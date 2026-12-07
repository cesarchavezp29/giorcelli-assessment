"""Log opera code error (nocon with two FE sets) and the Corago reconstruction result (2026-12-06)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from checks import log_finding
log_finding({
    "paper": "JPE2020_Opera", "id": "CODE-nocon-two-fe", "category": "5",
    "location": "Dofiles/GM20_state_level_analysis.do line 174 and 41 other regressions: reg ... i.state1 i.year ..., nocon robust",
    "printed": "Table 3 col 1: 2.201 (0.404)",
    "calculation": "code/opera_corago_reestimate.py and an inline check: same data, OLS with a constant vs Stata's nocon (which drops one level of each factor and the constant, forcing the Modena-1781 cell to zero)",
    "result": "with a constant (the intended two-way FE model) 2.242 (0.404); as written 2.201 (0.404). A specification error in the code, small, and it lowers the estimate, so it does not favor the paper",
    "innocent_explanation": "a habit carried over from specifications with a full set of dummies",
    "resolving_evidence": "none needed, the fix is mechanical",
})
log_finding({
    "paper": "JPE2020_Opera", "id": "RECON-corago-table3", "category": "NULL_RESULT",
    "location": "Table 3 cols 1 and 5, state-year counts rebuilt from Corago (prima assoluta, melodramma, 1781-1820), protocol 17_opera_reconstruction/PROTOCOL.md",
    "printed": "OLS 2.201, Poisson 0.627 on 657 premieres",
    "calculation": "code/opera_corago_reconstruction.py and code/opera_corago_reestimate.py",
    "result": ("Corago lists 2,083 premieres in the eight states (paper 657; Naples 498 vs 127, Venice 458 vs 73, but Bergamo 8 vs 52, "
               "Modena 12 vs 26, Reggio 4 vs 14). With Corago counts: OLS 2.825 (0.973), Poisson 0.465 (0.105). The sign and "
               "significance survive. Relative to the treated pre-period mean the effect falls from 142 percent (2.24/1.58) to 31 "
               "percent (2.83/9.23), and the Poisson effect from 87 to 59 percent"),
    "innocent_explanation": "the paper used a different source (narrower coverage) for its counts",
    "resolving_evidence": "the paper's source list record by record (80-record validation pending)",
})
print("ok")
