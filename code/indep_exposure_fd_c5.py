"""PLAN.md addendum 5: V1 covariate validation, C5 matching with official covariates only, M1 mechanism with official data."""
import sys
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy.optimize import linear_sum_assignment

sys.stdout.reconfigure(encoding="utf-8")
R = "D:/Giorcelli_Audit/"
O = R + "27_independent_exposure/"
C = pd.read_csv(O + "istat1991_census_municipal.csv")
I = pd.read_csv(O + "istat1991_municipalities.csv")
import geopandas as gpd
_cc = gpd.read_file(O + "istat_geo/x/Limiti1991/Com1991/Com1991_WGS84.shp", ignore_geometry=True)[["PRO_COM", "CC_P"]].rename(columns={"PRO_COM": "pro_com"})
U = I.merge(C, on="pro_com", how="inner").merge(_cc, on="pro_com")
U["dens"] = U["pop"] / U.area_km2
del C  # the name is needed by the formula interface
XW = pd.read_csv(O + "v3_crosswalk_1991_to_package.csv").set_index("pro_com").pkg_code
U["pkg"] = U.pro_com.map(XW)

# ---- V1: official covariates vs the package's matching file (re-identified rows)
S = pd.read_csv(O + "v4_matching_sample_identified.csv")
one = U[~U.pkg.duplicated(keep=False)].set_index("pkg")
v = S.drop(columns=["pop"], errors="ignore").set_index("pro_com").join(one[["pop", "area_km2", "dens", "dwellings", "share_owner", "share_under5"]], how="inner")
rows = []
for a, b in [("pop_1000", "pop"), ("superficie_census", "area_km2"), ("densita", "dens"), ("tot_abitazioni", "dwellings"), ("share_ab_proprieta", "share_owner"), ("share_sotto_3", "share_under5")]:
    x = v[[a, b]].dropna()
    rows.append(dict(package=a, official=b, n=len(x), pearson=x[a].corr(x[b]), spearman=x[a].corr(x[b], method="spearman"), median_ratio=(x[a] / x[b]).median(),
                     identical=int(np.isclose(x[a] * (1000 if a == "pop_1000" else 1), x[b], rtol=1e-3).sum())))
V1 = pd.DataFrame(rows); V1.to_csv(O + "v5_covariate_validation.csv", index=False)
print(V1.round(4).to_string())

# ---- M1 mechanism
M = pd.read_csv(O + "v3_municipal.csv", dtype={"window": str})
tb = M[(M.window == "0903") & (M.method == "B")].set_index("pro_com")
U["tons"] = U.pro_com.map(tb.tons).fillna(0); U["mission"] = U.pro_com.isin(tb.index).astype(int)
U["ihs"] = np.arcsinh(U.tons)
D = U[(U.CC_P != 1) & U.share_prewar.notna()].copy()
D["lpop"] = np.log(D["pop"]); D["ldens"] = np.log(D.dens); D["larea"] = np.log(D.area_km2)
mrows = []
for lab, f in [("region FE", "share_prewar ~ ihs + C(COD_REG)"), ("region FE + log pop, area, density", "share_prewar ~ ihs + lpop + larea + C(COD_REG)"),
               ("province FE + log pop, area", "share_prewar ~ ihs + lpop + larea + C(COD_PROV)")]:
    r = smf.ols(f, D).fit(cov_type="cluster", cov_kwds={"groups": D.COD_PROV})
    mrows.append(dict(test="prewar share on asinh(THOR tons)", spec=lab, b=r.params["ihs"], se=r.bse["ihs"], p=r.pvalues["ihs"], n=int(r.nobs), effect_of_tripling=r.params["ihs"] * np.log(3)))
Vl = pd.read_csv(O + "v3_variants_long.csv")
for name in ["P0 package layers", "C1 published pairs, layers rebuilt (B, rook)"]:
    g = Vl[Vl.variant == name].set_index("pro_com").role
    E = U[~U.pkg.duplicated(keep=False)].copy(); E["role"] = E.pkg.map(g); E = E.dropna(subset=["role", "share_prewar"])
    E["lpop"] = np.log(E["pop"])
    for lab, f in [("region FE", "share_prewar ~ role + C(COD_REG)"), ("region FE + log pop", "share_prewar ~ role + lpop + C(COD_REG)")]:
        r = smf.ols(f, E).fit(cov_type="cluster", cov_kwds={"groups": E.COD_PROV})
        mrows.append(dict(test=f"prewar share, treated vs control layer: {name}", spec=lab, b=r.params["role"], se=r.bse["role"], p=r.pvalues["role"], n=int(r.nobs)))

# ---- C5 matching, official covariates only
A = pd.read_csv(O + "v3_adjacency.csv"); A = A[A.rook]
e = pd.concat([A[["pro_com_left", "pro_com_right"]], A[["pro_com_right", "pro_com_left"]].set_axis(["pro_com_left", "pro_com_right"], axis=1)])
NB = e.groupby("pro_com_left").pro_com_right.apply(set).to_dict()
cap = set(U[U.CC_P == 1].pro_com)


