"""Round 3 Part B item 7: crosswalk package prov_num (anonymous) -> 1951 ISTAT province, using NON-bombing variables only.
Rule pre-declared in 27_independent_exposure/PLAN.md (Addendum Marshall, deviations 1 and 2). Package variables read here:
prov_num, reg_num, latitudine, longitudine, pop_residente (1951, 1961), superficiekm2 (1951). No bombing column is read.
Official side: ISTAT census 1961 Vol. I Tav. 1A (1951 and 1961 resident population, parsed by indep_mp_census1961_parse.py);
capital coordinates = centroid of the current capital municipality polygon (geometry only, FD map); geometric province area.
Writes marshall/crosswalk_frozen.csv and prints its SHA-256.
Run: python -I indep_mp_crosswalk.py
"""
import sys, os, hashlib
import numpy as np, pandas as pd, geopandas as gpd
from shapely.geometry import Polygon
from shapely.ops import unary_union
sys.stdout.reconfigure(encoding="utf-8")
R = "D:/Giorcelli_Audit/"
B = R + "27_independent_exposure/"
O = B + "marshall/"
PK = R + "downloads/pkg_marshall/x/ICPSR_167821-V1.1/"
# ---- official side
off = pd.read_csv(O + "istat_census_1951_1961_prov.csv").dropna(subset=["code_1951"])
off["code_1951"] = off.code_1951.astype(int)
c = pd.read_csv(B + "istat/comuni.csv", sep=";", encoding="latin-1", dtype=str)
c.columns = range(c.shape[1])
c["pc110"] = c[16].astype(int); c["prov_now"] = c[2].astype(int); c["cap"] = c[13].astype(int); c["reg"] = c[0].astype(int)
c["regname"] = c[10]
cap = c[(c.cap == 1) & (c.prov_now <= 92)][["prov_now", "pc110", 6, "reg", "regname"]].rename(columns={6: "capital"})
# Massa-Carrara: capital Massa; Pesaro e Urbino: Pesaro; Forli-Cesena: Forli (current flags may list two capitals)
cap = cap.drop_duplicates("prov_now", keep="first")
assert len(cap) == 92, len(cap)
cc = pd.read_stata(R + "06_FD/work/data/comunicoord.dta")
m = pd.read_stata(R + "06_FD/work/data/data_maps.dta", convert_categoricals=False)
geoms = {}
for i, g in cc.groupby("_ID", sort=True):
    xy = g[["_X", "_Y"]].to_numpy()
    brk = np.where(np.isnan(xy[:, 0]))[0].tolist() + [len(xy)]
    rings = [xy[a + 1:b] for a, b in zip(brk[:-1], brk[1:]) if b - a > 3]
    geoms[i] = unary_union([Polygon(r).buffer(0) for r in rings])
G = gpd.GeoDataFrame(m[["_ID", "pro_com"]].assign(geometry=m["_ID"].map(geoms)), crs="EPSG:32632")
G = G[~G.geometry.isna() & ~G.geometry.is_empty].copy()
G["pro_com"] = G.pro_com.astype(int)
G["area_km2"] = G.area / 1e6
cen = G.set_index("pro_com").geometry.centroid.to_crs("EPSG:4326")
cap["cap_lat"] = cap.pc110.map(cen.y); cap["cap_lon"] = cap.pc110.map(cen.x)
print("capitals without polygon:", cap[cap.cap_lat.isna()][["prov_now", "capital"]].values.tolist())
# geometric area by 1951 province (same parent mapping as indep_mp_province_tonnage.py, municipal exceptions ignored here)
PARENT = {93: 30, 94: 70, 95: 92, 96: 2, 97: 13, 98: 15, 99: 40, 100: 48, 101: 79, 102: 79, 103: 3,
          104: 90, 105: 91, 106: 92, 107: 92, 108: 15, 109: 44, 110: 72, 111: 92}
