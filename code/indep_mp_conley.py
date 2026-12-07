"""Round 4 R4-5 G5: spatial HAC (Conley) SEs as in package Table A15 (reg2hdfespatial: panelvar prov_num and timevar reg_year
partialled out, Bartlett spatial kernel with 5,000 km cutoff within each timevar value, Bartlett serial kernel with 20-lag cutoff
within each panel unit), implemented here because reg2hdfespatial is not installed. Distance as in Hsiang's ols_spatial_HAC:
sqrt((111*dlat)^2 + (111*cos(lat_i)*dlon)^2). Validated against the published log, then rerun with alternative coordinates
(marshall/coords_alt.csv: pkg, g1, g2, g2b). Writes marshall/conley_a15.csv.
Run: python -I indep_mp_conley.py
"""
import sys
import numpy as np, pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
K = "D:/Giorcelli_Audit/downloads/pkg_marshall/x/ICPSR_167821-V1.1/"
M = "D:/Giorcelli_Audit/27_independent_exposure/marshall/"
TR = ["densitaabPerkm2", "employment_rate", "potenza_cv", "share_industria", "share_agricoltura", "tot_mf_dead_cap"]
C = pd.read_csv(M + "coords_alt.csv")

def demean(A, g1, g2, tol=1e-12, it=10000):
    A = A.copy()
    for _ in range(it):
        old = A.copy()
        for g in (g1, g2):
            A -= pd.DataFrame(A).groupby(g).transform("mean").values
        if np.max(np.abs(A - old)) < tol * (1 + np.max(np.abs(A))):
            break
    return A

def conley(d, y, xs, lat, lon, cut=5000.0, lag=20):
    d = d.dropna(subset=[y] + xs + [lat, lon]).reset_index(drop=True)
    A = demean(d[[y] + xs].to_numpy(float), d.prov_num.values, d.reg_year.values)
    Y, X = A[:, 0], A[:, 1:]
    keep = np.abs(X).max(axis=0) > 1e-9          # drop regressors absorbed by the FE
    X = X[:, keep]
    XX = X.T @ X
    b = np.linalg.solve(XX, X.T @ Y)
    e = Y - X @ b
    Xe = X * e[:, None]
    meat = np.zeros((X.shape[1], X.shape[1]))
    la, lo = d[lat].to_numpy(float), d[lon].to_numpy(float)
    for t, idx in d.groupby("reg_year").indices.items():
        dla = 111 * (la[idx][:, None] - la[idx][None, :])
        dlo = 111 * np.cos(np.radians(la[idx]))[:, None] * (lo[idx][:, None] - lo[idx][None, :])
        D = np.sqrt(dla ** 2 + dlo ** 2)
        W = np.where(D <= cut, 1 - D / cut, 0.0)
        meat += Xe[idx].T @ W @ Xe[idx]
    tv = d.reg_year.to_numpy(float)
    for p, idx in d.groupby("prov_num").indices.items():
        dt = np.abs(tv[idx][:, None] - tv[idx][None, :])
        W = np.where((dt <= lag) & (dt > 0), 1 - dt / (lag + 1), 0.0)
        meat += Xe[idx].T @ W @ Xe[idx]
    inv = np.linalg.inv(XX)
    V = inv @ meat @ inv
    return b[0], np.sqrt(V[0, 0]), len(d)

rows = []
ind = pd.read_stata(K + "data_ind_year.dta", convert_categoricals=False)
ind = ind[(ind.keep_industry_3 == 1) & (ind.keep_regione_2 == 1)].copy()
for k in ind.ind_num.dropna().unique():
    ind[f"ind_{int(k)}"] = (ind.ind_num == k).astype(float)
indd = [c for c in ind.columns if c.startswith("ind_") and c != "ind_num"]
agr = pd.read_stata(K + "data_plots.dta", convert_categoricals=False)
agr = agr[(agr.keep_regione_2 == 1) & (agr.year >= 1937) & (agr.year < 1970)].copy()
trends = [f"{v}_trend{s}" for v in TR for s in ("", "_2", "_3")]
for s in ["pkg", "g1", "g2", "g2b"]:
    ci = C.dropna(subset=["prov_num"])[["prov_num", f"lat_{s}", f"lon_{s}"]]
    di = ind.merge(ci, on="prov_num", how="left")
    ca = C[["agri_code", f"lat_{s}", f"lon_{s}"]].rename(columns={"agri_code": "prov_num"})
    da = agr.merge(ca, on="prov_num", how="left")
    for y, d, xs in [("tot_es", di, ["tonnage_prov_best_post"] + trends + indd), ("tot_ad", di, ["tonnage_prov_best_post"] + trends + indd),
                     ("produzione_due", da, ["tonnage_prov_best_post"] + trends)]:
        b, se, n = conley(d, y, xs, f"lat_{s}", f"lon_{s}")
        rows.append(dict(coords=s, outcome=y, b=b, se=se, t=b / se, N=n))
        print(s, y, round(b, 7), round(se, 7), n, flush=True)
R = pd.DataFrame(rows)
R["published_b"] = R.outcome.map({"tot_es": 0.0535841, "tot_ad": 0.6403242, "produzione_due": 71.2198})
R["published_se"] = R.outcome.map({"tot_es": 0.024922, "tot_ad": 0.1969454, "produzione_due": 16.95058})
R.to_csv(M + "conley_a15.csv", index=False)
print(R.to_string())
