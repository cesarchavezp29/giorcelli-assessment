"""AER 2019: compare counts in the openICPSR 113184 intermediate files with the printed tables.

The firm-level file (data_productivity_program.dta) is not in the package (readme: archive
restrictions), so only the intermediate count files can be checked. Prints:
1. regional N (data_industries_regions) vs Table A.1 header N;
2. transfer-type N (data_industries_applications) vs Table 1 / Table 2 N;
3. industry totals across the two intermediate files;
4. adoption-file N vs Figure A.3 note and Table 2 treated N;
5. A.1 aggregation and the too-close rounding test re-run with the package regional N.
"""
import sys
import numpy as np
import pandas as pd
from scipy.stats import irwinhall
sys.stdout.reconfigure(encoding="utf-8")
B = "D:/Giorcelli_Audit/downloads/pkg_aer2019/x/data/"
reg = pd.read_stata(B + "data_industries_regions.dta")
app = pd.read_stata(B + "data_industries_applications.dta")
sec = ["food", "textile", "wood", "machinery", "mineral", "chemistry"]

print("1. Regional N")
printed_A1 = {"Lombardia": 2301, "Veneto": 1207, "Toscana": 1038, "Campania": 556, "Sicilia": 963}
pk = dict(zip(reg.region_name, reg.total.astype(int)))
for r, n in printed_A1.items():
    print(f"   {r:10s} package {pk[r]:5d}  A.1 {n:5d}  diff {pk[r]-n:+d}  row-sum {int(reg.loc[reg.region_name==r, sec].sum(1).iloc[0])}")
print("   sums:", sum(pk[r] for r in printed_A1), sum(printed_A1.values()))

print("2. Transfer-type N")
tt = {r.treatment_type: int(sum(r[s] for s in sec)) for _, r in app.iterrows()}
print("  ", tt, "sum", sum(tt.values()))
print("   Table 2 treated+comparison: 146+658=804, 233+945=1178, 386+1226=1612")
print("   Table 1 col N 809/1190/1625/2441: differences", 809-tt["Management"], 1190-tt["Technology"], 1625-tt["Both transfers"],
      2441-tt["Did not apply"], "(30 rejected applicants are in Table 1 groups, in 'did not apply' here)")
print("   share of 6,065 with package counts:", {k: round(v/6065, 4) for k, v in tt.items()})

print("3. Industry totals: regions file vs applications file")
for s in sec:
    a, b = int(reg.loc[reg.region_name == "All", s].iloc[0]), int(app["total_" + s].iloc[0])
    print(f"   {s:10s} regions {a:5d} applications {b:5d} {'' if a == b else '<-- differ'}")

print("4. Adoption files (treated + comparison) vs Figure A.3 note (538 / 748 / 1,082) and Table 2 treated (146 / 233 / 386)")
for f in ["management", "technology", "combined"]:
    d = pd.read_stata(B + f"data_{f}_adoption.dta")
    t, c = int(d.total_treated_firms.iloc[0]), int(d.total_control_firms.iloc[0])
    print(f"   {f:11s} treated {t:4d} comparison {c:4d} total {t+c:5d}")
print("   Table A.23 do-file hard-codes denominators 118 (management) and 321 (combined)")

print("5. A.1 aggregation with package regional N")
NA = np.array([pk[r] for r in printed_A1])
NP = np.array(list(printed_A1.values()))
tot = np.array([1.33, 47.67, 1632.59, 1015.63, 491.55, 12.41, 2.48])
A1 = np.array([[1.54, 1.23, 1.24, 1.13, 1.17], [55.65, 46.87, 43.47, 37.89, 39.78], [1873.49, 1546.73, 1567.89, 1289.28, 1432.55],
               [1278.90, 1345.98, 978.90, 357.21, 392.26], [567.88, 489.76, 398.58, 409.32, 459.10], [12.58, 13.57, 11.69, 10.38, 12.50],
               [2.71, 2.44, 2.39, 2.25, 2.21]])
comb = np.array([.31, .27, .28, .20, .12])
for lab, N in [("printed N", NP), ("package N", NA)]:
    w = N / N.sum()
    wm = A1 @ w
    d = np.abs(wm - np.round(wm, 2)) / 0.005  # normalized distance, U[0,1] under the null
    p = irwinhall(7).cdf(d.sum())
    print(f"   {lab}: weighted {np.round(wm, 4)}")
    print(f"      rounds to printed total: {np.round(wm, 2) == tot}")
    print(f"      normalized distances {np.round(d, 3)} mean {d.mean():.3f}  exact p = {p:.2e}")
    print(f"      combined share weighted {comb @ w:.4f} (Table 1 0.27; admissible [0.265, 0.275) from N 1,625 or 1,612)")
