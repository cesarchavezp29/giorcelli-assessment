"""EXPLORATORY (post hoc, labelled): which THOR target-category set reproduces the package's tonnage_prov_lax.
Window from 1944-03-01; start from all categories and from ground+transport; add/drop single TGT_INDUSTRY categories and report the
number of provinces (of the 75 with non-missing lax) whose tonnage equals lax exactly. Writes marshall/lax_explore.csv.
Run: python -I indep_mp_lax_explore.py
"""
import sys
import numpy as np, pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
O = "D:/Giorcelli_Audit/27_independent_exposure/marshall/"
exec(open("D:/Giorcelli_Audit/code/indep_mp_province_tonnage.py", encoding="utf-8").read().split("defs = {")[0])
O = "D:/Giorcelli_Audit/27_independent_exposure/marshall/"
D = pd.read_csv(O + "compare_province.csv")
m = D.tonnage_prov_lax.notna()
f["ind"] = f.TGT_INDUSTRY.astype(str).str.strip().str.strip('"').str.strip()
cats = f.ind.value_counts().index.tolist()
w = f[f.w_mar]
tab = w.pivot_table(index="prov1951", columns="ind", values="tons", aggfunc="sum").fillna(0.0)
tab = tab.reindex(D.code_1951).fillna(0.0)
lax = D.tonnage_prov_lax.values
def score(cols):
    v = tab[cols].sum(axis=1).values
    return int((np.abs(v[m] - lax[m]) < 0.5).sum()), float(np.corrcoef(v[m], lax[m])[0, 1]), v[m].sum()
GT = [c for c in tab.columns if f.loc[f.ind == c, "ground"].any() or f.loc[f.ind == c, "transp"].any()]
rows = []
base = list(tab.columns)
rows.append(("all categories", *score(base)))
for c in tab.columns:
    rows.append((f"all minus {c[:45]}", *score([x for x in base if x != c])))
rows.append(("ground+transport", *score(GT)))
for c in tab.columns:
    if c not in GT:
        rows.append((f"g+t plus {c[:45]}", *score(GT + [c])))
R = pd.DataFrame(rows, columns=["definition", "exact_equal_of_75", "pearson", "total"]).sort_values("exact_equal_of_75", ascending=False)
R.to_csv(O + "lax_explore.csv", index=False)
print("lax total (non-missing):", lax[m].sum())
print(R.head(15).to_string())
# second exploratory pass: ground+transport+bridges over alternative windows
rows2 = []
for start in ["1943-01-01", "1943-07-10", "1943-09-08", "1943-10-01", "1944-01-01", "1944-02-01", "1944-03-01", "1944-04-01"]:
    ww = f[(f.date >= start) & (f.ground | f.transp | (f.ind == "BRIDGES"))]
    v = ww.groupby("prov1951").tons.sum().reindex(D.code_1951).fillna(0.0).values
    rows2.append((start, int((np.abs(v[m] - lax[m]) < 0.5).sum()), float(np.corrcoef(v[m], lax[m])[0, 1]), v[m].sum(),
                  int(((v > 0) == m.values).sum())))
R2 = pd.DataFrame(rows2, columns=["window_start", "exact_equal_of_75", "pearson", "total", "zero_flag_agree_of_91"])
R2.to_csv(O + "lax_explore_windows.csv", index=False)
print(R2.to_string())
