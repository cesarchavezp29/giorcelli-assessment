"""Faith, Interrupted (Giorcelli, Havari, Sinani, JMP 3 Dec 2026): arithmetic checks of all tables.
Usage: python -I agent3_faith_tables.py <path to faith_interrupted.txt>"""
import sys, os, math, statistics, re
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from checks import binary_sd, sd_bound_check, half_unit, num

txt = open(sys.argv[1], encoding="utf-8").read().splitlines()

def pnorm2(t):
    return math.erfc(abs(t) / math.sqrt(2))

def stars_ok(coef, se, st, df=None):
    t = abs(coef / se) if se else float("inf")
    p = pnorm2(t)
    exp = 3 if p < 0.01 else 2 if p < 0.05 else 1 if p < 0.10 else 0
    return t, p, exp, exp == st

# ---------------- Table A.1 / A.2 ----------------
print("=== Table A.2 parse (61 districts) ===")
def block(start_pat, end_pat):
    i = next(k for k, l in enumerate(txt) if start_pat in l)
    return i
rows = []
i = next(k for k, l in enumerate(txt) if l.strip() == "Population 1945" and k > 1800)  # header of A.2
k = i + 1
cur = []
stop_markers = ("Table A.3",)
while not txt[k].startswith("Table A.3"):
    l = txt[k].strip()
    if l.startswith("<<<PAGE") or l.startswith("Table A.2") or l in ("District", "Share Illiterate Adults", "Share Catholic", "Share Orthodox", "Share Muslim", "Population 1945") or re.fullmatch(r"\d{2}", l):
        k += 1; continue
    cur.append(l); k += 1
assert len(cur) % 6 == 0, len(cur)
for j in range(0, len(cur), 6):
    name, ill, cat, orth, mus, pop = cur[j:j+6]
    rows.append(dict(name=name, ill=ill, cat=cat, orth=orth, mus=mus, pop=pop))
print("districts parsed:", len(rows))
names = [r["name"] for r in rows]
dups = {n for n in names if names.count(n) > 1}
print("duplicate district names:", dups)
for r in rows:
    s = num(r["cat"]) + num(r["orth"]) + num(r["mus"])
    if abs(s - 100) > 0.0025:
        print(f"  row-sum != 100: {r['name']} {s:.3f}")
print("all row sums of religion shares within 100 +/- 0.0025 checked")

def summ(key):
    v = [num(r[key]) for r in rows]
    return len(v), statistics.mean(v), statistics.stdev(v), min(v), statistics.median(v), max(v)
A1 = {"ill": ("42.101", "7.035", "24.518", "42.526", "54.745"),
      "cat": ("11.047", "26.052", "0.000", "0.211", "97.810"),
      "orth": ("18.903", "24.743", "0.024", "8.685", "99.603"),
      "mus": ("70.050", "29.904", "0.397", "80.985", "99.948"),
      "pop": ("18,550", "15,770", "411", "15,565", "95,853")}
print("=== Table A.1 recomputed from Table A.2 ===")
for key, pr in A1.items():
    n, m, s, lo, md, hi = summ(key)
    print(f"  {key}: N={n} mean={m:.3f} (pr {pr[0]}) sd={s:.3f} (pr {pr[1]}) min={lo} (pr {pr[2]}) median={md} (pr {pr[3]}) max={hi} (pr {pr[4]})")
    print("     SD bound check:", sd_bound_check(pr[0], pr[1], pr[2], pr[4], 61))
pops = [num(r["pop"]) for r in rows]
tot = sum(pops)
print(f"Sum of 1945 district populations = {tot:,.0f}; 61 x 18,550 = {61*18550:,}")
for key in ("cat", "orth", "mus", "ill"):
    w = sum(num(r[key]) * num(r["pop"]) for r in rows) / tot
    print(f"  population-weighted {key} = {w:.2f}%")
print("  population-weighted Christian (cat+orth) = %.2f%%" % (sum((num(r['cat'])+num(r['orth'])) * num(r['pop']) for r in rows) / tot))
for r in rows:
    if r["name"].startswith(("Kurbin", "Kavaj", "Tiran", "Shkod", "Kor")):
        print("   ", r)

