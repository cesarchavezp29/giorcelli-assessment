"""Independent bombing exposure from THOR, FD (EJ 2023). Plan: 27_independent_exposure/PLAN.md (steps F1-F2).
Only municipal geometry and codes are taken from the package map; bombing comes from THOR alone. The package's bombing columns
are read only in the comparison block at the end."""
import sys
import numpy as np
import pandas as pd
import geopandas as gpd
from shapely.geometry import Polygon
from shapely.ops import unary_union

sys.stdout.reconfigure(encoding="utf-8")
R = "D:/Giorcelli_Audit/"
O = R + "27_independent_exposure/"

# ---- municipal polygons (Stata shp2dta layout: rings separated by missing rows), UTM 32N
c = pd.read_stata(R + "06_FD/work/data/comunicoord.dta")
m = pd.read_stata(R + "06_FD/work/data/data_maps.dta", convert_categoricals=False)
geoms = {}
for i, g in c.groupby("_ID", sort=True):
    xy = g[["_X", "_Y"]].to_numpy()
    brk = np.where(np.isnan(xy[:, 0]))[0].tolist() + [len(xy)]
    rings = [xy[a + 1:b] for a, b in zip(brk[:-1], brk[1:]) if b - a > 3]
    polys = [Polygon(r).buffer(0) for r in rings]
    geoms[i] = unary_union(polys)
G = gpd.GeoDataFrame(m[["_ID", "pro_com"]].assign(geometry=m["_ID"].map(geoms)), crs="EPSG:32632")
G = G[~G.geometry.isna() & ~G.geometry.is_empty]
print("municipal polygons:", len(G), "area check (km2):", round(G.area.sum() / 1e6))

# ---- THOR, Italy
t = pd.read_csv(O + "thor_raw/THOR_WWII_DATA_CLEAN.csv", low_memory=False, encoding="latin-1")
it = t[t.TGT_COUNTRY == "ITALY"].copy()
it["date"] = pd.to_datetime(it.MSNDATE, format="%m/%d/%Y", errors="coerce")
for v in ["TONS_OF_HE", "TONS_OF_IC", "TONS_OF_FRAG", "TOTAL_TONS"]:
    it[v] = pd.to_numeric(it[v], errors="coerce")
it["tons_sum"] = it[["TONS_OF_HE", "TONS_OF_IC", "TONS_OF_FRAG"]].sum(axis=1, min_count=1)
it["tons"] = it.TOTAL_TONS.fillna(it.tons_sum)
print("THOR Italy missions:", len(it), "| with date:", it.date.notna().sum(), "| with coordinates:", it.LATITUDE.notna().sum(),
      "| with tons:", it.tons.notna().sum(), "| total tons:", round(it.tons.sum()))
P = gpd.GeoDataFrame(it, geometry=gpd.points_from_xy(pd.to_numeric(it.LONGITUDE, errors="coerce"), pd.to_numeric(it.LATITUDE, errors="coerce")),
                     crs="EPSG:4326").to_crs("EPSG:32632")
P = P[~P.geometry.is_empty & P.LATITUDE.notna()]
J = gpd.sjoin(P, G[["pro_com", "geometry"]], how="left", predicate="within")
print("missions with coordinates falling inside a municipality polygon:", J.pro_com.notna().sum(), "of", len(J))
# nearest municipality for points just offshore or on borders (ports), within 2 km
miss = J[J.pro_com.isna()].drop(columns=["index_right", "pro_com"])
if len(miss):
    N = gpd.sjoin_nearest(miss, G[["pro_com", "geometry"]], how="left", max_distance=2000, distance_col="dist")
    N = N[~N.index.duplicated()]
    J.loc[N.index, "pro_com"] = N.pro_com
    print("assigned to nearest municipality within 2 km:", N.pro_com.notna().sum(), "| still unassigned:", J.pro_com.isna().sum())
J = J[~J.index.duplicated()]
J[["WWII_ID", "date", "TGT_LOCATION", "TGT_TYPE", "TGT_INDUSTRY", "LATITUDE", "LONGITUDE", "tons", "pro_com", "MSN_TYPE", "NAF", "COUNTRY_FLYING_MISSION"]].to_csv(
    O + "thor_italy_missions_assigned.csv", index=False)

rows = []
for lab, d0 in [("after 1943-09-03 (Cassibile signed)", "1943-09-03"), ("after 1943-09-08 (armistice announced)", "1943-09-08")]:
    a = J[(J.date > d0) & J.pro_com.notna()]
    s = a.groupby("pro_com").agg(thor_tons=("tons", "sum"), thor_missions=("WWII_ID", "count")).reset_index()
    s["window"] = lab
    rows.append(s)
    print(lab, "| municipalities hit:", len(s), "| tons:", round(s.thor_tons.sum()), "| missions:", int(s.thor_missions.sum()))
allp = J[J.pro_com.notna()].groupby("pro_com").agg(thor_tons=("tons", "sum"), thor_missions=("WWII_ID", "count")).reset_index().assign(window="whole war")
pd.concat(rows + [allp]).to_csv(O + "thor_municipal_tonnage.csv", index=False)
G[["pro_com"]].assign(area_km2=G.area / 1e6).to_csv(O + "municipal_area.csv", index=False)
print("written")
