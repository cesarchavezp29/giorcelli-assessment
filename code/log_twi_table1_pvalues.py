"""TWI Table 1 p-value recomputation, 2026-12-06."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from checks import log_finding
log_finding({
    "paper": "JPE2022_TWI", "id": "T1-twi-pvalues-all", "category": "NULL_RESULT",
    "location": "JPE 2022 Table 1 (pp. 1646-1647), col. 7 p-values, 25 variables",
    "printed": "p-values of trained vs nontrained mean differences (6,056 vs 5,519 firms)",
    "calculation": "code/twi_table1_pvalues.py: two-sample z from printed pooled SD and group means, rounding intervals for means and SD; KS test of uniformity",
    "result": ("21 of 25 printed p-values lie inside the unadjusted IID range after rounding. Employees (.686 vs lower end .692) and Sales (.444 vs .452) sit marginally below it, "
               "a gap a fixed-effects or clustered specification can produce; No./Value of contracts (.719 vs .837, .507 vs .631) already logged (PDF-T6). The 25 p-values are "
               "not concentrated (exploratory KS assuming independence: D .174, p .39), unlike Sino-Soviet Table 2 (KS p 1.6e-8) and AER 2019 Table 2 (p ~1e-4)"),
    "innocent_explanation": "-",
    "resolving_evidence": "-",
})
