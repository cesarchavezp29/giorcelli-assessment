"""Version 3 comparison (PLAN.md addendum 2): THOR-built bombing on official ISTAT 1991 geography against the FD package, and
rebuilt adjacency layers. The package is read only here."""
import sys
import numpy as np
import pandas as pd
import geopandas as gpd
from scipy import stats

sys.stdout.reconfigure(encoding="utf-8")
R = "D:/Giorcelli_Audit/"
O = R + "27_independent_exposure/"
cen = pd.read_stata(R + "06_FD/work/data/census_8mila.dta", convert_categoricals=False)
cen = cen[cen.year == 1991][["pro_com", "bombed_after_arm", "tonnage_bombs_after_arm", "matched_bomb", "matched_nobomb", "layer1_matched_bomb",
                             "layer1_matched_nobomb", "capoluogo", "pop_residente"]].copy()
cen["pro_com"] = cen.pro_com.astype(int)
assert cen.pro_com.is_unique
I = pd.read_csv(O + "istat1991_municipalities.csv")
print("package municipalities:", len(cen), "| ISTAT 1991:", len(I), "| common codes:", len(set(cen.pro_com) & set(I.pro_com)),
      "| population identical on common codes:", int((cen.merge(I, on="pro_com").eval("pop_residente == POP_1991")).sum()))
print("package: flag bombed_after_arm", int(cen.bombed_after_arm.sum()), "| tonnage > 0", int((cen.tonnage_bombs_after_arm > 0).sum()),
      "| flag and zero tonnage", int(((cen.bombed_after_arm == 1) & (cen.tonnage_bombs_after_arm == 0)).sum()),
      "| flagged, not provincial capital", int(((cen.bombed_after_arm == 1) & (cen.capoluogo == 0)).sum()),
      "| flagged, tonnage > 0, not capital", int(((cen.bombed_after_arm == 1) & (cen.tonnage_bombs_after_arm > 0) & (cen.capoluogo == 0)).sum()))
# ---- code crosswalk: ISTAT 1991 codes -> the package's (2011) codes, by location of the 1991 polygon's interior point in the
# package map. The package map is used for code translation only.
from shapely.geometry import Polygon
from shapely.ops import unary_union
_c = pd.read_stata(R + "06_FD/work/data/comunicoord.dta")
_m = pd.read_stata(R + "06_FD/work/data/data_maps.dta", convert_categoricals=False)
_g = {}
for i, g in _c.groupby("_ID", sort=True):
    xy = g[["_X", "_Y"]].to_numpy()
    brk = np.where(np.isnan(xy[:, 0]))[0].tolist() + [len(xy)]
    _g[i] = unary_union([Polygon(xy[a + 1:b]).buffer(0) for a, b in zip(brk[:-1], brk[1:]) if b - a > 3])
PK = gpd.GeoDataFrame(_m[["pro_com"]].astype(int).assign(geometry=_m["_ID"].map(_g)), crs="EPSG:32632").rename(columns={"pro_com": "pkg_code"})
G91 = gpd.read_file(O + "istat_geo/x/Limiti1991/Com1991/Com1991_WGS84.shp")[["PRO_COM", "COMUNE", "geometry"]].rename(columns={"PRO_COM": "pro_com"})
G91["geometry"] = G91.geometry.buffer(0)
rp = G91.copy(); rp["geometry"] = rp.geometry.representative_point()
X = gpd.sjoin(rp, PK, how="left", predicate="within")
X = X[~X.index.duplicated()]
XW = dict(zip(X.pro_com, X.pkg_code))
ov = G91.assign(pkg_code=G91.pro_com.map(XW)).dropna(subset=["pkg_code"])
ia = ov.geometry.intersection(gpd.GeoSeries(PK.set_index("pkg_code").geometry.reindex(ov.pkg_code).values, index=ov.index, crs=ov.crs)).area / ov.geometry.area
print("crosswalk 1991 -> package codes: mapped", int(X.pkg_code.notna().sum()), "of", len(X), "| distinct package codes", X.pkg_code.nunique(),
      "| same code", int((X.pro_com == X.pkg_code).sum()), "| share of 1991 area inside its package polygon: median", round(float(ia.median()), 4), "p1", round(float(ia.quantile(.01)), 4))
