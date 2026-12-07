import sys, pandas as pd, numpy as np
sys.stdout.reconfigure(encoding="utf-8")
P = sys.argv[1]
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 80)
for f in ["pre_prov.dta","projects.dta","map_grants.dta","sum_stat_prov.dta"]:
    d = pd.read_stata(P + "/" + f, convert_categoricals=False)
    print("=====", f, d.shape)
    print(list(d.columns))
