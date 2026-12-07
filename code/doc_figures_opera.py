"""Opera figures for the documentation PDF (24_github_doc/fig), house style of doc_figures_recon.py: one file per panel,
Times New Roman 11 pt, no top or right spine, legend under the axes, vector PDF.
 opera_figure3_series.pdf   three candidate series for the printed Figure 3, 1791-1820 (the printed points coincide with the
                            do-file series within 0.008, see figure3_match_summary.csv, so they are not drawn separately)
 opera_dynamics_city.pdf    collapsed post-adoption coefficient, city panel, published and reconstructed (H2 | low) treatment,
                            intervals = CR1 SE x t(7)
Inputs: 17_opera_reconstruction/round7_dynamics/figure3_reproduction.csv, figure3_match_summary.csv, coefficients.csv."""
import sys
import numpy as np, pandas as pd
from scipy import stats
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.stdout.reconfigure(encoding="utf-8")
R = "D:/Giorcelli_Audit/"; F = R + "24_github_doc/fig/"; D = R + "17_opera_reconstruction/round7_dynamics/"
NAVY, TEAL, BRICK, GREY = "#1f3a5f", "#2a7f8e", "#a23b2a", "#8a8a8a"
plt.rcParams.update({"font.family": "Times New Roman", "font.size": 11, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#333333", "legend.frameon": False, "pdf.fonttype": 42})

# ---- (a) three series ----
f3 = pd.read_csv(D + "figure3_reproduction.csv")
sm = pd.read_csv(D + "figure3_match_summary.csv").set_index("series")
assert bool(sm.loc["do-file run literally, interactions", "matches_within_2px"]), "printed points no longer coincide with the do-file series: draw them"
fig = plt.figure(figsize=(6.2, 4.3)); ax = fig.add_axes([0.10, 0.27, 0.87, 0.69])
ax.axhline(0, color=GREY, lw=0.8); ax.axvline(1800.5, color=GREY, lw=0.8, ls=(0, (3, 3)))
for col, c, mk, lab in [("dofile_literal_b", BRICK, "o", "Do-file as written (matches the printed figure)"),
                        ("twfe_b", NAVY, "s", "State and year fixed effects, equation (2)"),
                        ("package_regsave_coef", TEAL, "^", "Released coefficient file")]:
    ax.plot(f3.year, f3[col], color=c, lw=0.8, marker=mk, ms=3.8, label=lab)
ax.set_xlim(1790.3, 1820.7); ax.set_xticks([1791, 1795, 1800, 1805, 1810, 1815, 1820])
lo, hi = f3[["dofile_literal_b", "twfe_b", "package_regsave_coef"]].min().min(), f3[["dofile_literal_b", "twfe_b", "package_regsave_coef"]].max().max()
ax.set_ylim(lo - 0.4, hi + 0.4)
ax.set_xlabel("Year"); ax.set_ylabel("Coefficient (operas per state and year)")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=1, handlelength=2.2, labelspacing=0.25)
fig.savefig(F + "opera_figure3_series.pdf"); plt.close(fig)

# ---- (b) city-level collapsed post coefficient ----
co = pd.read_csv(D + "coefficients.csv")
ROWS = [("B city CITY24", "Published treatment"), ("C1 city event time", "Reconstructed treatment,\nevent time"),
        ("C2 stacked, clean controls (never + not yet treated)", "Reconstructed treatment,\nstacked by cohort")]
tc = stats.t.ppf(0.975, 7)
fig = plt.figure(figsize=(5.6, 3.3)); ax = fig.add_axes([0.36, 0.30, 0.61, 0.66])
ends = []
for i, (des, lab) in enumerate(ROWS):
    for o, c, off, mk in [("paper (C)", NAVY, 0.14, "o"), ("Corago (D)", BRICK, -0.14, "s")]:
        x = co[(co.design == des) & (co.outcome == o) & (co.param == "collapsed") & (co.period == "post")]
        assert len(x) == 1 and int(x.clusters.iloc[0]) == 8
        b, se = float(x.b.iloc[0]), float(x.se_cr1.iloc[0])
        ax.errorbar(b, -i + off, xerr=tc * se, fmt=mk, color=c, ms=4.5, lw=1.1, capsize=2.5,
                    label={"paper (C)": "Paper's counts", "Corago (D)": "Corago counts"}[o] if i == 0 else None)
        ends += [b - tc * se, b + tc * se]
        print(lab.replace("\n", " "), "|", o, "|", round(b, 3), round(se, 3), "interval", round(b - tc * se, 3), round(b + tc * se, 3))
ax.axvline(0, color=GREY, lw=0.8)
ax.set_yticks([-i for i in range(len(ROWS))]); ax.set_yticklabels([l for _, l in ROWS])
pad = 0.06 * (max(ends) - min(ends)); ax.set_xlim(min(min(ends), 0) - pad, max(ends) + pad); ax.set_ylim(-len(ROWS) + 0.45, 0.55)
ax.set_xlabel("Post-adoption coefficient (premieres per city and year)")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.24), ncol=2, handlelength=1.5, columnspacing=1.6)
fig.savefig(F + "opera_dynamics_city.pdf"); plt.close(fig)
print("written:", F + "opera_figure3_series.pdf", F + "opera_dynamics_city.pdf")
