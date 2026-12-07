"""STEM freshmen by academic year from the ISTAT yearbooks (Annuario Statistico Italiano), with the definition that
reproduces the paper's two headline counts. Values transcribed in 19_stem_identification/verify_numbers.py."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
R = "D:/Giorcelli_Audit/"
plt.rcParams.update({"font.family": "Times New Roman", "font.size": 11, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#333333", "legend.frameon": False, "pdf.fonttype": 42})
NAVY, RUST, GREY = "#1f3a5f", "#b5482a", "#d9d9d9"
adm = {1960: (6941, 1034, 0, 5676, 639), 1961: (7590, 922, 0, 6753, 806), 1962: (8708, 972, 0, 7085, 696), 1963: (9176, 846, 0, 6786, 657),
       1964: (9418, 776, 0, 7088, 913), 1965: (14928, 991, 0, 12147, 1283), 1967: (22275, 1133, 1, 13799, 1757), 1968: (23301, 1484, 91, 14991, 1910)}
stem = {y: s - f - c + b + a for y, (s, f, c, b, a) in adm.items()}
assert stem[1960] == 12222 and stem[1968] == 38627
print(stem, "growth 1960-64", round(stem[1964] / stem[1960] - 1, 3), "1964-65", round(stem[1965] / stem[1964] - 1, 3))
fig, ax = plt.subplots(figsize=(7.4, 3.9))
ax.axvspan(1960.5, 1964.5, color=GREY, alpha=0.6, lw=0)
ax.text(1962.5, 39500, "Years of the quota", ha="center", fontsize=9.5, color="#555555")
ys = sorted(stem)
ax.plot([y for y in ys if y <= 1965], [stem[y] for y in ys if y <= 1965], color=NAVY, lw=1.6, marker="o", ms=5)
ax.plot([1965, 1967, 1968], [stem[1965], stem[1967], stem[1968]], color=NAVY, lw=1.6, marker="o", ms=5, ls=(0, (4, 2)))
for y in (1960, 1968): ax.scatter([y], [stem[y]], s=110, facecolor="none", edgecolor=RUST, lw=1.6, zorder=3)
ax.annotate("12,222, as in the paper", (1960, stem[1960]), textcoords="offset points", xytext=(6, -16), fontsize=9.5, color=RUST)
ax.annotate("38,627, as in the paper", (1968, stem[1968]), textcoords="offset points", xytext=(-118, 4), fontsize=9.5, color=RUST)
ax.annotate("cap lifted", (1965, stem[1965]), textcoords="offset points", xytext=(8, -4), fontsize=9.5, color="#333333")
ax.set_xticks(range(1960, 1969)); ax.set_xticklabels([f"{y}-{str(y + 1)[2:]}" for y in range(1960, 1969)], fontsize=9)
ax.set_ylim(0, 43000); ax.set_ylabel("First-year students in STEM courses"); ax.set_xlabel("Academic year")
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{int(v):,}"))
fig.tight_layout()
fig.savefig(R + "24_github_doc/fig/stem_freshmen.pdf", bbox_inches="tight"); fig.savefig(R + "16_essay/fig/stem_freshmen.png", dpi=200, bbox_inches="tight", facecolor="white")
print("saved")
