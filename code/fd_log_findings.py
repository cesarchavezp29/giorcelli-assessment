"""Log FD (Bianchi, Giorcelli, Martino, EJ 2023) findings."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from checks import log_finding
P = "EJ2023_FD"
log_finding({"paper": P, "id": "T2-coef-version", "category": "5",
    "location": "EJ 2023, Table 2 (balance), one coefficient; package output table_3.xls",
    "printed": "-2.450", "calculation": "Stata rerun of the package (06_FD/work/run_tables.do)",
    "result": "package gives -2.454; all other Table 2 numbers reproduce exactly",
    "innocent_explanation": "table edited by hand or produced with an earlier data vintage",
    "resolving_evidence": "none needed"})
log_finding({"paper": P, "id": "T3-col4-panelB", "category": "5",
    "location": "EJ 2023, Table 3 (Trends before the LPT), Panel B, column 4 (Spending per capita)",
    "printed": "Near targets x 1990: 41.927 (52.222); x 1991: -10.050 (54.871); Obs. 6,988",
    "calculation": "code/fd_compare_tables.py: 138 of 144 printed numbers in Table 3 match the rerun",
    "result": "package gives 50.732 (50.275), -13.772 (49.586), Obs. 7,007. The other 9 columns match exactly. Insignificant in both versions",
    "innocent_explanation": "column estimated on a slightly different sample (19 observations) in the published version",
    "resolving_evidence": "authors' log of the published run"})
log_finding({"paper": P, "id": "MP-aid-crosspaper", "category": "3",
    "location": "EJ 2023 Online Appendix Figure A14 controls (marshall_plan_aid_total/private/buildings in census_8mila.dta) vs Bianchi & Giorcelli JEH 2023 (91 provinces of 1951/52, pp. 2, 9)",
    "printed": "FD variables labelled 'MP aid at prov level', no units",
    "calculation": "code/fd_marshall_crosscheck.py: constant within each of 110 current provinces; sum 13,169,043; 19 provinces created after 1951 carry their own values (5.4% of total); total = 0 for Brindisi (74, a 1951 province), Biella (96), Fermo (109); private and buildings = 0 in 44 provinces",
    "result": "allocation to post-1951 provinces and the zero for Brindisi cannot be checked against the JEH data (openICPSR 167821 not accessed); units undocumented",
    "innocent_explanation": "aid geocoded by project location and re-aggregated to current provinces; Brindisi projects possibly coded under a neighboring province",
    "resolving_evidence": "openICPSR 167821 province-level ERP file; ECA Italy country reports"})
log_finding({"paper": P, "id": "census-anchor", "category": "NULL_RESULT",
    "location": "census_8mila.dta municipal populations 1951-2011",
    "printed": "-", "calculation": "code/fd_census_anchor.py vs ISTAT 'Popolazione legale' 2011, Prospetto 1",
    "result": "2011 national total exact; 1951-2001 within -0.03% to -0.36% (later municipalities); 21 municipalities with identical 2001/2011 populations, matching the ISTAT footnote",
    "innocent_explanation": "-", "resolving_evidence": "-"})
log_finding({"paper": P, "id": "reproduction", "category": "NULL_RESULT",
    "location": "EJ 2023 Tables 1, 2, 4, 5 and appendix tables A1-A11",
    "printed": "-", "calculation": "Stata 17 rerun of the replication package (public data; INPS tables not reproducible)",
    "result": "Table 1 exact; Table 2 exact except one cell; Table 4 78/78 numbers; Table 5 all coefficients, N and R2, and all SEs except the nursery-pupils row (printed 0.746 and 0.775, package code 0.637 and 0.766; clustering by target-matched pair reproduces the printed values, see IDRES-fd-T5-nursery-SE; corrected 2026-12-06) (outcome means/SDs not exported by the code); balance p-values approximately uniform",
    "innocent_explanation": "-", "resolving_evidence": "-"})
print("ok")
