import sys, pandas as pd, numpy as np
sys.stdout.reconfigure(encoding="utf-8")
P = sys.argv[1]
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 80); pd.set_option("display.max_rows", 200)
pp = pd.read_stata(P + "/pre_prov.dta", convert_categoricals=False)
pj = pd.read_stata(P + "/projects.dta", convert_categoricals=False)
resid = pp.all_grants - pp.reconstruction_grants - pp.loans - pp.food_drugs
print("other_grants (residual) vs food_drugs: max abs diff", (resid - pp.food_drugs).abs().max(), " corr", resid.corr(pp.food_drugs))
def two_dec(s):
    s = s.dropna(); return ((s*100).round(6) % 1 == 0).mean()
for c in ["share_transportation","share_hygienic","share_public","share_new_projects","share_transp_new"]:
    s = pj[c]
    print(f"{c}: frac exact 2-decimals={two_dec(s):.2f}; value counts top:", s.round(4).value_counts().head(8).to_dict())
print("hygienic == 1 - transp - public ?", ((pj.share_hygienic - (1-pj.share_transportation-pj.share_public)).abs()<1e-6).mean())
# rounding of money variables
for c in ["reconstruction_grants","damages","loans","food_drugs"]:
    s = pp[c].dropna()
    print(c, "integer-valued frac", (s.round(2)%1==0).mean(), " last-digit dist of integer part:", np.bincount((s.astype(np.int64)%10), minlength=10))
# ratio rec / damages
r = pp.reconstruction_grants/pp.damages
print("rec/damages ratio describe", r.describe().to_dict())
k = pp.keep_regione_2==1
c = pp.loc[k, ["reconstruction_grants","damages","tonnage_prov_best","tonnage_prov","perc_roads","perc_railroads","food_drugs","loans","densitaabPerkm2"]].corr()
print(c.round(3))
# Correlation on full sample incl. Sicily/Sardinia
print("Full-sample corr rec-damages", pp.reconstruction_grants.corr(pp.damages), " rec-ton", pp.reconstruction_grants.corr(pp.tonnage_prov_best))
# OLS slope rec on ton (keep) replicate 10108.637
import numpy.linalg as la
d = pp.loc[k].dropna(subset=["reconstruction_grants","tonnage_prov_best"])
X = np.c_[np.ones(len(d)), d.tonnage_prov_best]; b = la.lstsq(X, d.reconstruction_grants, rcond=None)[0]
print("OLS rec on IC tons (n=%d): slope=%.3f" % (len(d), b[1]))
X = np.c_[np.ones(len(d)), d.tonnage_prov_best]; b = la.lstsq(X, d.damages, rcond=None)[0]
print("OLS damages on IC tons slope=%.3f" % b[1])
# perc distributions
print("perc_roads values:", pp.perc_roads.value_counts().sort_index().to_dict())
print("perc_railroads values:", pp.perc_railroads.value_counts().sort_index().to_dict())
# Sicily/Sardinia (keep==0) values
print(pp.loc[~k, ["prov_num","reg_num","reconstruction_grants","damages","tonnage_prov_best","perc_roads","perc_railroads"]])
# Provinces with zero IC bombing: damages and grants
z = k & (pp.tonnage_prov_best==0)
print("keep & zero IC tons: n", z.sum(), " mean rec", pp.loc[z,"reconstruction_grants"].mean(), " mean dam", pp.loc[z,"damages"].mean())
print("keep & pos IC tons: mean rec", pp.loc[k&~z,"reconstruction_grants"].mean(), " mean dam", pp.loc[k&~z,"damages"].mean())
# projects: n_projects vs grants
pj2 = pj.copy()
print("n_projects corr with share_transportation", pj.n_projects.corr(pj.share_transportation))
print("share_transportation by quintile:", pj.groupby("quintile_tonnage_prov_best").share_transportation.agg(["mean","std","count"]).round(3).to_dict())
print("share_transportation sorted:", sorted(pj.share_transportation.round(4).tolist()))
print("share_public sorted:", sorted(pj.share_public.round(4).tolist()))
