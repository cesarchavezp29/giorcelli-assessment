"""Round 3 Part B item 6: rebuild Table 1 Panel B national aggregates of Bianchi-Giorcelli (JEH 2023) from THOR.
Filters fixed in 27_independent_exposure/PLAN.md, Addendum Marshall, before any tonnage was computed.
Writes marshall/thor_italy_flagged.csv (row-level flags, reused downstream) and marshall/thor_table1_panelB.csv.
Run: python -I indep_mp_thor_aggregates.py
"""
import sys, os, hashlib
import pandas as pd, numpy as np
sys.stdout.reconfigure(encoding="utf-8")
B = r"D:\Giorcelli_Audit\27_independent_exposure"
O = os.path.join(B, "marshall")
raw_f = os.path.join(B, "thor_raw", "THOR_WWII_DATA_CLEAN.csv")
print("raw sha256", hashlib.sha256(open(raw_f, "rb").read()).hexdigest())
raw = pd.read_csv(raw_f, low_memory=False, encoding="latin-1")
it = raw[raw.TGT_COUNTRY.astype(str).str.upper() == "ITALY"].copy()
it["date"] = pd.to_datetime(it.MSNDATE, format="%m/%d/%Y")
it["tons"] = pd.to_numeric(it.TOTAL_TONS, errors="coerce").fillna(0.0)
asg = pd.read_csv(os.path.join(B, "thor_italy_missions_assigned_v2.csv"))
it = it.merge(asg[["WWII_ID", "pro_com_v2"]], on="WWII_ID", how="left")
GROUND = {"DIRECT COOPERATION WITH GROUND FORCES", "TROOP CONCENTRATIONS", "RADIO & RADAR INSTALLATIONS", "GUN EMPLACEMENTS",
          "V - WEAPON LAUNCHING SITES", "TACTICAL TARGETS: (UNIDENTIFIED OR NOT LISTED BELOW)", "SUPPLY DUMPS AND WAREHOUSES"}
TRANSP = {"RR INSTALLATIONS,  TRACKS,  MARSHALLING YARDS,  AND STATIONS", "MOVING TRAINS & ROLLING STOCK",
          "HIGHWAYS AND VEHICLES", "TRANSPORTATION FACILITIES (NOT SPECIFICALLY IDENTIFIED BELOW)"}
ind = it.TGT_INDUSTRY.astype(str).str.strip().str.strip("\"").str.strip()
assert set(GROUND) <= set(ind) and set(TRANSP) <= set(ind), (set(GROUND) - set(ind), set(TRANSP) - set(ind))
it["ground"] = ind.isin(GROUND)
it["transp"] = ind.isin(TRANSP)
it["w_mar"] = it.date >= "1944-03-01"
it["w_apr"] = it.date >= "1944-04-01"
it["assigned"] = it.pro_com_v2.notna()
it["naf12"] = it.NAF.astype(str).str.strip() == "12 AF"
it[["WWII_ID", "date", "TGT_LOCATION", "TGT_TYPE", "TGT_INDUSTRY", "NAF", "tons", "pro_com_v2", "assigned", "ground", "transp",
    "w_mar", "w_apr", "naf12"]].to_csv(os.path.join(O, "thor_italy_flagged.csv"), index=False)

def agg(m, label):
    s = it[m]
    return dict(definition=label, rows=len(s), unique_date_loc=s[["date", "TGT_LOCATION"]].drop_duplicates().shape[0],
                tons=s.tons.sum())

rows = []
for univ, um in [("assigned", it.assigned), ("all Italy rows", pd.Series(True, index=it.index))]:
    for wl, wm in [("all dates", True), ("from 1944-03-01", it.w_mar), ("from 1944-04-01", it.w_apr)]:
        for cl, cm in [("all targets", True), ("ground", it.ground), ("transport", it.transp), ("ground+transport", it.ground | it.transp)]:
            for nl, nm in [("all NAF", True), ("12 AF", it.naf12)]:
                r = agg(um & wm & cm & nm, f"{univ} | {wl} | {cl} | {nl}")
                r.update(universe=univ, window=wl, targets=cl, naf=nl)
                rows.append(r)
out = pd.DataFrame(rows)
printed = {("all dates", "all targets"): 402045, ("all dates", "ground"): 57722, ("all dates", "transport"): 74332,
           ("from 1944-03-01", "ground+transport"): 82520, ("from 1944-03-01", "ground"): 44308, ("from 1944-03-01", "transport"): 38212,
           ("from 1944-04-01", "ground+transport"): 82520, ("from 1944-04-01", "ground"): 44308, ("from 1944-04-01", "transport"): 38212}
out["printed"] = [printed.get((w, c), np.nan) for w, c in zip(out.window, out.targets)]
out["ratio_to_printed"] = out.tons / out.printed
out.to_csv(os.path.join(O, "thor_table1_panelB.csv"), index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 200)
print(out[out.naf == "all NAF"][["universe", "window", "targets", "rows", "unique_date_loc", "tons", "printed", "ratio_to_printed"]].to_string())
print(out[(out.naf == "12 AF") & (out.universe == "assigned")][["window", "targets", "rows", "tons", "printed", "ratio_to_printed"]].to_string())
print("italy rows", len(it), "assigned", it.assigned.sum(), "tons all", it.tons.sum())
