"""Opera Table 3 col 1 inference and design checks: for the paper's counts and Corago (all melodramma):
(1) state-clustered SEs (8 clusters, caveat), (2) dropping Lombardy or Venetia, (3) all 28 assignments of 2 treated states out of 8
(placebo diagnostic, not a randomization test), (4) event study by 5-year bins relative to 1801 (reference 1796-1800).
Output: 17_opera_reconstruction/inference_checks.csv, event_study.csv"""
import os, sys, itertools
import numpy as np, pandas as pd, statsmodels.formula.api as smf
sys.stdout.reconfigure(encoding="utf-8")
R = os.environ.get("AUDIT_ROOT", "D:/Giorcelli_Audit") + "/"
e = pd.read_stata(R + "11_opera_sensitivity/base/Intermediate Data/operas_1781_1820.dta", convert_categoricals=True)
e = e[e.year <= 1820][["state", "year", "operas", "copyright_post1801"]].copy(); e["state"] = e.state.astype(str)
c = pd.read_csv(R + "17_opera_reconstruction/stata/sy_a_all_melodramma.csv")
e = e.merge(c, on=["state", "year"], validate="one_to_one").rename(columns={"oc": "corago"})
states = sorted(e.state.unique()); rows = []; es = []
for y in ["operas", "corago"]:
    f = f"{y} ~ copyright_post1801 + C(state) + C(year)"
    b = smf.ols(f, e).fit(cov_type="HC1"); cl = smf.ols(f, e).fit(cov_type="cluster", cov_kwds={"groups": e.state})
    rows.append(dict(outcome=y, check="baseline HC1", b=b.params["copyright_post1801"], se=b.bse["copyright_post1801"]))
    rows.append(dict(outcome=y, check="state-clustered (8 clusters)", b=cl.params["copyright_post1801"], se=cl.bse["copyright_post1801"]))
    for d in ["lombardy", "venetia"]:
        m = smf.ols(f, e[e.state != d]).fit(cov_type="HC1")
        rows.append(dict(outcome=y, check=f"drop {d}", b=m.params["copyright_post1801"], se=m.bse["copyright_post1801"]))
    pl = []
    for pair in itertools.combinations(states, 2):
        t = e.copy(); t["fake"] = (t.state.isin(pair) & (t.year >= 1801)).astype(int)
        pl.append((pair, smf.ols(f"{y} ~ fake + C(state) + C(year)", t).fit().params["fake"]))
    true = [v for p, v in pl if set(p) == {"lombardy", "venetia"}][0]
    rank = sum(v >= true for _, v in pl)
    rows.append(dict(outcome=y, check=f"placebo: rank of true pair among 28 assignments (1 = largest)", b=true, se=np.nan, rank=rank))
    t = e.copy(); t["bin"] = ((t.year - 1801) // 5).astype(int)
    for k in sorted(t.bin.unique()):
        if k != -1: t[f"d{k + 4}"] = ((t.bin == k) & t.state.isin(["lombardy", "venetia"])).astype(int)
    terms = [x for x in t.columns if x.startswith("d") and x[1:].isdigit()]
    m = smf.ols(f"{y} ~ " + " + ".join(terms) + " + C(state) + C(year)", t).fit(cov_type="HC1")
    for x in terms:
        k = int(x[1:]) - 4; es.append(dict(outcome=y, bin_start=1801 + 5 * k, b=m.params[x], se=m.bse[x]))
out = pd.DataFrame(rows).round(3); print(out.to_string(index=False))
ev = pd.DataFrame(es).round(3); print(ev.pivot(index="bin_start", columns="outcome", values="b").to_string())
out.to_csv(R + "17_opera_reconstruction/inference_checks.csv", index=False); ev.to_csv(R + "17_opera_reconstruction/event_study.csv", index=False)
