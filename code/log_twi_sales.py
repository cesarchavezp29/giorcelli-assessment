"""Log TWI sales checks on the public JPE replication data (code/twi_sales_checks.py), 2026-12-06."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from checks import log_finding
log_finding({
    "paper": "JPE2022_TWI", "id": "PKG-no-nominal-falls", "category": "1",
    "location": "JPE replication package 20200781, datasets/war_variables.dta, annual_sales_book (nominal), 1940-1950; Figure 3 Panel A (log sales event study)",
    "printed": "firm-level annual sales from financial statements (Moody's) for 11,575 applicant firms",
    "calculation": "code/twi_sales_checks.py T1b-T1c: count of firm-years with a fall in nominal book sales, by year and treatment status (outputs 18_twi_checks/T1c_nominal_decline_counts.csv)",
    "result": ("treated firms after their training year: 0 nominal sales falls in 31,003 firm-years (1941-1949), while never-treated "
               "firms fall in 692-3,391 of about 5,000-5,500 per year (e.g. 1,146 in 1945, 1,275 in 1946). In 1941 and 1943 not one of "
               "the 11,575 firms in the sample has a nominal fall. In 1942 and 1944 about 55-61 percent of untreated and pre-treatment "
               "firms fall together. The deflator is a single number per year, so these patterns are in the nominal series. For the "
               "five firms whose Moody's sales Baek transcribed, 31 of 94 firm-years (33 percent) show nominal falls in 1936-1960, "
               "against 4 of 50 for the same ids in the replication data. A population of real firms in 1945-46 reconversion "
               "with no sales falls after treatment is not compatible with firm accounting data"),
    "innocent_explanation": "sales in the public file were smoothed, imputed or modified for confidentiality (the readme would have to say so); or the variable is not the reported sales",
    "resolving_evidence": "the authors' data-construction code and the Moody's pages for a random sample of treated firms",
})
log_finding({
    "paper": "JPE2022_TWI", "id": "PKG-lockstep-growth", "category": "4",
    "location": "JPE replication package, app_main_outcomes_yearly.dta, annual_sales (2020 USD), 1935-1955",
    "printed": "firm-level sales",
    "calculation": "code/twi_sales_checks.py T1 and T2: share of firms with real sales falls by year; pairwise correlation of annual log growth, 400 random firms per group (seed 20261206)",
    "result": ("the yearly share of firms with a real sales fall is close to 0 or 1 in most years (never treated: 1.000 in 1938, 1942, 1944, "
               "1947, 1952, and 0.000-0.006 in 1939, 1941, 1943, 1950). Mean pairwise growth correlation 0.92 among treated firms and "
               "0.87 (median 0.99) among never-treated firms. Firms in different industries move almost identically"),
    "innocent_explanation": "a common series dominates because sales were interpolated between sparse observations",
    "resolving_evidence": "documentation of how annual sales were collected and any interpolation",
})
print("ok")
