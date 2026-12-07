"""Corago reconstruction variants to match the paper's population (OP-02).
The raw file has no birthplace, so the paper's composer universe is proxied by the surnames in operas_raw_data.composer_name.
Variants: (a) all melodramma, eight states [baseline]; (b) paper's 24 cities only; (c) composers whose surname is in the paper's
list; (d) both (b) and (c). Each re-estimates Table 3 col 1 (OLS two-way FE, constant, HC1) and col 5 (Poisson, HC0).
Output: 17_opera_reconstruction/reestimates_variants.csv"""
import sys, re, unicodedata
import numpy as np, pandas as pd, statsmodels.formula.api as smf
sys.stdout.reconfigure(encoding="utf-8")
R = "D:/Giorcelli_Audit/"
sys.argv = [sys.argv[0], R + "17_opera_reconstruction/raw/corago_melodramma_prima_assoluta_1781_1821.csv"]
exec(open(R + "code/opera_corago_reconstruction.py", encoding="utf-8").read().split("# paper raw records")[0])  # builds c, inn
def sk(x):
    x = unicodedata.normalize("NFKD", str(x)).encode("ascii", "ignore").decode().lower().strip()
    return re.split(r"\s+", x)[0] if x else ""
r = pd.read_stata(R + "downloads/pkg_opera/x/Raw Data/operas_raw_data.dta", convert_categoricals=True)
paper_sur = {sk(x) for x in r.composer_name.dropna()}
inn = inn.copy()
inn["sur"] = inn.autore.map(sk)
inn["in_paper"] = inn.sur.isin(paper_sur)
print("Corago records in eight states:", len(inn), "| by a composer surname in the paper's list:", int(inn.in_paper.sum()))
e0 = pd.read_stata(R + "11_opera_sensitivity/base/Intermediate Data/operas_1781_1820.dta", convert_categoricals=True)
e0 = e0[e0.year <= 1820][["state", "year", "operas", "copyright_post1801"]].copy(); e0["state"] = e0.state.astype(str)
def est(df, y):
    o = smf.ols(f"{y} ~ copyright_post1801 + C(state) + C(year)", df).fit(cov_type="HC1")
    p = smf.poisson(f"{y} ~ copyright_post1801 + C(state) + C(year)", df).fit(cov_type="HC0", disp=0, maxiter=300)
    pre = df[(df.year < 1801) & df.state.isin(["lombardy", "venetia"])][y].mean()
    b = o.params["copyright_post1801"]
    return dict(total=int(df[y].sum()), treated_pre_mean=round(pre, 3), ols_b=round(b, 3), ols_se=round(o.bse["copyright_post1801"], 3),
                ols_rel=round(b / pre, 3), pois_b=round(p.params["copyright_post1801"], 3), pois_se=round(p.bse["copyright_post1801"], 3),
                pois_rel=round(np.exp(p.params["copyright_post1801"]) - 1, 3))
rows = [dict(variant="paper", **est(e0, "operas"))]
V = {"a_all_melodramma": inn, "b_24_cities": inn[inn.pcity.notna()], "c_paper_composers": inn[inn.in_paper],
     "d_24_cities_paper_composers": inn[inn.pcity.notna() & inn.in_paper]}
for k, d in V.items():
    sy = d.groupby(["state", "year"]).size().rename("oc").reset_index()
    e = e0.merge(sy, on=["state", "year"], how="left", validate="one_to_one").fillna({"oc": 0})
    e[["state", "year", "oc"]].to_csv(R + f"17_opera_reconstruction/stata/sy_{k}.csv", index=False)
    rows.append(dict(variant=k, **est(e, "oc")))
    if k == "d_24_cities_paper_composers":
        print("\nvariant d by state:", d.groupby("state").size().to_dict())
out = pd.DataFrame(rows); print(out.to_string(index=False))
out.to_csv(R + "17_opera_reconstruction/reestimates_variants.csv", index=False)
