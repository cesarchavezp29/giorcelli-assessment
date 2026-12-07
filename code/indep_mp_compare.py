"""Round 3 Part B items 8-9: THOR-rebuilt province tonnage vs the package's tonnage_prov_best (and, exploratory, lax / best_vero).
Uses the frozen crosswalk (marshall/crosswalk_frozen.csv) and marshall/thor_prov1951_tonnage.csv.
Writes marshall/compare_province.csv, marshall/compare_summary.csv, marshall/compare_exploratory.csv.
Run: python -I indep_mp_compare.py
"""
import sys, hashlib
import numpy as np, pandas as pd
from scipy import stats
sys.stdout.reconfigure(encoding="utf-8")
O = "D:/Giorcelli_Audit/27_independent_exposure/marshall/"
PK = "D:/Giorcelli_Audit/downloads/pkg_marshall/x/ICPSR_167821-V1.1/"
assert hashlib.sha256(open(O + "crosswalk_frozen.csv", "rb").read()).hexdigest() == \
    "1ce0d0c37d661dbca6c389d3dc535822bd759e485159233a7c51efd20bc35af8"
X = pd.read_csv(O + "crosswalk_frozen.csv")
X = X[X.status.str.startswith("resolved")][["prov_num", "code_1951", "name_1951", "pk_reg"]]
T = pd.read_csv(O + "thor_prov1951_tonnage.csv")
P = pd.read_stata(PK + "data_prov_year.dta", convert_categoricals=False,
                  columns=["prov_num", "tonnage_prov_best", "tonnage_prov_lax", "tonnage_prov_best_vero", "keep_regione_2"]).drop_duplicates("prov_num")
D = X.merge(P, on="prov_num").merge(T, left_on="code_1951", right_on="prov1951")
assert len(D) == 91
D.to_csv(O + "compare_province.csv", index=False)

def compare(a, b, sample):
    a, b = np.asarray(a, float), np.asarray(b, float)
    pa, pb = a > 0, b > 0
    top = lambda v: set(np.argsort(-v)[:5])
    return dict(sample=sample, N=len(a), both_pos=int((pa & pb).sum()), pkg_pos_thor_zero=int((pa & ~pb).sum()),
                pkg_zero_thor_pos=int((~pa & pb).sum()), both_zero=int((~pa & ~pb).sum()),
                flag_agreement=float((pa == pb).mean()),
                recall_of_pkg_pos=float((pa & pb).sum() / pa.sum()) if pa.sum() else np.nan,
                precision_thor_pos=float((pa & pb).sum() / pb.sum()) if pb.sum() else np.nan,
                pearson=stats.pearsonr(a, b)[0], spearman=stats.spearmanr(a, b)[0],
                spearman_both_pos=stats.spearmanr(a[pa & pb], b[pa & pb])[0] if (pa & pb).sum() > 2 else np.nan,
                total_pkg=a.sum(), total_thor=b.sum(),
                top5_share_pkg=np.sort(a)[-5:].sum() / a.sum(), top5_share_thor=np.sort(b)[-5:].sum() / b.sum(),
                top5_overlap=len(top(a) & top(b)), exact_equal=int((np.abs(a - b) < 0.5).sum()),
                within_5pct=int((np.abs(a - b) <= 0.05 * np.maximum(a, b)).sum()))

rows = []
for nm, m in [("all 91", np.ones(len(D), bool)), ("keep_regione_2==1", D.keep_regione_2.values == 1)]:
    for d in ["best_mar", "best_apr"]:
        r = compare(D.tonnage_prov_best[m], D[d][m], nm); r["thor_def"] = d; r["pkg_var"] = "tonnage_prov_best"; rows.append(r)
S = pd.DataFrame(rows)
S.to_csv(O + "compare_summary.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40); pd.set_option("display.max_rows", 200)
print(S.T.to_string())
D["diff"] = D.best_mar - D.tonnage_prov_best
print("\nTop 5 package:", D.nlargest(5, "tonnage_prov_best")[["prov_num", "name_1951", "tonnage_prov_best", "best_mar"]].values.tolist())
print("Top 5 THOR   :", D.nlargest(5, "best_mar")[["prov_num", "name_1951", "tonnage_prov_best", "best_mar"]].values.tolist())
print("\nLargest absolute discrepancies (THOR best_mar - package):")
print(D.reindex(D["diff"].abs().sort_values(ascending=False).index)[["prov_num", "name_1951", "keep_regione_2", "tonnage_prov_best", "best_mar", "best_apr", "diff"]].head(15).to_string())
print("\nDisagreeing zero flags:")
print(D[(D.tonnage_prov_best > 0) != (D.best_mar > 0)][["prov_num", "name_1951", "tonnage_prov_best", "best_mar", "all"]].to_string())
# ---- exploratory (post hoc label): which THOR definitions track lax and best_vero
defs = ["best_mar", "best_apr", "best_mar_12af", "all", "all_mar", "ground_mar", "transp_mar", "gt_alldates", "pre_armistice",
        "post_armistice", "post_armistice_gt"]
ex = []
for pv in ["tonnage_prov_best", "tonnage_prov_lax", "tonnage_prov_best_vero"]:
    for d in defs:
        a, b = D[pv].values, D[d].values
        ex.append(dict(pkg_var=pv, thor_def=d, total_pkg=a.sum(), total_thor=b.sum(), pearson=stats.pearsonr(a, b)[0],
                       spearman=stats.spearmanr(a, b)[0], exact_equal=int((np.abs(a - b) < 0.5).sum()),
                       flag_agreement=float(((a > 0) == (b > 0)).mean())))
E = pd.DataFrame(ex)
E.to_csv(O + "compare_exploratory.csv", index=False)
print("\nEXPLORATORY (post hoc):")
print(E.round(3).to_string())