def neigh(Sx):
    o = set()
    for s in Sx:
        o |= NB.get(s, set())
    return o


out, info = [], []
for meth in ["B", "A"]:
    g = M[(M.window == "0903") & (M.method == meth)]
    hit, pos = set(g.pro_com), set(g[g.tons > 0].pro_com)
    T = U[U.pro_com.isin(pos) & (U.CC_P != 1)]
    Cc = U[~U.pro_com.isin(hit) & ~U.pro_com.isin(neigh(hit)) & (U.CC_P != 1)]
    Dm = pd.concat([T.assign(t=1), Cc.assign(t=0)]).dropna(subset=["pop", "area_km2", "dwellings", "share_owner", "share_under5"]).copy()
    X = pd.get_dummies(Dm.COD_REG.astype(int), prefix="r", drop_first=True).astype(float)
    X["pop"] = Dm["pop"] / 1000; X["pop2"] = X["pop"] ** 2; X["area"] = Dm.area_km2; X["area2"] = X.area ** 2; X["dens"] = Dm.dens
    X["dw"] = Dm.dwellings / 1000; X["own"] = Dm.share_owner; X["u5"] = Dm.share_under5
    bad = [c for c in X.columns if c.startswith("r_") and Dm.loc[X[c] == 1, "t"].nunique() < 2]
    ok = X[bad].sum(axis=1) == 0 if bad else pd.Series(True, index=X.index)
    Dm, X = Dm[ok], sm.add_constant(X.loc[ok].drop(columns=bad))
    fit = sm.Logit(Dm.t, X).fit(disp=0, maxiter=500)
    Dm["lin"] = X @ fit.params
    lo, hi = max(Dm[Dm.t == 1].lin.min(), Dm[Dm.t == 0].lin.min()), min(Dm[Dm.t == 1].lin.max(), Dm[Dm.t == 0].lin.max())
    Dm = Dm[Dm.lin.between(lo, hi)]
    t, c = Dm[Dm.t == 1].sort_values("pro_com"), Dm[Dm.t == 0].sort_values("pro_com")
    dist = np.abs(t.lin.to_numpy()[:, None] - c.lin.to_numpy()[None, :])
    adm = dist <= 0.2 * Dm.lin.std()
    r, k = linear_sum_assignment(np.where(adm, dist, 1e6))
    pr = [(t.pro_com.iloc[i], c.pro_com.iloc[j]) for i, j in zip(r, k) if adm[i, j]]
    T_, C_ = {a for a, _ in pr}, {b for _, b in pr}
    lt = neigh(T_) - hit - cap - T_ - C_
    lc = neigh(C_) - hit - cap - T_ - C_ - lt
    d = pd.concat([pd.DataFrame(dict(p91=list(lt), role=1)), pd.DataFrame(dict(p91=list(lc), role=0))])
    d["pro_com"] = d.p91.map(XW); d = d.dropna(subset=["pro_com"]).drop_duplicates("pro_com", keep=False)
    name = f"C5 frozen protocol, official ISTAT covariates, THOR targets ({meth})"
    out.append(d.assign(variant=name))
    us = U.set_index("pro_com")
    smd = {v_: float((us.loc[list(T_), v_].mean() - us.loc[list(C_), v_].mean()) / np.sqrt((us.loc[list(T_), v_].var() + us.loc[list(C_), v_].var()) / 2))
           for v_ in ["pop", "area_km2", "dens", "dwellings", "share_owner", "share_under5", "share_prewar"]}
    info.append(dict(variant=name, eligible_targets=len(T), eligible_controls=len(Cc), pairs=len(pr), treated_layer=int((d.role == 1).sum()), control_layer=int((d.role == 0).sum()), **{"smd_" + k_: round(v_, 3) for k_, v_ in smd.items()}))
    E = U.copy(); E["role"] = np.where(E.pro_com.isin(lt), 1.0, np.where(E.pro_com.isin(lc), 0.0, np.nan)); E = E.dropna(subset=["role", "share_prewar"])
    rr = smf.ols("share_prewar ~ role + C(COD_REG)", E).fit(cov_type="cluster", cov_kwds={"groups": E.COD_PROV})
    mrows.append(dict(test=f"prewar share, treated vs control layer: {name}", spec="region FE", b=rr.params["role"], se=rr.bse["role"], p=rr.pvalues["role"], n=int(rr.nobs)))
Vv = pd.concat(out); Vv["pro_com"] = Vv.pro_com.astype(int)
names = {v_: 21 + i for i, v_ in enumerate(Vv.variant.drop_duplicates())}
Vv["vid"] = Vv.variant.map(names)
W = Vv.pivot_table(index="pro_com", columns="vid", values="role", aggfunc="first"); W.columns = [f"role{x}" for x in W.columns]
W.reset_index().to_stata(O + "v5_variants_wide.dta", write_index=False)
VI = pd.DataFrame(info); VI.insert(0, "vid", VI.variant.map(names)); VI.to_csv(O + "v5_variants_info.csv", index=False)
MR = pd.DataFrame(mrows); MR.to_csv(O + "v5_mechanism.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 90)
print(VI.to_string()); print(MR.round(4).to_string())
