import sys, pandas as pd, numpy as np
sys.stdout.reconfigure(encoding="utf-8")
P = sys.argv[1]
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 80); pd.set_option("display.max_rows", 200)
pp = pd.read_stata(P + "/pre_prov.dta", convert_categoricals=False)
pj = pd.read_stata(P + "/projects.dta", convert_categoricals=False)
mg = pd.read_stata(P + "/map_grants.dta", convert_categoricals=False)
for c in ["reconstruction_grants","loans","food_drugs","all_grants","damages","perc_roads","perc_railroads","tonnage_prov_best","tonnage_prov"]:
    s = pp[c]
    print(f"{c:22s} n={s.notna().sum():3d} zeros={(s==0).sum():3d} sum={s.sum():,.0f} mean={s.mean():,.1f} sd={s.std():,.1f} min={s.min():,.2f} max={s.max():,.2f}")
print("all_grants - (rec+loans+food_drugs) sum:", (pp.all_grants-pp.reconstruction_grants-pp.loans-pp.food_drugs).sum())
k = pp.keep_regione_2==1
print("estimation sample n", k.sum(), "rec sum", pp.loc[k,"reconstruction_grants"].sum())
print("rec_grants nonmissing & tonnage nonmissing:", (pp.reconstruction_grants.notna()&pp.tonnage_prov_best.notna()&k).sum())
print("Mean rec over keep & nonmissing:", pp.loc[k,"reconstruction_grants"].mean(), "sd", pp.loc[k,"reconstruction_grants"].std())
print("Mean damages keep:", pp.loc[k,"damages"].mean(), " food keep", pp.loc[k,"food_drugs"].mean(), " loans keep", pp.loc[k,"loans"].mean(), " all keep", pp.loc[k,"all_grants"].mean())
print("ton mean/sd keep:", pp.loc[k,"tonnage_prov_best"].mean(), pp.loc[k,"tonnage_prov_best"].std())
print()
print("projects n_projects sum:", pj.n_projects.sum(), " by year:", [pj[f"n_projects_{y}"].sum() for y in range(1948,1953)], " transp:", pj.n_projects_transp.sum())
print("projects keep sum:", pj.loc[pj.keep_regione_2==1,"n_projects"].sum())
print(pj[["reg","n_projects","n_projects_transp","average_project_cost","share_transportation","share_hygienic","share_public"]].describe().T)
print("share sums (transp+hyg+public) describe:", (pj.share_transportation+pj.share_hygienic+pj.share_public).describe())
print()
print("map_grants describe"); print(mg.describe().T)
print("map_grants rec_grants_mil sum", mg.rec_grants_mil.sum(), " all_grants_mil sum", mg.all_grants_mil.sum(), " food sum", mg.food_mil.sum())
