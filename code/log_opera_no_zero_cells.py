"""Log the absence of zero state-years in the opera panel (2026-12-06)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from checks import log_finding
log_finding({
    "paper": "JPE2020_Opera", "id": "PANEL-no-zero-cells", "category": "4",
    "location": "Intermediate Data/operas_1781_1820.dta (Table 3 sample, 320 state-years); Raw Data/operas_raw_data.dta",
    "printed": "pre-period mean 1.406 premieres per state-year, minimum 1",
    "calculation": "distribution of state-year counts; Corago melodramma premieres for the same cells (code/opera_corago_reconstruction.py)",
    "result": ("not one of the 320 state-years has zero premieres. The Duchy of Modena has exactly one premiere in each of 40 years "
               "(41 raw records, one per year 1781-1821); Tuscany exactly one in each of the 20 pre-period years; Lombardy exactly one "
               "in 19 of 20 pre-period years. Under a Poisson with mean 1, forty straight years of exactly one has probability 4e-18. "
               "Corago shows no premiere in Modena in 70 percent of these years and in Parma in 32 percent"),
    "innocent_explanation": "the authors kept one record per state-year by design, which the paper does not describe",
    "resolving_evidence": "the source list for the small states and the rule used to build the raw file",
})
print("ok")
