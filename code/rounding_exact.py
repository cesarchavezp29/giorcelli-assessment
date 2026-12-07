"""Exact p-values (Irwin-Hall) for the too-close rounding test, with a guard, and a corrected FD control.

Guard: a variable enters only if its subgroup means span at least 5 rounding units (0.05),
otherwise the weighted mean of rounded subgroup means sits on the grid mechanically.
FD control: subgroup means are rounded to the published 2-decimal precision before weighting.
"""
import sys, csv, math
sys.stdout.reconfigure(encoding="utf-8")
import numpy as np
from math import comb, factorial

def irwin_hall_cdf(x, n):
    return sum((-1) ** k * comb(n, k) * (x - k) ** n for k in range(int(math.floor(x)) + 1)) / factorial(n)

def p_mean_uniform(mean_obs, n, half=0.005):
    # P(mean of n iid U[0,half] <= mean_obs) = IrwinHall_n(n*mean_obs/half)
    return irwin_hall_cdf(n * mean_obs / half, n)

def test(label, N, M, guard=0.05):
    w = np.array(N) / sum(N)
    keep = [i for i in range(len(M)) if np.ptp(M[i]) >= guard]
    wm = (np.array(M)[keep] * w).sum(1)
    d = np.abs(wm - np.round(wm, 2))
    p = p_mean_uniform(d.mean(), len(d))
    print(f"{label}: vars kept {len(keep)}/{len(M)}, mean dist {d.mean():.6f}, exact p = {p:.3g}")
    return p

A1 = [[1.54, 1.23, 1.24, 1.13, 1.17], [55.65, 46.87, 43.47, 37.89, 39.78], [1873.49, 1546.73, 1567.89, 1289.28, 1432.55],
      [1278.90, 1345.98, 978.90, 357.21, 392.26], [567.88, 489.76, 398.58, 409.32, 459.10], [12.58, 13.57, 11.69, 10.38, 12.50], [2.71, 2.44, 2.39, 2.25, 2.21]]
T1 = [[1.25, 1.45, 1.62, 1.10], [41.27, 59.89, 66.47, 31.32], [1891.49, 1545.82, 1932.59, 1389.37], [915.63, 945.78, 1293.44, 897.88],
      [507.55, 558.41, 633.28, 359.30], [10.93, 15.67, 9.87, 13.00], [2.67, 2.55, 2.70, 2.24]]
test("AER Table A.1 (5 regions)", [2301, 1207, 1038, 556, 963], A1)
test("AER Table 1 (4 groups)", [809, 1190, 1625, 2441], T1)

# Corrected FD negative control
rows = [r for r in csv.reader(open("06_FD/work/rerun/table_1.csv", encoding="latin-1"))]
clean = lambda s: s.replace('="', "").replace('"', "")
d = []
for r in rows:
    r = [clean(x) for x in r]
    if len(r) >= 16 and r[0] not in ("", "N") and r[1] != "mean" and r[6] not in (".", ""):
        try:
            n, m1, n1, m2, n2 = int(r[3]), round(float(r[6]), 2), int(r[8]), round(float(r[11]), 2), int(r[13])
        except ValueError:
            continue
        if n1 + n2 == n and abs(m1 - m2) >= 0.05:
            wm = (m1 * n1 + m2 * n2) / n
            d.append(abs(wm - round(wm, 2)))
d = np.array(d)
print(f"FD Table 1 control (subgroups rounded to 2 dp, guard on): {len(d)} vars, mean dist {d.mean():.5f}, exact p = {p_mean_uniform(d.mean(), len(d)):.3g}")