# ---------------- Table A.6 weighted share consistency ----------------
print("=== Table A.6: weighted Muslim share vs Muslim share ===")
i = next(k for k, l in enumerate(txt) if l.startswith("Table A.6"))
j = next(k for k, l in enumerate(txt) if l.startswith("Table A.7"))
seg = [l.strip() for l in txt[i:j]]
a6 = []
k = 0
while k < len(seg) - 5:
    if re.fullmatch(r"\d{1,2}", seg[k]) and k + 6 < len(seg) and seg[k+5] in ("TRUE", "FALSE"):
        a6.append((int(seg[k]), seg[k+1], seg[k+2], seg[k+3], seg[k+4], seg[k+5], seg[k+6])); k += 7
    else:
        k += 1
print("A.6 rows:", len(a6))
ratios = []
for no, nm, rni, w, sh, mm, cm in a6:
    r = num(sh) / num(w)
    lo = num(sh) / (num(w) + 0.005); hi = num(sh) / max(num(w) - 0.005, 1e-9)
    ratios.append((nm, r, lo, hi, mm, cm, num(w)))
glo = max(x[2] for x in ratios); ghi = min(x[3] for x in ratios)
print(f"  implied national Muslim share interval intersection: [{glo:.2f}, {ghi:.2f}]")
for nm, r, lo, hi, mm, cm, w in ratios:
    if not (lo <= 73.2 <= hi):
        print(f"   {nm}: implied {r:.2f} [{lo:.2f},{hi:.2f}]")
    if (w >= 1) != (mm == "TRUE"):
        print(f"   label check {nm}: w={w} MuslimMaj={mm}")
    if (mm == "TRUE") == (cm == "TRUE"):
        print(f"   both/neither {nm}")
# match A.6 Muslim share to A.2
a2m = {re.sub(r"[^a-z]", "", r["name"].lower().replace("¨", "")): r for r in rows}
print("  A.6 Muslim share vs A.2 Muslim share (2dp):")
for no, nm, rni, w, sh, mm, cm in a6:
    cands = [r for r in rows if abs(num(r["mus"]) - num(sh)) < 0.006]
    if not cands:
        print("    no A.2 match for", nm, sh)

# ---------------- Table A.3 ----------------
print("=== Table A.3 religious buildings / lapidare ===")
i = next(k for k, l in enumerate(txt) if l.startswith("Table A.3:"))
k = i + 1
cells = []
while txt[k].strip() != "Total":
    l = txt[k].strip()
    if l.startswith("<<<PAGE") or l.startswith("Table A.3") or l in ("District", "Christian (total)", "Muslim (total)", "Total buildings", "Lapidare") or (re.fullmatch(r"\d{2}", l) and k + 1 < len(txt) and txt[k+1].startswith("<<<PAGE")):
        k += 1; continue
    cells.append(l); k += 1
a3 = [cells[j:j+5] for j in range(0, len(cells), 5)]
print("A.3 rows:", len(a3))
sc = sm = st = sl = 0
for nm, c, m, t, lp in a3:
    c, m, t, lp = int(c), int(m), int(t), int(lp)
    sc += c; sm += m; st += t; sl += lp
    if c + m != t:
        print(f"   row mismatch {nm}: {c}+{m}={c+m} vs total {t}")
print(f"  column sums: Christian {sc} (pr 171), Muslim {sm} (pr 40), Total {st} (pr 216), Lapidare {sl} (pr 659); 171+40={171+40}")
a3n = [r[0] for r in a3]
print("  duplicates in A.3:", {n for n in a3n if a3n.count(n) > 1})

# ---------------- Table 1 ----------------
print("=== Table 1 ===")
for lab, c, s, st in [("const c1", 0.299, 0.845, 0), ("const c2", 0.158, 1.29, 3), ("father c1", .358, .014, 3), ("father c2", .190, .013, 3),
                      ("mother c1", .129, .007, 3), ("mother c2", .055, .006, 3), ("share c1", .262, .029, 3), ("share c2", .229, .048, 3),
                      ("year c1", -0.0001, 0.0004, 0), ("year c2", -0.008, 0.0007, 3)]:
    t, p, e, ok = stars_ok(c, s, st)
    print(f"  {lab}: t={t:.2f} p={p:.4f} stars printed {st} expected {e} {'OK' if ok else 'MISMATCH'}")
