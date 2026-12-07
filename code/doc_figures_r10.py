"""Figures revised after the Round 10 review. Every number is already in the ledger or in the files named below.
synthesis_panels: three separate panels (inputs that reproduce, estimates that change, printed values outside their bounds).
fd_size_adjust: Fiscal Decentralization estimates before and after holding log 1936 population fixed
                (27_independent_exposure/v8_size1936.csv and v9_nursery.csv, design P0).
closinggap_sd: standard deviation of plants against its feasible interval.
defund_identities: the two adding-up identities in separate panels."""
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
R = "D:/Giorcelli_Audit/"; F = R + "24_github_doc/fig/"; E = R + "16_essay/fig/"
plt.rcParams.update({"font.family": "Times New Roman", "font.size": 11, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#333333", "legend.frameon": False, "pdf.fonttype": 42})
NAVY, RUST, GREY = "#1f3a5f", "#b5482a", "#a8a8a8"
def save(fig, name):
    fig.savefig(F + name + ".pdf", bbox_inches="tight"); fig.savefig(E + name + ".png", dpi=200, bbox_inches="tight", facecolor="white"); plt.close(fig); print(name)

import matplotlib.gridspec as gridspec
def two_plus_one(figsize, hspace=0.55, wspace=0.9):
    """Three panels on a two-by-two grid, with the third centred in the second row."""
    fig = plt.figure(figsize=figsize); gs = gridspec.GridSpec(2, 4, figure=fig, hspace=hspace, wspace=wspace)
    return fig, [fig.add_subplot(gs[0, 0:2]), fig.add_subplot(gs[0, 2:4]), fig.add_subplot(gs[1, 1:3])]

# ---------------- synthesis in three panels
fig, ax = two_plus_one((10.6, 7.6), hspace=0.5, wspace=1.6)
def pairs(a, rows, la, lb, title):
    y = 0; ticks = []
    for name, va, vb, fa, fb in rows:
        m = max(va, vb)
        a.barh(y, va / m, height=0.36, color=NAVY); a.barh(y + 0.4, vb / m, height=0.36, color=GREY)
        a.text(va / m + 0.02, y, fa, va="center", fontsize=9.5); a.text(vb / m + 0.02, y + 0.4, fb, va="center", fontsize=9.5)
        ticks.append((y + 0.2, name)); y += 1.25
    a.set_yticks([t for t, _ in ticks]); a.set_yticklabels([n for _, n in ticks], fontsize=9.5); a.invert_yaxis()
    a.set_xlim(0, 1.42); a.set_xticks([]); a.spines["bottom"].set_visible(False); a.set_title(title, fontsize=11)
    a.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=NAVY), plt.Rectangle((0, 0), 1, 1, color=GREY)], labels=[la, lb], fontsize=8.8, loc="lower center", bbox_to_anchor=(0.5, -0.2), ncol=2)
pairs(ax[0], [("STEM freshmen,\n1960", 12222, 12222, "12,222", "12,222"), ("Marshall Plan,\ntons of bombs", 82520, 82970, "82,520", "82,970"), ("Fiscal Decentr.,\ntons of bombs", 327689, 329855, "327,689", "329,855")],
      "In the paper", "Rebuilt from the source", "(a) Historical quantities that reproduce")
pairs(ax[1], [("Marshall Plan,\nwheat and maize", 9446, 9364, "9,446", "9,364"), ("Opera, premieres\nper state and year", 2.242, 1.078, "2.24", "1.08"), ("Fiscal Decentr.,\nnursery pupils", 2.39, 0.69, "2.39", "0.69")],
      "Baseline", "Re-estimated", "(b) Estimates under reconstruction")
rows = [("AER 2019,\nSD of plants", np.sqrt(0.33 * 0.67), np.sqrt(0.33 * 3.67), 1.58), ("ESMWT, SD of a\n0 to 1 variable", 0.0, 0.5, 0.51), ("Productivity Program\nin Europe, SD of plants", np.sqrt(0.44 * 0.56), np.sqrt(0.44 * 3.56), 0.33)]
for i, (name, lo, hi, v) in enumerate(rows):
    ax[2].barh(i, hi - lo, left=lo, height=0.36, color=GREY); ax[2].scatter([v], [i], color=RUST, s=55, zorder=3)
    ax[2].text(v, i - 0.33, f"{v:.2f}", ha="center", fontsize=9.5, color=RUST)
ax[2].set_yticks(range(3)); ax[2].set_yticklabels([r[0] for r in rows], fontsize=9.5); ax[2].invert_yaxis(); ax[2].set_xlim(0, 1.75); ax[2].set_ylim(2.6, -0.7)
ax[2].set_xlabel("Standard deviation", fontsize=10); ax[2].set_title("(c) Printed values outside their bounds", fontsize=11)
ax[2].legend(handles=[plt.Rectangle((0, 0), 1, 1, color=GREY), plt.Line2D([], [], marker="o", color=RUST, ls="")], labels=["Values that the printed mean and range allow", "Printed value"], fontsize=8.8, loc="lower center", bbox_to_anchor=(0.5, -0.36), ncol=1)
save(fig, "synthesis_panels")

