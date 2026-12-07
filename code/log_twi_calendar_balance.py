"""TWI common-calendar balance (round 7 T3), 2026-12-06. Numbers from 18_twi_checks/T10_balance_calendar.csv and T10_smd_calendar.csv."""
import os, sys
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from checks import log_finding, LEDGER, FIELDS
t = pd.read_csv("D:/Giorcelli_Audit/18_twi_checks/T10_balance_calendar.csv"); s = pd.read_csv("D:/Giorcelli_Audit/18_twi_checks/T10_smd_calendar.csv").set_index("var")
def F(fe, model, test): return t[(t.fe.str.startswith(fe)) & (t.model == model) & (t.test == test)].F.iloc[0]
c = t[(t.fe.str.startswith("cell")) & (t.test == "coef:ln_employees_g")].iloc[0]
res = (f"{int(t.n.iloc[0]):,} applicants with complete data at calendar years a-3..a-1 (a = application year). Cell + application-day FE: levels F {F('cell','M1 levels','all'):.2f}, "
       f"growth F {F('cell','M2 growth','all'):.1f}, growth given levels F {F('cell','M3 both','growth | levels'):.1f}, levels given growth F {F('cell','M3 both','levels | growth'):.2f}. "
       f"Paper's Table 2 FE: levels F {F('Table','M1 levels','all'):.2f}, growth F {F('Table','M2 growth','all'):.1f}. Employment growth SMD {s.loc['ln_employees_g','smd']:.2f} "
       f"(raw difference small, growth dispersion very narrow); coefficient {c.b:.2f}, t {c.t:.1f}, one SD shifts P(trained) by {abs(c.effect_of_1sd):.3f}. "
       "Trained firms grew employment more slowly before applying. This supersedes ID-twi-pretrend-balance (event-time version) as the main balance result")
print(res)
log_finding({
    "paper": "JPE2022_TWI", "id": "ID-twi-calendar-balance", "category": "4",
    "location": "JPE 2022 Table 2 and text p. 1636 (trained and untrained applicants balanced on pre-period characteristics)",
    "printed": "no significant pre-period differences between trained and untrained applicants",
    "calculation": "code/twi_round7.py t3_balance: pre-application levels (a-1) and growth (a-3 to a-1) on a common calendar window; cluster-robust Wald tests by cell",
    "result": res,
    "innocent_explanation": "selection on recent employment dynamics (e.g. firms losing workers to the draft applied or were served first), not visible in the paper's levels-only balance table",
    "resolving_evidence": "the assignment records (application and service dates, district priorities)",
})
L = pd.read_csv(LEDGER, keep_default_na=False, dtype=str)
m = L.id == "ID-twi-pretrend-balance"
if m.any() and "Supporting diagnostic" not in L.loc[m, "result"].iloc[0]:
    L.loc[m, "result"] = "Supporting diagnostic; main result is ID-twi-calendar-balance. " + L.loc[m, "result"]
    import csv; L[FIELDS].to_csv(LEDGER, index=False, quoting=csv.QUOTE_MINIMAL)