X.drop(columns="geometry")[["pro_com", "COMUNE", "pkg_code"]].to_csv(O + "v3_crosswalk_1991_to_package.csv", index=False)
print("package polygons: invalid", int((~PK.geometry.is_valid).sum()), "| package area km2", round(PK.area.sum() / 1e6), "| ISTAT 1991 area km2", round(G91.area.sum() / 1e6))
M = pd.read_csv(O + "v3_municipal.csv", dtype={"window": str})
M["pro_com"] = M.pro_com.map(XW)
M = M.dropna(subset=["pro_com"]).groupby(["window", "method", "pro_com"], as_index=False)[["tons", "missions"]].sum()
M["pro_com"] = M.pro_com.astype(int)
out = []
for (w, meth), g in M.groupby(["window", "method"]):
    d = cen.merge(g[["pro_com", "tons", "missions"]], on="pro_com", how="left").fillna({"tons": 0, "missions": 0})
    for ind, th in [("mission", d.missions > 0), ("tons", d.tons > 0)]:
        for pkname, pk in [("pkg tonnage>0", d.tonnage_bombs_after_arm > 0), ("pkg flag", d.bombed_after_arm == 1)]:
            both = pk & (d.tons > 0) & (d.tonnage_bombs_after_arm > 0)
            a, b, c = int((pk & th).sum()), int((pk & ~th).sum()), int((~pk & th).sum())
            out.append(dict(window=w, method=meth, thor_indicator=ind, package_indicator=pkname, common=a, pkg_only=b, thor_only=c,
                            agreement=float((pk == th).mean()), jaccard=a / (a + b + c), pkg_found=a / (a + b), thor_found=a / (a + c),
                            pkg_tons=float(d.tonnage_bombs_after_arm.sum()), thor_tons=float(d.tons.sum()),
                            pearson=float(np.corrcoef(d.tonnage_bombs_after_arm[both], d.tons[both])[0, 1]),
                            spearman=float(stats.spearmanr(d.tonnage_bombs_after_arm[both], d.tons[both])[0]),
                            exact_equal=int(np.isclose(d.tonnage_bombs_after_arm[both], d.tons[both], atol=0.011).sum()),
                            targets_found=int(((d.matched_bomb == 1) & th).sum()), targets_pkg_zero_tons=int(((d.matched_bomb == 1) & (d.tonnage_bombs_after_arm == 0)).sum()),
                            controls_hit=int(((d.matched_nobomb == 1) & th).sum())))
    if (w, meth) == ("0903", "B"):
        d.to_csv(O + "v3_compare_municipal_0903_B.csv", index=False)
S = pd.DataFrame(out)
S.to_csv(O + "v3_compare_summary.csv", index=False)
pd.set_option("display.width", 250)
print(S[S.package_indicator == "pkg tonnage>0"].round(4).drop(columns=["package_indicator", "pkg_tons"]).to_string())

# ---- adjacency on official geometry
G = gpd.read_file(O + "istat_geo/x/Limiti1991/Com1991/Com1991_WGS84.shp")[["PRO_COM", "geometry"]].rename(columns={"PRO_COM": "pro_com"})
G["geometry"] = G.geometry.buffer(0)
Bf = G.copy(); Bf["geometry"] = Bf.geometry.buffer(50)
A = gpd.sjoin(Bf, G, how="inner", predicate="intersects")
A = A[A.pro_com_left < A.pro_com_right][["pro_com_left", "pro_com_right"]].drop_duplicates().reset_index(drop=True)
gg = G.set_index("pro_com").geometry
gl = gpd.GeoSeries(gg.reindex(A.pro_com_left).values, crs=G.crs); gr = gpd.GeoSeries(gg.reindex(A.pro_com_right).values, crs=G.crs)
A["queen"] = gl.intersects(gr).values
A["shared_m"] = gl.boundary.intersection(gr.boundary).length.values
A["rook"] = A.shared_m > 1.0
A.to_csv(O + "v3_adjacency.csv", index=False)
A["pro_com_left"] = A.pro_com_left.map(XW); A["pro_com_right"] = A.pro_com_right.map(XW)
A = A.dropna(subset=["pro_com_left", "pro_com_right"]); A = A[A.pro_com_left != A.pro_com_right]
print("pairs within 50 m:", len(A), "| queen:", int(A.queen.sum()), "| rook:", int(A.rook.sum()))


