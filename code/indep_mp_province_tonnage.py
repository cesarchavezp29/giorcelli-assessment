"""Round 3 Part B: THOR tonnage by 1951 province (91 provinces; Trieste, code 32, not Italian in 1951, kept separately).
Municipality codes of the assignment (pro_com_v2) are in 2010-2016 (110-province) ISTAT geography. Mapping to 1951 provinces
by parent of provinces created later, with the municipal exceptions pre-declared in PLAN.md (Addendum Marshall).
Writes marshall/thor_prov1951_tonnage.csv (one row per 1951 province code, several definitions).
Run: python -I indep_mp_province_tonnage.py
"""
import sys, os
import pandas as pd, numpy as np
sys.stdout.reconfigure(encoding="utf-8")
B = r"D:\Giorcelli_Audit\27_independent_exposure"
O = os.path.join(B, "marshall")
c = pd.read_csv(os.path.join(B, "istat", "comuni.csv"), sep=";", encoding="latin-1", dtype=str)
c.columns = range(c.shape[1])
names = dict(zip(c[16].astype(int), c[6]))      # 110-province codes (2010-2016) -> name
PARENT = {93: 30, 94: 70, 95: 92, 96: 2, 97: 13, 98: 15, 99: 40, 100: 48, 101: 79, 102: 79, 103: 3,
          104: 90, 105: 91, 106: 92, 107: 92, 108: 15, 109: 44, 110: 72, 111: 92}
EXC = {"Calolziocorte": 16, "Carenno": 16, "Erve": 16, "Monte Marenzo": 16, "Torre de' Busi": 16, "Vercurago": 16,
       "Margherita di Savoia": 71, "San Ferdinando di Puglia": 71, "Trinitapoli": 71,
       "Casteldelci": 41, "Maiolo": 41, "Novafeltria": 41, "Pennabilli": 41, "San Leo": 41, "Sant'Agata Feltria": 41,
       "Talamello": 41}
f = pd.read_csv(os.path.join(O, "thor_italy_flagged.csv"), parse_dates=["date"])
f = f[f.assigned].copy()
f["pc"] = f.pro_com_v2.astype(int)
f["name"] = f.pc.map(names)
f["prov_now"] = f.pc // 1000
f["prov1951"] = f.prov_now.map(lambda p: PARENT.get(p, p))
hit = f.name.isin(EXC)
f.loc[hit, "prov1951"] = f.loc[hit, "name"].map(EXC)
print("exception rows", hit.sum(), f.loc[hit, "name"].value_counts().to_dict())
missing_exc = [n for n in EXC if n not in set(names.values())]
print("exception names not found in ISTAT list:", missing_exc)
assert f.prov1951.between(1, 92).all()
defs = {
    "best_mar": f.w_mar & (f.ground | f.transp),        # primary (pre-declared)
    "best_apr": f.w_apr & (f.ground | f.transp),        # secondary (pre-declared)
    "best_mar_12af": f.w_mar & (f.ground | f.transp) & f.naf12,
    "all": pd.Series(True, index=f.index),
    "all_mar": f.w_mar,
    "ground_mar": f.w_mar & f.ground,
    "transp_mar": f.w_mar & f.transp,
    "gt_alldates": f.ground | f.transp,
    "pre_armistice": f.date < "1943-09-03",
    "post_armistice": f.date >= "1943-09-08",
    "post_armistice_gt": (f.date >= "1943-09-08") & (f.ground | f.transp),
}
out = pd.DataFrame({"prov1951": range(1, 93)})
for k, m in defs.items():
    out = out.merge(f[m].groupby("prov1951").tons.sum().rename(k), on="prov1951", how="left")
out = out.fillna(0.0)
out["trieste"] = out.prov1951 == 32
out.to_csv(os.path.join(O, "thor_prov1951_tonnage.csv"), index=False)
print(out[~out.trieste][list(defs)].sum().round(1).to_string())
print("provinces with best_mar>0 (excl. Trieste):", (out[~out.trieste].best_mar > 0).sum())
