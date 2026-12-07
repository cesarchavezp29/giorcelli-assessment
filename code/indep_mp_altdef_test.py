"""Round 4 R4-3 (pre-declared in PLAN.md, Addendum Marshall Round 4): test whether the package's tonnage_prov_lax equals THOR
ground + transport + BRIDGES + TUNNELS + WATERWAYS AND BOATS + AIR FIELDS AND AIRDROMES (appendix note to Table A18 Panel D),
window from 1944-03-01 (primary) and 1943-09-03 (secondary); and whether tonnage_prov_best_vero equals THOR ground + transport
from 1943-09-03 (appendix note) and 1943-09-08 (paper text). Comparisons on 1951 provinces via the frozen crosswalk
(marshall/compare_province.csv). Writes marshall/altdef_test.csv.
Run: python -I indep_mp_altdef_test.py
"""
import sys
import numpy as np, pandas as pd
from scipy.stats import spearmanr
sys.stdout.reconfigure(encoding="utf-8")
O = "D:/Giorcelli_Audit/27_independent_exposure/marshall/"
exec(open("D:/Giorcelli_Audit/code/indep_mp_province_tonnage.py", encoding="utf-8").read().split("defs = {")[0])
O = "D:/Giorcelli_Audit/27_independent_exposure/marshall/"
D = pd.read_csv(O + "compare_province.csv")
f["ind"] = f.TGT_INDUSTRY.astype(str).str.strip().str.strip('"').str.strip()
EXTRA = {"BRIDGES", "TUNNELS", "WATERWAYS AND BOATS", "AIR FIELDS AND AIRDROMES"}
assert EXTRA <= set(f.ind)
gt = f.ground | f.transp
rows = []
for pkgvar, label, sel, start in [
        ("tonnage_prov_lax", "g+t+bridges+tunnels+waterways+airfields from 1944-03-01 (primary)", gt | f.ind.isin(EXTRA), "1944-03-01"),
        ("tonnage_prov_lax", "g+t+bridges+tunnels+waterways+airfields from 1943-09-03 (secondary)", gt | f.ind.isin(EXTRA), "1943-09-03"),
        ("tonnage_prov_lax", "g+t+bridges from 1944-03-01 (round-3 closest, reference)", gt | (f.ind == "BRIDGES"), "1944-03-01"),
        ("tonnage_prov_best_vero", "g+t from 1943-09-03 (appendix note)", gt, "1943-09-03"),
        ("tonnage_prov_best_vero", "g+t from 1943-09-08 (paper text)", gt, "1943-09-08")]:
    v = f[sel & (f.date >= start)].groupby("prov1951").tons.sum().reindex(D.code_1951).fillna(0.0).values
    p = D[pkgvar].values
    m = ~np.isnan(p)
    rows.append(dict(package_var=pkgvar, thor_definition=label, n_nonmissing=int(m.sum()),
                     exact_equal=int((np.abs(v[m] - p[m]) < 0.5).sum()), within_5pct=int((np.abs(v[m] - p[m]) <= 0.05 * np.maximum(p[m], 1)).sum()),
                     pearson=float(np.corrcoef(v[m], p[m])[0, 1]), spearman=float(spearmanr(v[m], p[m]).correlation),
                     thor_total=float(v[m].sum()), package_total=float(p[m].sum()),
                     thor_positive_where_pkg_missing=int(((v > 0) & ~m).sum()), pkg_missing_n=int((~m).sum())))
R = pd.DataFrame(rows)
R.to_csv(O + "altdef_test.csv", index=False)
pd.set_option("display.width", 250)
print(R.to_string())
mm = D.tonnage_prov_lax.isna()
print("1951 provinces with missing lax:", D.loc[mm, "name_1951"].tolist())
