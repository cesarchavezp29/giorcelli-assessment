"""Opera raw data integrity checks (GM20 2026 deposit, operas_raw_data.dta)."""
import sys, re, numpy as np, pandas as pd
from scipy.stats import spearmanr
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 400)
r = pd.read_stata(sys.argv[1], convert_categoricals=False)
out = sys.argv[2]

# 1. records per composer vs tot_operas (lifetime output per README)
cnt = r.groupby("composer_name").agg(records=("title", "size"), tot=("tot_operas", "max"), tot_min=("tot_operas", "min"))
bad = cnt[cnt.records > cnt.tot]
print("composers with more records than tot_operas:", len(bad), "of", len(cnt))
print(bad.sort_values("records", ascending=False).head(30).to_string())
print("composers whose tot_operas varies across their records:", (cnt.tot != cnt.tot_min).sum())

# 2. alphabet-year pattern among one-off composers (tot_operas==1), pooled within city
r["alpha"] = r.composer_name.str.lower().rank(method="dense")
s = r[r.tot_operas == 1].copy()
s["yd"] = s.year - s.groupby("city").year.transform("mean")
s["ad"] = s.alpha - s.groupby("city").alpha.transform("mean")
print("one-off composers: n =", len(s), " pooled within-city Spearman rho(year, alphabet) =", round(spearmanr(s.yd, s.ad).statistic, 3))
rng = np.random.default_rng(2)
perm = []
for _ in range(2000):
    t = s.copy(); t["ad"] = t.groupby("city").ad.transform(lambda x: rng.permutation(x.values))
    perm.append(spearmanr(t.yd, t.ad).statistic)
print("  permutation p (within-city shuffles):", (np.abs(perm) >= abs(spearmanr(s.yd, s.ad).statistic)).mean())
m = r[r.tot_operas > 1].copy()
m["yd"] = m.year - m.groupby("city").year.transform("mean"); m["ad"] = m.alpha - m.groupby("city").alpha.transform("mean")
print("multi-opera composers: n =", len(m), " pooled within-city rho =", round(spearmanr(m.yd, m.ad).statistic, 3))

# 3. one-off composer records: one per city-year?
print("one-off records per city-year: max", s.groupby(["city", "year"]).size().max(), "| share city-years with exactly 1:", round((s.groupby(["city", "year"]).size() == 1).mean(), 3))

# 4. language of titles
fr = re.compile(r"\b(le|la|les|du|des|de la|au|et|une|un)\b.*|.*[éèêàç]", re.I)
de = re.compile(r"\b(der|die|das|des|und|aus|im|von)\b", re.I)
es = re.compile(r"\b(y|el|los)\b", re.I)
def lang(t):
    t = str(t)
    if de.search(t) and not re.search(r"\b(di|del|della)\b", t, re.I): return "german?"
    if re.search(r"\b(les|une|et|du|au)\b|[éèêç]", t, re.I): return "french?"
    if re.search(r"\b(y)\b", t): return "spanish?"
    if re.search(r"\b(eventyr|i Rosenborg)\b", t): return "danish?"
    return ""
r["lang_flag"] = r.title.map(lang)
print(r[r.lang_flag != ""][["city", "year", "composer_name", "title", "tot_operas", "lang_flag"]].sort_values(["city", "year"]).to_string(index=False))
print("flagged non-Italian titles:", (r.lang_flag != "").sum(), "| among tot_operas==1:", ((r.lang_flag != "") & (r.tot_operas == 1)).sum())

# 5. duplicate titles
r["tnorm"] = r.title.str.lower().str.replace(r"[^a-z ]", "", regex=True).str.strip()
dup = r[r.duplicated("tnorm", keep=False)].sort_values("tnorm")
print("records sharing a normalized title:", len(dup))
print(dup[["tnorm", "city", "year", "composer_name"]].to_string(index=False))
r.drop(columns=["alpha"]).to_csv(out, index=False)