for col, b, bse, cst in [("c1", -0.0001, 0.0004, 0.845), ("c2", -0.008, 0.0007, 1.29)]:
    for yr in (1957, 1961.5, 1966):
        print(f"  {col}: year-coef x {yr} = {b*yr:.3f}; year-SE x {yr} = {bse*yr:.3f} (constant SE printed {cst})")
# LPM: mean(y) = const + sum b_k mean(x_k); bounds with year in [1957,1966], regressors in [0,1]
for col, c, bf, bm, bs, by, hy in [("c2", 0.158, .190, .055, .229, -0.008, 0.0005), ("c1", 0.299, .358, .129, .262, -0.0001, 0.00005)]:
    hi = c + bf + bm + bs + (by + hy) * 1957
    lo = c + (by - hy) * 1966
    print(f"  {col}: implied mean(Child) range if Birth year enters as calendar year: [{lo:.2f}, {hi:.2f}]")

# ---------------- Table 2 / A.10 ----------------
print("=== Table 2 and A.10 ===")
T2 = {"Chr": [(-5.283, .934, 3), (-11.250, 1.763, 3), (-9.857, 1.962, 3), (-10.784, 3.065, 3)],
      "Mus": [(-7.033, .755, 3), (-9.829, .909, 3), (-7.499, 1.744, 3), (-10.216, .997, 3)],
      "Alb": [(11.999, 1.061, 3), (14.195, 1.771, 3), (6.953, 6.565, 0), (17.516, 3.163, 3), (11.217, 1.133, 3), (11.651, 1.621, 3), (12.394, 1.318, 3)]}
A10 = {"Chr": [(-20.027, 3.541, 3), (-19.121, 2.997, 3), (-15.363, 3.058, 3), (-24.538, 6.975, 3)],
       "Mus": [(-26.323, 2.827, 3), (-27.290, 2.524, 3), (-22.498, 5.233, 3), (-27.699, 2.702, 3)],
       "Alb": [(42.611, 3.768, 3), (88.668, 11.065, 3), (51.087, 48.238, 0), (74.444, 13.442, 3), (32.337, 3.265, 3), (34.272, 4.768, 3), (35.846, 3.812, 3)]}
cols = {"Chr": ["1", "2", "3", "4"], "Mus": ["1", "5", "6", "7"], "Alb": ["1", "2", "3", "4", "5", "6", "7"]}
for g in T2:
    for (b, s, st), (b2, s2, st2), cl in zip(T2[g], A10[g], cols[g]):
        for tag, bb, ss, sst in (("T2", b, s, st), ("A10", b2, s2, st2)):
            t, p, e, ok = stars_ok(bb, ss, sst)
            if not ok:
                print(f"  {tag} {g} col{cl}: t={t:.2f} stars {sst} expected {e} MISMATCH")
        print(f"  {g} col{cl}: pct/pp coef ratio {b2/b:.3f}  SE ratio {s2/s:.3f}  t(pp)={b/s:.2f} t(pct)={b2/s2:.2f}  implied pre-ban mean {100*b/b2:.1f}%")
print("  Text: intro Christian 20% (5pp), Muslim 22.6% (7pp), Albanian +46% (12pp); abstract 'religious names reduced by 46%'; sec 5.3.1: 20%, 26.3%, 42.6%")
print("  A.14 pooled N 27556 vs 13,030 + 14,526 =", 13030 + 14526)

# ---------------- Table 3 ----------------
print("=== Table 3 ===")
T3 = [("PriorSec", [(1.051, .482, 2), (-0.752, .522, 0), (0.696, .322, 2), (-0.886, .401, 2)]),
      ("OppShare", [(1.240, .556, 2), (-0.040, .604, 0), (0.224, .296, 0), (-0.253, .391, 0)]),
      ("Illit", [(-0.691, .611, 0), (1.740, .619, 3), (-1.114, .292, 3), (0.807, .417, 1)]),
      ("Bldg", [(0.562, .413, 0), (-1.195, .409, 3), (0.456, .280, 0), (0.111, .297, 0)]),
      ("Monum", [(0.885, .490, 1), (-1.021, .511, 1), (0.803, .294, 3), (-0.308, .381, 0)])]
