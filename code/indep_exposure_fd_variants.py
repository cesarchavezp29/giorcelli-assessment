"""Rebuilt FD treatment variants (PLAN.md addendum 3). Output: one row per (variant, package municipality code) with role 1 =
treated layer, 0 = control layer. No outcome is read here."""
import sys
import numpy as np
import pandas as pd
import geopandas as gpd
import statsmodels.api as sm
from scipy.optimize import linear_sum_assignment

sys.stdout.reconfigure(encoding="utf-8")
R = "D:/Giorcelli_Audit/"
O = R + "27_independent_exposure/"
G = gpd.read_file(O + "istat_geo/x/Limiti1991/Com1991/Com1991_WGS84.shp").rename(columns={"PRO_COM": "pro_com"})
G["area"] = G.geometry.area / 1e6
U = pd.DataFrame(G.drop(columns="geometry"))[["pro_com", "COD_REG", "COD_PROV", "POP_1991", "CC_P", "area"]]
U["dens"] = U.POP_1991 / U.area
print("capitals flagged in ISTAT file (CC_P):", int((U.CC_P == 1).sum()))
A = pd.read_csv(O + "v3_adjacency.csv")
XW = pd.read_csv(O + "v3_crosswalk_1991_to_package.csv").set_index("pro_com").pkg_code
M = pd.read_csv(O + "v3_municipal.csv", dtype={"window": str})


def nbmap(col):
    x = A[A[col]]
    e = pd.concat([x[["pro_com_left", "pro_com_right"]], x[["pro_com_right", "pro_com_left"]].set_axis(["pro_com_left", "pro_com_right"], axis=1)])
    return e.groupby("pro_com_left").pro_com_right.apply(set).to_dict()


NB = {"rook": nbmap("rook"), "queen": nbmap("queen")}


def neigh(nb, S):
    o = set()
    for s in S:
        o |= nb.get(s, set())
    return o


cap = set(U[U.CC_P == 1].pro_com)
out, info = [], []


def layers(name, T, C, hit, adj):
    nb = NB[adj]
    lt = neigh(nb, T) - hit - cap - T - C
    lc = neigh(nb, C) - hit - cap - T - C - lt
    d = pd.concat([pd.DataFrame(dict(p91=list(lt), role=1)), pd.DataFrame(dict(p91=list(lc), role=0))])
    d["pro_com"] = d.p91.map(XW)
    d = d.dropna(subset=["pro_com"]).drop_duplicates("pro_com", keep=False)
    d["variant"] = name
    out.append(d[["variant", "pro_com", "role"]])
    info.append(dict(variant=name, targets=len(T), controls=len(C), treated_layer=int((d.role == 1).sum()), control_layer=int((d.role == 0).sum())))


def thor(window, meth):
    g = M[(M.window == window) & (M.method == meth)]
    return set(g.pro_com), set(g[g.tons > 0].pro_com)


# ---- package pairs in 1991 codes (for C1): package targets/controls via inverse crosswalk
cen = pd.read_stata(R + "06_FD/work/data/census_8mila.dta", convert_categoricals=False)
cen = cen[cen.year == 1991]
inv = pd.Series(XW.index, index=XW.values)
inv = inv[~inv.index.duplicated(keep=False)]
pkT = set(inv.reindex(cen[cen.matched_bomb == 1].pro_com.astype(int)).dropna().astype(int))
pkC = set(inv.reindex(cen[cen.matched_nobomb == 1].pro_com.astype(int)).dropna().astype(int))
P0 = pd.concat([cen[cen.layer1_matched_bomb == 1][["pro_com"]].assign(role=1), cen[cen.layer1_matched_nobomb == 1][["pro_com"]].assign(role=0)]).assign(variant="P0 package layers")
out.append(P0[["variant", "pro_com", "role"]])
info.append(dict(variant="P0 package layers", targets=314, controls=314, treated_layer=int((P0.role == 1).sum()), control_layer=int((P0.role == 0).sum())))
for meth in ["B", "A"]:
    hit, pos = thor("0903", meth)
    for adj in ["rook", "queen"]:
        layers(f"C1 published pairs, layers rebuilt ({meth}, {adj})", pkT, pkC, hit, adj)
    layers(f"C1v published pairs with THOR-confirmed target ({meth}, rook)", pkT & pos, pkC, hit, "rook")


