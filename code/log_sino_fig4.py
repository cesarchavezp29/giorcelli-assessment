"""Sino-Soviet Figure 4 panel F vs C, vector-level, 2026-12-06. All numbers are computed here from 22_sino_checks/fig4_series.csv."""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from checks import log_finding
df = pd.read_csv("D:/Giorcelli_Audit/22_sino_checks/fig4_series.csv")
dup = int(df.duplicated(["panel", "series", "year"]).sum()); df = df.drop_duplicates(["panel", "series", "year"])
W = df.pivot_table(index="year", columns=["panel", "series"], values="b")
def resid(reg, rs, sd, a, b):
    r = (W[(reg, rs)] - (W[(sd, a)] - W[(sd, b)])).dropna(); return r.abs().max(), r.abs().mean(), int(r.abs().idxmax()), len(r)
A = resid("A", "physical", "C", "physical", "no transfers"); B = resid("B", "know-how", "C", "know-how", "physical")
D = resid("D", "physical", "F", "physical", "no transfers"); E = resid("E", "know-how", "F", "know-how", "physical")
cf = max((W[("C", s)] - W[("F", s)]).abs().max() for s in ["know-how", "physical", "no transfers"])
y = D[2]; dv = W.loc[y, ("D", "physical")]; fp = W.loc[y, ("F", "physical")]; fn = W.loc[y, ("F", "no transfers")]
txt = (f"Output identity holds: max |A - (C_ph - C_none)| {A[0]:.3f} (mean {A[1]:.4f}, {A[3]} years), max |B - (C_kh - C_ph)| {B[0]:.3f} (mean {B[1]:.4f}, {B[3]} years). "
       f"TFPQ identity fails: max |D - (F_ph - F_none)| {D[0]:.3f} at year {y} (D {dv:.3f} vs F_ph {fp:.3f} - F_none {fn:.3f} = {fp - fn:.3f}; mean {D[1]:.4f}, {D[3]} years), "
       f"max |E - (F_kh - F_ph)| {E[0]:.3f} (mean {E[1]:.4f}, {E[3]} years). Panel F's three series equal panel C's within {cf:.3f} at every year. "
       f"The output-side residual is an empirical benchmark for the figure-construction procedure, not an extraction-error bound. Panel E has no markers for years 39-40; "
       f"{dup} duplicate marker(s) at year -1 dropped. Identity exact if C/F are group-specific coefficients of the same regression, approximate if separately estimated")
print(txt)
log_finding({
    "paper": "RES2026_SinoSoviet", "id": "FIG-sino-fig4-F-repeats-C", "category": "4",
    "location": "RES 2026 Figure 4, p. 22: Panel C (single differences, log output) and Panel F (single differences, log TFPQ); Panels A, B, D, E (equation (1) coefficients)",
    "printed": "single differences by group (know-how, physical capital, no transfers) for log output (C) and log TFPQ (F), years -5 to 40",
    "calculation": ("code/sino_fig4_series.py: marker coordinates read from the PDF's vector drawing, y calibrated on ticks 0/.25/.5, x on ticks -5..40, one marker per panel-series-year asserted; "
                    "gamma = additional effect of know-how over physical capital (eq. 1), so B = C_kh - C_ph and A = C_ph - C_none if C reports group-specific coefficients; output: 22_sino_checks/fig4_series.csv, "
                    "fig4_identity.png, fig4_triptych.png; numbers computed by code/log_sino_fig4.py"),
    "result": txt,
    "innocent_explanation": "the graph code plotted single differences of log output again (possibly on the TFPQ estimation sample) under the TFPQ title; if confirmed, a presentation error",
    "resolving_evidence": "the authors' Figure 4 code; TFPQ single differences recomputed from the plant data",
})
