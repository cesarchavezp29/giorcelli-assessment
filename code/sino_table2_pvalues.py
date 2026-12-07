"""Sino-Soviet (RES 2026) Table 2 p. 19: recompute mean-equality p-values from printed means, SDs and N (98 / 91 / 115).
iid two-sample Welch t and one-way ANOVA. Rounding bounds: means +-0.005 (or +-0.5 of last digit), SDs at printed value.
Output: 22_sino_checks/T2_pvalues.csv
"""
import sys, numpy as np, pandas as pd
from scipy import stats
sys.stdout.reconfigure(encoding="utf-8")
N = np.array([98, 91, 115])
# label: means, printed p (1-2, 2-3, all), SDs, half-unit of last printed digit of means
R = [("Expected equipment value", (188.67, 190.23, 193.18), (0.506, 0.496, 0.572), (206.41, 207.96, 210.44), .005),
     ("Expected arrival capital", (1957.31, 1957.44, 1957.08), (0.731, 0.610, 0.581), (3.45, 3.59, 3.12), .005),
     ("Expected arrival experts", (1958.56, 1958.78, 1958.21), (0.689, 0.572, 0.532), (2.96, 2.71, 2.88), .005),
     ("Share existing plants", (0.08, 0.09, 0.12), (0.646, 0.661, 0.615), (0.12, 0.11, 0.15), .005),
     ("Distance coal", (5.77, 6.03, 5.82), (0.663, 0.560, 0.549), (2.58, 2.41, 2.98), .005),
     ("Distance coke", (7.59, 7.68, 7.21), (0.504, 0.556, 0.499), (3.48, 3.87, 3.09), .005),
     ("Output", (602.06, 604.24, 602.85), (0.689, 0.623, 0.655), (19.43, 18.67, 23.67), .005),
     ("log TFPQ", (1.21, 1.28, 1.25), (0.578, 0.651, 0.678), (0.32, 0.55, 0.25), .005),
     ("Crude steel", (153.49, 152.82, 154.62), (0.569, 0.486, 0.642), (13.98, 14.18, 14.23), .005),
     ("Pig iron", (96.08, 101.04, 99.31), (0.254, 0.761, 0.555), (15.18, 15.70, 15.12), .005),
     ("Capital stock", (57.92, 58.18, 58.40), (0.608, 0.624, 0.516), (8.04, 7.81, 7.54), .005),
     ("Employees", (3.49, 3.60, 3.44), (0.453, 0.532, 0.492), (1.03, 0.72, 0.83), .005),
     ("Engineers", (0.38, 0.36, 0.37), (0.801, 0.853, 0.827), (0.04, 0.05, 0.05), .005),
     ("High-skilled technicians", (0.51, 0.57, 0.52), (0.497, 0.563, 0.647), (0.14, 0.36, 0.33), .005),
     ("Unskilled workers", (2.60, 2.64, 2.62), (0.578, 0.489, 0.542), (1.05, 0.75, 0.91), .005)]


def welch_p(m1, m2, s1, s2, n1, n2):
    se = np.sqrt(s1**2 / n1 + s2**2 / n2)
    return 2 * stats.norm.sf(abs(m1 - m2) / se), abs(m1 - m2) / se


def anova_p(m, s):
    gm = (N * m).sum() / N.sum()
    ssb = (N * (m - gm)**2).sum(); ssw = ((N - 1) * s**2).sum()
    F = (ssb / 2) / (ssw / (N.sum() - 3))
    return stats.f.sf(F, 2, N.sum() - 3)


rows = []
for lab, m, p, s, h in R:
    m, s = np.array(m), np.array(s)
    out = dict(var=lab)
    for k, (i, j) in enumerate([(0, 1), (1, 2)]):
        pc, t = welch_p(m[i], m[j], s[i], s[j], N[i], N[j])
        d = abs(m[i] - m[j]); se = np.sqrt(s[i]**2 / N[i] + s[j]**2 / N[j])
        pmin = 2 * stats.norm.sf((d + 2 * h) / se); pmax = 2 * stats.norm.sf(max(d - 2 * h, 0) / se)
        out[f"t_{i+1}{j+1}"] = t; out[f"p_iid_{i+1}{j+1}"] = pc; out[f"p_range_{i+1}{j+1}"] = f"[{pmin:.3f}, {pmax:.3f}]"
        out[f"p_printed_{i+1}{j+1}"] = p[k]
        out[f"se_inflation_needed_{i+1}{j+1}"] = (t / stats.norm.isf(p[k] / 2)) if t > 0 else np.nan
    out["p_iid_all"] = anova_p(m, s); out["p_printed_all"] = p[2]
    rows.append(out)
df = pd.DataFrame(rows)
df.to_csv("D:/Giorcelli_Audit/22_sino_checks/T2_pvalues.csv", index=False)
pd.set_option("display.width", 250)
print(df[["var", "t_12", "p_iid_12", "p_range_12", "p_printed_12", "se_inflation_needed_12", "t_23", "p_iid_23", "p_range_23", "p_printed_23", "se_inflation_needed_23", "p_iid_all", "p_printed_all"]].round(3).to_string(index=False))
pr = df[["p_printed_12", "p_printed_23", "p_printed_all"]].to_numpy().ravel()
print("\nprinted p-values: n", len(pr), "min", pr.min(), "max", pr.max(), "all in [0.25, 0.86]:", ((pr >= .25) & (pr <= .86)).all())
print("KS vs U(0,1):", stats.kstest(pr, "uniform"))