def nbmap(mask):
    x = A[mask]
    e = pd.concat([x[["pro_com_left", "pro_com_right"]], x[["pro_com_right", "pro_com_left"]].set_axis(["pro_com_left", "pro_com_right"], axis=1)])
    return e.groupby("pro_com_left").pro_com_right.apply(set).to_dict()


def neigh(nb, S):
    o = set()
    for s in S:
        o |= nb.get(s, set())
    return o


targets, controls = set(cen[cen.matched_bomb == 1].pro_com), set(cen[cen.matched_nobomb == 1].pro_com)
flag = set(cen[cen.bombed_after_arm == 1].pro_com)
L1b, L1n = set(cen[cen.layer1_matched_bomb == 1].pro_com), set(cen[cen.layer1_matched_nobomb == 1].pro_com)
rows = []
for adj, mask in [("rook", A.rook), ("queen", A.queen), ("tolerance 50 m", A.rook | True)]:
    nb = nbmap(mask)
    rt = neigh(nb, targets) - flag - controls
    rc = neigh(nb, controls) - flag - targets - controls - L1b
    r = dict(adjacency=adj, treated_layer_pkg=len(L1b), rebuilt=len(rt), common=len(rt & L1b), pkg_only=len(L1b - rt), rebuilt_only=len(rt - L1b),
             control_layer_pkg=len(L1n), c_rebuilt=len(rc), c_common=len(rc & L1n), c_pkg_only=len(L1n - rc), c_rebuilt_only=len(rc - L1n))
    for (w, meth) in [("0903", "A"), ("0903", "B"), ("0908", "B")]:
        g = M[(M.window == w) & (M.method == meth)]
        th = set(g.pro_com.astype(int))
        nth = neigh(nb, th)
        r[f"{w}{meth} treated layer adjacent to THOR-bombed"] = len(L1b & nth)
        r[f"{w}{meth} treated layer bombed itself"] = len(L1b & th)
        r[f"{w}{meth} control layer adjacent to THOR-bombed"] = len(L1n & nth)
        r[f"{w}{meth} control layer bombed itself"] = len(L1n & th)
    rows.append(r)
L = pd.DataFrame(rows)
L.to_csv(O + "v3_layers_summary.csv", index=False)
print(L.T.to_string())
# distance from each layer municipality (polygon) to the nearest mission coordinate after 1943-09-03
ms = pd.read_csv(O + "v3_missions.csv", parse_dates=["date"])
ms = ms[(ms.date > "1943-09-03") & ms.LATITUDE.notna()]
pts = gpd.GeoDataFrame(ms[["WWII_ID"]], geometry=gpd.points_from_xy(ms.LONGITUDE, ms.LATITUDE), crs="EPSG:4326").to_crs("EPSG:32632")
for lab, Sx in [("treated layer", L1b), ("control layer", L1n)]:
    q = gpd.sjoin_nearest(G[G.pro_com.map(XW).isin(Sx)], pts, how="left", distance_col="d")
    dd = q.groupby("pro_com").d.min() / 1000
    print(f"km from municipality polygon to nearest mission coordinate, {lab}: p10 {dd.quantile(.1):.1f} median {dd.median():.1f} p90 {dd.quantile(.9):.1f} | within 5 km: {int((dd<=5).sum())} of {len(dd)}")
