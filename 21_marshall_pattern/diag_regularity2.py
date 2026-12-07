import sys, pandas as pd, numpy as np
from scipy import stats
sys.stdout.reconfigure(encoding="utf-8")
P = sys.argv[1]
pp = pd.read_stata(P + "/pre_prov.dta", convert_categoricals=False)
pj = pd.read_stata(P + "/projects.dta", convert_categoricals=False)
grid = lambda s: (np.abs(s.astype(float)*100 - np.round(s.astype(float)*100)) < 1e-4)
for c in ["share_transportation", "share_public", "share_hygienic", "share_new_projects"]:
    g = grid(pj[c]); print(f"{c}: on 0.01 grid {g.sum()}/{len(g)}; off-grid values {sorted(pj.loc[~g, c].round(4).tolist())[:8]}")
st = pj.share_transportation.round(2); vc = st[st <= 0.55].value_counts().sort_index()
print("share_transportation counts 0.50-0.55:", vc.to_dict(), " chi2 uniform:", stats.chisquare(vc.values))
for c, lo, hi in [("perc_roads", 65, 80), ("perc_railroads", 38, 51)]:
    vc = pp[c].value_counts().reindex(range(lo, hi+1), fill_value=0)
    print(c, "chi2 uniform on", lo, "-", hi, stats.chisquare(vc.values), " mean", pp[c].mean())
k = pp.keep_regione_2 == 1
z = k & (pp.tonnage_prov_best == 0); pz = k & (pp.tonnage_prov_best > 0)
for c in ["damages", "reconstruction_grants"]:
    print(c, "keep zero-IC n=%d mean=%.0f sd=%.0f | pos-IC n=%d mean=%.0f sd=%.0f | t-test p=%.3f" % (z.sum(), pp.loc[z, c].mean(), pp.loc[z, c].std(), pz.sum(), pp.loc[pz, c].mean(), pp.loc[pz, c].std(), stats.ttest_ind(pp.loc[z, c], pp.loc[pz, c]).pvalue))
d = pp.loc[pz]
print("pos-IC only: corr(damages, tons)=%.3f corr(rec, tons)=%.3f corr(rec,damages)=%.3f" % (d.damages.corr(d.tonnage_prov_best), d.reconstruction_grants.corr(d.tonnage_prov_best), d.reconstruction_grants.corr(d.damages)))
# sorted by tons: show damages for top tonnage
print(pp.loc[k].sort_values("tonnage_prov_best", ascending=False)[["tonnage_prov_best", "damages", "reconstruction_grants"]].head(8).to_string())
print(pp.loc[z][["tonnage_prov_best", "tonnage_prov", "damages", "reconstruction_grants"]].describe().loc[["min", "50%", "max"]].to_string())
r = (pp.reconstruction_grants / pp.damages)
print("rec/damages: CV=%.3f, share in [1.7,2.2]=%.2f; outliers:" % (r.std()/r.mean(), ((r > 1.7) & (r < 2.2)).mean()), r[(r < 1.5) | (r > 2.25)].round(3).tolist())
# share of grants explained by damages
import numpy.linalg as la
X = np.c_[np.ones(len(pp)), pp.damages]; b, res, *_ = la.lstsq(X, pp.reconstruction_grants, rcond=None)
print("rec = %.0f + %.3f * damages ; R2=%.3f" % (b[0], b[1], 1 - res[0]/((pp.reconstruction_grants - pp.reconstruction_grants.mean())**2).sum()))
