"""Figures for the Substack essay (draft, not published). Inputs are audit outputs only.

F1 nonwhite pool: applicants the ESMWT paper needs vs 1940 Census totals and the program's own count.
F2 rounding test: AER 2019 Tables A.1 and 1 against 15 control papers by other authors.
F3 ESMWT Figure 4D (Top executive) re-plotted from the digitized bins, with the binomial sampling band.
"""
import sys, csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
import cv2
from scipy.stats import truncnorm
sys.stdout.reconfigure(encoding="utf-8")
R = "D:/Giorcelli_Audit/"
OUT = R + "16_essay/fig/"
INK, MUTED, ACC, BG, GRID = "#2b2622", "#8a8079", "#b5462f", "#fbf8f3", "#e8e1d8"
plt.rcParams.update({"font.family": "Georgia", "font.size": 11, "axes.facecolor": BG, "figure.facecolor": BG,
                     "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
                     "axes.spines.top": False, "axes.spines.right": False})


def note(fig, text):
    fig.text(0.01, 0.01, text, fontsize=8, color=MUTED, ha="left", va="bottom", wrap=True)


# ---- F1 ----
labels = ["Nonwhite applicants the paper\nimplies (8% of 675,463, aged 22-31)",
          "All nonwhite college graduates,\nany age (1940 Census)",
          "All nonwhite non-farm proprietors,\nmanagers and officials, any age",
          "Black trainees in every ESMWT field,\n1940-45 (program final report)"]
vals = [0.08 * 675463, 87546, 63380, 25158]
fig, ax = plt.subplots(figsize=(8, 4.2))
cols = [ACC, MUTED, MUTED, MUTED]
y = np.arange(len(vals))[::-1]
ax.barh(y, vals, color=cols, height=0.6)
for yi, v in zip(y, vals):
    ax.text(v + 1200, yi, f"{v:,.0f}", va="center", color=INK)
ax.set_yticks(y); ax.set_yticklabels(labels, fontsize=9.5)
ax.set_xlim(0, 105000); ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}")); ax.xaxis.grid(True, color=GRID); ax.set_axisbelow(True)
ax.set_title("The applicant pool against the population it had to come from", loc="left", color=INK)
note(fig, "Sources: Giorcelli, ESMWT working paper (Jan 2024) pp. 10-11; 1940 Census, Characteristics of the Nonwhite "
          "Population by Race, Table 6 p. 34 and Table 8 p. 47; Armsby (1946) p. 46.")
fig.tight_layout(rect=(0, 0.06, 1, 1)); fig.savefig(OUT + "F1_nonwhite_pool.png", dpi=200); plt.close(fig)

# ---- F2 ----
ctrl = [float(r["exact_p"]) for r in csv.DictReader(open(R + "09_baserate/batch3/rounding_summary_b3.csv", encoding="utf-8"))]
fig, ax = plt.subplots(figsize=(8, 3.4))
rng = np.random.default_rng(1)
ax.scatter(ctrl, 1 + rng.uniform(-0.12, 0.12, len(ctrl)), s=46, color=MUTED, label="15 control papers, other authors")
ax.scatter([1.07e-6, 0.0047], [0, 0], s=70, color=ACC, zorder=3)
ax.annotate("AER 2019, Table A.1\np = 1.1e-6", (1.07e-6, 0), xytext=(1.6e-6, -0.45), fontsize=9, color=ACC)
ax.annotate("AER 2019, Table 1\np = 0.0047", (0.0047, 0), xytext=(0.0065, -0.45), fontsize=9, color=ACC)
ax.axvline(0.05, color=GRID, lw=1); ax.text(0.052, 1.35, "0.05", fontsize=8, color=MUTED)
ax.set_xscale("log"); ax.set_xlim(3e-7, 2); ax.set_ylim(-0.8, 1.6)
ax.set_yticks([0, 1]); ax.set_yticklabels(["Giorcelli", "Control"])
ax.set_xlabel("Exact p-value: are subgroup means too close to the printed total for independent rounding?")
ax.set_title("Rounding test, audited tables against a control group fixed in advance", loc="left", color=INK)
note(fig, "Irwin-Hall exact null. Control: first qualifying table of each of 15 papers with historical micro data, "
          "screening order fixed before computing. Code: rounding_exact.py, rounding_general.py.")
