"""TWI (Bianchi and Giorcelli, JPE 2022): independent checks on the public replication data (JPE package 20200781).

Pre-specified before running (2026-12-06), replicating the logic of Youn Baek's thread with our own code:
 T1  Share of firm-years with a fall in annual_sales (real, 2020 USD) by group: treated after treatment, treated before,
     applicants never treated, all years. Also by calendar year, to see the 1953-54 NBER recession (1949 and 1954 too).
 T2  Co-movement: mean pairwise correlation of annual log sales growth across firms, treated vs never treated, on firms
     with at least 10 non-missing growth observations (each growth rate is between consecutive years), pairs with 8+ common years (random 400 firms per group, seed 20261206).
 T3  Named firms vs Moody's Industrial Manuals: Baek's published Moody's extract (mergent_sales_1935_1960.csv), matched by
     normalized firm name to war_variables.firm_name, growth correlation and sign agreement. Moody's values are Baek's;
     the comparison and code are ours.
Outputs: 18_twi_checks/*.csv and figures.
"""
import sys, re, os
import numpy as np, pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
R = "D:/Giorcelli_Audit/"
D = R + "downloads/pkg_twi_jpe/x/x/20200781 Giorcelli and Bianchi/datasets/"
OUT = R + "18_twi_checks/"
os.makedirs(OUT, exist_ok=True)

a = pd.read_stata(D + "app_main_outcomes_yearly.dta", columns=["id", "year", "treatment_full", "treat_post", "time",
                  "annual_sales", "balanced"], convert_categoricals=False)
w = a.sort_values(["id", "year"]).copy()
print("app_main rows", len(w), "firms", w.id.nunique(), "years", int(w.year.min()), int(w.year.max()))
w["ln_s"] = np.log(w.annual_sales.where(w.annual_sales > 0))
w["g"] = w.groupby("id").ln_s.diff()
w.loc[w.groupby("id").year.diff() != 1, "g"] = np.nan
w["ever_treated"] = w.groupby("id").treatment_full.transform("max") == 1
w["grp"] = np.where(~w.ever_treated, "never treated",
                    np.where(w.treat_post == 1, "treated, after treatment", "treated, before treatment"))
v = w.dropna(subset=["g"])
t1 = v.groupby("grp").g.agg(n="size", share_decline=lambda s: (s < 0).mean(), mean_growth="mean", sd_growth="std")
print("\nT1 share of firm-years with falling real sales\n", t1.round(4).to_string())
t1.to_csv(OUT + "T1_decline_share_by_group.csv")
t1y = v.groupby(["year", "grp"]).g.agg(share_decline=lambda s: (s < 0).mean(), n="size").unstack()
print("\nT1 by year\n", t1y.round(3).to_string())
t1y.to_csv(OUT + "T1_decline_share_by_year.csv")
# T2 co-movement
rng = np.random.default_rng(20261206)
piv = v.pivot_table(index="year", columns="id", values="g")
out = {}
for lab, ids in [("treated", w.loc[w.ever_treated, "id"].unique()), ("never treated", w.loc[~w.ever_treated, "id"].unique())]:
    cols = [i for i in ids if i in piv.columns and piv[i].notna().sum() >= 10]
    cols = list(rng.choice(cols, size=min(400, len(cols)), replace=False))
    c = piv[cols].corr(min_periods=8).values
    iu = np.triu_indices_from(c, 1)
    vals = c[iu][~np.isnan(c[iu])]
    out[lab] = dict(firms=len(cols), pairs=len(vals), mean_corr=vals.mean(), median_corr=np.median(vals), share_corr_above_0_9=(vals > 0.9).mean())
t2 = pd.DataFrame(out).T
print("\nT2 pairwise growth correlation\n", t2.round(3).to_string())
t2.to_csv(OUT + "T2_pairwise_growth_corr.csv")

# T3 Moody's
mpath = R + "downloads/pkg_baek/x/mergent/mergent_sales_1935_1960.csv"
m = pd.read_csv(mpath)
print("\nMoody's file columns", list(m.columns), len(m))
m.to_csv(OUT + "T3_moodys_raw_copy.csv", index=False)

# T1b nominal sales (war_variables, 1940-1950): rules out the common deflator as the source of lockstep movements
wv = pd.read_stata(D + "war_variables.dta", columns=["id", "year", "treatment_full", "treatment_year_1", "annual_sales_book", "deflator"],
                   convert_categoricals=False).sort_values(["id", "year"])
