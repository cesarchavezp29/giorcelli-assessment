"""Re-estimate Giorcelli and Moser (2020) Table 3 cols 1 and 5 with a treatment rebuilt from legislative sources.

Protocol: 17_opera_reconstruction/PROTOCOL_TREATMENT.md (fixed before any estimate with the rebuilt treatment).
Input coding: 17_opera_reconstruction/treatment_coding.csv with one row per city (Corago spelling in `luogo`, paper name in
`pcity`, state in `state`): first_year and last_year in which an author-right statute was in force by 1 July (blank = never),
plus `coding` (the variant the row belongs to: H = main historical coding, or an alternative label for unresolved items),
source and confidence.
Designs:
  S  state-year, paper's 8 states, treatment = share of the state's paper cities treated (equal weights)
  W  same, weights = Corago 1781-1800 premieres by city (independent of the paper's records)
  C  city-year panel on Corago premieres for all mapped cities (city and year fixed effects), treatment by city
Each is run with the paper's counts (S, W only) and with Corago melodramma counts, beside the paper's own treatment.
Output: 17_opera_reconstruction/treatment_reestimates.csv
"""
import os, sys
import numpy as np, pandas as pd, statsmodels.formula.api as smf
sys.stdout.reconfigure(encoding="utf-8")
R = os.environ.get("AUDIT_ROOT", "D:/Giorcelli_Audit") + "/"
O = R + "17_opera_reconstruction/"
cod = pd.read_csv(O + "treatment_coding.csv")
variants = sorted(cod.coding.unique())

est = pd.read_stata(R + "11_opera_sensitivity/base/Intermediate Data/operas_1781_1820.dta", convert_categoricals=True)
est = est[est.year <= 1820][["state", "year", "operas", "copyright_post1801"]].copy(); est["state"] = est.state.astype(str)
cs = pd.read_csv(O + "stata/sy_a_all_melodramma.csv").rename(columns={"oc": "corago"})
est = est.merge(cs, on=["state", "year"], validate="one_to_one")

# Corago city-year panel (same cleaning as opera_corago_reconstruction.py)
c = pd.read_csv(O + "raw/corago_melodramma_prima_assoluta_1781_1821.csv")
c = c[c.titolo.notna() & (c.titolo != "ERROR")].copy()
c["year"] = pd.to_numeric(c.data_ord.astype(str).str[:4], errors="coerce")
c = c[(c.year >= 1781) & (c.year <= 1820)].drop_duplicates(["titolo", "autore", "data_ord", "luogo"])


def treated(rows, year):
    f, l = rows.first_year, rows.last_year
    return ((f.notna()) & (year >= f) & (l.isna() | (year <= l))).astype(float)


def fit(df, y, d, fe):
    f = f"{y} ~ {d} + " + " + ".join(f"C({x})" for x in fe)
    o = smf.ols(f, df).fit(cov_type="HC1")
    p = smf.poisson(f, df).fit(disp=0, cov_type="HC1")
    return dict(ols_b=o.params[d], ols_se=o.bse[d], pois_b=p.params[d], pois_se=p.bse[d], pois_rel=np.exp(p.params[d]) - 1)


rows = []
for y in ["operas", "corago"]:
    rows.append(dict(design="paper treatment", variant="paper", outcome=y, **fit(est, y, "copyright_post1801", ["state", "year"])))
w0 = c[c.year <= 1800].groupby("luogo").size()
for v in variants:
    k = cod[(cod.coding == v) & cod.pcity.notna()].copy()
    k["w"] = k.luogo.map(w0).fillna(0)
    for lab, wcol in [("S equal-weight share", None), ("W Corago-premiere-weighted share", "w")]:
        sh = []
        for yr in range(1781, 1821):
            k["t"] = treated(k, yr)
            g = k.groupby("state").apply(lambda z: np.average(z.t, weights=None if wcol is None or z[wcol].sum() == 0 else z[wcol]))
            sh.append(g.rename("d").reset_index().assign(year=yr))
        e = est.merge(pd.concat(sh), on=["state", "year"], how="left").fillna({"d": 0})
        for y in ["operas", "corago"]:
            rows.append(dict(design=lab, variant=v, outcome=y, **fit(e, y, "d", ["state", "year"])))
    kc = cod[cod.coding == v]
    cy = c[c.luogo.isin(kc.luogo)].groupby(["luogo", "year"]).size().rename("n")
    grid = pd.MultiIndex.from_product([kc.luogo.unique(), range(1781, 1821)], names=["luogo", "year"])
    cy = cy.reindex(grid, fill_value=0).reset_index().merge(kc[["luogo", "first_year", "last_year"]], on="luogo")
    cy["d"] = treated(cy, cy.year)
    cy = cy[cy.groupby("luogo").n.transform("sum") > 0]
    rows.append(dict(design="C city-year, Corago cities", variant=v, outcome="corago", **fit(cy, "n", "d", ["luogo", "year"])))
out = pd.DataFrame(rows).round(3)
print(out.to_string(index=False))
out.to_csv(O + "treatment_reestimates.csv", index=False)