for nm, cs in T3:
    for j, (b, s, st) in enumerate(cs):
        t, p, e, ok = stars_ok(b, s, st)
        print(f"  {nm} col{j+1}: t={t:.3f} p={p:.4f} printed {st} expected(normal) {e} {'OK' if ok else 'MISMATCH'}")

# ---------------- Table 4, A.17, A.18 ----------------
print("=== Table 4 / A.17 / A.18 stars ===")
T4 = [(-0.355, .213, 1), (0.012, .092, 0), (0.052, .057, 0), (0.049, .107, 0), (-0.102, .115, 0), (-0.348, .166, 2),
      (0.040, .027, 0), (0.013, .012, 0), (-0.005, .007, 0), (-0.011, .014, 0), (0.013, .016, 0), (0.021, .022, 0),
      (-0.036, .036, 0), (-0.044, .015, 3), (-0.004, .010, 0), (0.015, .018, 0), (-0.009, .020, 0), (0.013, .028, 0)]
A17 = [(-0.066, .041, 0), (-0.177, .190, 0), (0.012, .092, 0), (-0.010, .052, 0), (0.005, .006, 0), (-0.009, .024, 0), (0.013, .012, 0), (0.004, .007, 0),
       (-0.006, .007, 0), (0.004, .032, 0), (-0.044, .015, 3), (-0.014, .009, 0),
       (-0.331, .223, 0), (-0.003, .018, 0), (-0.105, .043, 2), (-0.278, .202, 0), (-0.355, .213, 1),
       (0.051, .030, 1), (0.004, .003, 0), (0.008, .006, 0), (0.040, .025, 0), (0.040, .027, 0),
       (-0.054, .038, 0), (-0.003, .003, 0), (-0.004, .008, 0), (-0.040, .034, 0), (-0.036, .036, 0)]
A18 = [(0.052, .057, 0), (0.049, .107, 0), (-0.014, .031, 0), (0.011, .028, 0), (0.075, .081, 0),
       (-0.005, .007, 0), (-0.011, .014, 0), (0.001, .004, 0), (-0.004, .004, 0), (-0.022, .011, 2),
       (-0.004, .010, 0), (0.015, .018, 0), (-0.002, .005, 0), (0.002, .005, 0), (-0.002, .014, 0),
       (-0.214, .274, 0), (-0.236, .260, 0), (0.015, .243, 0), (-0.163, .248, 0), (-0.117, .187, 0), (-0.102, .115, 0),
       (0.051, .037, 0), (0.026, .034, 0), (-0.031, .031, 0), (0.021, .033, 0), (0.028, .024, 0), (0.013, .016, 0),
       (-0.018, .046, 0), (-0.014, .044, 0), (0.028, .041, 0), (-0.024, .042, 0), (-0.007, .031, 0), (-0.009, .020, 0),
       (-0.003, .047, 0), (0.001, .061, 0), (-0.140, .084, 1), (-0.116, .089, 0), (-0.127, .090, 0), (-0.348, .166, 2),
       (-0.009, .006, 0), (-0.016, .008, 2), (0.013, .012, 0), (0.029, .012, 2), (0.007, .012, 0), (0.021, .022, 0),
       (0.012, .008, 0), (0.015, .010, 0), (0.006, .014, 0), (-0.034, .016, 2), (0.010, .015, 0), (0.013, .028, 0)]
for nm, tab in (("T4", T4), ("A17", A17), ("A18", A18)):
    bad = []
    for b, s, st in tab:
        t, p, e, ok = stars_ok(b, s, st)
        if not ok:
            # tolerate rounding of b and s
            tl = (abs(b) - half_unit(f"{abs(b):.3f}")) / (s + half_unit(f"{s:.3f}"))
            th = (abs(b) + half_unit(f"{abs(b):.3f}")) / (s - half_unit(f"{s:.3f}"))
            bad.append((b, s, st, e, round(t, 3), round(tl, 3), round(th, 3)))
    print(f"  {nm}: {len(tab)} cells, star mismatches (coef, se, printed, expected, t, t_lo, t_hi): {bad}")
