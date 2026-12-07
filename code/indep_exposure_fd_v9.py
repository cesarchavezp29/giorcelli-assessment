"""PLAN.md addendum 9, T1: C3 and C4u with a common layer-exclusion set (union of THOR-hit and package-flagged)."""
import sys
import numpy as np
import pandas as pd
sys.path.insert(0, "D:/Giorcelli_Audit/code")
import indep_exposure_fd_v6 as v6
mp, S, c, neigh, cap = v6.mp, v6.S, v6.c, v6.neigh, v6.cap
O = mp.O
hitB, posB = v6.thor("B")
flagset = set(c[c.bombed_after_arm == 1].pro_com)
UN = hitB | flagset
v6.out.clear(); v6.info.clear()
allc = pd.Series(0.0, index=S.pro_com.unique())
tB = allc.copy(); tB[tB.index.isin(posB)] = 1.0; tB[tB.index.isin((UN - posB) | (neigh(UN) - posB))] = np.nan
v6.run("C3x THOR targets, published covariates, common exclusion set", tB, UN, mp.COV)
flag = S.set_index("pro_com").bombed_after_arm.astype(float)
tF = flag.copy(); tF[(tF == 0) & tF.index.isin(UN | neigh(UN))] = np.nan
v6.run("C4x package flag as target, published covariates, common exclusion set", tF, UN, mp.COV)
V = pd.concat(v6.out); V["pro_com"] = V.pro_com.astype(int); V = V.drop_duplicates(["variant", "pro_com"], keep=False)
names = {v: 29 + i for i, v in enumerate(V.variant.drop_duplicates())}; V["vid"] = V.variant.map(names)
W = V.pivot_table(index="pro_com", columns="vid", values="role", aggfunc="first"); W.columns = [f"role{x}" for x in W.columns]
W.reset_index().to_stata(O + "v9_variants_wide.dta", write_index=False)
VI = pd.DataFrame(v6.info); VI.insert(0, "vid", VI.variant.map(names)); VI.to_csv(O + "v9_variants_info.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 80); print(VI.to_string())
# discordant targets inside the matching universe
u = set(S.pro_com); pk = set(S[S.bombed_after_arm == 1].pro_com)
print("matching universe:", len(u), "| package targets:", len(pk), "| THOR positive-tonnage in universe:", len(posB & u), "| common:", len(pk & posB), "| package only:", len(pk - posB), "| THOR only:", len((posB & u) - pk))
