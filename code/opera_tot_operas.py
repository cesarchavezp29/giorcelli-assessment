"""composer_roster tot_operas ('lifetime output', README) vs premiere records in operas_raw_data (1781-1821)."""
import sys, glob, pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
b = "downloads/pkg_opera/x/"
c = pd.read_stata(glob.glob(b + "**/composer_roster.dta", recursive=True)[0])
raw = pd.read_stata(glob.glob(b + "**/operas_raw_data.dta", recursive=True)[0])
print(raw.repeated_premiere.value_counts(dropna=False).to_dict())
for lab, sub in [("all records", raw), ("excl. repeated_premiere==1", raw[raw.repeated_premiere != 1]),
                 ("excl. repeated & distinct titles", raw[raw.repeated_premiere != 1].drop_duplicates(["composer_id", "title"]))]:
    n = sub.groupby("composer_id").size().rename("records")
    m = c.set_index("composer_id").join(n).fillna({"records": 0})
    d = m.tot_operas - m.records
    print(f"{lab:35s} composers {len(m)}  lifetime<records: {(d<0).sum()}  max shortfall {(-d).max():.0f}")
    if lab.startswith("excl. repeated &"):
        s = m[d < 0].join(raw.groupby("composer_id").composer_name.first())
        print(s.sort_values("records", ascending=False).head(12).to_string())
# within-raw consistency: is tot_operas constant per composer in raw?
print("tot_operas varies within composer in raw:", int((raw.groupby("composer_id").tot_operas.nunique() > 1).sum()))

# Consequence for Table 5 Panel B ('excluding top 10%': tot_operas<30) and Panel C (tot_operas<20)
n = raw.groupby("composer_id").size().rename("records")
m = c.set_index("composer_id").join(n).fillna({"records": 0}).join(raw.groupby("composer_id").composer_name.first())
for thr in (30, 20):
    ex_tot = set(m.index[m.tot_operas >= thr]); ex_rec = set(m.index[m.records >= thr])
    print(f"threshold {thr}: excluded by tot_operas {len(ex_tot)} ({len(ex_tot)/len(m):.1%}); by own record count {len(ex_rec)}")
    print("   kept by tot_operas but >=thr records in data:", m.loc[sorted(ex_rec - ex_tot), ["composer_name", "tot_operas", "records", "returning"]].to_dict("records"))
    print("   records of those composers in raw:", int(m.loc[sorted(ex_rec - ex_tot), "records"].sum()), "of", len(raw))
