"""Apply both SD bounds to every audited row with mean, SD, min and max, as in the control protocol.

Input: 07_pdf_checks/sd_cells_audited.csv (from count_sd_cells.py). Rows that the audit scripts checked through
the raw bound functions (Sino-Soviet Table 1, AER Table 2 plants) carry no SD there, so their printed SDs are
added below from the same transcriptions (code/agent2_sino.py, ledger T2-plants-sd).
own_range = False marks rows whose min and max come from another table (AER Table 2 uses the Table 1 range,
ESMWT A.33 uses the A.2 range). The control admits only rows that print their own min and max.
Output: 07_pdf_checks/sd_cells_symmetric.csv and the counts printed below.
"""
import sys, os
import pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from checks import sd_bound_check
from agent_common import sd_lb_check
from scipy.stats import fisher_exact

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = pd.read_csv(os.path.join(ROOT, "07_pdf_checks", "sd_cells_audited.csv"), dtype=str)
paper = {"aer2019_table1.py": "AER2019", "agent2_civvic.py": "CivVic", "agent3_faith_tables.py": "Faith",
         "agent_esmwt_tables.py": "ESMWT", "agent_twi_table1.py": "TWI", "agent_twi_tableA15.py": "TWI"}
rows = []
for _, r in d[d.kind.isin(["upper", "lower"])].iterrows():
    own = not (r.script == "agent_esmwt_tables.py" and r.n == "37654")  # A.33 rows checked against the A.2 range
    rows.append(dict(paper=paper[r.script], mean=r["mean"], sd=r["sd"], min=r["min"], max=r["max"], n=int(float(r.n)), own_range=own))
# Sino-Soviet Table 1 (transcription in agent2_sino.py)
src = open(os.path.join(ROOT, "code", "agent2_sino.py"), encoding="utf-8").read()
block = src[src.index("T1 = {") + 5:src.index("\nNN = {")]
T1 = eval("\n".join(line.split("#", 1)[0] for line in block.splitlines()))
NN = {"A": 139, "B": 20}
for pan, vals in T1.items():
    for lab, (m, s, lo, hi) in vals.items():
        rows.append(dict(paper="SinoSoviet", mean=m, sd=s, min=lo, max=hi, n=NN[pan], own_range=True))
# AER Table 2 plants per firm: mean (SD), N per column; range [1,5] taken from Table 1
for m, s, n in [("1.17", "1.21", 146), ("1.28", "1.25", 658), ("1.32", "1.29", 233), ("1.50", "1.31", 945)]:
    rows.append(dict(paper="AER2019", mean=m, sd=s, min="1", max="5", n=n, own_range=False))
o = pd.DataFrame(rows).drop_duplicates(["paper", "mean", "sd", "min", "max", "n"])
o["upper_ok"] = [sd_bound_check(r["mean"], r.sd, r["min"], r["max"], r.n)["possible"] for _, r in o.iterrows()]
o["lower_ok"] = [sd_lb_check(r["mean"], r.sd, r["min"], r["max"], r.n)["possible"] for _, r in o.iterrows()]
o.to_csv(os.path.join(ROOT, "07_pdf_checks", "sd_cells_symmetric.csv"), index=False)


def summary(x, label):
    g = x.groupby("paper").agg(rows=("sd", "size"), upper_fail=("upper_ok", lambda v: int((~v).sum())),
                               lower_fail=("lower_ok", lambda v: int((~v).sum())))
    up, lo = int(g.upper_fail.sum()), int(g.lower_fail.sum())
    anyp = int(((g.upper_fail + g.lower_fail) > 0).sum())
    print(f"== {label}: {len(x)} rows in {len(g)} papers, upper fails {up}, lower fails {lo}, papers with any fail {anyp}")
    print(g.to_string())
    print(f"   Fisher vs control (0/83 rows, 0/5 papers): upper rows p={fisher_exact([[up, len(x)-up], [0, 83]]).pvalue:.3f}"
          f"  lower rows p={fisher_exact([[lo, len(x)-lo], [0, 83]]).pvalue:.4f}"
          f"  papers p={fisher_exact([[anyp, len(g)-anyp], [0, 5]]).pvalue:.3f}")


summary(o, "all audited rows")
summary(o[o.own_range], "rows printing their own min and max (control protocol)")
