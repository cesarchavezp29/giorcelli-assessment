"""FD exposure, step F2 continued: where the package and the coordinate-based THOR assignment put the same tonnage in different
municipalities, which one carries the THOR target name? Uses the ISTAT list of municipality codes and names."""
import sys
import unicodedata
import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
O = "D:/Giorcelli_Audit/27_independent_exposure/"


def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper()
    return "".join(ch if ch.isalpha() else " " for ch in s).split()


I = pd.read_csv(O + "istat/comuni.csv", sep=";", encoding="latin-1", dtype=str)
codecol = [c for c in I.columns if c.startswith("Codice Comune formato numerico")][0]
namecol = "Denominazione in italiano"
names = dict(zip(I[codecol].astype(float).astype(int), I[namecol]))
d = pd.read_csv(O + "fd_compare_municipal.csv")
M = pd.read_csv(O + "thor_italy_missions_assigned.csv", parse_dates=["date"])
M = M[(M.date > "1943-09-03") & M.pro_com.notna()]
tgt = M.groupby("pro_com").TGT_LOCATION.agg(lambda x: " | ".join(x.value_counts().index[:4].astype(str)))
po = d[(d.tonnage_bombs_after_arm > 0) & (d.thor_missions == 0)].copy()
to = d[(d.tonnage_bombs_after_arm == 0) & (d.thor_tons > 0)].copy()
pairs, used = [], set()
for r in po.itertuples():
    c = to[(np.abs(to.thor_tons - r.tonnage_bombs_after_arm) < 0.011) & ~to.pro_com.isin(used)]
    if len(c):
        j = c.iloc[0]
        used.add(j.pro_com)
        tn = tgt.get(j.pro_com, "")
        pk_name, my_name = names.get(int(r.pro_com), "?"), names.get(int(j.pro_com), "?")
        tset = set(w for part in tn.split(" | ") for w in norm(part))
        pairs.append(dict(tons=r.tonnage_bombs_after_arm, pkg_pro_com=int(r.pro_com), pkg_name=pk_name, coord_pro_com=int(j.pro_com), coord_name=my_name,
                          thor_target_names=tn, pkg_name_in_target=bool(set(norm(pk_name)) & tset and len(set(norm(pk_name)) - tset) == 0),
                          coord_name_in_target=bool(set(norm(my_name)) & tset and len(set(norm(my_name)) - tset) == 0),
                          same_province=int(r.pro_com) // 1000 == int(j.pro_com) // 1000))
P = pd.DataFrame(pairs)
P.to_csv(O + "fd_assignment_pairs.csv", index=False)
print("pairs with identical tonnage:", len(P), "| same province:", int(P.same_province.sum()))
print(pd.crosstab(P.pkg_name_in_target, P.coord_name_in_target))
print(P.sort_values("tons", ascending=False).head(25)[["tons", "pkg_name", "coord_name", "thor_target_names", "same_province"]].to_string())
# name agreement where both sources agree on the municipality
b = d[(d.tonnage_bombs_after_arm > 0) & (d.thor_missions > 0)]
ok = sum(1 for r in b.itertuples() if set(norm(names.get(int(r.pro_com), "?"))) <= set(w for part in str(tgt.get(r.pro_com, "")).split(" | ") for w in norm(part)))
print("municipalities bombed in both:", len(b), "| municipality name appears among THOR target names:", ok)
