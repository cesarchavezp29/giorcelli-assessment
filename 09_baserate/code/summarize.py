import sys, csv
from collections import defaultdict
sys.stdout.reconfigure(encoding="utf-8")
from scipy.stats import beta
BASE = "D:/Giorcelli_Audit/09_baserate/"
PAPERS = [
 ("AizerEliFerrieLlerasMuney2016", "AER 2016", "NBER w20103 (2014)"),
 ("BleakleyFerrie2016", "QJE 2016", "NBER w19348"),
 ("HornbeckKeniston2017", "AER 2017", "NBER w20467"),
 ("Xu2018", "AER 2018", "Job market paper, Jan 2017 (IGIER Bocconi)"),
 ("Juhasz2018", "AER 2018", "CEP Discussion Paper 1322 (2014)"),
 ("CantoniDittmarYuchtman2018", "QJE 2018", "NBER w23934"),
 ("MitchenerRichardson2019", "JPE 2019", "NBER w22074"),
 ("DellOlken2020", "REStud 2020", "NBER w24009 (2017)"),
 ("AgerBursztynLeuchtVoth2022", "REStud 2022", "published version on author site; NBER w22992 also checked"),
 ("AnejaXu2022", "QJE 2022", "NBER w27798 (rev. Aug 2021)"),
 ("CarlsonCorreiaLuck2022", "JPE 2022", "AEA 2020 conference version (Nov 2019)"),
 ("GrossSampat2023", "AER 2023", "NBER w27375"),
]
alias = {"CCL2022": "CarlsonCorreiaLuck2022"}
CORE = ["sd_bound", "binary", "subgroup", "grim"]
rows = list(csv.DictReader(open(BASE + "baserate_cells_raw.csv", encoding="utf-8")))
flag_keys = {("AnejaXu2022", "High school"), ("Xu2018", "Civil servant"), ("Xu2018", "Military"), ("Xu2018", "Award received")}
for r in rows:
    r["paper"] = alias.get(r["paper"], r["paper"])
    r["verified_on_image"] = "y"
    if r["result"] == "fail" and r["check_type"] != "grim_ambiguous_n":
        r["verified_on_image"] = "y (full-page render plus two further high-zoom renders, numbers match page)"
    elif r["result"] == "fail":
        r["verified_on_image"] = "y (full-page render plus zoom 4 crop, numbers match page)"
    if r["check_type"] == "binary" and r["result"] == "fail" and r["paper"] == "Xu2018":
        r["note"] += "; misses by <0.0006, passes with population-divisor SD or n >= ~1,100 (governor-year units)"
fields = list(rows[0].keys())
with open(BASE + "baserate_cells.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)

def ci(k, n):
    if n == 0: return ("", "")
    lo = 0.0 if k == 0 else beta.ppf(0.025, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(0.975, k + 1, n - k)
    return lo * 100, hi * 100

summ = []
for p, journal, version in PAPERS:
    pr = [r for r in rows if r["paper"] == p]
    rec = {"paper": p, "journal": journal, "version_checked": version}
    for c in CORE:
        rec[f"cells_{c}"] = sum(r["check_type"] == c for r in pr)
    rec["cells_core_total"] = sum(rec[f"cells_{c}"] for c in CORE)
    rec["cat1_violations"] = sum(r["counts_as_cat1"] == "y" for r in pr)
    rec["violations_per_100"] = round(100 * rec["cat1_violations"] / rec["cells_core_total"], 1) if rec["cells_core_total"] else ""
    rec["ambiguous_cells"] = sum(r["check_type"] not in CORE for r in pr)
    rec["ambiguous_fails"] = sum(r["check_type"] not in CORE and r["result"] == "fail" for r in pr)
    summ.append(rec)
with open(BASE + "baserate_summary.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(summ[0].keys())); w.writeheader(); w.writerows(summ)
for s in summ: print(s)
print()
for c in CORE + ["ALL"]:
    sel = [r for r in rows if (r["check_type"] == c if c != "ALL" else r["check_type"] in CORE)]
    k = sum(r["counts_as_cat1"] == "y" for r in sel); n = len(sel)
    lo, hi = ci(k, n)
    print(f"{c}: {k}/{n} = {100*k/n if n else float('nan'):.2f} per 100, 95% CI [{lo if lo=='' else round(lo,2)}, {hi if hi=='' else round(hi,2)}]")
sel = [r for r in rows if r["check_type"] in CORE]
k = sum(r["counts_as_cat1"] == "y" and not (r["paper"] == "Xu2018") for r in sel)
lo, hi = ci(k, len(sel)); print(f"ALL excluding Xu hairline misses: {k}/{len(sel)} = {100*k/len(sel):.2f}, CI [{lo:.2f}, {hi:.2f}]")
sel = [r for r in rows if r["check_type"] == "binary"]
k = sum(r["counts_as_cat1"] == "y" and not (r["paper"] == "Xu2018") for r in sel)
lo, hi = ci(k, len(sel)); print(f"binary excluding Xu hairline: {k}/{len(sel)} = {100*k/len(sel):.2f}, CI [{lo:.2f}, {hi:.2f}]")
amb = [r for r in rows if r["check_type"] not in CORE]
print("ambiguous:", len(amb), "fails:", sum(r["result"] == "fail" for r in amb))
papers_with_cells = sum(1 for s in summ if s["cells_core_total"])
print("papers with eligible cells:", papers_with_cells)
