"""Round 4 R4-5: alternative coordinates per package province (provincial prov_num and agricultural code).
pkg = package values; G1 = package values with Trento, Brescia, Napoli, Massa-Carrara replaced by the capital's Wikidata coordinates;
G2 = all capitals from Wikidata (P635/P625; missing or duplicated items handled as printed); G2b = centroid of the 1951 province
(union of current municipal polygons by 1951 parent, FD map geometry). Great-circle distance to the Brenner Pass (47.0042 N, 11.5072 E)
for each set. Writes marshall/coords_alt.csv.
Run: python -I indep_mp_coords_build.py
"""
import sys, json
import numpy as np, pandas as pd, geopandas as gpd
from shapely.geometry import Polygon
from shapely.ops import unary_union
sys.stdout.reconfigure(encoding="utf-8")
R = "D:/Giorcelli_Audit/"
B = R + "27_independent_exposure/"
M = B + "marshall/"
K = R + "downloads/pkg_marshall/x/ICPSR_167821-V1.1/"
c = pd.read_csv(B + "istat/comuni.csv", sep=";", encoding="latin-1", dtype=str)
c.columns = range(c.shape[1])
cap = c[(c[13].astype(int) == 1) & (c[2].astype(int) <= 92)].drop_duplicates(2)[[2, 4, 6]]
cap.columns = ["code_1951", "istat", "capital"]; cap["code_1951"] = cap.code_1951.astype(int)
wd = json.load(open(M + "downloads/wikidata/capitals.json", encoding="utf-8"))["results"]["bindings"]
w = pd.DataFrame([dict(istat=x["code"]["value"], item=x["item"]["value"], wkt=x["coord"]["value"]) for x in wd])
w["lon"] = w.wkt.str.extract(r"Point\(([-\d\.]+) ")[0].astype(float)
w["lat"] = w.wkt.str.extract(r" ([-\d\.]+)\)")[0].astype(float)
dup = w[w.istat.duplicated(keep=False)]
print("Wikidata duplicates:\n", dup.to_string())
w = w.groupby("istat", as_index=False).agg(lat=("lat", "mean"), lon=("lon", "mean"), n_items=("item", "nunique"))
cap = cap.merge(w, on="istat", how="left")
print("capitals missing in Wikidata:", cap[cap.lat.isna()][["code_1951", "capital", "istat"]].values.tolist())
# G2b: 1951 province centroid from municipal polygons
cc = pd.read_stata(R + "06_FD/work/data/comunicoord.dta")
mm = pd.read_stata(R + "06_FD/work/data/data_maps.dta", convert_categoricals=False)
geoms = {}
for i, g in cc.groupby("_ID", sort=True):
    xy = g[["_X", "_Y"]].to_numpy()
    brk = np.where(np.isnan(xy[:, 0]))[0].tolist() + [len(xy)]
    rings = [xy[a + 1:b] for a, b in zip(brk[:-1], brk[1:]) if b - a > 3]
    geoms[i] = unary_union([Polygon(r).buffer(0) for r in rings])
G = gpd.GeoDataFrame(mm[["_ID", "pro_com"]].assign(geometry=mm["_ID"].map(geoms)), crs="EPSG:32632")
G = G[~G.geometry.isna() & ~G.geometry.is_empty].copy()
PARENT = {93: 30, 94: 70, 95: 92, 96: 2, 97: 13, 98: 15, 99: 40, 100: 48, 101: 79, 102: 79, 103: 3,
          104: 90, 105: 91, 106: 92, 107: 92, 108: 15, 109: 44, 110: 72, 111: 92}
G["p51"] = (G.pro_com.astype(int) // 1000).map(lambda p: PARENT.get(p, p))
P51 = G.dissolve("p51")
cen = P51.geometry.centroid.to_crs("EPSG:4326")
cap["lat_g2b"] = cap.code_1951.map(cen.y); cap["lon_g2b"] = cap.code_1951.map(cen.x)
cap = cap.rename(columns={"lat": "lat_g2", "lon": "lon_g2"})
# fallback if a capital is missing in Wikidata: polygon centroid of the capital municipality, flagged
miss = cap.lat_g2.isna()
if miss.any():
    mc = G.set_index(G.pro_com.astype(int)).geometry.centroid.to_crs("EPSG:4326")
    pc = cap.loc[miss, "istat"].astype(int)
    cap.loc[miss, "lat_g2"] = pc.map(mc.y).values; cap.loc[miss, "lon_g2"] = pc.map(mc.x).values
cap["g2_source"] = np.where(miss, "capital polygon centroid (not in Wikidata)", "Wikidata")
link = pd.read_csv(M + "thor_by_agri_code.csv")[["agri_code", "prov_num", "code_1951", "name_1951"]]
pk = pd.read_stata(K + "data_plots.dta", convert_categoricals=False).drop_duplicates("prov_num")[["prov_num", "latitudine", "longitudine"]].rename(columns={"prov_num": "agri_code", "latitudine": "lat_pkg", "longitudine": "lon_pkg"})
D = link.merge(pk, on="agri_code", how="left").merge(cap, on="code_1951", how="left")
D["lat_g1"], D["lon_g1"] = D.lat_pkg, D.lon_pkg
fix = D.name_1951.isin(["Trento", "Brescia", "Napoli", "Massa-Carrara"])
D.loc[fix, "lat_g1"] = D.loc[fix, "lat_g2"]; D.loc[fix, "lon_g1"] = D.loc[fix, "lon_g2"]
def hav(la1, lo1, la2, lo2):
    la1, lo1, la2, lo2 = map(np.radians, (la1, lo1, la2, lo2))
    a = np.sin((la2 - la1) / 2) ** 2 + np.cos(la1) * np.cos(la2) * np.sin((lo2 - lo1) / 2) ** 2
    return 6371 * 2 * np.arcsin(np.sqrt(a))
for s in ["pkg", "g1", "g2", "g2b"]:
    D[f"brenner_gc_{s}"] = hav(D[f"lat_{s}"], D[f"lon_{s}"], 47.0042, 11.5072)
D["pkg_vs_g2_km"] = hav(D.lat_pkg, D.lon_pkg, D.lat_g2, D.lon_g2)
D.to_csv(M + "coords_alt.csv", index=False)
pd.set_option("display.width", 250)
print(D.sort_values("pkg_vs_g2_km", ascending=False)[["agri_code", "prov_num", "name_1951", "lat_pkg", "lon_pkg", "lat_g2", "lon_g2", "pkg_vs_g2_km"]].head(10).round(3).to_string())
print("median pkg-vs-capital distance km:", D.pkg_vs_g2_km.median().round(2), " pkg vs G2b centroid median km:", hav(D.lat_pkg, D.lon_pkg, D.lat_g2b, D.lon_g2b).median().round(1))
