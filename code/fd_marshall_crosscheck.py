"""Cross-paper check: Marshall aid variables in FD census_8mila.dta vs JEH 2023 descriptions."""
import sys, pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
df = pd.read_stata("06_FD/work/data/census_8mila.dta", columns=["pro_com", "cod_pro", "marshall_plan_aid_total",
                   "marshall_plan_aid_private", "marshall_plan_aid_buildings"], convert_categoricals=False)
v = ["marshall_plan_aid_total", "marshall_plan_aid_private", "marshall_plan_aid_buildings"]
nun = df.groupby("cod_pro")[v].nunique().max()
print("max distinct values within province:", nun.to_dict())
p = df.groupby("cod_pro")[v].first()
print("provinces:", len(p))
print(p.describe().round(1).to_string())
print("sum:", p.sum().to_dict())
print("zero counts:", (p == 0).sum().to_dict())
print("provinces with total==0:", p.index[p.marshall_plan_aid_total == 0].tolist())
print("private+buildings > total:", int(((p.marshall_plan_aid_private + p.marshall_plan_aid_buildings) > p.marshall_plan_aid_total + 1e-6).sum()))
print("buildings > total:", int((p.marshall_plan_aid_buildings > p.marshall_plan_aid_total).sum()),
      " private > total:", int((p.marshall_plan_aid_private > p.marshall_plan_aid_total).sum()))
# provinces created after 1951 (ISTAT codes): 92-111 range includes post-1951 provinces
post = p.loc[p.index >= 92]
print("codes>=92:", len(post), "their total share:", round(post.marshall_plan_aid_total.sum() / p.marshall_plan_aid_total.sum(), 4))
print(post.marshall_plan_aid_total.to_dict())
