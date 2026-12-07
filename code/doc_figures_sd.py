"""Printed standard deviations against their mathematical bounds, in-scope papers (24_github_doc/fig). Cells come from
07_pdf_checks/sd_cells_audited.csv (every mean, SD, min, max, N on which a bound was applied); bounds are recomputed here with the
project's functions, which allow for rounding of the printed values."""
import sys
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.path.insert(0, "D:/Giorcelli_Audit/code")
import checks, agent_common
sys.stdout.reconfigure(encoding="utf-8")
R = "D:/Giorcelli_Audit/"; F = R + "24_github_doc/fig/"
NAVY, BRICK, GREY = "#1f3a5f", "#a23b2a", "#8a8a8a"
plt.rcParams.update({"font.family": "Times New Roman", "font.size": 11, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#333333", "legend.frameon": False, "pdf.fonttype": 42})
PAPER = {"aer2019_table1.py": "AER 2019", "log_agent2.py": "AER 2019", "agent_esmwt_tables.py": "ESMWT", "agent_twi_table1.py": "TWI", "agent_twi_tableA15.py": "TWI", "agent2_sino.py": "Sino-Soviet"}
ORDER = ["AER 2019", "ESMWT", "TWI", "Sino-Soviet"]
s = pd.read_csv(R + "07_pdf_checks/sd_cells_audited.csv", dtype=str, keep_default_na=False)
s["paper"] = s.script.map(PAPER); s = s[s.paper.notna() & s.kind.isin(["upper", "lower"])].copy()
rows = []
for r in s.itertuples():
    n = None if r.n in ("", "None") else int(float(r.n))
    try:
        sd = checks.num(r.sd) + (-1 if r.kind == 'upper' else 1) * checks.half_unit(r.sd)  # most favourable value given rounding
        if r.kind == "upper":
            b = checks.sd_upper_bound(r.mean, r.min, r.max, n)
        else:
            b = agent_common.sd_lower_bound(r.mean, r.min, r.max, n)
        if b and b > 0 and sd > 0:
            fl = r.possible_or_bound == "False"
            assert fl == ((sd > b) if r.kind == "upper" else (sd < b)), (r.script, r.mean, r.sd, r.kind)
            rows.append(dict(paper=r.paper, kind=r.kind, ratio=sd / b, flagged=fl))
    except Exception as e:
        print("skipped", r.script, r.mean, r.sd, e)
# Sino-Soviet Table 1: the printed values are in the audit script itself (the cells file stores only their bounds)
src = open(R + "code/agent2_sino.py", encoding="utf-8").read()
ns = {}
exec(src[src.index("T1 = {"):src.index("print(", src.index("NN = "))], ns)
for pan, cells in ns["T1"].items():
    n = ns["NN"][pan]
    for lab, (m, sd_, a_, b_) in cells.items():
        ub = checks.sd_upper_bound(m, a_, b_, n); lb = agent_common.sd_lower_bound(m, a_, b_, n)
        hu = checks.half_unit(sd_)
        rows.append(dict(paper="Sino-Soviet", kind="upper", ratio=(checks.num(sd_) - hu) / ub, flagged=(checks.num(sd_) - hu) > ub))
        rows.append(dict(paper="Sino-Soviet", kind="lower", ratio=(checks.num(sd_) + hu) / lb, flagged=(checks.num(sd_) + hu) < lb))
D = pd.DataFrame(rows)
D.to_csv(R + "24_github_doc/tables/sd_bounds_cells.csv", index=False)
print(D.groupby(["paper", "kind"]).agg(cells=("ratio", "size"), flagged=("flagged", "sum"), over=("ratio", lambda x: int((x > 1).sum())), under=("ratio", lambda x: int((x < 1).sum()))).to_string())
rng = np.random.default_rng(1)
for kind, name, xl in [("upper", "sd_bounds_upper.pdf", "Printed SD over the largest feasible SD"), ("lower", "sd_bounds_lower.pdf", "Printed SD over the smallest feasible SD")]:
    d = D[D.kind == kind]
    fig = plt.figure(figsize=(4.7, 3.0)); ax = fig.add_axes([0.24, 0.2, 0.72, 0.75])
    for i, p in enumerate(ORDER):
        g = d[d.paper == p]
        y = -i + rng.uniform(-0.22, 0.22, len(g))
        bad = g.flagged.to_numpy()
        ax.scatter(g.ratio[~bad], y[~bad], s=11, color=NAVY, alpha=0.6, linewidths=0)
        ax.scatter(g.ratio[bad], y[bad], s=20, color=BRICK, linewidths=0, zorder=3)
        if not len(g):
            ax.text(1.0, -i, "no cell of this kind", fontsize=9, color=GREY, va="center", ha="center")
    ax.axvline(1, color=GREY, lw=0.9)
    ax.set_xscale("log")
    lo, hi = d.ratio.min(), d.ratio.max()
    ax.set_xlim(min(lo, 1) / 1.3, max(hi, 1) * 1.3)
    ax.set_yticks([-i for i in range(len(ORDER))]); ax.set_yticklabels(ORDER); ax.set_ylim(-len(ORDER) + 0.5, 0.5)
    ax.set_xlabel(xl)
    fig.savefig(F + name); plt.close(fig)
print("done")
