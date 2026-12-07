"""PLAN.md addendum 8, tests S1 and S2: pre-bombing size (1936 census) and the pre-war dwelling mechanism. Also writes the 1936
population file used by the Stata size-by-year regressions (S3)."""
import sys
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

sys.stdout.reconfigure(encoding="utf-8")
O = "D:/Giorcelli_Audit/27_independent_exposure/"
P = pd.read_csv(O + "istat_pop1936/pop1936_municipal.csv").dropna(subset=["pop1936"])
P = P[(P.pop1936 / P.pop1951).between(0.5, 2)]
CEN = pd.read_csv(O + "istat1991_census_municipal.csv")
I = pd.read_csv(O + "istat1991_municipalities.csv")
U = I.merge(CEN, on="pro_com").merge(P[["pro_com", "pop1936", "pop1951"]], on="pro_com", how="left")
XW = pd.read_csv(O + "v3_crosswalk_1991_to_package.csv").set_index("pro_com").pkg_code
U["pkg"] = U.pro_com.map(XW)
U = U[~U.pkg.duplicated(keep=False)].copy()
cen = pd.read_stata("D:/Giorcelli_Audit/06_FD/work/data/census_8mila.dta", convert_categoricals=False)
cen = cen[cen.year == 1991].set_index("pro_com")
U["pair"] = U.pkg.map(cen.pro_com_bombed_layer_match)
U["capoluogo"] = U.pkg.map(cen.capoluogo)
U = U[U.capoluogo != 1]
U["l36"] = np.log(U.pop1936); U["l91"] = np.log(U["pop"]); U["l51"] = np.log(U.pop1951)
U["g3651"] = U.l51 - U.l36; U["g5191"] = U.l91 - U.l51
U[["pkg", "pop1936"]].dropna().rename(columns={"pkg": "pro_com"}).astype({"pro_com": int}).to_stata(O + "pop1936_pkg.dta", write_index=False)
roles = {"P0 package layers": pd.read_csv(O + "v3_variants_long.csv").query("variant == 'P0 package layers'").set_index("pro_com").role}
w4 = pd.read_stata(O + "v4_variants_wide.dta").set_index("pro_com")
roles["C3 (B) rebuilt matching, published covariates"] = w4.role18.dropna()
rows = []
for name, g in roles.items():
    E = U.copy(); E["role"] = E.pkg.map(g)
    E = E.dropna(subset=["role", "l36", "share_prewar"])
    n_all = int(U.pkg.map(g).notna().sum())
    med = E.groupby("role").pop1936.median()
    print(f"\n{name}: {len(E)} of {n_all} layer municipalities have a 1936 value | median 1936 population treated {med.get(1.0):.0f}, control {med.get(0.0):.0f}")
    specs = [("S1 log 1936 population on layer", "l36 ~ role + C(COD_REG)", "region FE"),
             ("S1 log 1991 population on layer", "l91 ~ role + C(COD_REG)", "region FE"),
             ("S1 growth 1936-1951 on layer", "g3651 ~ role + C(COD_REG)", "region FE"),
             ("S1 growth 1951-1991 on layer", "g5191 ~ role + C(COD_REG)", "region FE"),
             ("S2 pre-war dwelling share on layer", "share_prewar ~ role + C(COD_REG)", "region FE"),
             ("S2 pre-war dwelling share on layer", "share_prewar ~ role + l36 + C(COD_REG)", "region FE + log 1936 population"),
             ("S2 pre-war dwelling share on layer", "share_prewar ~ role + l91 + C(COD_REG)", "region FE + log 1991 population"),
             ("S2 pre-war dwelling share on layer", "share_prewar ~ role + l36 + g3651 + g5191 + C(COD_REG)", "region FE + log 1936 population + growth 1936-51 and 1951-91")]
    if name.startswith("P0"):
        specs += [("S1 log 1936 population on layer", "l36 ~ role + C(pair)", "pair FE"),
                  ("S2 pre-war dwelling share on layer", "share_prewar ~ role + C(pair)", "pair FE"),
                  ("S2 pre-war dwelling share on layer", "share_prewar ~ role + l36 + C(pair)", "pair FE + log 1936 population")]
    for test, f, lab in specs:
        d = E.dropna(subset=["pair"]) if "pair" in f else E
        r = smf.ols(f, d).fit(cov_type="cluster", cov_kwds={"groups": d.COD_PROV})
        rows.append(dict(design=name, test=test, spec=lab, b=r.params["role"], se=r.bse["role"], p=r.pvalues["role"], n=int(r.nobs)))
        print(f"  {test:36s} {lab:62s} {r.params['role']:7.3f} ({r.bse['role']:.3f}) p={r.pvalues['role']:.3f} n={int(r.nobs)}")
pd.DataFrame(rows).to_csv(O + "v8_size1936.csv", index=False)