G["p51"] = (G.pro_com // 1000).map(lambda p: PARENT.get(p, p))
garea = G.groupby("p51").area_km2.sum()
off = off.merge(cap, left_on="code_1951", right_on="prov_now", how="right")
off["code_1951"] = off.prov_now
off["geo_area"] = off.code_1951.map(garea)
# Trieste kept as a candidate (deviation 2: the package contains it)
# ---- package side (non-bombing only)
y = pd.read_stata(PK + "pre_prov_year.dta", convert_categoricals=False, columns=["prov_num", "year", "pop_residente", "superficiekm2"])
p = pd.read_stata(PK + "pre_prov.dta", convert_categoricals=False, columns=["prov_num", "reg_num"])
ll = pd.read_stata(PK + "data_prov_year.dta", convert_categoricals=False, columns=["prov_num", "latitudine", "longitudine"]).drop_duplicates("prov_num")
pk = p.merge(ll, on="prov_num")
for yr in (1951, 1961):
    pk = pk.merge(y[y.year == yr][["prov_num", "pop_residente"]].rename(columns={"pop_residente": f"pk_pop{yr % 100}"}), on="prov_num", how="left")
pk = pk.merge(y[y.year == 1951][["prov_num", "superficiekm2"]].rename(columns={"superficiekm2": "pk_area51"}), on="prov_num", how="left")
def hav(la1, lo1, la2, lo2):
    la1, lo1, la2, lo2 = map(np.radians, (la1, lo1, la2, lo2))
    a = np.sin((la2 - la1) / 2) ** 2 + np.cos(la1) * np.cos(la2) * np.sin((lo2 - lo1) / 2) ** 2
    return 6371 * 2 * np.arcsin(np.sqrt(a))
trip = set(pd.read_csv(O + "istat_census_1951_1961_prov_all_triples.csv").total.astype(int))
off["name"] = off.name_1951.fillna(off.capital)
# deviation 3: manual reading of the 1951 MF column replaces missing/inconsistent OCR values
man = pd.read_csv(O + "istat_tav1a_1951_manual.csv").set_index("code_1951").mf51
off["pop51_ocr"] = off.pop51
off["pop51"] = off.code_1951.map(man).fillna(off.pop51)
off["pop51_source"] = np.where(off.code_1951.isin(man.index), "manual", "ocr")
# official rows claimed by exact matches from two different package provinces (e.g. a 1951 triple shifted onto the wrong OCR
# row) are excluded from rule (a) and left to rule (b)
claims = {}
for _, r in pk.iterrows():
    js = np.where(off.pop51.values == r.pk_pop51)[0]
    if not len(js):                      # 1961 used only when 1951 gives no exact match, as the rule states
        js = np.where(off.pop61.values == r.pk_pop61)[0]
    for j in js:
        claims.setdefault(int(j), set()).add(int(r.prov_num))
conflict = {j for j, s_ in claims.items() if len(s_) > 1}
print("conflicting official rows:", [off["name"].values[j] for j in conflict])
rows = []
for _, r in pk.iterrows():
    dist = hav(r.latitudine, r.longitudine, off.cap_lat.values, off.cap_lon.values)
    rec = dict(prov_num=int(r.prov_num), pk_reg=int(r.reg_num), pk_lat=r.latitudine, pk_lon=r.longitudine, pk_pop51=r.pk_pop51,
               pk_pop61=r.pk_pop61, pk_area51=r.pk_area51)
    m51 = np.where(off.pop51.values == r.pk_pop51)[0]
    m61 = np.where(off.pop61.values == r.pk_pop61)[0]
    hit = m51 if len(m51) else m61
    near = int(np.argmin(dist))
    if len(hit) == 1 and int(hit[0]) in conflict:
        hit = []
    if len(hit) == 1:
        j = int(hit[0]); rec["status"] = "resolved (population exact, " + ("1951" if len(m51) else "1961") + ")"
    elif dist[near] <= 30 and (int(r.pk_pop51) in trip or int(r.pk_pop61) in trip):
        j = near; rec["status"] = "resolved (coordinates + population in table)"
    elif dist[near] <= 30:
        j = near; rec["status"] = "candidate (coordinates only)"
    else:
        j = None; rec["status"] = "unresolved"
    if j is not None:
        o = off.iloc[j]
        rec.update(code_1951=int(o.code_1951), name_1951=o["name"], capital=o.capital, off_region=o.regname, dist_km=dist[j],
                   nearest_capital=off.capital.values[near], off_pop51=o.pop51, off_pop61=o.pop61,
                   relerr_pop51=r.pk_pop51 / o.pop51 - 1 if pd.notna(o.pop51) else np.nan,
                   relerr_pop61=r.pk_pop61 / o.pop61 - 1 if pd.notna(o.pop61) else np.nan,
                   geo_area=o.geo_area, relerr_area=r.pk_area51 / o.geo_area - 1)
    rows.append(rec)
X = pd.DataFrame(rows)
# (b) may not take a province already taken under (a)
taken = set(X[X.status.str.startswith("resolved (population exact")].code_1951)
bad = X.status.str.startswith("resolved (coord") & X.code_1951.isin(taken)
X.loc[bad, "status"] = "unresolved (coordinate candidate already taken)"
# (c) region singletons
sing = X.groupby("pk_reg").prov_num.transform("size") == 1
offn = off.regname.value_counts()
ex = sing & (X.status == "candidate (coordinates only)") & (X.off_region.map(offn) == 1)
X.loc[ex, "status"] = "resolved (region singleton + coordinates)"
X.loc[X.status == "candidate (coordinates only)", "status"] = "unresolved (coordinates only)"
res = X.status.str.startswith("resolved")
d = X[res].code_1951.duplicated(keep=False)
assert not d.any(), X[res][d]
cons = X[res].groupby("pk_reg").off_region.nunique()
print("package region codes mapping to >1 official region:", cons[cons > 1].to_dict())
X["coord_error_flag"] = res & (X.dist_km > 30)
X = X.sort_values("prov_num")
X.to_csv(O + "crosswalk_frozen.csv", index=False)
print("SHA-256 crosswalk_frozen.csv", hashlib.sha256(open(O + "crosswalk_frozen.csv", "rb").read()).hexdigest())
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 200)
print(X[["prov_num", "pk_reg", "name_1951", "off_region", "dist_km", "nearest_capital", "relerr_pop51", "relerr_pop61", "relerr_area", "status"]].round(4).to_string())
print(X.status.value_counts().to_string())
print("official provinces not matched:", sorted(set(off.name) - set(X[res].name_1951)))
print("coordinate errors >30 km:", X[X.coord_error_flag][["prov_num", "name_1951", "dist_km", "nearest_capital"]].round(1).values.tolist())
