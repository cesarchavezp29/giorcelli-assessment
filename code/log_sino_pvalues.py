"""Sino-Soviet Table 2 p-values, 2026-12-06 (code/sino_table2_pvalues.py, 22_sino_checks/T2_pvalues.csv)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from checks import log_finding
log_finding({
    "paper": "RES2026_SinoSoviet", "id": "T2-sino-pvalues", "category": "4",
    "location": "RES 2026 Table 2 p. 19, columns 4-6 (p-values for mean equality 1-2, 2-3, all), N = 98 / 91 / 115",
    "printed": "45 p-values, from 0.254 to 0.853",
    "calculation": ("iid Welch z-tests and one-way ANOVA from printed means, SDs and N, with rounding bounds on means (code/sino_table2_pvalues.py). "
                    "KS test of the 45 printed p-values against U(0,1)"),
    "result": ("All 45 printed p-values lie in [0.254, 0.853]; KS against uniform p = 1.6e-8. Several printed p-values are far below the iid values the printed "
               "moments imply, which clustering (it inflates SEs) cannot produce: expected equipment value 1-2 iid p 0.959 vs printed 0.506 (needs SE 13x smaller), "
               "2-3 iid 0.920 vs 0.496; capital stock 0.822 vs 0.608 and 0.838 vs 0.624; unskilled workers 0.863 vs 0.489; joint test equipment value 0.987 vs 0.572. "
               "Others go the other way (pig iron 1-2 iid 0.027 vs printed 0.254, would need SE inflation 1.9x). Convergent with a public post by K. Tadepalli "
               "(X, 2 Dec 2026) listing 'inconsistent p-values in the balance table', read after this check was designed"),
    "innocent_explanation": "tests from regressions with fixed effects or controls not stated in the notes, on a sample different from the printed moments",
    "resolving_evidence": "the balancing-test code and data (package holds synthetic data only)",
})
