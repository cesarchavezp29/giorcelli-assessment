"""TWI vs Moody's: exact firm-year match (Baek's transcription, status == reported) to war_variables (1940-1950) and
app_main_outcomes_yearly (1935-1955). Growth compared only over consecutive matched years. Moody's values are nominal.
Output: 18_twi_checks/T6_moodys_exact_match.csv"""
import sys
import numpy as np, pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
R = "D:/Giorcelli_Audit/"
D = R + "downloads/pkg_twi_jpe/x/x/20200781 Giorcelli and Bianchi/datasets/"
m = pd.read_csv(R + "downloads/pkg_baek/x/mergent/mergent_sales_1935_1960.csv")
m = m[m.status == "reported"].copy()
m["id"] = m.twi_id.astype(int); m["year"] = pd.to_numeric(m.fiscal_year).astype(int)
m["moodys"] = pd.to_numeric(m.reported_sales_usd)
ids = m.id.unique().tolist()
w = pd.read_stata(D + "war_variables.dta", columns=["id", "year", "firm_name", "treatment_full", "treatment_year_1", "annual_sales_book", "annual_sales", "deflator"], convert_categoricals=False)
w = w[w.id.isin(ids)]
a = pd.read_stata(D + "app_main_outcomes_yearly.dta", columns=["id", "year", "annual_sales"], convert_categoricals=False)
a = a[a.id.isin(ids)].rename(columns={"annual_sales": "app_real_sales"})
x = m[["id", "firm_name", "year", "moodys", "metric_as_used"]].merge(w.drop(columns="firm_name"), on=["id", "year"], how="left", validate="one_to_one")
x = x.merge(a, on=["id", "year"], how="left", validate="one_to_one")
print("package firm names:", w.groupby("id").firm_name.first().to_dict())
x = x.sort_values(["id", "year"])
for c in ["moodys", "annual_sales_book"]:
    x["g_" + c] = np.log(x[c]).groupby(x.id).diff()
    x.loc[x.groupby("id").year.diff() != 1, "g_" + c] = np.nan
x["ratio_book_to_moodys"] = x.annual_sales_book / x.moodys
x.to_csv(R + "18_twi_checks/T6_moodys_exact_match.csv", index=False)
b = x.dropna(subset=["g_moodys", "g_annual_sales_book"])
print("\nmatched firm-years with both growth rates:", len(b))
print(b[["id", "year", "treatment_full", "treatment_year_1", "moodys", "annual_sales_book", "ratio_book_to_moodys", "g_moodys", "g_annual_sales_book"]].round(3).to_string(index=False))
print("\ncorr of growth (Moody's vs package):", round(b.g_moodys.corr(b.g_annual_sales_book), 3),
      "| sign agreement:", round((np.sign(b.g_moodys) == np.sign(b.g_annual_sales_book)).mean(), 3),
      "| Moody's falls:", int((b.g_moodys < 0).sum()), "package falls:", int((b.g_annual_sales_book < 0).sum()))
print("SD of growth: Moody's", round(b.g_moodys.std(), 3), "package", round(b.g_annual_sales_book.std(), 3))
print("level ratio book/Moody's by firm (median, min, max):")
print(x.groupby("id").ratio_book_to_moodys.agg(["median", "min", "max"]).round(3).to_string())
