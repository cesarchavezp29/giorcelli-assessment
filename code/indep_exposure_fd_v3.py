"""Independent THOR bombing by municipality, version 3 (PLAN.md addendum 2). Geography = official ISTAT 1991 boundaries.
Nothing from the replication package is read in this script."""
import sys
import unicodedata
import numpy as np
import pandas as pd
import geopandas as gpd

sys.stdout.reconfigure(encoding="utf-8")
O = "D:/Giorcelli_Audit/27_independent_exposure/"


def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper()
    return " ".join("".join(ch if ch.isalpha() else " " for ch in s).split())


G = gpd.read_file(O + "istat_geo/x/Limiti1991/Com1991/Com1991_WGS84.shp")[["PRO_COM", "COD_PROV", "COD_REG", "COMUNE", "POP_1991", "geometry"]]
G = G.rename(columns={"PRO_COM": "pro_com"})
assert G.pro_com.is_unique
G["name"] = G.COMUNE.map(norm)
print("ISTAT 1991 municipalities:", len(G), "| invalid geometries:", int((~G.geometry.is_valid).sum()), "| area km2:", round(G.area.sum() / 1e6))
G["geometry"] = G.geometry.buffer(0)

t = pd.read_csv(O + "thor_raw/THOR_WWII_DATA_CLEAN.csv", low_memory=False, encoding="latin-1")
it = t[t.TGT_COUNTRY == "ITALY"].copy()
print("THOR Italy records:", len(it), "| WWII_ID unique:", it.WWII_ID.is_unique)
it["date"] = pd.to_datetime(it.MSNDATE, format="%m/%d/%Y", errors="coerce")
for v in ["TONS_OF_HE", "TONS_OF_IC", "TONS_OF_FRAG", "TOTAL_TONS", "LATITUDE", "LONGITUDE"]:
    it[v] = pd.to_numeric(it[v], errors="coerce")
it["tons"] = it.TOTAL_TONS.fillna(it[["TONS_OF_HE", "TONS_OF_IC", "TONS_OF_FRAG"]].sum(axis=1, min_count=1))
it["tname"] = it.TGT_LOCATION.map(lambda s: norm(s) if isinstance(s, str) else "")
has = it.LATITUDE.notna() & it.LONGITUDE.notna()
P = gpd.GeoDataFrame(it[has], geometry=gpd.points_from_xy(it.LONGITUDE[has], it.LATITUDE[has]), crs="EPSG:4326").to_crs("EPSG:32632")

# ---- assignment A: coordinates only
JA = gpd.sjoin(P[["geometry"]], G[["pro_com", "geometry"]], how="left", predicate="within")
JA = JA[~JA.index.duplicated()]
it["a_in"] = JA.pro_com.reindex(it.index)
miss = P.loc[it.index[has & it.a_in.isna()], ["geometry"]]
N = gpd.sjoin_nearest(miss, G[["pro_com", "geometry"]], how="left", max_distance=2000, distance_col="d").sort_values(["d", "pro_com"])
N = N[~N.index.duplicated()]
it["a_near"] = N.pro_com.reindex(it.index)
it["pc_A"] = it.a_in.fillna(it.a_near)

# ---- assignment B: name first within 10 km
B = P[["tname", "geometry"]].copy()
B["pt"] = B.geometry
B["geometry"] = B.geometry.buffer(10000)
C = gpd.sjoin(B, G[["pro_com", "name", "geometry"]], how="inner", predicate="intersects")


def mtype(tn, n):
    if not tn or not n:
        return 0
    if tn == n:
        return 3
    tw, nw = tn.split(), n.split()
    if nw[0] == tw[0] and (set(tw) <= set(nw) or set(nw) <= set(tw)):
        return 2
    if tn.replace(" ", "") == n.replace(" ", ""):
        return 1
    return 0


C["mt"] = [mtype(a, b) for a, b in zip(C.tname, C.name)]
C = C[C.mt > 0].copy()
gg = G.set_index("pro_com").geometry
C["dist"] = gpd.GeoSeries(C.pt, crs="EPSG:32632").distance(gpd.GeoSeries(gg.reindex(C.pro_com).values, index=C.index, crs="EPSG:32632"))
C = C.sort_values(["mt", "dist", "pro_com"], ascending=[False, True, True])
C["idx"] = C.index
top = C.groupby("idx").mt.transform("max")
namb = C[C.mt == top].groupby("idx").pro_com.nunique()
best = C.drop_duplicates("idx").set_index("idx")
it["b_name"] = best.pro_com.reindex(it.index)
it["b_type"] = best.mt.reindex(it.index).map({3: "exact", 2: "token", 1: "nospace"})
it["b_ambiguous"] = namb.reindex(it.index).fillna(0) > 1
it["pc_B"] = it.b_name.fillna(it.pc_A)

# ---- missions without coordinates: unique exact national name
cnt = G.name.value_counts()
uniq = G[G.name.map(cnt) == 1].set_index("name").pro_com
it["nameonly"] = np.where(~has, it.tname.map(uniq), np.nan)
it["pc_Bn"] = it.pc_B.fillna(it.nameonly)

it["status"] = np.select(
    [it.b_type.eq("exact"), it.b_type.isin(["token", "nospace"]), it.a_in.notna(), it.a_near.notna(), has, it.nameonly.notna()],
    ["name exact", "name approximate", "coordinates inside polygon", "nearest polygon within 2 km", "coordinates, no municipality within 2 km", "no coordinates, unique name"],
    default="no coordinates, not identified")
cov = it.groupby("status").agg(records=("WWII_ID", "count"), tons=("tons", "sum"), missing_tons=("tons", lambda x: int(x.isna().sum()))).reset_index()
cov.loc[len(cov)] = ["ALL", len(it), it.tons.sum(), int(it.tons.isna().sum())]
cov.to_csv(O + "v3_coverage_ledger.csv", index=False)
print(cov.to_string())
print("ambiguous name matches:", int(it.b_ambiguous.sum()), "| missing date:", int(it.date.isna().sum()))
it[["WWII_ID", "date", "TGT_LOCATION", "TGT_TYPE", "TGT_INDUSTRY", "LATITUDE", "LONGITUDE", "tons", "NAF", "MSN_TYPE", "COUNTRY_FLYING_MISSION",
    "pc_A", "pc_B", "pc_Bn", "b_type", "b_ambiguous", "status"]].to_csv(O + "v3_missions.csv", index=False)

rows = []
for w, d0 in [("0903", "1943-09-03"), ("0908", "1943-09-08")]:
    for meth in ["A", "B", "Bn"]:
        a = it[(it.date > d0) & it["pc_" + meth].notna()]
        s = a.groupby("pc_" + meth).agg(tons=("tons", "sum"), missions=("WWII_ID", "count")).reset_index().rename(columns={"pc_" + meth: "pro_com"})
        s["window"] = w; s["method"] = meth
        rows.append(s)
        print(w, meth, "| municipalities with a mission:", len(s), "| with tons > 0:", int((s.tons > 0).sum()), "| tons:", round(s.tons.sum()))
pd.concat(rows).to_csv(O + "v3_municipal.csv", index=False)
G.drop(columns="geometry").assign(area_km2=G.area / 1e6).to_csv(O + "istat1991_municipalities.csv", index=False)
