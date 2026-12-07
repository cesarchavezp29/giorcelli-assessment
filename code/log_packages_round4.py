"""Ledger entries after opening openICPSR 113184 (AER 2019) and 167821 (JEH 2023), 2026-12-05.

Evidence: code/aer2019_package_counts.py, code/marshall_package_checks.py and the checks printed in
those scripts' comments. Edits existing rows in place (category, result, resolving_evidence) and adds new rows.
"""
import csv, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from checks import LEDGER, FIELDS, log_finding

NOFIRM = ("not resolvable from openICPSR 113184: the firm-level file data_productivity_program.dta is not posted "
          "(readme: ASC and ASI-IMI are private archives); needs the archives or the author's file")

with open(LEDGER, newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
for r in rows:
    if r["paper"] == "AER2019" and r["id"] in ("T1-plants-sd", "A1-shares-sum", "A1-combined-vs-T1", "T2-plants-sd", "PDF2-A1"):
        r["resolving_evidence"] = NOFIRM
    if r["paper"] == "AER2019" and r["id"] == "T1-apply-share":
        r["result"] += ("; package counts (data_industries_applications) give 804+1,178+1,612 = 3,594 applicants net of the 30 "
                        "rejected, 3,594/6,065 = 0.5926, which rounds to 0.59")
        r["innocent_explanation"] = "the share excludes the 30 rejected applications (confirmed by the package counts)"
    if r["paper"] == "JEH2023_Marshall" and r["id"] == "PDF-M1":
        r["category"] = "4"
        r["result"] = ("[Reclassified 2026-12-05 after opening openICPSR 167821] table_1.log reproduces the printed 863 / 747 / 42 "
                       "(post-1950) and 704 / 667 / 36 (pre-1950). In sum_stat_ind.dta the size classes do not add up to the total "
                       "from 1951 on: tot_es - (<=10 + >10) is nonzero in 4,102 of 4,255 post-1950 cells, 6.0% of establishments in "
                       "1951, 8.0% 1961, 15.3% 1971, 6.8-7.8% 1981-2001, versus -0.2% and +0.2% in 1927 and 1937. The 11 cells "
                       "with a total but no size split move the mean by 0.02 only")
        r["innocent_explanation"] = ("establishments with no employees or unknown size counted in the total but not in either "
                                     "size class in the 1951-2001 censuses")
        r["resolving_evidence"] = "ISTAT industrial census size-class tables 1951-2001 (whether a no-employee class exists)"
    if r["paper"] == "JEH2023_Marshall" and r["id"] == "PDF-M2":
        r["result"] = ("[Confirmed 2026-12-05] projects.dta: the means are over 81 provinces (463/81 = 5.716, 1,765/81 = 21.79, "
                       "306/81 = 3.778, 782/81 = 9.654). table_app_1.do takes the mean with 'sum if keep_regione_2==1' and reports "
                       "the reghdfe N, which drops the two single-province regions as singletons, giving 79")
        r["resolving_evidence"] = "resolved: openICPSR 167821 projects.dta and JEH-21-0104_table_app_1.do"
    if r["paper"] == "EJ2023_FD" and r["id"] == "MP-aid-crosspaper":
        r["result"] += ("; [Update 2026-12-05, openICPSR 167821 opened] no JEH province aid series (reconstruction_grants, all_grants, "
                        "food_drugs, loans in pre_prov.dta, 91 provinces) has a zero, and none is a rescaling of the FD variables "
                        "(top-20 sorted ratios have CV 0.12-0.24); the JEH files carry no province names or ISTAT codes "
                        "(prov_num matches the ISTAT region of the same code in 7 of 91), so a province-by-province match is not possible")
with open(LEDGER, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=FIELDS)
    w.writeheader()
    w.writerows(rows)

log_finding({
    "paper": "AER2019", "id": "PKG-region-N", "category": "4",
    "location": "AER 2019 online appendix p. A6, Table A.1 Observations row and note; openICPSR 113184 data_industries_regions.dta (Figure A.1 panel A)",
    "printed": "A.1 N 2,301 / 1,207 / 1,038 / 556 / 963 (Lombardia, Veneto, Toscana, Campania, Sicilia), sum 6,065",
    "calculation": "code/aer2019_package_counts.py: package regional totals and A.1 means weighted by each set of N",
    "result": ("package counts 2,293 / 1,202 / 1,033 / 553 / 984, sum 6,065 (Sicilia +21, others -3 to -8). With the package N the "
               "A.1 means do not reproduce the Table 1 totals in 4 of 7 variables (employees 47.641 vs 47.67, assets 1,631.87 vs "
               "1,632.59, sales 1,013.21 vs 1,015.63, value added 491.456 vs 491.55); with the printed N all 7 reproduce them, "
               "with the too-close pattern of A1-T1-too-close (exact p 1.07e-6; with package N p = 0.086)"),
    "innocent_explanation": ("the intermediate count file comes from a different data vintage than the tables (the two intermediate "
                             "count files also disagree with each other, PKG-industry-totals), or some variables have missing values "
                             "so the relevant N differ by variable"),
    "resolving_evidence": NOFIRM,
})
log_finding({
    "paper": "AER2019", "id": "PKG-transfer-N", "category": "NULL_RESULT",
    "location": "AER 2019 Table 1 (p. 129) cols 5-8 N and Table 2 (pp. 132-133) N; openICPSR 113184 data_industries_applications.dta",
    "printed": "Table 1 N 809 / 1,190 / 1,625 / 2,441; Table 2 146+658, 233+945, 386+1,226",
    "calculation": "code/aer2019_package_counts.py",
    "result": ("package counts 804 / 1,178 / 1,612 / 2,471 equal the Table 2 totals exactly; Table 1 groups exceed them by 5 / 12 / 13, "
               "total 30, the number of rejected applications in the text (the package puts them under 'did not apply')"),
    "innocent_explanation": "n/a: consistent",
    "resolving_evidence": "resolved",
})
log_finding({
    "paper": "AER2019", "id": "PKG-industry-totals", "category": "5",
    "location": "openICPSR 113184 data_industries_regions.dta vs data_industries_applications.dta (both used for appendix Figure A.1)",
    "printed": "Figure A.1 panels A and B (bar charts, no printed counts)",
    "calculation": "code/aer2019_package_counts.py: industry totals in both files",
    "result": "food, textile, wood, machinery agree (639, 2,732, 877, 1,390); minerals 115 vs 106 and chemicals 312 vs 321 (both files sum to 6,065)",
    "innocent_explanation": "nine firms classified differently in the two exports, or a digit slip in one file",
    "resolving_evidence": NOFIRM,
})
log_finding({
    "paper": "AER2019", "id": "PKG-adoption-N", "category": "5",
    "location": ("AER 2019 online appendix p. A5 Figure A.3 note; openICPSR 113184 data_*_adoption.dta; AER-2017-0619_tableA23.do; "
                 "main text Figure 2 / Table 2 treated N"),
    "printed": "Figure A.3 note: 538 management, 748 technology, 1,082 combined applicants",
    "calculation": "code/aer2019_package_counts.py: treated + comparison firms in the files that draw Figure A.3",
    "result": ("files: management 118+420 = 538 (matches), technology 206+652 = 858 (note 748), combined 362+828 = 1,190 (note 1,082). "
               "Treated firms in the files 118 / 206 / 362 vs Table 2 treated 146 / 233 / 386. The Table A.23 do-file divides by "
               "hard-coded 118 and 321 and issues 'gen perc_firms_*' twice per loop, so it cannot run as posted"),
    "innocent_explanation": ("Figure A.3 keeps firms observed from 5 years before to 15 after treatment (the do-file restricts "
                             "after_treatment to [-5,15]), so N differ from Table 2; the note's 748 and 1,082 may come from another "
                             "draft; A.23 uses only firms with U.S. technical reports"),
    "resolving_evidence": NOFIRM,
})
print("ledger updated")
