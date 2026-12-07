"""TWI JPE 2022 Table 1 (pp. 1646-1647): recompute each column-7 p-value from the printed overall SD (col 2), group means (cols 5-6)
and group sizes (6,056 trained, 5,519 nontrained). Two-sample z with the pooled SD; rounding of means to the printed digits gives an
interval for |diff| and thus a feasible p-value range [p_lo, p_hi]. The range uses unadjusted i.i.d. standard errors. Clustering, covariates and fixed effects can move p either way, so a printed p outside
the range is outside the unadjusted IID range, not impossible. Also KS test of uniformity.
Output: 23_stat_battery/twi_table1_pvalues.csv
"""
import sys, numpy as np, pandas as pd
from scipy import stats
sys.stdout.reconfigure(encoding="utf-8")
N1, N0 = 6056, 5519
# var, sd (col 2), mean trained (5), mean nontrained (6), printed p (7), decimals of means
R = [("Plants", 1.90, 6.09, 6.07, .588, 2), ("Employees", 378.53, 1036.99, 1039.77, .686, 2), ("Foundation year", 3.73, 1930.96, 1931.05, .229, 2),
     ("Agriculture", .16, .03, .03, .678, 2), ("Manufacturing", .34, .86, .86, .746, 2), ("Transportation", .29, .09, .09, .400, 2), ("Services", .14, .02, .02, .624, 2),
     ("Sales", 77.12, 191.27, 192.34, .444, 2), ("Current assets", 8.02, 18.47, 18.33, .341, 2), ("Total assets", 25.79, 64.40, 64.51, .808, 2),
     ("TFP", .49, 3.87, 3.86, .316, 2), ("ROA", .01, .03, .03, .010, 2), ("Inventory", 6.24, 15.36, 15.38, .854, 2), ("Injuries", 5.09, 10.33, 10.47, .141, 2),
     ("Repairs", 7.26, 15.28, 15.48, .134, 2), ("Bonus payments", 3.97, 8.22, 8.32, .176, 2), ("Share African Americans", .01, .06, .06, .180, 2),
     ("Share women", .01, .05, .05, .703, 2), ("Years of education", 1.36, 8.50, 8.52, .457, 2), ("Age of workforce", 3.53, 28.96, 29.00, .611, 2),
     ("Share drafted", .03, .23, .23, .180, 2), ("Switched 2-digit SIC", .50, .57, .57, .556, 2), ("Switched 1-digit SIC", .48, .37, .38, .257, 2),
     ("No. of contracts", 2.61, .68, .68, .719, 2), ("Value of contracts", 293.01, 23.87, 26.48, .507, 2)]
rows = []
for v, sd, m1, m0, p, dec in R:
    h = 0.5 * 10 ** -dec; sdh = 0.5 * 10 ** -dec
    d = abs(m1 - m0); dlo, dhi = max(0, d - 2 * h), d + 2 * h
    se_hi = (sd + sdh) * np.sqrt(1 / N1 + 1 / N0); se_lo = max(sd - sdh, 1e-12) * np.sqrt(1 / N1 + 1 / N0)
    p_lo = 2 * stats.norm.sf(dhi / se_lo); p_hi = 2 * stats.norm.sf(dlo / se_hi); p_pt = 2 * stats.norm.sf(d / (sd * np.sqrt(1 / N1 + 1 / N0)))
    # design effect needed to raise p_lo..: if printed p > p_hi, deff = (z_needed_at_dlo / z_printed)^2
    z_pr = stats.norm.isf(p / 2)
    deff_min = ((dlo / se_hi) / z_pr) ** 2 if p > p_hi and z_pr > 0 else np.nan
    status = "below unadjusted IID range" if p < p_lo else ("above unadjusted IID range" if p > p_hi else "inside unadjusted IID range")
    rows.append(dict(var=v, sd=sd, m_trained=m1, m_nontrained=m0, p_printed=p, p_point=p_pt, p_lo=p_lo, p_hi=p_hi, status=status, min_design_effect=deff_min))
df = pd.DataFrame(rows); df.to_csv("D:/Giorcelli_Audit/23_stat_battery/twi_table1_pvalues.csv", index=False)
print(df.round(4).to_string(index=False))
ps = np.array([r[4] for r in R])
print("Exploratory KS (assumes independent p-values) uniformity of 25 printed p-values: D %.3f p %.4f | range %.3f-%.3f | share in [0.1,0.9] %.2f" % (*stats.kstest(ps, "uniform"), ps.min(), ps.max(), ((ps > .1) & (ps < .9)).mean()))
