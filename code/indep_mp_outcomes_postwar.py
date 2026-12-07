"""Rounds 4-5 R4-7/R5-1: package produzione_due (wheat + maize, quintals) and trattrici (number) for the 25 pre-declared provinces vs
ISTAT Annuario di statistica agraria, reference years 1955, 1958, 1959, 1960 (public ebiblio scans; URL/date/SHA-256 in
marshall/download_log.csv). Official values: marshall/official_postwar_transcription.csv (visual reading; one row per province x
reference year x variable with edition, table heading, evidence for the reference year, unit, PDF and printed page, heading crop in
marshall/annagr_heading_crops/; regional subtotals checked against printed totals for Piemonte, Liguria, Lombardia, Trentino-A.A.).
Writes:
  marshall/outcomes_postwar_matrix.csv   official reference year x package year (1946-1969): provinces identical
                                         (crops |diff| <= 50 q; tractors exact), median ratio package/official
  marshall/outcomes_postwar_compare.csv  province-level same-year and best-match comparison
Run: python -I indep_mp_outcomes_postwar.py
"""
import sys
import numpy as np, pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
M = "D:/Giorcelli_Audit/27_independent_exposure/marshall/"
K = "D:/Giorcelli_Audit/downloads/pkg_marshall/x/ICPSR_167821-V1.1/"
o = pd.read_csv(M + "official_postwar_transcription.csv")
w = o.pivot_table(index=["province", "reference_year"], columns="variable", values="value").reset_index()
w["wm"] = w.wheat + w.maize
assert len(w) == 100 and w.wm.notna().all() and w.tractors.notna().all()
a = pd.read_stata(K + "data_plots.dta", convert_categoricals=False)
link = pd.read_csv(M + "thor_by_agri_code.csv")[["agri_code", "name_1951"]]
pk = a[a.year >= 1946][["prov_num", "year", "produzione_due", "trattrici"]].merge(link, left_on="prov_num", right_on="agri_code")
pk = pk[pk.name_1951.isin(w.province.unique())]
assert pk.name_1951.nunique() == 25
rows = []
for ry in sorted(w.reference_year.unique()):
    off = w[w.reference_year == ry].set_index("province")
    for py in sorted(pk.year.unique()):
        p = pk[pk.year == py].set_index("name_1951").reindex(off.index)
        for var, pv, ov, tol in [("wheat+maize", "produzione_due", "wm", 50), ("tractors", "trattrici", "tractors", 0)]:
            d = (p[pv] - off[ov]).abs()
            rows.append(dict(official_ref_year=int(ry), package_year=int(py), variable=var,
                             n_pkg_nonmissing=int(p[pv].notna().sum()), n_identical=int((d <= tol).sum()),
                             median_ratio_pkg_over_official=float(np.nanmedian(p[pv] / off[ov]))))
X = pd.DataFrame(rows)
X.to_csv(M + "outcomes_postwar_matrix.csv", index=False)
for var in ["wheat+maize", "tractors"]:
    T = X[X.variable == var].pivot(index="official_ref_year", columns="package_year", values="n_identical")
    print(var, "- provinces identical (of 25), official reference year (rows) x package year (columns):")
    print(T.loc[:, [c for c in T.columns if 1950 <= c <= 1965]].to_string())
C = w.merge(pk, left_on=["province", "reference_year"], right_on=["name_1951", "year"], how="left")
C["ratio_wm_same_year"] = C.produzione_due / C.wm
C["ratio_tractors_same_year"] = C.trattrici / C.tractors
C[["province", "reference_year", "wheat", "maize", "wm", "produzione_due", "ratio_wm_same_year", "tractors", "trattrici", "ratio_tractors_same_year"]].to_csv(M + "outcomes_postwar_compare.csv", index=False)