# ---- C2 rebuilt matching
def match(window="0903", meth="B", caliper=0.2, replace=False, exact_region=False, adj="rook", name=None):
    hit, pos = thor(window, meth)
    T = U[U.pro_com.isin(pos) & (U.CC_P != 1)].copy()
    C = U[~U.pro_com.isin(hit) & ~U.pro_com.isin(neigh(NB["rook"], hit)) & (U.CC_P != 1)].copy()
    D = pd.concat([T.assign(t=1), C.assign(t=0)]).dropna(subset=["POP_1991", "area"])
    X = pd.get_dummies(D.COD_REG.astype(int), prefix="r", drop_first=True).astype(float)
    X["pop"] = D.POP_1991 / 1000; X["area"] = D.area; X["dens"] = D.dens
    X = sm.add_constant(X)
    keep = [c for c in X.columns if not c.startswith("r_") or D.loc[X[c] == 1, "t"].nunique() == 2]
    drop_regions = [c for c in X.columns if c not in keep]
    ok = (X[drop_regions].sum(axis=1) == 0) if drop_regions else pd.Series(True, index=X.index)
    D, X = D[ok], X.loc[ok, keep]
    fit = sm.Logit(D.t, X).fit(disp=0, maxiter=200)
    D["lps"] = X @ fit.params
    lo, hi = max(D[D.t == 1].lps.min(), D[D.t == 0].lps.min()), min(D[D.t == 1].lps.max(), D[D.t == 0].lps.max())
    D = D[D.lps.between(lo, hi)]
    t, c = D[D.t == 1].sort_values("pro_com"), D[D.t == 0].sort_values("pro_com")
    dist = np.abs(t.lps.to_numpy()[:, None] - c.lps.to_numpy()[None, :])
    adm = np.ones_like(dist, bool)
    if caliper is not None:
        adm &= dist <= caliper * D.lps.std()
    if exact_region:
        adm &= t.COD_REG.to_numpy()[:, None] == c.COD_REG.to_numpy()[None, :]
    if replace:
        j = np.where(adm, dist, np.inf).argmin(1)
        okr = adm[np.arange(len(t)), j]
        pairs = [(t.pro_com.iloc[i], c.pro_com.iloc[j[i]], dist[i, j[i]]) for i in range(len(t)) if okr[i]]
    else:
        r, cc = linear_sum_assignment(np.where(adm, dist, 1e6))
        pairs = [(t.pro_com.iloc[i], c.pro_com.iloc[k], dist[i, k]) for i, k in zip(r, cc) if adm[i, k]]
    Pm = pd.DataFrame(pairs, columns=["target", "control", "dist"])
    Tm, Cm = set(Pm.target), set(Pm.control)
    name = name or f"C2 rebuilt matching ({meth}, {window}, caliper {caliper}, {'with' if replace else 'without'} replacement{', exact region' if exact_region else ''}, {adj})"
    layers(name, Tm, Cm, hit, adj)
    def smd(v):
        a, b = U.set_index("pro_com").loc[list(Tm), v], U.set_index("pro_com").loc[list(Cm), v]
        return (a.mean() - b.mean()) / np.sqrt((a.var() + b.var()) / 2)
    info[-1].update(eligible_targets=len(T), eligible_controls=len(C), on_support_targets=len(t), pairs=len(Pm), distinct_controls=len(Cm),
                    median_dist=float(Pm.dist.median()), smd_pop=float(smd("POP_1991")), smd_area=float(smd("area")), smd_dens=float(smd("dens")),
                    targets_also_published=len(Tm & pkT), controls_also_published=len(Cm & pkC))
    Pm.assign(variant=name).to_csv(O + f"v3_pairs_{len(info)}.csv", index=False)


match()
match(meth="A")
match(window="0908")
match(caliper=None)
match(caliper=0.1)
match(caliper=0.3)
match(replace=True)
match(exact_region=True)
match(adj="queen")
# ---- U: unmatched first layer vs second layer
for meth in ["B", "A"]:
    hit, pos = thor("0903", meth)
    T = pos - cap
    l1 = neigh(NB["rook"], T) - hit - cap
    l2 = neigh(NB["rook"], l1) - hit - cap - l1
    d = pd.concat([pd.DataFrame(dict(p91=list(l1), role=1)), pd.DataFrame(dict(p91=list(l2), role=0))])
    d["pro_com"] = d.p91.map(XW); d = d.dropna(subset=["pro_com"]).drop_duplicates("pro_com", keep=False); d["variant"] = f"U first layer vs second layer ({meth}, rook)"
    out.append(d[["variant", "pro_com", "role"]])
    info.append(dict(variant=d.variant.iloc[0], targets=len(T), treated_layer=int((d.role == 1).sum()), control_layer=int((d.role == 0).sum())))
V = pd.concat(out)
V["pro_com"] = V.pro_com.astype(int)
names = {v: i for i, v in enumerate(V.variant.drop_duplicates())}
V["vid"] = V.variant.map(names)
V.to_csv(O + "v3_variants_long.csv", index=False)
W = V.pivot_table(index="pro_com", columns="vid", values="role", aggfunc="first")
W.columns = [f"role{c}" for c in W.columns]
W.reset_index().to_stata(O + "v3_variants_wide.dta", write_index=False)
I = pd.DataFrame(info); I.insert(0, "vid", I.variant.map(names))
I.to_csv(O + "v3_variants_info.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 70)
print(I.round(3).to_string())
