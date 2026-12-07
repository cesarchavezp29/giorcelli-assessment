"""Opera raw data: is premiere year ordered by composer alphabetical rank within city?

composer_id appears alphabetical (Abadia=1). Under genuine historical data,
the alphabetical rank of a composer's surname should be unrelated to the year
in which an opera premiered in a given city. Compute Spearman rho(year, composer_id)
by city, plus a permutation p-value, and per-city counts per year.
"""
import sys, numpy as np, pandas as pd
from scipy.stats import spearmanr
r = pd.read_stata(sys.argv[1], convert_categoricals=False)
names = r.drop_duplicates("composer_id").sort_values("composer_id").composer_name.tolist()
print("composer_id alphabetical?", names == sorted(names, key=str.lower), "| first 12:", names[:12])
rng = np.random.default_rng(0)
out = []
for c, g in r.groupby("city"):
    if len(g) < 8: continue
    rho = spearmanr(g.year, g.composer_id).statistic
    perm = np.array([spearmanr(g.year, rng.permutation(g.composer_id.values)).statistic for _ in range(2000)])
    p = (np.abs(perm) >= abs(rho)).mean()
    out.append((c, len(g), g.year.nunique(), round(rho, 3), p, g.groupby("year").size().max()))
res = pd.DataFrame(out, columns=["city", "n", "distinct_years", "rho_year_alpha", "perm_p", "max_per_year"]).sort_values("rho_year_alpha", ascending=False)
print(res.to_string(index=False))
print("pooled within-city rho:", round(spearmanr(r.year - r.groupby('city').year.transform('mean'), r.composer_id - r.groupby('city').composer_id.transform('mean')).statistic, 3))
res.to_csv(sys.argv[2], index=False)
