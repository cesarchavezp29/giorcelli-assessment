"""Opera (GM20): do the 2026 raw data rebuild the 2020 analysis datasets exactly?"""
import pandas as pd, sys
base = sys.argv[1]
rd = lambda p: pd.read_stata(f"{base}/{p}", convert_categoricals=False)
o20 = rd("orig/datasets/operas_1781_1820.dta")
o26 = rd("Intermediate Data/operas_1781_1820.dta")
raw = rd("Raw Data/operas_raw_data.dta")
print("raw years", raw.year.min(), raw.year.max(), "records", len(raw))
print("raw records by year range:", (raw.year <= 1820).sum(), "<=1820;", (raw.year == 1821).sum(), "in 1821")
print("2020 states:", sorted(o20.state.unique()) if o20.state.dtype == object else o20.state1.unique())
print("2026 states:", sorted(o26.state.unique()) if o26.state.dtype == object else o26.state1.unique())
print("2020 years", o20.year.min(), o20.year.max(), " 2026 years", o26.year.min(), o26.year.max())
for v in ["operas", "operas_annals", "operas_amazon", "operas_met", "operas_no_milan", "operas_novenice", "opera_nomi_nove"]:
    print(f"{v:18s} sum2020={o20[v].sum():8.1f}  sum2026(<=1820)={o26.loc[o26.year<=1820, v].sum():8.1f}")
m = o20.merge(o26, on=["state1", "year"], suffixes=("_20", "_26"), how="outer", indicator=True)
print(m._merge.value_counts())
for v in ["operas", "operas_annals", "operas_amazon", "operas_met"]:
    d = m[(m._merge == "both") & (m[v + "_20"] != m[v + "_26"])]
    print(v, "cells differing:", len(d))
    if len(d): print(d[["state1", "year", v + "_20", v + "_26"]].head(20).to_string())
