"""Marshall Plan (JEH 2023) Cantoni-pattern test, 2026-12-06.
Package items re-run by the auditor (projects.dta, pre_prov.dta). Statute and MSA-table items come from the research agent's report
21_marshall_pattern/marshall_pattern_audit.md (sources saved in 21_marshall_pattern/src, scripts diag_*.py); logged cat 3 until the
auditor re-reads the cited pages, except where the agent's category rests only on package arithmetic.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from checks import log_finding
A = "21_marshall_pattern/marshall_pattern_audit.md"
log_finding({
    "paper": "JEH2023_Marshall", "id": "PKG-mp-share-regularity", "category": "4",
    "location": "JEH 83(2) p. 513 and Table 3: average province used 52% of ERP grants for transportation, 32% public buildings, 15% sanitation; package projects.dta",
    "printed": "province shares of grants by use",
    "calculation": "projects.dta (92 provinces): share_transportation, share_public, share_hygienic; count share n_projects_transp / n_projects",
    "result": ("share_transportation takes only the values 0.50, 0.51, 0.52, 0.53, 0.54, 0.55 in 91 of 92 provinces (counts 15/17/14/15/17/13) plus one 0.64; "
               "share_public and share_hygienic are whole percents in 90 of 92; the three sum to exactly 1 in all 92. The transport grant share is uncorrelated "
               "with the province's share of transport projects (r = -0.03; count share ranges 0.08-0.83). Twelve provinces have a 'share of new projects' "
               "above 1 (max 1.12). Shares summed from project-level costs would not be confined to six whole-percent values"),
    "innocent_explanation": "shares rounded to whole percents before release; transport share measured on a different base from project counts",
    "resolving_evidence": "project-level cost file behind projects.dta",
})
log_finding({
    "paper": "JEH2023_Marshall", "id": "PKG-mp-project-count", "category": "3",
    "location": "JEH 2023 text: 14,912 ERP projects; package projects.dta",
    "printed": "14,912 projects",
    "calculation": "sum of n_projects over 92 provinces in projects.dta",
    "result": "6,778 projects (3,142 transport), 45.5% of the printed count; the 14,912 figure is not reproduced anywhere in the package",
    "innocent_explanation": "the package may keep only projects with cost data or a subset of years",
    "resolving_evidence": "definition of the 14,912 count; full project list",
})
log_finding({
    "paper": "JEH2023_Marshall", "id": "HIST-mp-allocation-law", "category": "3",
    "location": "JEH 2023 pp. 506-508 and fn. 5: ECA approved projects one by one and transferred grant money; no reconstruction aid before the Marshall Plan",
    "printed": "ECA project-by-project grants; no pre-ERP reconstruction aid",
    "calculation": f"{A}: ECA Act 1948 sec. 115(b)(6); Law 508/1949; Law 55/1950; D.Lgs.C.P.S. 877/1947; Sliger (1950) pp. 96-97; MSA Second Report to Congress (June 1952) Tables C-1, C-3, C-8, C-11, C-12 (read by research agent)",
    "result": ("Agent reports: grant goods generated lira counterpart deposits used for purposes 'agreed to between such country and the Administrator'; Italian laws "
               "assigned the lire (Law 508/1949: 16.8 bn lire for the South by the Minister of Transport; Law 55/1950 covering a 1947 railway appropriation); "
               "D.Lgs.C.P.S. 877/1947 authorized 165 bn lire for railway reconstruction before the ERP; MSA Table C-11 lists $173.2 M of pre-ERP aid deposits for Italy; "
               "the paper's 74% equals the grant-financed commodity share (1,059.1 / 1,437.9); loans 6.6% officially vs 2% printed. Package transport grants "
               "($430.0 M deflated) exceed MSA Table C-12 counterpart approvals for transportation and communication 1948-June 1952 ($348.9 M)"),
    "innocent_explanation": "the paper simplifies the counterpart-fund mechanism; its grants may include funds outside the counterpart account",
    "resolving_evidence": "auditor re-read of the statutes and MSA tables in 21_marshall_pattern/src; ACS CIR-ERP quarterly programmes",
})
log_finding({
    "paper": "JEH2023_Marshall", "id": "PKG-mp-grants-track-damage", "category": "4",
    "location": "package pre_prov.dta: ERP grants and war damages by province",
    "printed": "bombing as instrument for grants; no allocation formula claimed",
    "calculation": f"{A}, diag_regularity.py",
    "result": ("Agent reports grants between 1.7 and 2.2 times damages in 95% of provinces (r = 0.87), two provinces at about 0.20 (possible tenfold slips), "
               "and unusable-road shares that are whole numbers from 65 to 80, uncorrelated with bombing. No source describes a proportional rule"),
    "innocent_explanation": "allocations followed damage assessments closely; damages measured from the same records as grants",
    "resolving_evidence": "province allocation records (ACS CIR-ERP)",
})
