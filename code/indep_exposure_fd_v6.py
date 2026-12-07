"""PLAN.md addendum 6: proper pair restriction (C1p), clean control layers (C1c, C3c), common-universe variants (C2u, C4u)."""
import sys
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.optimize import linear_sum_assignment

sys.path.insert(0, "D:/Giorcelli_Audit/code")
import indep_exposure_fd_match_pub as mp  # re-identified universe S, adjacency NB (package codes), THOR table M, helpers

O = mp.O
S, NB, M, cap, neigh, c = mp.S, mp.NB, mp.M, mp.cap, mp.neigh, mp.c
out, info = [], []


def thor(meth):
    g = M[(M.window == "0903") & (M.method == meth)].dropna(subset=["pk"])
    return set(g.pk.astype(int)), set(g[g.tons > 0].pk.astype(int))


def layers(name, T_, C_, hit, clean=False, extra=None):
    lt = neigh(T_) - hit - cap - T_ - C_
    lc = neigh(C_) - hit - cap - T_ - C_ - lt
    n_adj = len(lc & neigh(hit))
    if clean:
        lc = lc - neigh(hit)
    out.append(pd.concat([pd.DataFrame(dict(pro_com=list(lt), role=1)), pd.DataFrame(dict(pro_com=list(lc), role=0))]).assign(variant=name))
    d = dict(variant=name, targets=len(T_), controls=len(C_), treated_layer=len(lt), control_layer=len(lc), control_layer_bordering_a_mission_before_cleaning=n_adj)
    d.update(extra or {})
    info.append(d)


pairs = c[(c.matched_bomb == 1) | (c.matched_nobomb == 1)][["pro_com", "pro_com_bombed_match", "matched_bomb"]]
tg = pairs[pairs.matched_bomb == 1].set_index("pro_com_bombed_match").pro_com
ct = pairs[pairs.matched_bomb == 0].set_index("pro_com_bombed_match").pro_com
assert len(tg) == 314 and len(ct) == 314
for meth in ["B", "A"]:
    hit, pos = thor(meth)
    keep = [k for k in tg.index if tg[k] in pos]
    layers(f"C1p published pairs kept only if target has THOR tonnage, both members dropped otherwise ({meth})", set(tg[keep]), set(ct[keep]), hit, extra=dict(pairs=len(keep)))
hitB, posB = thor("B")
layers("C1c published pairs, layers rebuilt, clean control layer (B)", set(tg), set(ct), hitB, clean=True, extra=dict(pairs=314))

COVR = ["pop_1000", "superficie_census", "densita"]


def run(name, t_series, hit, cov, clean=False):
    D0 = S.copy()
    D0["t"] = t_series.reindex(D0.pro_com).to_numpy()
    D0 = D0[(D0.capoluogo != 1) & D0.t.notna()].dropna(subset=cov)
    X = D0[cov + mp.regcols].astype(float)
    X = X.loc[:, X.std() > 0]
    reg = [x for x in X.columns if x.startswith("regd")]
    bad = [x for x in reg if D0.loc[X[x] == 1, "t"].nunique() < 2]
    ok = X[bad].sum(axis=1) == 0 if bad else pd.Series(True, index=X.index)
    D0, X = D0[ok], X.loc[ok].drop(columns=bad)
    X = sm.add_constant(X.drop(columns=[r for r in X.columns if r.startswith("regd")][:1]))
    fit = sm.Logit(D0.t, X).fit(disp=0, maxiter=500)
    D0["lin"] = X @ fit.params
    lo, hi = max(D0[D0.t == 1].lin.min(), D0[D0.t == 0].lin.min()), min(D0[D0.t == 1].lin.max(), D0[D0.t == 0].lin.max())
    D = D0[D0.lin.between(lo, hi)]
    t, cc = D[D.t == 1].sort_values("pro_com"), D[D.t == 0].sort_values("pro_com")
    dist = np.abs(t.lin.to_numpy()[:, None] - cc.lin.to_numpy()[None, :])
    adm = dist <= 0.2 * D.lin.std()
    r, k = linear_sum_assignment(np.where(adm, dist, 1e6))
    pr = [(t.pro_com.iloc[i], cc.pro_com.iloc[j]) for i, j in zip(r, k) if adm[i, j]]
    layers(name, {a for a, _ in pr}, {b for _, b in pr}, hit, clean=clean, extra=dict(pairs=len(pr), eligible_targets=int((D0.t == 1).sum()), eligible_controls=int((D0.t == 0).sum())))


allc = pd.Series(0.0, index=S.pro_com.unique())
elig_nan = (hitB - posB) | (neigh(hitB) - posB)
tB = allc.copy(); tB[tB.index.isin(posB)] = 1.0; tB[tB.index.isin(elig_nan)] = np.nan
run("C3c frozen protocol, published covariates, THOR targets, clean control layer (B)", tB, hitB, mp.COV, clean=True)
run("C2u reduced covariates inside the package matching universe, THOR targets (B)", tB, hitB, COVR)
flag = S.set_index("pro_com").bombed_after_arm.astype(float)
tF = flag.copy(); tF[(tF == 0) & tF.index.isin(hitB | neigh(hitB))] = np.nan  # same control eligibility as C3
run("C4u package flag as target, C3 eligibility for controls, published covariates", tF, hitB | set(c[c.bombed_after_arm == 1].pro_com), mp.COV)

V = pd.concat(out); V["pro_com"] = V.pro_com.astype(int)
V = V.drop_duplicates(["variant", "pro_com"], keep=False)
names = {v: 23 + i for i, v in enumerate(V.variant.drop_duplicates())}
V["vid"] = V.variant.map(names)
W = V.pivot_table(index="pro_com", columns="vid", values="role", aggfunc="first"); W.columns = [f"role{x}" for x in W.columns]
W.reset_index().to_stata(O + "v6_variants_wide.dta", write_index=False)
VI = pd.DataFrame(info); VI.insert(0, "vid", VI.variant.map(names)); VI.to_csv(O + "v6_variants_info.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 95)
print(VI.to_string())
