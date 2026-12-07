"""Log TWI do-file review and exit-path check (2026-12-06)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from checks import log_finding
log_finding({
    "paper": "JPE2022_TWI", "id": "PKG-growth-before-exit", "category": "4",
    "location": "war_variables.dta, annual_sales_book, firms whose sales end before 1950",
    "printed": "90 percent of trained firms survive 10 years, 64 percent of untrained (p. 1648, fig. A3A)",
    "calculation": "code/twi_sales_checks.py T4: nominal growth in the three years before the last year with sales",
    "result": ("60 trained firms close after training. In their last three years: 0 falls in 180 firm-years, mean nominal growth 11.4 "
               "percent a year. The 710 untrained firms that close fall in 1,041 of 2,130 firm-years (mean growth 1.3 percent). Firms "
               "that close with sales rising every year up to closure are hard to reconcile with accounting data"),
    "innocent_explanation": "closures by merger or acquisition of growing firms",
    "resolving_evidence": "reason for exit of the 60 firms in Moody's",
})
log_finding({
    "paper": "JPE2022_TWI", "id": "CODE-review-dofiles", "category": "NULL_RESULT",
    "location": "JPE package do_files (42 files, 5,822 lines): figure3, tables 1-5 read in full, the rest scanned",
    "printed": "event-study and DiD estimates",
    "calculation": "reading plus data checks: treat_post_k equals treatment_full x post_k in 100 percent of rows; post_k equals event time k-6; time runs -5 to 10 for every firm; post-exit rows carry no sales; the 6 merges are m:1 on id with keep(1 3); no nocon, no hard-coded coefficients",
    "result": ("no coding error found in the estimation code. The gap is upstream: the package contains no code that builds annual sales "
               "from Moody's, deflates them, or estimates TFPR (no prodest, acfest or levpet call), so the series behind every result "
               "cannot be audited from the package. Event studies absorb application window, application day and county-sector-year "
               "but not firm fixed effects, a design choice the paper states. Figure 3 hard-codes the y-axis at -0.05 to 0.25 after "
               "computing data-driven limits it never uses (cosmetic)"),
    "innocent_explanation": "n/a", "resolving_evidence": "the data-construction code",
})
print("ok")
