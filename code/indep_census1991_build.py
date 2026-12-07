"""Official 1991 census variables by municipality, aggregated from ISTAT census-section data (dati-cpa_1991.zip)."""
import io
import sys
import zipfile
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
O = "D:/Giorcelli_Audit/27_independent_exposure/"
z = zipfile.ZipFile(O + "istat_cpa1991/dati-cpa_1991.zip")
V = ["P1", "P14", "A1", "A2", "A8", "A11", "A12", "A13", "A14", "A15", "A16", "PF1"]
out = []
for i in z.infolist():
    xl = pd.ExcelFile(io.BytesIO(z.read(i.filename)))
    sh = [s_ for s_ in xl.sheet_names if "meta" not in s_.lower()]
    d = pd.concat([xl.parse(s_) for s_ in sh])
    d.columns = [str(c).strip().upper() for c in d.columns]
    d = d[["PRO_COM"] + V].apply(pd.to_numeric, errors="coerce").dropna(subset=["PRO_COM"])
    print("   sheets:", sh, flush=True)
    g = d.groupby("PRO_COM")[V].sum().reset_index()
    out.append(g)
    print(i.filename, len(d), len(g), flush=True)
C = pd.concat(out).rename(columns={"PRO_COM": "pro_com", "P1": "pop", "P14": "pop_under5", "A1": "dwellings", "A2": "dwellings_occupied", "A8": "owner_occupied",
                                   "A11": "built_pre1919", "A12": "built_1919_45", "A13": "built_1946_61", "A14": "built_1962_71", "A15": "built_1972_81", "A16": "built_post1981",
                                   "PF1": "households"})
assert C.pro_com.is_unique
C["share_owner"] = 100 * C.owner_occupied / C.dwellings_occupied
C["share_under5"] = 100 * C.pop_under5 / C["pop"]
C["share_prewar"] = 100 * (C.built_pre1919 + C.built_1919_45) / C.dwellings_occupied
C.to_csv(O + "istat1991_census_municipal.csv", index=False)
I = pd.read_csv(O + "istat1991_municipalities.csv")
m = C.merge(I[["pro_com", "POP_1991"]], on="pro_com", how="outer", indicator=True)
print(len(C), "municipalities | total population", int(C["pop"].sum()), "| merge with boundary file:", m._merge.value_counts().to_dict(),
      "| population equal to boundary-file POP_1991:", int((m["pop"] == m.POP_1991).sum()))
print(C[["share_owner", "share_under5", "share_prewar"]].describe().T[["mean", "min", "max"]])