print("  cross-table: T4 'Proud' obs 2122 vs A18 2122; 'Important born' 1201/1201; SRS T4 1044 vs A17 1044 vs A8 1045; Raised 474 vs A8 476")

# ---------------- Table A.8 ----------------
print("=== Table A.8 summary stats ===")
A8 = [("Religious person", "2.67", "0.53", "1", "3", 2074, 0), ("Attend", "3.87", "2.14", "1", "8", 2160, 0), ("Raised", "0.40", "0.49", "0", "1", 476, 1),
      ("Comfort", "0.59", "0.49", "0", "1", 1423, 1), ("God importance", "7.51", "2.81", "1", "10", 2129, 0), ("Believe God", "0.95", "0.23", "0", "1", 2103, 1),
      ("Afterlife", "0.27", "0.44", "0", "1", 1710, 1), ("Proud", "3.53", "0.67", "1", "4", 2124, 0), ("Born here", "3.12", "0.90", "1", "4", 1201, 0),
      ("Trust", "1.15", "0.36", "1", "2", 2038, 2), ("Party", "0.09", "0.29", "0", "1", 1691, 1), ("Interest", "2.11", "0.96", "1", "4", 2170, 0),
      ("Left", "5.70", "2.79", "1", "10", 1845, 0), ("Income eq", "5.49", "2.85", "1", "10", 2136, 0), ("State own", "4.01", "2.71", "1", "10", 2097, 0),
      ("Govt resp", "5.60", "2.94", "1", "10", 2169, 0), ("Competition", "2.99", "2.19", "1", "10", 2123, 0), ("Demo good", "3.66", "0.58", "1", "4", 2091, 0),
      ("Demo better", "3.49", "0.59", "1", "4", 1509, 0), ("Econ runs well", "2.81", "0.75", "1", "4", 1470, 0), ("Decisive", "2.70", "0.84", "1", "4", 1433, 0),
      ("Order", "2.78", "0.83", "1", "4", 1449, 0), ("SRS", "-0.17", "1.76", "-4.84", "2.26", 1045, 0), ("SIRS", "-0.16", "1.69", "-4.67", "1.75", 1049, 0)]
for nm, m, s, lo, hi, n, b in A8:
    r = sd_bound_check(m, s, lo, hi, n)
    extra = ""
    if b:
        p = m if b == 1 else f"{num(m)-1:.2f}"
        blo, bhi = binary_sd(p, n)
        extra = f" binary SD range [{blo:.3f},{bhi:.3f}] {'OK' if blo - half_unit(s) <= num(s) <= bhi + half_unit(s) else 'MISMATCH'}"
    print(f"  {nm}: UB {r['sd_upper_bound']} printed {s} {'OK' if r['possible'] else 'IMPOSSIBLE'}{extra}")
print("  note: A.8 statistics may be survey-weighted; binary SD identity holds for weighted moments too (with weighted p)")

# ---------------- Table A.9 ----------------
print("=== Table A.9 event study ===")
i = next(k for k, l in enumerate(txt) if l.startswith("Table A.9"))
j = next(k for k, l in enumerate(txt) if l.startswith("Table A.10"))
seg = [l.strip() for l in txt[i:j]]
coef = {}; ses = {}
k = 0
while k < len(seg):
    m = re.fullmatch(r"T bin=(\d+)", seg[k])
    if m:
        b = int(m.group(1)); vals = []; kk = k + 1
        while len(vals) < 6:
            l = seg[kk]
            if re.fullmatch(r"\(?-?\d+\.\d+\)?∗*|\(\.\)", l):
                vals.append(l)
            kk += 1
        coef[b] = vals[:3]; ses[b] = vals[3:]; k = kk
    else:
        k += 1
print("bins parsed:", len(coef), min(coef), max(coef))
def val(s):
    return float(s.replace("∗", ""))
def st(s):
    return s.count("∗")
mism = []
pre_sig = {0: 0, 1: 0, 2: 0}
for b in sorted(coef):
    for g in range(3):
        c = coef[b][g]; s = ses[b][g]
        if s == "(.)":
            continue
        se = float(s.strip("()"))
        t, p, e, ok = stars_ok(val(c), se, st(c))
        if not ok:
            mism.append((b, ["Chr", "Mus", "Alb"][g], c, se, round(t, 3)))
        if b < 354 and p < 0.05:
            pre_sig[g] += 1
