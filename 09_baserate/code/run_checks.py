import sys, csv, itertools
from decimal import Decimal
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, "D:/Giorcelli_Audit/code")
from checks import sd_upper_bound, sd_bound_check, binary_sd, grim, half_unit, num

BASE = "D:/Giorcelli_Audit/09_baserate/"

def rescale(s, scale):
    """Shift a printed percent string to a share string, keeping printed precision."""
    if scale == 1:
        return s
    d = Decimal(s) / Decimal(scale)
    return format(d, "f")

def interval(s):
    return num(s) - half_unit(s), num(s) + half_unit(s)

out = []
for r in csv.DictReader(open(BASE + "cells_input.csv", encoding="utf-8")):
    ct = r["check_type"]
    scale = int(r["scale"] or 1)
    rec = {k: r[k] for k in ("paper", "table", "page", "variable", "check_type")}
    rec["printed"] = ""
    rec["bound"] = ""
    if ct in ("binary", "binary_ambiguous"):
        p, sd = rescale(r["mean"], scale), rescale(r["sd"], scale)
        n = int(r["n"]) if r["n"] else None
        lo, hi = binary_sd(p, n)
        slo, shi = interval(sd)
        ok = shi >= lo and slo <= hi
        rec["printed"] = f"mean={r['mean']} sd={r['sd']} n={r['n'] or 'NA'}" + (f" (percent)" if scale != 1 else "")
        rec["bound"] = f"binary SD range [{lo * scale:.4f}, {hi * scale:.4f}]"
    elif ct == "sd_bound":
        n = int(r["n"]) if r["n"] else None
        res = sd_bound_check(r["mean"], r["sd"], r["min"], r["max"], n)
        ok = res["possible"]
        rec["printed"] = f"mean={r['mean']} sd={r['sd']} min={r['min']} max={r['max']} n={r['n']}"
        rec["bound"] = f"SD upper bound {res['sd_upper_bound']}"
    elif ct in ("grim", "grim_ambiguous_n"):
        if "-" in r["n"]:
            a, b = map(int, r["n"].split("-"))
            ns = range(a, b + 1)
        else:
            ns = [int(r["n"])]
        good = [n for n in ns if grim(r["mean"], n)]
        ok = bool(good)
        rec["printed"] = f"mean={r['mean']} n={r['n']}"
        rec["bound"] = "consistent n: " + (",".join(map(str, good)) if good else "none")
    elif ct == "subgroup":
        p_lo, p_hi = interval(r["mean"])
        cands = []
        for g1, g2, w in itertools.product(interval(r["g1_mean"]), interval(r["g2_mean"]), interval(r["w2"])):
            cands.append(g1 + w * (g2 - g1))
        i_lo, i_hi = min(cands), max(cands)
        ok = i_hi >= p_lo and i_lo <= p_hi
        rec["printed"] = f"pooled={r['mean']} g1={r['g1_mean']} g2={r['g2_mean']} w2={r['w2']}"
        rec["bound"] = f"implied pooled range [{i_lo:.4f}, {i_hi:.4f}] vs printed [{p_lo:.4f}, {p_hi:.4f}]"
    else:
        raise ValueError(ct)
    rec["result"] = "pass" if ok else "fail"
    rec["counts_as_cat1"] = "y" if (not ok and ct in ("binary", "sd_bound", "grim", "subgroup")) else "n"
    rec["verified_on_image"] = ""
    rec["note"] = r["note"]
    out.append(rec)

fields = ["paper", "table", "page", "variable", "check_type", "printed", "bound", "result", "counts_as_cat1", "verified_on_image", "note"]
with open(BASE + "baserate_cells_raw.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(out)
print(len(out), "cells")
for o in out:
    if o["result"] == "fail":
        print("FAIL", o["paper"], o["table"], "p", o["page"], o["variable"], o["check_type"], o["printed"], o["bound"])