# ---------------- FD, pre-war size
S = pd.read_csv(R + "27_independent_exposure/v8_size1936.csv"); S = S[S.design == "P0 package layers"]
N = pd.read_csv(R + "27_independent_exposure/v9_nursery.csv"); N = N[N.vid == 0]
def g(df, **k):
    for c, v in k.items(): df = df[df[c] == v]
    assert len(df) == 1, k; return float(df.b.iloc[0]), float(df.se.iloc[0])
panels = [("(a) Dwellings built before 1946,\ngap in percentage points", g(S, test="S2 pre-war dwelling share on layer", spec="region FE"), g(S, test="S2 pre-war dwelling share on layer", spec="region FE + log 1936 population")),
          ("(b) Nursery pupils,\neffect of the reform", g(N, outcome="count", spec="s36base"), g(N, outcome="count", spec="s36lpop")),
          ("(c) Nursery pupils per 100\nchildren under three", g(N, outcome="rate_u3fix", spec="s36base"), g(N, outcome="rate_u3fix", spec="s36lpop"))]
fig, ax = two_plus_one((9.4, 7.2), hspace=0.5, wspace=0.8)
for a, (title, (b0, s0), (b1, s1)) in zip(ax, panels):
    a.errorbar([0], [b0], yerr=1.96 * s0, fmt="o", color=NAVY, ms=6, capsize=3); a.errorbar([1], [b1], yerr=1.96 * s1, fmt="o", color=RUST, ms=6, capsize=3)
    a.axhline(0, color="#333333", lw=0.8); a.set_xlim(-0.6, 1.6); a.set_xticks([0, 1]); a.set_xticklabels([("Without population\ncontrol" if title.startswith("(a)") else "Published\nspecification"), "Holding 1936\npopulation fixed"], fontsize=9.5)
    a.set_title(title, fontsize=10.5)
    for x, b in [(0, b0), (1, b1)]: a.annotate(f"{b:.2f}", (x, b), textcoords="offset points", xytext=(10, 0), va="center", fontsize=9.5)
    print(title.replace("\n", " "), round(b0, 3), round(s0, 3), "->", round(b1, 3), round(s1, 3))
save(fig, "fd_size_adjust")

# ---------------- Productivity Program in Western Europe, SD only
lo, hi = np.sqrt(0.44 * 0.56), np.sqrt(0.44 * 3.56)
fig, a = plt.subplots(figsize=(6.6, 2.3))
a.barh([0], [hi - lo], left=[lo], color=GREY, height=0.35, label="Values that a count with mean 1.44 and range 1 to 5 can take")
a.scatter([0.33], [0], color=RUST, s=70, zorder=3, label="Printed standard deviation, 0.33")
a.set_ylim(-0.9, 1.5); a.set_yticks([]); a.set_xlim(0, 1.4); a.set_xlabel("Standard deviation of the number of plants"); a.legend(fontsize=9, loc="upper center")
a.text(lo, -0.36, f"{lo:.2f}", ha="center", fontsize=9.5); a.text(hi, -0.36, f"{hi:.2f}", ha="center", fontsize=9.5); a.spines["left"].set_visible(False)
fig.tight_layout(); save(fig, "closinggap_sd")

# ---------------- Public funding of the arts, identities in two panels
rows = [("Table 2", -0.709, -0.709, 0.000), ("A3, row 1", -0.367, -0.156, -0.080), ("A3, row 2", -0.710, -0.830, 0.053), ("A3, row 3", -1.396, -1.124, 0.163),
        ("A4, row 1", -0.469, -0.528, 0.021), ("A4, row 2", -0.796, -0.723, -0.257), ("A4, row 3", -1.181, -0.996, -0.253),
        ("A5, row 1", -0.523, -0.928, -0.497), ("A5, row 2", -0.399, -0.423, -0.248), ("A5, row 3", -0.113, -0.096, -0.011)]
fig, ax = plt.subplots(1, 2, figsize=(10.2, 3.7), sharey=True)
yy = np.arange(len(rows))
for a, vals, tol, title, col in [(ax[0], [r[1] - r[2] for r in rows], 0.002, "(a) Sum of the three components\nminus the printed total", NAVY), (ax[1], [r[3] for r in rows], 0.0015, "(b) Sum of the three\nshare coefficients", RUST)]:
    a.axvspan(-tol, tol, color="#dddddd"); a.axvline(0, color="#333333", lw=0.8)
    a.hlines(yy, 0, vals, color=col, lw=1.2, alpha=0.6); a.scatter(vals, yy, color=col, s=38, zorder=3)
    for y, v in zip(yy, vals): a.annotate(f"{v:+.3f}" if abs(v) > 0.0005 else "0.000", (v, y), textcoords="offset points", xytext=(8 if v >= 0 else -8, 0), ha="left" if v >= 0 else "right", va="center", fontsize=9)
    a.set_title(title, fontsize=10.5); a.set_xlim(-0.62, 0.55); a.set_xlabel("Departure from the identity", fontsize=10)
ax[0].set_yticks(yy); ax[0].set_yticklabels([r[0] for r in rows], fontsize=9.5); ax[0].invert_yaxis()
fig.tight_layout(); save(fig, "defund_identities")
