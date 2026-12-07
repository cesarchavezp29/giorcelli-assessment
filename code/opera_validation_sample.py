"""Draw the 80-record validation sample (PROTOCOL.md rule 4: simple random sample, seed 20261206, from operas_raw_data)."""
import sys, json
import numpy as np, pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
R = "D:/Giorcelli_Audit/"
r = pd.read_stata(R + "downloads/pkg_opera/x/Raw Data/operas_raw_data.dta", convert_categoricals=True).reset_index(names="row")
idx = np.random.default_rng(20261206).choice(len(r), size=80, replace=False)
s = r.iloc[sorted(idx)][["row", "title", "composer_name", "city", "state", "year", "theater"]]
s.to_csv(R + "17_opera_reconstruction/validation_sample_80.csv", index=False)
print(len(s)); print(json.dumps(s[["row", "title", "composer_name"]].astype(str).values.tolist(), ensure_ascii=False))
