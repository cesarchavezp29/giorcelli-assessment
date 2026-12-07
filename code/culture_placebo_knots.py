"""Culture (JoEG 2022) identification test I1 (26_culture_ngram/PLAN.md addendum): placebo knots for the Darwinian index."""
import sys
import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
D = "D:/Giorcelli_Audit/26_culture_ngram/"
S = pd.read_csv(D + "ngram_series.csv")
S = S[(S.corpus == "en-2012") & (S.case_insensitive)]
DARWIN = ["Natural selection", "Evolution", "Selection", "Competition", "Survival", "Adaptation"]
W = S.pivot(index="year", columns="term", values="per_million")
idx = {"darwin_level": W[DARWIN].mean(1), "darwin_log": np.log(W[DARWIN].mean(1)),
       "control_log": np.log(W[[c for c in W.columns if c not in DARWIN]].mean(1))}
t = np.arange(20, 100, dtype=float)
rows = []
for name, y in idx.items():
    y = y.to_numpy()
    for k in range(35, 86):
        X = np.column_stack([np.ones_like(t), np.minimum(t, k), np.maximum(t, k) - k])
        b, *_ = np.linalg.lstsq(X, y, rcond=None)
        u = y - X @ b
        r2 = 1 - (u ** 2).sum() / ((y - y.mean()) ** 2).sum()
        rows.append(dict(series=name, knot=1800 + k, r2=r2, rss=float((u ** 2).sum()), slope_change=b[2] - b[1]))
R = pd.DataFrame(rows)
R["rss_rel_best"] = R.rss / R.groupby("series").rss.transform("min")
R["rss_rel_1859"] = R.rss / R.series.map(R[R.knot == 1859].set_index("series").rss)
R["change_rel_1859"] = R.slope_change / R.series.map(R[R.knot == 1859].set_index("series").slope_change)
R.to_csv(D + "placebo_knots.csv", index=False)
print(R[R.knot.isin([1840, 1850, 1855, 1859, 1861, 1865, 1870])].round(4).to_string())
for name, g in R.groupby("series"):
    best = g.loc[g.r2.idxmax()]
    at59 = g[g.knot == 1859].iloc[0]
    pre55 = g[g.knot < 1855].slope_change
    print(f"{name:13s} best knot {int(best.knot)} R2 {best.r2:.3f} | 1859 R2 {at59.r2:.3f} change {at59.slope_change:.4f} | "
          f"knots<1855 change range {pre55.min():.4f}..{pre55.max():.4f} | knots 1860-70 change {g[g.knot.between(1860,1870)].slope_change.min():.4f}..{g[g.knot.between(1860,1870)].slope_change.max():.4f}")