fig.tight_layout(rect=(0, 0.07, 1, 1)); fig.savefig(OUT + "F2_rounding_control.png", dpi=200); plt.close(fig)

# ---- F3: digitize Fig 4D with the audit's digitizer ----
ROOT = R + "12_identification/esmwt_fig/"
mu, s = 74.89, 10.17
T = truncnorm((37 - mu) / s, (100 - mu) / s, mu, s)
img = cv2.imread(ROOT + "img_p41_3.png"); ticks = [.02, .03, .04, .05, .06, .07]
b, g, r = [img[:, :, k].astype(int) for k in range(3)]
light = (abs(b - 243) < 8) & (abs(g - 242) < 8) & (abs(r - 234) < 10)
rows = np.where(light.mean(1) > 0.35)[0]
gl = [int(gr.mean()) for gr in np.split(rows, np.where(np.diff(rows) > 3)[0] + 1) if len(gr)]
gl = [o for o in gl if 5 < o < img.shape[0] - 5]
xr = int(np.argmax(((r > 200) & (g < 60) & (b < 60)).sum(0)))
gray = (abs(r - g) < 15) & (abs(g - b) < 15) & (r > 90) & (r < 175)
m = (gray * 255).astype(np.uint8)
blk = (r < 60) & (g < 60) & (b < 60)
ycol = int(np.argmax(blk[:, :400].sum(0))); xrow = int(np.argmax(blk[img.shape[0] // 2:, :].sum(1))) + img.shape[0] // 2
m[:, :ycol + 6] = 0; m[xrow - 4:, :] = 0
c = cv2.HoughCircles(cv2.GaussianBlur(m, (3, 3), 0), cv2.HOUGH_GRADIENT, dp=1, minDist=12, param1=50, param2=12,
                     minRadius=9, maxRadius=13)[0]
c = np.array([(x0, y0) for x0, y0, _ in c if blk[max(0, int(y0) - 14):int(y0) + 15, max(0, int(x0) - 14):int(x0) + 15].mean() < 0.02])
ypix = np.array(sorted(gl, reverse=True)); k = min(len(ypix), len(ticks))
a, b0 = np.polyfit(ypix[:k], np.array(ticks[:k]), 1)
X = np.round((c[:, 0] - xr) / ((xr - c[:, 0].min()) / 10), 1); Y = a * c[:, 1] + b0
fig, ax = plt.subplots(figsize=(8, 4.4))
for side in (X < -0.02, X > -0.02):
    x, yv = X[side], Y[side]; o = np.argsort(x); x, yv = x[o], yv[o]
    fit = np.polyval(np.polyfit(x, yv, 1), x)
    nb = 675463 * (T.cdf(80 + x + 0.05) - T.cdf(80 + x - 0.05))
    sd = np.sqrt(fit * (1 - fit) / nb)
    ax.fill_between(x, fit - 2 * sd, fit + 2 * sd, color=ACC, alpha=0.15, lw=0)
    ax.plot(x, fit, color=ACC, lw=1.2)
    ax.scatter(x, yv, s=12, color=INK, zorder=3)
ax.axvline(0, color=MUTED, lw=1, ls="--")
ax.set_xlabel("Entry exam score minus 80 (0.1-point bins)"); ax.set_ylabel("Share who became top executives")
ax.set_title("Top executive, re-plotted from the paper's Figure 4D", loc="left", color=INK)
ax.text(0.02, 0.72, "Shaded: 95% band of pure sampling noise if every applicant\nin each bin were counted (the case most favourable to the paper)",
        transform=ax.transAxes, fontsize=8.5, color=MUTED, va="top")
note(fig, "Points digitized from the raster image embedded in the PDF (code: esmwt_rd_digitize.py). Right of the cutoff the "
          "points scatter at 0.15 of the binomial variance (P = 1e-21). Exploratory: test designed after seeing the figure, no control yet.")
fig.tight_layout(rect=(0, 0.08, 1, 1)); fig.savefig(OUT + "F3_rd_top_executive.png", dpi=200); plt.close(fig)
print("figures written", len(X))
