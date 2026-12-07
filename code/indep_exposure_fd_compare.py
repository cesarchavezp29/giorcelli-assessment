"""Compare THOR-built municipal bombing with the FD package (plan step F2). Reads the package's bombing columns for the first time."""
import sys
import numpy as np
import pandas as pd
from scipy import stats

sys.stdout.reconfigure(encoding="utf-8")
R = "D:/Giorcelli_Audit/"
O = R + "27_independent_exposure/"
m = pd.read_stata(R + "06_FD/work/data/data_maps.dta", convert_categoricals=False)
T = pd.read_csv(O + "thor_municipal_tonnage.csv")
out = []
print("package: municipalities with tonnage > 0:", int((m.tonnage_bombs_after_arm > 0).sum()), "| total tons:", round(m.tonnage_bombs_after_arm.sum()),
      "| bombed_after_arm == 1:", int((m.bombed_after_arm == 1).sum()), "== 0:", int((m.bombed_after_arm == 0).sum()))
for w, g in T.groupby("window"):
    d = m[["pro_com", "tonnage_bombs_after_arm", "bombed_after_arm", "capoluogo"]].merge(g[["pro_com", "thor_tons", "thor_missions"]], on="pro_com", how="left")
    d["thor_tons"] = d.thor_tons.fillna(0); d["thor_missions"] = d.thor_missions.fillna(0)
    pk = d.tonnage_bombs_after_arm > 0
    th = d.thor_missions > 0
    tht = d.thor_tons > 0
    both = pk & tht
    r = dict(window=w, pkg_bombed=int(pk.sum()), thor_hit=int(th.sum()), thor_hit_with_tons=int(tht.sum()), both=int((pk & th).sum()),
             pkg_only=int((pk & ~th).sum()), thor_only=int((~pk & th).sum()), thor_only_with_tons=int((~pk & tht).sum()),
             agreement=float(((pk == th).mean())), pkg_tons=float(d.tonnage_bombs_after_arm.sum()), thor_tons=float(d.thor_tons.sum()),
             pearson=float(np.corrcoef(d.tonnage_bombs_after_arm[both], d.thor_tons[both])[0, 1]) if both.sum() > 2 else np.nan,
             spearman=float(stats.spearmanr(d.tonnage_bombs_after_arm[both], d.thor_tons[both])[0]) if both.sum() > 2 else np.nan,
             exact_equal=int((np.isclose(d.tonnage_bombs_after_arm[both], d.thor_tons[both], rtol=1e-4, atol=0.01)).sum()),
             within_5pct=int((np.abs(d.tonnage_bombs_after_arm[both] / d.thor_tons[both] - 1) < 0.05).sum()),
             median_ratio=float((d.tonnage_bombs_after_arm[both] / d.thor_tons[both]).median()))
    out.append(r)
    print("\n", w, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items() if k != "window"})
    if w.startswith("after 1943-09-03"):
        d.to_csv(O + "fd_compare_municipal.csv", index=False)
        top = d.sort_values("tonnage_bombs_after_arm", ascending=False).head(12)[["pro_com", "tonnage_bombs_after_arm", "thor_tons", "thor_missions"]]
        print(top.to_string())
        f = d[d.bombed_after_arm == 1]
        print("package target cities (bombed_after_arm == 1):", len(f), "| hit in THOR:", int((f.thor_missions > 0).sum()),
              "| control cities (== 0):", int((d.bombed_after_arm == 0).sum()), "| of which hit in THOR:", int(((d.bombed_after_arm == 0) & (d.thor_missions > 0)).sum()))
pd.DataFrame(out).to_csv(O + "fd_compare_summary.csv", index=False)
