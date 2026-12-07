"""Independent THOR assignment, version 2 (addendum to 27_independent_exposure/PLAN.md, written after the name check showed that
THOR coordinates are rounded and the target name identifies the municipality). Rule, fixed before rerunning the comparison:
a mission goes to the municipality within 10 km of its coordinates whose ISTAT name matches the THOR target name; if none matches,
to the municipality containing the point (or the nearest within 2 km). The package's bombing columns are not used here."""
import sys
import unicodedata
import numpy as np
import pandas as pd
import geopandas as gpd
from shapely.geometry import Polygon
from shapely.ops import unary_union

sys.stdout.reconfigure(encoding="utf-8")
R = "D:/Giorcelli_Audit/"
O = R + "27_independent_exposure/"


def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper()
    return " ".join("".join(ch if ch.isalpha() else " " for ch in s).split())


c = pd.read_stata(R + "06_FD/work/data/comunicoord.dta")
m = pd.read_stata(R + "06_FD/work/data/data_maps.dta", convert_categoricals=False)
geoms = {}
for i, g in c.groupby("_ID", sort=True):
    xy = g[["_X", "_Y"]].to_numpy()
    brk = np.where(np.isnan(xy[:, 0]))[0].tolist() + [len(xy)]
    geoms[i] = unary_union([Polygon(xy[a + 1:b]).buffer(0) for a, b in zip(brk[:-1], brk[1:]) if b - a > 3])
G = gpd.GeoDataFrame(m[["_ID", "pro_com"]].assign(geometry=m["_ID"].map(geoms)), crs="EPSG:32632")
I = pd.read_csv(O + "istat/comuni.csv", sep=";", encoding="latin-1", dtype=str)
codecol = [x for x in I.columns if x.startswith("Codice Comune formato numerico")][0]
G["name"] = G.pro_com.map(dict(zip(I[codecol].astype(float).astype(int), I["Denominazione in italiano"]))).map(lambda s: norm(s) if isinstance(s, str) else "")
print("municipalities with an ISTAT name:", int((G.name != "").sum()), "of", len(G))

J = pd.read_csv(O + "thor_italy_missions_assigned.csv", parse_dates=["date"])
J = J[J.LATITUDE.notna()].rename(columns={"pro_com": "pro_com_coord"})
P = gpd.GeoDataFrame(J, geometry=gpd.points_from_xy(J.LONGITUDE, J.LATITUDE), crs="EPSG:4326").to_crs("EPSG:32632")
P["tname"] = P.TGT_LOCATION.map(norm)
B = P[["tname", "geometry"]].copy()
B["geometry"] = B.geometry.buffer(10000)
C = gpd.sjoin(B, G[["pro_com", "name", "geometry"]], how="left", predicate="intersects")
C = C[C.name.notna() & (C.name != "")]


def match(t, n):
    if not t or not n:
        return 0
    if t == n:
        return 3
    tw, nw = t.split(), n.split()
    if nw[0] == tw[0] and (set(tw) <= set(nw) or set(nw) <= set(tw)):
        return 2
    if t.replace(" ", "") == n.replace(" ", ""):
        return 2
    return 0


C["score"] = [match(t, n) for t, n in zip(C.tname, C.name)]
best = C[C.score > 0].sort_values("score", ascending=False)
best = best[~best.index.duplicated()]
P["pro_com_name"] = best.pro_com.reindex(P.index)
P["pro_com_v2"] = P.pro_com_name.fillna(P.pro_com_coord)
print("missions:", len(P), "| assigned by name:", int(P.pro_com_name.notna().sum()), "| by coordinates:", int((P.pro_com_name.isna() & P.pro_com_coord.notna()).sum()),
      "| unassigned:", int(P.pro_com_v2.isna().sum()))
P.drop(columns="geometry")[["WWII_ID", "date", "TGT_LOCATION", "TGT_TYPE", "LATITUDE", "LONGITUDE", "tons", "pro_com_coord", "pro_com_name", "pro_com_v2", "NAF", "MSN_TYPE"]].to_csv(
    O + "thor_italy_missions_assigned_v2.csv", index=False)
a = P[(P.date > "1943-09-03") & P.pro_com_v2.notna()]
s = a.groupby("pro_com_v2").agg(thor_tons=("tons", "sum"), thor_missions=("WWII_ID", "count")).reset_index().rename(columns={"pro_com_v2": "pro_com"})
s.to_csv(O + "thor_municipal_tonnage_v2.csv", index=False)
print("after 1943-09-03: municipalities hit", len(s), "| tons", round(s.thor_tons.sum()))

# ---- comparison with the package (package bombing columns read only from here on)
from scipy import stats
d = m[["pro_com", "tonnage_bombs_after_arm", "bombed_after_arm", "pro_com_bombed", "circle", "capoluogo"]].merge(s, on="pro_com", how="left").fillna({"thor_tons": 0, "thor_missions": 0})
pk, th = d.tonnage_bombs_after_arm > 0, d.thor_missions > 0
both = pk & (d.thor_tons > 0)
res = dict(pkg_bombed=int(pk.sum()), thor_hit=int(th.sum()), both=int((pk & th).sum()), pkg_only=int((pk & ~th).sum()), thor_only=int((~pk & th).sum()),
           flag_agreement=float((pk == th).mean()), share_pkg_bombed_found=float((pk & th).sum() / pk.sum()),
           pkg_tons=float(d.tonnage_bombs_after_arm.sum()), thor_tons=float(d.thor_tons.sum()),
           pearson=float(np.corrcoef(d.tonnage_bombs_after_arm[both], d.thor_tons[both])[0, 1]),
           spearman=float(stats.spearmanr(d.tonnage_bombs_after_arm[both], d.thor_tons[both])[0]),
           exact_equal=int(np.isclose(d.tonnage_bombs_after_arm[both], d.thor_tons[both], atol=0.011).sum()),
           pkg_only_tons=float(d.tonnage_bombs_after_arm[pk & ~th].sum()), thor_only_tons=float(d.thor_tons[~pk & th].sum()),
           target_cities=int((d.bombed_after_arm == 1).sum()), target_cities_hit=int(((d.bombed_after_arm == 1) & th).sum()),
           control_cities=int((d.bombed_after_arm == 0).sum()), control_cities_hit=int(((d.bombed_after_arm == 0) & th).sum()))
for k, v in res.items():
    print(f"  {k}: {v:.4f}" if isinstance(v, float) else f"  {k}: {v}")
pd.Series(res).to_csv(O + "fd_compare_summary_v2.csv")
d.to_csv(O + "fd_compare_municipal_v2.csv", index=False)
x = d[(d.bombed_after_arm == 1) & ~th].sort_values("tonnage_bombs_after_arm", ascending=False)
print("target cities not hit in THOR v2:", len(x), "| of which package tonnage 0:", int((x.tonnage_bombs_after_arm == 0).sum()))
print(x.head(12)[["pro_com", "tonnage_bombs_after_arm"]].assign(name=x.pro_com.map(dict(zip(G.pro_com, G.name)))).to_string())
