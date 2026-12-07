"""GM20 Table 2 (p. 4183): recompute from orig/datasets balancing_tests.dta and state_level_data_1800.dta."""
import sys, numpy as np, pandas as pd
from scipy import stats
b = sys.argv[1]
bt = pd.read_stata(b + "/orig/datasets/balancing_tests.dta")
st = bt.groupby("state").agg({c: ["min", "max"] for c in ["copyright", "total_theaters", "theaters_opera", "number_seats", "composers", "libretto", "librettist"]})
print("state-level vars constant within state? ")
for c in ["total_theaters", "theaters_opera", "number_seats", "composers", "libretto", "librettist"]:
    v = (st[(c, "min")] != st[(c, "max")])
    print(f"  {c:15s} varies within state for: {list(st.index[v])}")
print(bt[bt.state == "two_sicily"][["city", "composers", "libretto", "librettist"]])
S = bt.groupby("state").first()
lv = S.copyright == 1
printed = {"total_theaters": ("4.67", "5.50"), "theaters_opera": ("2.00", "1.67"), "number_seats": ("4,710.00", "3,711.00"),
           "composers": ("1.00", "1.17"), "libretto": ("4.50", "3.83"), "librettist": ("4.00", "3.50")}
def ttest(a, c):
    t = stats.ttest_ind(a, c, equal_var=True)
    se = (a.mean() - c.mean()) / t.statistic if t.statistic else np.nan
    return a.mean(), c.mean(), a.mean() - c.mean(), se, t.pvalue
print("\nState-level rows (first value per state; L&V n=2, others n=6)")
for c, (p1, p2) in printed.items():
    m1, m2, d, se, p = ttest(S.loc[lv, c], S.loc[~lv, c])
    print(f"  {c:15s} computed {m1:8.2f} {m2:8.2f} diff {d:8.3f} se {se:8.3f} p {p:.3f} | printed {p1} {p2}")
# composers with the alternative (max within state)
S2 = bt.groupby("state").max()
m1, m2, d, se, p = ttest(S2.loc[S2.copyright == 1, "composers"], S2.loc[S2.copyright == 0, "composers"])
print(f"  composers (max within state) {m1:.2f} {m2:.2f} diff {d:.3f} se {se:.3f} p {p:.3f}")
print("\nCity-level rows (L&V cities n=%d, others n=%d)" % ((bt.copyright == 1).sum(), (bt.copyright == 0).sum()))
for c, pr in [("total_theaters_city", "1.22 / .88"), ("theaters_opera_city", ".44 / .31"), ("number_seats_city", "1,046.67 / 695.81")]:
    m1, m2, d, se, p = ttest(bt.loc[bt.copyright == 1, c], bt.loc[bt.copyright == 0, c])
    print(f"  {c:20s} computed {m1:8.2f} {m2:8.2f} diff {d:8.3f} se {se:8.3f} p {p:.3f} | printed {pr}")
sd = pd.read_stata(b + "/orig/datasets/state_level_data_1800.dta")
print("\nPanel A")
for c, pr in [("population", "3.18 2.98 .199 (.101)"), ("cities", "15.50 16.00 -.500 (.972)"), ("urbanization", "17.50 16.90 .599 (.632)"), ("gdp_capita", "1,450 1,386 64.000 (50.903)")]:
    m1, m2, d, se, p = ttest(sd.loc[sd.copyright == 1, c], sd.loc[sd.copyright == 0, c])
    print(f"  {c:13s} computed {m1:8.2f} {m2:8.2f} diff {d:8.3f} se {se:8.3f} p {p:.3f} | printed {pr}")
