"""Figures for the sections on the Darwin paper, the Productivity Program in Western Europe and public funding of the arts.
Culture: series and knot search from 26_culture_ngram. The other two use numbers printed in the papers (ledger entries
EXT-closinggap-observations, EXT-closinggap-sd-plants, EXT-defund-adding-up, EXT-defund-theater-counts)."""
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
R = "D:/Giorcelli_Audit/"; F = R + "24_github_doc/fig/"; E = R + "16_essay/fig/"
plt.rcParams.update({"font.family": "Times New Roman", "font.size": 11, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#333333", "legend.frameon": False, "pdf.fonttype": 42})
NAVY, RUST, GREY, OCHRE = "#1f3a5f", "#b5482a", "#9a9a9a", "#c9952f"
def save(fig, name):
    fig.savefig(F + name + ".pdf", bbox_inches="tight"); fig.savefig(E + name + ".png", dpi=200, bbox_inches="tight", facecolor="white"); plt.close(fig); print(name)

# ---------------- Culture
S = pd.read_csv(R + "26_culture_ngram/ngram_series.csv")
S = S[(S.corpus == "en-2012") & (S.case_insensitive)]
DARWIN = ["Natural selection", "Evolution", "Selection", "Competition", "Survival", "Adaptation"]
W = S.pivot(index="year", columns="term", values="per_million")
idx = W[DARWIN].mean(1).loc[1820:1899]
K = pd.read_csv(R + "26_culture_ngram/placebo_knots.csv"); K = K[K.series == "darwin_log"]
best = int(K.loc[K.rss.idxmin(), "knot"])
t = np.arange(20, 100, dtype=float); y = np.log(idx.to_numpy())
def fit(k):
    X = np.column_stack([np.ones_like(t), np.minimum(t, k), np.maximum(t, k) - k]); b = np.linalg.lstsq(X, y, rcond=None)[0]; return X @ b
fig, ax = plt.subplots(1, 2, figsize=(10.2, 3.9))
ax[0].plot(idx.index, y, color=NAVY, lw=1.6, label="Six Darwinian terms, log of mean frequency")
ax[0].plot(idx.index, fit(59), color=RUST, lw=1.2, ls="--", label="Spline with a knot at 1859")
ax[0].axvline(1859, color=GREY, lw=0.8); ax[0].set_ylabel("Log of occurrences per million words"); ax[0].set_xlabel("Year"); ax[0].legend(fontsize=9, loc="upper left")
ax[0].set_title("(a) Frequency of the Darwinian terms", fontsize=11)
ax[1].plot(K.knot, K.rss / K.rss.min(), color=NAVY, lw=1.6)
for yr, c, lab in [(1859, RUST, "1859"), (best, OCHRE, f"best fit, {best}")]:
    v = float(K.loc[K.knot == yr, "rss"].iloc[0] / K.rss.min()); ax[1].scatter([yr], [v], color=c, zorder=3, s=40); ax[1].annotate(lab, (yr, v), textcoords="offset points", xytext=((-30, 12) if yr == 1859 else (8, 14)), fontsize=9.5, color=c)
ax[1].set_xlabel("Year of the knot"); ax[1].set_ylabel("Residual sum of squares, best fit = 1"); ax[1].set_title("(b) Fit of the spline by year of the knot", fontsize=11)
fig.tight_layout(); save(fig, "culture_knots")
print("culture: best knot", best, "rss(1859)/min", round(float(K.loc[K.knot == 1859, 'rss'].iloc[0] / K.rss.min()), 3), "rss(1850)/min", round(float(K.loc[K.knot == 1850, 'rss'].iloc[0] / K.rss.min()), 3))

# ---------------- Productivity Program in Western Europe
fig, ax = plt.subplots(1, 2, figsize=(10.2, 3.6), gridspec_kw={"width_ratios": [1.25, 1]})
labs = ["Italian and American firms,\n(532 + 2,638) x 15 years", "Italian firms alone,\n532 x 15 years", "Printed, main table", "Printed, weighted table"]
vals = [47550, 7980, 7980, 3918]; cols = [GREY, GREY, RUST, RUST]
ax[0].barh(range(4), vals, color=cols, height=0.6); ax[0].set_yticks(range(4)); ax[0].set_yticklabels(labs, fontsize=9.5); ax[0].invert_yaxis()
for i, v in enumerate(vals): ax[0].text(v + 700, i, f"{v:,}", va="center", fontsize=10)
ax[0].set_xlim(0, 56000); ax[0].set_xlabel("Firm-year observations"); ax[0].set_title("(a) Observations of the regression tables", fontsize=11)
lo, hi = np.sqrt(0.44 * 0.56), np.sqrt(0.44 * 3.56)
ax[1].barh([0], [hi - lo], left=[lo], color=GREY, height=0.35, label="Values that a count with mean 1.44\nand range 1 to 5 can take")
ax[1].scatter([0.33], [0], color=RUST, s=70, zorder=3, label="Printed standard deviation, 0.33")
ax[1].set_ylim(-1, 1.6); ax[1].set_yticks([]); ax[1].set_xlim(0, 1.4); ax[1].set_xlabel("Standard deviation of the number of plants"); ax[1].legend(fontsize=9, loc="upper center")
ax[1].text(lo, -0.33, f"{lo:.2f}", ha="center", fontsize=9.5); ax[1].text(hi, -0.33, f"{hi:.2f}", ha="center", fontsize=9.5)
ax[1].spines["left"].set_visible(False); ax[1].set_title("(b) Plants per Italian firm", fontsize=11)
fig.tight_layout(); save(fig, "closinggap_checks")

# ---------------- Public funding of the arts
rows = [("Table 2", -0.709, -0.709, 0.000), ("A3, row 1", -0.367, -0.156, -0.080), ("A3, row 2", -0.710, -0.830, 0.053), ("A3, row 3", -1.396, -1.124, 0.163),
        ("A4, row 1", -0.469, -0.528, 0.021), ("A4, row 2", -0.796, -0.723, -0.257), ("A4, row 3", -1.181, -0.996, -0.253),
        ("A5, row 1", -0.523, -0.928, -0.497), ("A5, row 2", -0.399, -0.423, -0.248), ("A5, row 3", -0.113, -0.096, -0.011)]
fig, ax = plt.subplots(1, 2, figsize=(10.2, 3.9), gridspec_kw={"width_ratios": [1.5, 1]})
yy = np.arange(len(rows))
ax[0].axvline(0, color="#333333", lw=0.8)
ax[0].scatter([r[1] - r[2] for r in rows], yy - 0.13, color=NAVY, s=36, label="Sum of the three components minus the printed total")
ax[0].scatter([r[3] for r in rows], yy + 0.13, color=RUST, s=36, marker="s", label="Sum of the three share coefficients")
ax[0].set_yticks(yy); ax[0].set_yticklabels([r[0] for r in rows], fontsize=9.5); ax[0].invert_yaxis(); ax[0].set_xlabel("Departure from the identity (zero if it holds)")
ax[0].legend(fontsize=8.8, loc="lower left", bbox_to_anchor=(0, 1.08), ncol=1); ax[0].set_title("(a) Adding-up identities", fontsize=11, loc="right")
names = ["Official survey,\nas quoted from Sorba (2001)", "Paper, text", "Paper, tables"]; v = [942, 1132, 1164]
ax[1].bar(range(3), v, color=[GREY, RUST, RUST], width=0.6)
for i, x in enumerate(v): ax[1].text(i, x + 15, f"{x:,}", ha="center", fontsize=10)
ax[1].set_xticks(range(3)); ax[1].set_xticklabels(names, fontsize=9.3); ax[1].set_ylabel("Theatres"); ax[1].set_ylim(0, 1350); ax[1].set_title("(b) Number of theatres", fontsize=11)
fig.tight_layout(); save(fig, "defund_checks")
