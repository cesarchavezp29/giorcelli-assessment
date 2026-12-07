"""Re-estimate Table 3 col 1 (OLS, state and year FE, HC1) and col 5 (Poisson, robust) with Corago counts.
Python mirror of the do-file lines 174 and 198 (reg operas copyright_post1801 i.state1 i.year if year<=1820, robust).
Arg 1: Corago state-year file (default melodramma). Output appended to 17_opera_reconstruction/reestimates.csv."""
import sys
import pandas as pd, statsmodels.formula.api as smf
sys.stdout.reconfigure(encoding="utf-8")
R = "D:/Giorcelli_Audit/"
lab = sys.argv[1] if len(sys.argv) > 1 else "corago_melodramma"
e = pd.read_stata(R + "downloads/pkg_opera/x/Intermediate Data/operas_1781_1820.dta", convert_categoricals=True)
e = e[e.year <= 1820][["state", "year", "operas", "copyright_post1801"]].copy()
e["state"] = e.state.astype(str)
c = pd.read_csv(R + "17_opera_reconstruction/corago_state_year.csv")
e = e.merge(c, on=["state", "year"], how="left").fillna({"operas_corago": 0})
rows = []
for y in ["operas", "operas_corago"]:
    o = smf.ols(f"{y} ~ copyright_post1801 + C(state) + C(year)", e).fit(cov_type="HC1")
    p = smf.poisson(f"{y} ~ copyright_post1801 + C(state) + C(year)", e).fit(cov_type="HC0", disp=0, maxiter=200)
    pre = e[(e.year < 1801) & (e.copyright_post1801 == 0) & e.state.isin(["lombardy", "venetia"])][y].mean()
    rows.append(dict(source=("paper" if y == "operas" else lab), N=len(e), total=e[y].sum(), treated_pre_mean=round(pre, 3),
                     ols_b=o.params["copyright_post1801"], ols_se=o.bse["copyright_post1801"],
                     pois_b=p.params["copyright_post1801"], pois_se=p.bse["copyright_post1801"]))
out = pd.DataFrame(rows).round(3)
print(out.to_string(index=False))
out.to_csv(R + f"17_opera_reconstruction/reestimates_{lab}.csv", index=False)
