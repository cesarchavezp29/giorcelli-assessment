"""Synthesis figure for the essay and the technical document. Each row is one number of a paper divided by the value
obtained in this audit from a primary source, a rebuilt input, a re-estimation or an arithmetic bound. A ratio of 1 is
agreement. Every pair of numbers is in the technical document and the ledger; nothing is estimated here.
Writes 24_github_doc/fig/synthesis_ratios.pdf and 16_essay/fig/synthesis_ratios.png."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import csv
ROOT = "D:/Giorcelli_Audit/"
PAPER_BG, INK, GREY = "#faf6ee", "#2b2b2b", "#9a948a"
COL = {"AER 2019": "#7a1f1f", "ESMWT": "#b5482a", "TWI": "#d9892b", "Opera": "#8a6fa8", "Sino-Soviet": "#4f7f5b",
       "Fiscal Decentralization": "#1f3a5f", "Marshall Plan": "#3f86b5", "STEM": "#6b6b6b"}
# (group, paper, label, paper's number, audit's number, text for the two numbers)
ROWS = [
 ("Historical inputs and totals, against the primary source", "STEM", "STEM freshmen in 1960", 12222, 12222, "12,222 in the paper, 12,222 in ISTAT"),
 ("Historical inputs and totals, against the primary source", "Marshall Plan", "Tons of tactical bombing", 82520, 82970, "82,520 in the paper, 82,970 rebuilt from mission records"),
 ("Historical inputs and totals, against the primary source", "Fiscal Decentralization", "Tons of bombing after the armistice", 327689, 329855, "327,689 in the package, 329,855 rebuilt from mission records"),
 ("Historical inputs and totals, against the primary source", "TWI", "Instructors", 48424, 23367, "48,424 in the paper, 23,367 certified trainers in the official history"),
 ("Historical inputs and totals, against the primary source", "Sino-Soviet", "Steel output of 304 plants", 46730, 84.95407, "46,730 million tons as printed, 85 million tons produced in China, 1953 to 1962"),
 ("Estimates, published against re-estimated", "TWI", "Productivity effect after ten years", 0.242, 0.245, "0.242 published, 0.245 comparing firms that applied on the same day"),
 ("Estimates, published against re-estimated", "Marshall Plan", "Effect of aid on wheat and maize", 9446, 9364, "9,446 published, 9,364 with the rebuilt instrument"),
 ("Estimates, published against re-estimated", "Fiscal Decentralization", "Effect on local tax revenue", 12.32, 14.38, "12.3 published, 14.4 with targets from mission records"),
 ("Estimates, published against re-estimated", "Opera", "Event-study coefficient for 1801", 2.73, 1.90, "2.73 in the figure, 1.90 with state and year fixed effects"),
 ("Estimates, published against re-estimated", "Opera", "Effect of copyright on premieres", 2.242, 1.078, "2.24 published, 1.08 with the rebuilt legal treatment"),
 ("Estimates, published against re-estimated", "Fiscal Decentralization", "Effect on nursery pupils", 2.39, 0.69, "2.4 published specification, 0.7 allowing for pre-war size"),
 ("Estimates, published against re-estimated", "TWI", "Sales effect in the first year", 0.052, 0.015, "0.052 published, 0.015 comparing firms that applied on the same day"),
 ("Estimates, published against re-estimated", "Fiscal Decentralization", "Effect on women in the labour force, 2011", 22.78, 3.71, "22.8 published, 3.7 with targets from mission records"),
 ("Printed statistics, against the largest value arithmetic allows", "ESMWT", "SD of a variable bounded by 0 and 1", 0.51, 0.50, "0.51 printed, 0.50 at most"),
 ("Printed statistics, against the largest value arithmetic allows", "AER 2019", "SD of plants per firm", 1.58, 1.108, "1.58 printed, 1.11 at most with the printed mean and range"),
]
plt.rcParams.update({"font.family": "Georgia", "font.size": 10.5, "pdf.fonttype": 42})
fig, ax = plt.subplots(figsize=(10.6, 8.6), facecolor=PAPER_BG)
ax.set_facecolor(PAPER_BG)
ax.set_xscale("log")
y, yt, last, out = 0.0, [], None, []
for g, p, lab, a, b, txt in ROWS:
    if g != last:
        y -= 1.25 if last else 0.2
        ax.text(0.02, y, g.upper(), fontsize=8.8, color=GREY, va="center", ha="left", transform=ax.get_yaxis_transform(), clip_on=False)
        y -= 0.95; last = g
    r = a / b
    out.append([g, p, lab, a, b, round(r, 4)])
    ax.plot([1, r], [y, y], color=COL[p], lw=2.2, alpha=0.55, solid_capstyle="round", zorder=2)
    ax.scatter([r], [y], s=95, color=COL[p], zorder=3, edgecolor=PAPER_BG, linewidth=1.2)
    rt = f"{r:,.0f} times" if r >= 100 else (f"{r:.1f} times" if abs(r - 1) > 0.25 else f"{r:.2f}")
    ax.text(max(r, 1) * 1.12, y - 0.02, rt, va="center", ha="left", fontsize=10.5, color=COL[p], fontweight="bold")
    ax.text(0.02, y + 0.13, lab, transform=ax.get_yaxis_transform(), ha="left", va="center", fontsize=10.8, color=INK, clip_on=False)
    ax.text(0.02, y - 0.30, f"{p}. {txt}", transform=ax.get_yaxis_transform(), ha="left", va="center", fontsize=8.1, color="#6f6a61", clip_on=False)
    y -= 1.0
ax.axvline(1, color=INK, lw=1.0, zorder=1)
ax.text(1.08, 0.72, "1 = the two numbers agree", ha="left", va="bottom", fontsize=9, color=INK)
ax.set_ylim(y + 0.3, 1.1)
ax.set_xlim(0.0016, 1500)
ax.set_xticks([1, 2, 5, 10, 100, 500]); ax.set_xticklabels(["1", "2", "5", "10", "100", "500"])
ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
ax.set_yticks([])
for s in ["top", "right", "left"]: ax.spines[s].set_visible(False)
ax.spines["bottom"].set_bounds(0.8, 1500); ax.spines["bottom"].set_color(GREY); ax.tick_params(axis="x", colors="#555", length=3)
ax.text(34, y - 0.75, "the paper's number divided by the number obtained in the audit (log scale)", ha="center", va="top", fontsize=9.5, color="#555")
fig.subplots_adjust(left=0.0, right=0.985, top=0.99, bottom=0.075)
fig.savefig(ROOT + "16_essay/fig/synthesis_ratios.png", dpi=200, facecolor=PAPER_BG)
ax.set_facecolor("white"); fig.patch.set_facecolor("white")
fig.savefig(ROOT + "24_github_doc/fig/synthesis_ratios.pdf", facecolor="white")
with open(ROOT + "24_github_doc/tables/synthesis_ratios.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["group", "paper", "quantity", "paper_value", "audit_value", "ratio"]); w.writerows(out)
print("saved", len(ROWS))