wv["gn"] = np.log(wv.annual_sales_book.where(wv.annual_sales_book > 0)).groupby(wv.id).diff()
wv.loc[~wv.groupby("id").year.diff().eq(1), "gn"] = np.nan  # consecutive years only (no gaps exist; checked 2026-12-06)
wv["grp"] = np.where(wv.treatment_full != 1, "never treated",
                     np.where(wv.year > wv.treatment_year_1, "treated, after treatment", "treated, before/at treatment"))
t1n = wv.dropna(subset=["gn"]).groupby(["year", "grp"]).gn.apply(lambda s: (s < 0).mean()).unstack()
dfl = wv.groupby("year").deflator.agg(["min", "max"])
print("\nT1b nominal (book) sales, share of firms with a fall, and the deflator by year\n", t1n.join(dfl).round(3).to_string())
t1n.join(dfl).to_csv(OUT + "T1b_nominal_decline_share_by_year.csv")

# T1c exact counts behind T1b
cnt = wv.dropna(subset=["gn"]).groupby(["year", "grp"]).gn.agg(firms="size", declines=lambda s: int((s < 0).sum())).unstack()
print("\nT1c nominal: firms and number with a fall\n", cnt.to_string())
cnt.to_csv(OUT + "T1c_nominal_decline_counts.csv")
tot = wv.dropna(subset=["gn"]).query("grp == 'treated, after treatment' and year <= 1949").gn
print("treated after treatment, 1941-1949: firm-years", len(tot), "with nominal fall", int((tot < 0).sum()))

# T3a Moody's (Baek's transcription): how often do real reported nominal sales fall, 1941-1955?
m = m[pd.to_numeric(m.reported_sales_usd, errors="coerce").notna()].copy()
m["s"] = pd.to_numeric(m.reported_sales_usd)
m["fy"] = pd.to_numeric(m.fiscal_year, errors="coerce")
m = m.sort_values(["firm_name", "fy"]).drop_duplicates(["firm_name", "fy"])
m["gn"] = np.log(m.s).groupby(m.firm_name).diff()
m.loc[m.groupby("firm_name").fy.diff() != 1, "gn"] = np.nan
mm = m.dropna(subset=["gn"])
print("\nT3a Moody's: firms", m.firm_name.nunique(), "firm-years with growth", len(mm),
      "share with nominal fall", round((mm.gn < 0).mean(), 3))
print(mm.groupby("fy").gn.agg(n="size", falls=lambda s: int((s < 0).sum())).to_string())
mm.groupby("fy").gn.agg(n="size", falls=lambda s: int((s < 0).sum())).to_csv(OUT + "T3a_moodys_nominal_falls_by_year.csv")
# T3b same firms in the replication data
ids = pd.to_numeric(m.twi_id, errors="coerce").dropna().astype(int).unique()
rep = wv[wv.id.isin(ids)].dropna(subset=["gn"])
print("T3b same firms in replication data: ids", len(ids), "firm-years", len(rep), "with nominal fall", int((rep.gn < 0).sum()))

# T4 exiting firms: sales growth in the years just before the last year with sales (nominal, war_variables 1940-1950)
wv2 = pd.read_stata(D + "war_variables.dta", columns=["id", "year", "treatment_full", "treatment_year_1", "annual_sales_book"],
                    convert_categoricals=False).sort_values(["id", "year"])
wv2["gn"] = np.log(wv2.annual_sales_book.where(wv2.annual_sales_book > 0)).groupby(wv2.id).diff()
lastyr = wv2.dropna(subset=["annual_sales_book"]).groupby("id").year.max().rename("last")
wv2 = wv2.merge(lastyr, left_on="id", right_index=True)
ex = wv2[(wv2["last"] < 1950) & wv2.gn.notna() & (wv2.year >= wv2["last"] - 2)]
ex["grp"] = np.where(ex.treatment_full == 1, np.where(ex.year > ex.treatment_year_1, "treated, post", "treated, pre"), "never treated")
t4 = ex.groupby("grp").agg(firms=("id", "nunique"), firm_years=("gn", "size"), falls=("gn", lambda s: int((s < 0).sum())),
                           mean_growth=("gn", "mean"))
print("\nT4 last three years before exit: nominal sales growth\n", t4.round(4).to_string())
t4.to_csv(OUT + "T4_growth_before_exit.csv")
