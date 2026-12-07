"""Too-close consistency test for subgroup vs total means (AER 2019 Table 1 and Table A.1).

Under honest computation, weighted(printed subgroup means) = true total + e, with e from
subgroup rounding; the true total is continuous, so the distance from weighted(printed)
to the nearest 0.01 grid point is ~Uniform[0, 0.005] for each variable, independently.
Statistic: mean distance over the 7 continuous variables (pre-registered form: mean, not a
threshold count). p = P(mean of 7 iid U[0,.005] <= observed).
Also reports whether weighted(printed) rounds to the printed total (consistency check).
"""
import numpy as np
rng = np.random.default_rng(11)
tot = np.array([1.33, 47.67, 1632.59, 1015.63, 491.55, 12.41, 2.48])
A1 = np.array([[1.54, 1.23, 1.24, 1.13, 1.17], [55.65, 46.87, 43.47, 37.89, 39.78], [1873.49, 1546.73, 1567.89, 1289.28, 1432.55],
      [1278.90, 1345.98, 978.90, 357.21, 392.26], [567.88, 489.76, 398.58, 409.32, 459.10], [12.58, 13.57, 11.69, 10.38, 12.50], [2.71, 2.44, 2.39, 2.25, 2.21]])
T1 = np.array([[1.25, 1.45, 1.62, 1.10], [41.27, 59.89, 66.47, 31.32], [1891.49, 1545.82, 1932.59, 1389.37], [915.63, 945.78, 1293.44, 897.88],
      [507.55, 558.41, 633.28, 359.30], [10.93, 15.67, 9.87, 13.00], [2.67, 2.55, 2.70, 2.24]])
null = rng.uniform(0, 0.005, (1_000_000, 7)).mean(1)
for lab, N, M in [("Table A.1 (5 regions)", [2301, 1207, 1038, 556, 963], A1), ("Table 1 (4 application groups)", [809, 1190, 1625, 2441], T1)]:
    w = np.array(N) / sum(N); wm = (M * w).sum(1)
    d = np.abs(wm - np.round(wm, 2))
    print(lab)
    print("  weighted:", np.round(wm, 5), "\n  rounds to printed total:", np.round(wm, 2) == tot)
    print("  distance to grid:", np.round(d, 5), " mean", round(d.mean(), 6), " p =", (null <= d.mean()).mean())
