"""Figures for the independent reconstructions (24_github_doc/fig). One file per panel, Times, legends under the axes,
axes cover the full intervals."""
import sys
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.stdout.reconfigure(encoding="utf-8")
R = "D:/Giorcelli_Audit/"; F = R + "24_github_doc/fig/"; O = R + "27_independent_exposure/"
NAVY, TEAL, BRICK, AMBER, GREY = "#1f3a5f", "#2a7f8e", "#a23b2a", "#d08c2c", "#8a8a8a"
plt.rcParams.update({"font.family": "Times New Roman", "font.size": 11, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#333333", "legend.frameon": False, "pdf.fonttype": 42})


def canvas(w=4.6, h=4.0, left=0.17, bottom=0.16):
    fig = plt.figure(figsize=(w, h)); ax = fig.add_axes([left, bottom, 0.97 - left, 0.95 - bottom]); return fig, ax


def scatter(x, y, name, xl, yl, ticks):
    fig, ax = canvas()
    tx, ty = np.arcsinh(x), np.arcsinh(y)
    hi = max(tx.max(), ty.max()) * 1.04
    ax.plot([0, hi], [0, hi], color=GREY, lw=0.8, zorder=1)
    ax.scatter(tx, ty, s=9, color=NAVY, alpha=0.55, linewidths=0, zorder=2)
    tk = np.arcsinh(np.array(ticks, float))
    ax.set_xticks(tk); ax.set_xticklabels([f"{t:,}" for t in ticks]); ax.set_yticks(tk); ax.set_yticklabels([f"{t:,}" for t in ticks])
    ax.set_xlim(-0.3, hi); ax.set_ylim(-0.3, hi)
    ax.set_xlabel(xl); ax.set_ylabel(yl)
    fig.savefig(F + name); plt.close(fig)


d = pd.read_csv(O + "v3_compare_municipal_0903_B.csv")
d = d[(d.tonnage_bombs_after_arm > 0) | (d.tons > 0)]
scatter(d.tonnage_bombs_after_arm.to_numpy(), d.tons.to_numpy(), "fd_thor_scatter.pdf", "Tons in the replication package", "Tons rebuilt from THOR", [0, 10, 100, 1000, 10000])
print("FD scatter points:", len(d))
m = pd.read_csv(O + "marshall/compare_province.csv")
scatter(m.tonnage_prov_best.to_numpy(), m.best_mar.to_numpy(), "mp_thor_scatter.pdf", "Tons in the replication package", "Tons rebuilt from THOR", [0, 10, 100, 1000, 10000])
print("Marshall provinces:", len(m))

# FD coefficients by design
r = pd.concat([pd.read_csv(O + f) for f in ["v3_regs.csv", "v4_regs.csv", "v5_regs.csv", "v6_regs.csv"]])
DES = [(0, "Published treatment"), (1, "Published pairs, layers rebuilt"), (23, "Pairs with confirmed target"), (28, "Package flag, rebuilt matching"),
       (18, "THOR targets, published covariates"), (27, "THOR targets, reduced covariates"), (21, "THOR targets, official covariates")]
for out, term, name, xl in [("rev_tax", "post", "fd_designs_revenue.pdf", "Local-tax revenue per capita"), ("nursery", "post", "fd_designs_nursery.pdf", "Nursery pupils"),
                            ("attivi_f", "2011", "fd_designs_women.pdf", "Women in the labour force, 2011")]:
    fig, ax = canvas(w=4.9, h=3.5, left=0.50, bottom=0.17)
    lo, hi = [], []
    for i, (v, lab) in enumerate(DES):
        x = r[(r.vid == v) & (r.outcome == out) & (r.term.astype(str) == term)].iloc[0]
        c = NAVY if v in (0, 1, 23, 28) else TEAL
        ax.errorbar(x.b, -i, xerr=1.96 * x.se, fmt="o", color=c, ms=4.5, lw=1.1, capsize=2.5)
        lo.append(x.b - 1.96 * x.se); hi.append(x.b + 1.96 * x.se)
    ax.axvline(0, color=GREY, lw=0.8)
    ax.set_yticks([-i for i in range(len(DES))]); ax.set_yticklabels([l for _, l in DES], fontsize=9.5)
    pad = 0.06 * (max(hi) - min(lo)); ax.set_xlim(min(min(lo), 0) - pad, max(hi) + pad); ax.set_ylim(-len(DES) + 0.4, 0.6)
    ax.set_xlabel(xl)
    fig.savefig(F + name); plt.close(fig)
print("done")