print("  star mismatches (bin, group, coef, se, t):", mism)
npre = len([b for b in coef if b < 354])
print(f"  pre-ban bins: {npre}; significant at 5% (normal): Chr {pre_sig[0]}, Mus {pre_sig[1]}, Alb {pre_sig[2]}")
print("  pre-ban Albanian coefs positive:", sum(val(coef[b][2]) > 0 for b in coef if b < 354), "of", npre)
for g, nmg, t2 in ((0, "Chr", -5.283), (1, "Mus", -7.033), (2, "Alb", 11.999)):
    pre = [val(coef[b][g]) for b in coef if b <= 354]
    post = [val(coef[b][g]) for b in coef if b > 354]
    post10 = [val(coef[b][g]) for b in coef if 354 < b <= 474]
    print(f"  {nmg}: mean pre (incl ref) {statistics.mean(pre):.3f}; mean post (all {len(post)}) {statistics.mean(post):.3f}; mean post10 ({len(post10)}) {statistics.mean(post10):.3f};"
          f" post - pre = {statistics.mean(post)-statistics.mean(pre):.3f} / post10 - pre = {statistics.mean(post10)-statistics.mean(pre):.3f} (Table 2 col1 {t2})")
print("  sample months: bins 234..486 step 3 ->", (486 - 234) // 3 + 1, "bins x 3 months =", 3 * ((486 - 234) // 3 + 1), "; x 61 districts =", 61 * 3 * ((486 - 234) // 3 + 1), "cells max vs N 15,112")

# ---------------- A.11 vs A.12 identical ----------------
i11 = next(k for k, l in enumerate(txt) if l.startswith("Table A.11"))
i12 = next(k for k, l in enumerate(txt) if l.startswith("Table A.12"))
i13 = next(k for k, l in enumerate(txt) if l.startswith("Table A.13"))
b11 = [l for l in txt[i11 + 1:i12] if not l.startswith("<<<PAGE") and not re.fullmatch(r"\d{2}", l.strip())]
b12 = [l for l in txt[i12 + 1:i13] if not l.startswith("<<<PAGE")]
print("=== A.11 vs A.12 identical body:", b11 == b12, len(b11), len(b12))
print("  A.11/A.12 star checks:")
for b, s, stt in [(-25.365, 4.591, 3), (-14.264, 3.282, 3), (36.542, 3.773, 3), (19.957, 3.570, 3), (3.539, .494, 3), (1.270, .471, 3), (3.448, .611, 3), (3.085, .574, 3),
                  (1.755, .614, 3), (1.153, .415, 3), (-3.171, .652, 3), (-2.093, .484, 3), (-20.317, 4.088, 3), (-30.177, 3.604, 3), (14.695, 2.648, 3), (28.836, 3.142, 3),
                  (1.450, .588, 2), (1.087, .433, 2), (1.959, .509, 3), (1.127, .456, 2), (1.797, .628, 3), (1.065, .513, 2), (-0.521, .368, 0), (-1.088, .529, 2)]:
    t, p, e, ok = stars_ok(b, s, stt)
    if not ok:
        print(f"    {b} ({s}) t={t:.3f} printed {stt} expected {e}")
print("  A.14 stars:")
for b, s, stt in [(-0.709, .333, 2), (-1.354, .575, 2), (-0.025, .363, 0)]:
    print("   ", b, s, stars_ok(b, s, stt))
print("  A.14 equality p=0.055: z for difference if independent:", round((-1.354 + 0.025) / math.sqrt(.575**2 + .363**2), 3), "p=", round(pnorm2((-1.354 + 0.025) / math.sqrt(.575**2 + .363**2)), 3))

# ---------------- A.15 / A.16 ----------------
print("=== A.15 / A.16 ===")
A15 = [[(-1.686, 1.442, 0), (-1.600, 1.511, 0), (7.037, 1.917, 3), (4.834, 1.911, 2), (-7.633, 1.706, 3), (12.456, 1.676, 3)],
       [(-3.217, 1.661, 1), (2.126, 2.071, 0), (9.661, 2.296, 3), (9.648, 2.124, 3), (-12.274, 1.654, 3), (16.959, 1.910, 3)],
       [(-5.415, 1.708, 3), (2.339, 1.765, 0), (9.664, 2.759, 3), (2.887, 2.075, 0), (-7.678, 1.619, 3), (7.899, 1.934, 3)],
       [(-4.362, 1.541, 3), (0.131, 1.351, 0), (4.467, 2.775, 0), (1.276, 2.332, 0), (-0.615, 2.212, 0), (3.565, 2.777, 0)],
       [(-0.065, 1.909, 0), (-1.756, 1.969, 0), (2.206, 3.001, 0), (5.813, 2.941, 1), (-2.328, 1.940, 0), (3.169, 1.995, 0)]]
A16 = [[(-2.756, 2.357, 0), (-2.815, 2.659, 0), (15.711, 4.281, 3), (11.465, 4.532, 2), (-13.422, 2.999, 3), (26.918, 3.621, 3)],
       [(-5.146, 2.657, 1), (3.779, 3.681, 0), (21.514, 5.112, 3), (23.631, 5.202, 3), (-21.261, 2.865, 3), (37.426, 4.215, 3)],
       [(-8.342, 2.631, 3), (4.112, 3.103, 0), (20.598, 5.881, 3), (7.369, 5.297, 0), (-13.043, 2.750, 3), (17.591, 4.307, 3)],
       [(-6.438, 2.274, 3), (0.227, 2.350, 0), (9.156, 5.687, 0), (3.267, 5.969, 0), (-1.014, 3.648, 0), (7.889, 6.144, 0)],
       [(-0.093, 2.755, 0), (-3.048, 3.418, 0), (4.429, 6.026, 0), (15.377, 7.779, 1), (-3.787, 3.155, 0), (7.120, 4.483, 0)]]
for pi, (r15, r16) in enumerate(zip(A15, A16)):
    for cj, ((b, s, a), (b2, s2, a2)) in enumerate(zip(r15, r16)):
        for tag, bb, ss, aa in (("A15", b, s, a), ("A16", b2, s2, a2)):
            t, p, e, ok = stars_ok(bb, ss, aa)
            if not ok:
                print(f"  {tag} panel {'ABCDE'[pi]} col{cj+1}: {bb} ({ss}) t={t:.3f} printed {aa} expected {e}")
        print(f"  panel {'ABCDE'[pi]} col{cj+1}: coef ratio {b2/b:.3f} SE ratio {s2/s:.3f} -> implied pre-mean {100*b/b2:.1f}%")

# ---------------- A.20 validation ----------------
print("=== A.20 validation arithmetic ===")
cells = [(40, .625), (41, .951), (43, .860), (87, .759), (49, .531), (71, .817)]
corr = [round(n * a) for n, a in cells]
print("  correct counts:", corr, "check pct:", [round(100 * c / n, 1) for c, (n, a) in zip(corr, cells)])
ncl = sum(n for n, a in cells); nco = sum(corr)
print(f"  classified {ncl}, correct {nco}, accuracy {100*nco/ncl:.2f}% (pr 75.8); coverage 43.8% -> test N = {ncl/0.438:.1f}")
for nt in (756, 757, 758):
    print(f"   test N {nt}: coverage {100*ncl/nt:.2f}%, unconditional acc {100*nco/nt:.2f}% (pr 33.2)")
G = 1689 + 967 + 1134
print(f"  gazetteer {G}: Alb {100*1689/G:.2f} Mus {100*1134/G:.2f} Chr {100*967/G:.2f} (pr 44.6/29.9/25.5); 20% = {0.2*G:.1f}")
print("  recall Muslim", round(100 * (37 + 58) / (0.2 * 1134), 1), "Christian", round(100 * (39 + 26) / (0.2 * 967), 1))
print("  register mix 38.6+13.0+19.2+22.5+6.7 =", round(38.6 + 13.0 + 19.2 + 22.5 + 6.7, 1))
print("  A.4: 2372+1022+1629 =", 2372 + 1022 + 1629, "-> after cleaning", 1689 + 967 + 1134)
print("=== Sec 2: 740+609+158+530 =", 740 + 609 + 158 + 530, "of 2,169 ; 216/2169 =", round(216 / 2169, 3))
print("=== Footnote 10 shares: Muslim-named fathers 43+30+17 =", 43 + 30 + 17, "; Christian-named 64+20+12 =", 64 + 20 + 12)
print("=== Text: Shkoder Christian 40.063+2.559 =", round(40.063 + 2.559, 3), "Muslim 57.378 (text 42.6 / 57.3)")

print("=== Star re-check with t(60) critical values (61 district clusters) for flagged cells ===")
T60 = (1.6706, 2.0003, 2.6603)
for lab, b, se, st in [("T3 Monum col2", -1.021, .511, 1), ("A9 bin261 Alb", 2.592, 1.312, 1), ("A9 bin288 Alb", 2.532, .972, 2), ("A9 bin303 Alb", 2.643, 1.0, 2),
                       ("A9 bin345 Alb", 2.394, .918, 2), ("A15 E col4", 5.813, 2.941, 1), ("A16 E col4", 15.377, 7.779, 1), ("T3 Illit col2", 1.740, .619, 3),
                       ("T3 Illit col4", .807, .417, 1), ("T3 Monum col3", .803, .294, 3), ("T3 Bldg col2", -1.195, .409, 3), ("T1 const c2", .158, 1.29, 3)]:
    t = abs(b / se); e = 3 if t > T60[2] else 2 if t > T60[1] else 1 if t > T60[0] else 0
    print(f"  {lab}: t={t:.3f} printed {st} expected t60 {e} {'OK' if e == st else 'MISMATCH'}")

print("=== A.9 all cells under t(60) ===")
bad60 = []
for b in sorted(coef):
    for g in range(3):
        c = coef[b][g]; s_ = ses[b][g]
        if s_ == "(.)":
            continue
        t = abs(val(c) / float(s_.strip("()")))
        e = 3 if t > T60[2] else 2 if t > T60[1] else 1 if t > T60[0] else 0
        if e != c.count("∗"):
            bad60.append((b, g, c, s_, round(t, 3), e))
print("  mismatches under t60:", bad60)

print("=== A.9 pre-ban significance under t(60) ===")
cnt = [0, 0, 0]
for b in coef:
    if b >= 354:
        continue
    for g in range(3):
        t = abs(val(coef[b][g]) / float(ses[b][g].strip("()")))
        if t > T60[1]:
            cnt[g] += 1
print("  pre-ban bins with |t| > 2.0003: Chr %d, Mus %d, Alb %d of 40" % tuple(cnt))
print("  pre-ban bins with any star printed: Chr %d, Mus %d, Alb %d" % tuple(sum(1 for b in coef if b < 354 and coef[b][g].count("∗") > 0) for g in range(3)))

print("=== Table A.7 vs Table A.6 (A.7 rows taken in alphabetical order of A.6 names) ===")
i7 = next(k for k, l in enumerate(txt) if l.strip() == "Majority religion from Pop. Census 1945")
j7 = next(k for k, l in enumerate(txt) if l.startswith("Table A.7"))
seg7 = [l.strip() for l in txt[i7 + 1:j7]]
a7 = [(int(seg7[k]), float(seg7[k + 1]), seg7[k + 2]) for k in range(0, len(seg7), 3)]
print("  A.7 rows:", len(a7), "christian labels:", sum(1 for r in a7 if r[2] == "christian"))
a6s = sorted(a6, key=lambda r: r[1].lower())
print("  A.6 Christian-concentrated count:", sum(1 for r in a6 if r[6] == "TRUE"))
agree = 0; diffs = []
for (no, v7, lab7), r6 in zip(a7, a6s):
    lab6 = "christian" if r6[6] == "TRUE" else "muslim"
    agree += lab6 == lab7
    diffs.append(v7 - num(r6[2]))
    print(f"   {no:2d} {r6[1]:<20s} A6 RNI {r6[2]:>6s} ({lab6})  A7 {v7:6.2f} ({lab7})")
print("  label agreement:", agree, "of", len(a7), "; mean |RNI diff|", round(statistics.mean(abs(d) for d in diffs), 2))
print("  A.7 RNI range", min(r[1] for r in a7), max(r[1] for r in a7), "; A.6 range", min(num(r[2]) for r in a6), max(num(r[2]) for r in a6))
