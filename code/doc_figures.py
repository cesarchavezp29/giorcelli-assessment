"""Figures for the GitHub documentation PDF (24_github_doc/fig). One file per panel, Times, fixed axes box, legends under the axes."""
import sys, glob, shutil
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from PIL import Image
sys.stdout.reconfigure(encoding="utf-8")
R = "D:/Giorcelli_Audit/"; F = R + "24_github_doc/fig/"
NAVY, TEAL, BRICK, AMBER, PLUM, GREEN, GREY = "#1f3a5f", "#2a7f8e", "#a23b2a", "#d08c2c", "#6b4c7a", "#4a7c3a", "#8a8a8a"
plt.rcParams.update({"font.family": "Times New Roman", "font.size": 11, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#333333", "legend.frameon": False, "pdf.fonttype": 42})
def canvas(w=4.6, h=3.6, bottom=0.30):
    fig = plt.figure(figsize=(w, h)); ax = fig.add_axes([0.15, bottom, 0.80, 0.95 - bottom]); return fig, ax
def legend_below(ax, ncol=2, y=-0.20):
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, y), ncol=ncol, fontsize=9.5, handlelength=2.2, columnspacing=1.2)

# TWI: published spec vs same cell-day-year comparison
r = pd.concat([pd.read_csv(f) for f in glob.glob(R + "18_twi_checks/T13_results_*.csv")]).drop_duplicates(["spec", "outcome"])
K = [k for k in range(-5, 11) if k != -1]
for y, name, lab in [("ln_annual_sales", "twi_sales", "Log sales"), ("ln_tfpr", "twi_tfp", "Log TFP")]:
    fig, ax = canvas()
    lo_all, hi_all = [], []
    for spec, col, off, lbl in [("S0", NAVY, -0.15, "Published specification"), ("S6b", TEAL, 0.15, "Same cell, application day and year")]:
        x = r[r.spec.str.startswith(spec + " ") & (r.outcome == y)].iloc[0]
        b = np.array([0.0 if k == -1 else x[f"b{k}"] for k in range(-5, 11)]); se = np.array([0.0 if k == -1 else x[f"se{k}"] for k in range(-5, 11)])
        kk = np.arange(-5, 11) + off
        ax.errorbar(kk, b, yerr=1.96 * se, fmt="o", ms=3.5, color=col, ecolor=col, elinewidth=1, capsize=0, label=lbl)
        lo_all.append((b - 1.96 * se).min()); hi_all.append((b + 1.96 * se).max())
    ax.axhline(0, color=GREY, lw=0.8); ax.axvline(-0.5, color=GREY, lw=0.8, ls="--")
    ax.set_ylim(min(lo_all) - 0.02, max(hi_all) + 0.02); ax.set_xticks(range(-5, 11)); ax.set_xlabel("Years since training"); ax.set_ylabel(lab)
    legend_below(ax); fig.savefig(F + name + ".pdf"); plt.close(fig)

# Sino-Soviet Figure 4 identity
df = pd.read_csv(R + "22_sino_checks/fig4_series.csv").drop_duplicates(["panel", "series", "year"])
W = df.pivot_table(index="year", columns=["panel", "series"], values="b")
for reg_kh, reg_ph, sd, name, lab in [("B", "A", "C", "sino_identity_output", "Log output"), ("E", "D", "F", "sino_identity_tfpq", "Log TFPQ")]:
    fig, ax = canvas(4.6, 4.4, bottom=0.40)
    ax.plot(W.index, W[(reg_kh, "know-how")], "-", color=NAVY, lw=1.8, label="Know-how coefficient")
    ax.plot(W.index, W[(sd, "know-how")] - W[(sd, "physical")], "--", color=NAVY, lw=1.2, label="Know-how minus physical, single differences")
    ax.plot(W.index, W[(reg_ph, "physical")], "-", color=AMBER, lw=1.8, label="Physical capital coefficient")
    ax.plot(W.index, W[(sd, "physical")] - W[(sd, "no transfers")], "--", color=AMBER, lw=1.2, label="Physical minus none, single differences")
    ax.axhline(0, color=GREY, lw=0.8); ax.set_ylim(-0.05, 0.45); ax.set_xlabel("Years since Soviet transfer"); ax.set_ylabel(lab)
    legend_below(ax, ncol=1); fig.savefig(F + name + ".pdf"); plt.close(fig)
fig, ax = canvas(4.6, 4.4, bottom=0.40)
for s, col, nm in [("know-how", NAVY, "Know-how"), ("physical", AMBER, "Physical capital"), ("no transfers", GREY, "No transfers")]:
    ax.plot(W.index, W[("C", s)], "-", color=col, lw=2.4, alpha=0.55, label=f"{nm}, output (Panel C)")
    ax.plot(W.index, W[("F", s)], ":", color="black", lw=1.1)
ax.plot([], [], ":", color="black", lw=1.1, label="Same series, TFPQ (Panel F)")
ax.axhline(0, color=GREY, lw=0.8); ax.set_ylim(-0.05, 0.45); ax.set_xlabel("Years since Soviet transfer"); ax.set_ylabel("Single difference")
legend_below(ax, ncol=2); fig.savefig(F + "sino_single_diff_CF.pdf"); plt.close(fig)

# AER 2019 rounding test against the control papers
c = pd.read_csv(R + "09_baserate/batch3/rounding_summary_b3.csv")
fig, ax = canvas(6.0, 3.0, bottom=0.34)
yj = np.linspace(-0.25, 0.25, len(c))
ax.scatter(c.exact_p, yj, s=22, color=NAVY, label="Control papers by other authors (15)")
ax.scatter([1.07e-6, 0.0047], [0, 0], s=36, marker="D", color=BRICK, label="AER 2019, Tables A.1 and 1")
ax.set_xscale("log"); ax.set_xlim(3e-7, 1.5); ax.set_yticks([]); ax.spines["left"].set_visible(False)
ax.axvline(0.05, color=GREY, lw=0.8, ls="--"); ax.set_xlabel("Probability of rounding agreement this close (exact test)")
legend_below(ax, ncol=2); fig.savefig(F + "aer_rounding.pdf"); plt.close(fig)

# image panels copied from the extraction folders
for src, dst in [("23_stat_battery/esmwt/obj_p62_1.png", "esmwt_A16_B.png"), ("23_stat_battery/esmwt/obj_p64_1.png", "esmwt_A17_B.png"),
                 ("23_stat_battery/esmwt/obj_p52_4.png", "esmwt_cia_topexec.png"), ("23_stat_battery/esmwt/obj_p53_5.png", "esmwt_cia_sbic.png"),
                 ("23_stat_battery/esmwt/obj_p52_2.png", "esmwt_cia_plant.png"), ("23_stat_battery/esmwt/obj_p53_3.png", "esmwt_cia_innov.png"),
                 ("22_sino_checks/figs/paper_p16_1.png", "sino_fig2_A.png"), ("22_sino_checks/figs/app_p2_5.png", "sino_figA2_B.png"), ("22_sino_checks/figs/app_p2_1.png", "sino_figA2_A.png")]:
    shutil.copy(R + src, F + dst)
print("figures written")
