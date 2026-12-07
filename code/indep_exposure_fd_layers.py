"""FD exposure, plan step F3: rebuild 'target adjacent' and 'target distant' municipalities from geometry and from the THOR-based
assignment (v2), then compare with the package's layer1 variables."""
import sys
import numpy as np
import pandas as pd
import geopandas as gpd
from shapely.geometry import Polygon
from shapely.ops import unary_union

sys.stdout.reconfigure(encoding="utf-8")
R = "D:/Giorcelli_Audit/"
O = R + "27_independent_exposure/"
c = pd.read_stata(R + "06_FD/work/data/comunicoord.dta")
m = pd.read_stata(R + "06_FD/work/data/data_maps.dta", convert_categoricals=False)
geoms = {}
for i, g in c.groupby("_ID", sort=True):
    xy = g[["_X", "_Y"]].to_numpy()
    brk = np.where(np.isnan(xy[:, 0]))[0].tolist() + [len(xy)]
    geoms[i] = unary_union([Polygon(xy[a + 1:b]).buffer(0) for a, b in zip(brk[:-1], brk[1:]) if b - a > 3])
G = gpd.GeoDataFrame(m[["pro_com"]].assign(geometry=m["_ID"].map(geoms)), crs="EPSG:32632")
# adjacency: polygons within 50 m of each other (tolerance for digitising gaps)
B = G.copy(); B["geometry"] = B.geometry.buffer(50)
A = gpd.sjoin(B, G, how="inner", predicate="intersects")
A = A[A.pro_com_left != A.pro_com_right][["pro_com_left", "pro_com_right"]].drop_duplicates()
nb = A.groupby("pro_com_left").pro_com_right.apply(set).to_dict()
print("adjacency pairs:", len(A), "| mean neighbours:", round(len(A) / len(G), 2))
pd.DataFrame(A).to_csv(O + "municipal_adjacency.csv", index=False)

cen = pd.read_stata(R + "06_FD/work/data/census_8mila.dta", convert_categoricals=False)
cen = cen[cen.year == 1991][["pro_com", "bombed_after_arm", "matched_bomb", "matched_nobomb", "layer1_matched_bomb", "layer1_matched_nobomb",
                             "layer1_matched_layer1", "pro_com_bombed_layer", "tonnage_bombs_after_arm", "capoluogo"]]
T = pd.read_csv(O + "thor_municipal_tonnage_v2.csv")
thor = set(T.pro_com.astype(int))
pkg_bombed = set(cen[cen.bombed_after_arm == 1].pro_com.astype(int))
targets = set(cen[cen.matched_bomb == 1].pro_com.astype(int))
controls = set(cen[cen.matched_nobomb == 1].pro_com.astype(int))
L1b = set(cen[cen.layer1_matched_bomb == 1].pro_com.astype(int))
L1n = set(cen[cen.layer1_matched_nobomb == 1].pro_com.astype(int))


def neigh(S):
    out = set()
    for s in S:
        out |= nb.get(s, set())
    return out


res = {}
res["pkg_bombed_flag"] = len(pkg_bombed); res["thor_bombed_v2"] = len(thor); res["pkg_bombed_and_thor"] = len(pkg_bombed & thor)
res["targets"] = len(targets); res["controls"] = len(controls); res["layer1_bomb"] = len(L1b); res["layer1_nobomb"] = len(L1n); res["layer_overlap"] = len(L1b & L1n)
# A. geometry: are package layers the neighbours of package targets / controls?
nt, nc = neigh(targets), neigh(controls)
for lab, rule in [("all neighbours", nt), ("neighbours not targets", nt - targets), ("neighbours not package-bombed", nt - pkg_bombed),
                  ("neighbours not package-bombed, not controls", nt - pkg_bombed - controls)]:
    res[f"A bomb layer vs {lab}: rebuilt/common/pkg-only/rebuilt-only"] = f"{len(rule)}/{len(rule & L1b)}/{len(L1b - rule)}/{len(rule - L1b)}"
for lab, rule in [("all neighbours", nc), ("neighbours not package-bombed", nc - pkg_bombed), ("neighbours not package-bombed, not targets, not controls", nc - pkg_bombed - targets - controls),
                  ("... and not in bomb layer", nc - pkg_bombed - targets - controls - L1b)]:
    res[f"A nobomb layer vs {lab}: rebuilt/common/pkg-only/rebuilt-only"] = f"{len(rule)}/{len(rule & L1n)}/{len(L1n - rule)}/{len(rule - L1n)}"
# B. THOR-based checks of what the design needs
nth = neigh(thor)
res["B treated-adjacent municipalities adjacent to a THOR-bombed municipality"] = f"{len(L1b & nth)} of {len(L1b)}"
res["B treated-adjacent municipalities themselves bombed in THOR"] = f"{len(L1b & thor)} of {len(L1b)}"
res["B target-distant municipalities adjacent to a THOR-bombed municipality"] = f"{len(L1n & nth)} of {len(L1n)}"
res["B target-distant municipalities themselves bombed in THOR"] = f"{len(L1n & thor)} of {len(L1n)}"
res["B targets bombed in THOR"] = f"{len(targets & thor)} of {len(targets)}"
res["B controls bombed in THOR"] = f"{len(controls & thor)} of {len(controls)}"
res["B controls adjacent to a THOR-bombed municipality"] = f"{len(controls & nth)} of {len(controls)}"
# distance from each layer municipality to the nearest THOR-bombed municipality (centroids, km)
cent = G.set_index("pro_com").geometry.centroid
tc = np.array([[cent[p].x, cent[p].y] for p in thor if p in cent.index])
def dist(S):
    pts = np.array([[cent[p].x, cent[p].y] for p in S if p in cent.index])
    return np.sqrt(((pts[:, None, :] - tc[None, :, :]) ** 2).sum(-1)).min(1) / 1000
for lab, S in [("treated-adjacent", L1b), ("target-distant", L1n)]:
    dd = dist(S)
    res[f"B km to nearest THOR-bombed municipality, {lab}: p10/median/p90"] = f"{np.percentile(dd,10):.1f}/{np.median(dd):.1f}/{np.percentile(dd,90):.1f}"
for k, v in res.items():
    print(f"{k}: {v}")
pd.Series(res).to_csv(O + "fd_layers_summary.csv")
cen.assign(thor_bombed=cen.pro_com.isin(thor).astype(int), adj_thor=cen.pro_com.isin(nth).astype(int)).to_csv(O + "fd_layers_municipal.csv", index=False)
