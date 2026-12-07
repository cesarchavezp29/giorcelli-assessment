"""Round 3/4 Part B: link the agricultural file's own province codes (data_plots.dta, 94 codes) to the provincial prov_num and to the
1951 ISTAT code, using only package coordinates + region code (non-bombing). Trento and Udine share coordinates in the package and are
separated by region. Brindisi (agricultural code with Brindisi's coordinates, region 13) has no provincial prov_num and takes ISTAT
code 74 directly. Two codes without coordinates (present only 1921-1937) stay unlinked. Adds THOR tonnage (marshall/thor_prov1951_tonnage.csv).
Writes marshall/thor_by_agri_code.csv.
Run: python -I indep_mp_agri_link.py
"""
import sys
import pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
K = "D:/Giorcelli_Audit/downloads/pkg_marshall/x/ICPSR_167821-V1.1/"
M = "D:/Giorcelli_Audit/27_independent_exposure/marshall/"
P0 = pd.read_stata(K + "data_prov_year.dta", convert_categoricals=False)
A0 = pd.read_stata(K + "data_plots.dta", convert_categoricals=False)
for d0 in (P0, A0):  # coordinates constant within province code (non-missing values)
    assert (d0.dropna(subset=["latitudine"]).groupby("prov_num")[["latitudine", "longitudine"]].nunique() <= 1).all().all()
p = P0.drop_duplicates("prov_num")[["prov_num", "latitudine", "longitudine"]]
p = p.merge(pd.read_stata(K + "pre_prov.dta", convert_categoricals=False)[["prov_num", "reg_num"]], on="prov_num")
a = A0.drop_duplicates("prov_num")[["prov_num", "latitudine", "longitudine", "reg_num"]].rename(columns={"prov_num": "agri_code"})
for d in (a, p):
    d["la"] = d.latitudine.round(4); d["lo"] = d.longitudine.round(4)
m = a.merge(p[["prov_num", "la", "lo", "reg_num"]], on=["la", "lo", "reg_num"], how="left")
assert not m.agri_code.duplicated().any()
assert not m.prov_num.dropna().duplicated().any()          # one-to-one: no provincial code linked twice
assert m.prov_num.notna().sum() == p.prov_num.nunique() == 91  # every provincial code linked
X = pd.read_csv(M + "crosswalk_frozen.csv")[["prov_num", "code_1951", "name_1951"]]
m = m.merge(X, on="prov_num", how="left")
br = m.prov_num.isna() & (m.reg_num == 13) & ((m.la - 40.6385).abs() < 0.1) & ((m.lo - 17.9381).abs() < 0.1)
assert br.sum() == 1
m.loc[br, "code_1951"] = 74; m.loc[br, "name_1951"] = "Brindisi"
T = pd.read_csv(M + "thor_prov1951_tonnage.csv")
m = m.merge(T, left_on="code_1951", right_on="prov1951", how="left")
out = m[["agri_code", "prov_num", "code_1951", "name_1951", "best_mar", "best_apr"]].rename(columns={"best_mar": "thor_best", "best_apr": "thor_apr"})
assert not out.agri_code.duplicated().any() and not out.code_1951.dropna().duplicated().any()
out.to_csv(M + "thor_by_agri_code.csv", index=False)
print(out.notna().sum().to_dict(), "unlinked agri codes:", out[out.code_1951.isna()].agri_code.tolist())
