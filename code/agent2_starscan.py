"""Generic star-vs-(coef/SE) scan over text extracts.
Pairs a run of k coefficient lines with the following run of k '(se)' lines (column layout
produced by the PDF extractor). Reports pairs whose printed stars are outside the range
reachable under rounding of coef and SE (normal approximation; also t with df if given).
Usage: python -I agent2_starscan.py <txt> <first_page> <last_page> [df]"""
import re, sys, math
sys.stdout.reconfigure(encoding="utf-8")
class _N:
    @staticmethod
    def sf(x): return 0.5 * math.erfc(x / math.sqrt(2))
class stats:  # normal only; df argument treated via normal (scipy import avoided)
    norm = _N
    class t:
        @staticmethod
        def sf(x, df):
            # Hill-type approximation: inflate via Cornish-Fisher-free scaling
            z = x * (1 - 1 / (4 * df)) / math.sqrt(1 + x * x / (2 * df))
            return _N.sf(z)
STAR = "∗*"
num_re = re.compile(r"^\s*(-|−|–)?\s*(\d[\d,]*\.?\d*)\s*([∗*]{0,3})\s*$")
se_re = re.compile(r"^\s*[\(\[]\s*(-?\d[\d,]*\.?\d*)\s*[\)\]]\s*$")

def half(s):
    return 0.5 * 10 ** -len(s.split(".")[1]) if "." in s else 0.5

def lvl(p):
    return 3 if p < 0.01 else 2 if p < 0.05 else 1 if p < 0.1 else 0

def scan(path, p0, p1, df=None, verbose=False):
    lines = open(path, encoding="utf-8").read().split("\n")
    page = 0; recs = []
    for ln in lines:
        m = re.match(r"<<<PAGE (\d+)>>>", ln)
        if m: page = int(m.group(1)); continue
        if p0 <= page <= p1: recs.append((page, ln))
    out = []; n = 0
    i = 0
    while i < len(recs):
        # collect run of coef lines
        j = i; coefs = []
        while j < len(recs) and num_re.match(recs[j][1]):
            coefs.append(recs[j]); j += 1
        k = j; ses = []
        while k < len(recs) and se_re.match(recs[k][1]):
            ses.append(recs[k]); k += 1
        if coefs and ses and len(ses) <= len(coefs):
            cs = coefs[-len(ses):]
            for (pg, c), (_, s) in zip(cs, ses):
                mc = num_re.match(c); ms = se_re.match(s)
                cv = mc.group(2).replace(",", ""); sv = ms.group(1).replace(",", "")
                st = len(mc.group(3))
                try:
                    a, b = float(cv), float(sv)
                except ValueError:
                    continue
                if b <= 0: continue
                n += 1
                t = a / b
                tlo = max(a - half(cv), 0) / (b + half(sv)); thi = (a + half(cv)) / max(b - half(sv), 1e-12)
                lo = lvl(2 * stats.norm.sf(tlo)) if df is None else min(lvl(2 * stats.norm.sf(tlo)), lvl(2 * stats.t.sf(tlo, df)))
                hi = lvl(2 * stats.norm.sf(thi))
                if not (lo <= st <= hi):
                    sign = "-" if mc.group(1) else ""
                    out.append((pg, f"{sign}{cv}{'*'*st}", f"({sv})", round(t, 2), round(2 * stats.norm.sf(t), 4)))
            i = k if k > j else j + 1
        else:
            i = j if coefs else i + 1
    return n, out

if __name__ == "__main__":
    df = int(sys.argv[4]) if len(sys.argv) > 4 else None
    n, out = scan(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), df)
    print(f"{n} coef/SE pairs scanned on pp.{sys.argv[2]}-{sys.argv[3]}; {len(out)} star mismatches")
    for o in out: print("  p.%d coef %s se %s t=%.2f p_norm=%.4f" % o)
