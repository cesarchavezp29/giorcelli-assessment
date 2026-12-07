"""Log verified agent PDF findings (re-categorized after visual check) and ESMWT historical findings."""
import csv, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from checks import log_finding
# Rows reclassified later by other scripts or by review must not be rewritten from this file (found on 2026-12-06, when a rerun
# reverted five of them; they were restored from the previous ledger). They are skipped here.
_SKIP = {"PDF-S2", "PDF-M1", "PDF-M2", "PDF-T2", "PDF-T6"}
_log = log_finding
def log_finding(d):
    if d.get("id") in _SKIP:
        return
    return _log(d)
sys.stdout.reconfigure(encoding="utf-8")

PAPER = {"ESMWT": "WP2024_ESMWT", "TWI": "JPE2022_TWI", "STEM": "JEEA2020_STEM", "MARSHALL": "JEH2023_Marshall"}
# Re-categorization after own check of the rendered pages:
#  E4: keep only Econ&Business (.49/.51); A.33 is section-level averages, so Manufacturing SD .41 < binary .44 is feasible
#  E5: same 205,933 people, section sizes 37-42 (A.3) -> weighting cannot produce the gaps -> cat 1
#  E6: p-values could come from university-clustered SEs (218 clusters) -> cat 4
#  E8: SD .49 for p=.45/.54 is truncation (.497) -> cat 5
RECAT = {("ESMWT", "E5"): "1", ("ESMWT", "E6"): "4", ("ESMWT", "E8"): "5"}
INNOCENT = {
    "E1": "columns 5 and 6 transposed and/or mis-pasted cells", "E2": "min/max taken from a trimmed or percentile column",
    "E3": "SD and max computed on different variables or samples", "E4": "typo in SD",
    "E5": "different data vintages for the two tables", "E6": "p-values from regressions with clustered SEs not stated in the note",
    "E7": "p-values from regressions with clustered SEs", "E8": "truncation instead of rounding", "E9": "editing slips",
    "T1": "typo in max or SD", "T2": "typo (14 or 24)", "T3": "variable normalized or mislabeled", "T4": "editing slips",
    "T5": "loose wording", "T6": "p-values from FE regressions", "T7": "panels share regressors",
    "S1": "note not updated after specification change", "S2": "missing values in the enrolled variable or typo",
    "S3": "clustered SEs", "M1": "size breakdown available for fewer census years than the firm total",
    "M2": "means computed on the 81-province sample", "M3": "editing slips",
}
RESOLVE = {
    "ESMWT": "author's microdata (no replication package; WP) and the NARA RG 12.5.8 series cited",
    "TWI": "JPE replication package (publisher supplement, not downloadable without login)",
    "STEM": "JEEA replication package",
    "MARSHALL": "openICPSR 167821",
}
n = 0
for r in csv.DictReader(open("07_pdf_checks/agent_findings.csv", encoding="utf8")):
    cat = RECAT.get((r["paper"], r["id"]), r["category"])
    printed = r["printed"]
    if (r["paper"], r["id"]) == ("ESMWT", "E4"):
        printed = "Economics and Business mean .49, SD .51 (Panel A)"
        r["calculation_result"] = "variable in [0,1]: max SD .5 < .505 (lowest value rounding to .51). Manufacturing row dropped: section averages are not binary"
    log_finding({"paper": PAPER[r["paper"]], "id": "PDF-" + r["id"], "category": cat, "location": r["location"],
                 "printed": printed, "calculation": "code/agent_*.py; page image " + r["png"],
                 "result": r["calculation_result"], "innocent_explanation": INNOCENT.get(r["id"], ""),
                 "resolving_evidence": RESOLVE[r["paper"]]})
    n += 1
print("agent rows logged", n)

H = "WP2024_ESMWT"
log_finding({"paper": H, "id": "HIST-admission-rule", "category": "3",
    "location": "ESMWT WP (Jan 2024) p.2 and p.8: 'The ESMWT established that the exam grade should be expressed in hundred points and that only applicants who score above 80 points were admitted'",
    "printed": "central ESMWT entry exam, 100-point scale, 80-point admission cutoff",
    "calculation": "U.S. Office of Education, 'Answers to Questions Pertaining to ESMWT, 1944-45' (archive.org answers-to-questions-pertaining-to-esmwt-1944-45), Q18: 'Each institution is responsible for the selection of persons to be admitted to its courses, subject to ... the prerequisites stated in its approved proposals'; Q19: high-school graduation is the minimum. Armsby (1946) Final Report, Bulletin 1946 No. 9: selection and admission 'vested in the engineering colleges, but high-school graduation should be considered the minimum prerequisite'",
    "result": "official program documents assign selection to each institution under course-specific prerequisites and describe no program-wide scored entry exam. OCR of the 1946 report contains no entrance-exam passage (OCR quality is poor, so absence is not conclusive). Institution-level selection and a common minimum score are not logically incompatible, so the documents do not corroborate the program-wide scored examination and cutoff and do not show that it could not have existed. [Reclassified 2 -> 3 on 2026-12-06: the existence of the universal scored examination is unverified; category 2 is kept for the specific contradicted statements in HIST-quote-comprehensive, HIST-wmc-anachronism and HIST-course-vs-end]",
    "innocent_explanation": "institutions may have run their own scored exams, or a later directive not contained in these two documents set a common rule",
    "resolving_evidence": "NARA RG 12.5.8 issuances/course plans 1941-45: any directive on entrance examinations; sample of trainee registration forms"})
log_finding({"paper": H, "id": "HIST-quote-comprehensive", "category": "2",
    "location": "ESMWT WP p.2 (also p.13): ESMWT courses 'lasted 18 months and offered \"a comprehensive business education to organize, coordinate and supervise production within and across plants\" (Armsby, 1946)'",
    "printed": "quotation attributed to Armsby (1946); 18-month duration",
    "calculation": "Armsby (1946) Final Report, printed p.3 (PDF p.13), Chapter I, 'Specific training for specific needs': 'The program was not intended to provide complete engineering, scientific, or business education ... but rather to give specific, intensive training to meet specific and definitely determined needs of defense and war industries.' Quoted phrase and '18 months' not found in OCR text (08_history/esmwt_final_report_1946.txt)",
    "result": "the cited source states the opposite characterization; the quotation could not be located",
    "innocent_explanation": "quotation from a different document (e.g., a single university's course catalog) attributed to the final report",
    "resolving_evidence": "page-by-page reading of the 158-page report (scan has no reliable text layer); author's page reference"})
log_finding({"paper": H, "id": "HIST-black-trainees", "category": "4",
    "location": "ESMWT WP p.43 Table 1 col 5 (Afro-American .10 of 205,933 admitted); p.97 Table note (20,595 nonwhite admitted managers)",
    "printed": "about 20,600 admitted Afro-American managers in the management component",
    "calculation": "Armsby (1946) printed p.46: 'The total number of Negroes trained in the program was 25,158' (all fields, all years, enrollments incl. re-enrollments). Table I p.45: production supervision = 22% of 1,795,716 enrollments",
    "result": "the paper implies >=78% (19,560/25,158 at the lower rounding bound .095) of all Black ESMWT trainees were in management courses, against a 22% management share overall. Possible but strongly at odds with the official breakdown",
    "innocent_explanation": "'Afro-American' coded differently from the report's 'Negroes', or the official count is incomplete",
    "resolving_evidence": "Opening Enrollment Reports (counts of female, Negro and veteran trainees by section) in NARA RG 12.5.8"})
log_finding({"paper": H, "id": "HIST-census-college", "category": "4",
    "location": "ESMWT WP p.43 Table 1: 675,463 applicants, age 22-31, education min 16 years, degree shares Econ+STEM+Other = 1.00, male .85",
    "printed": "every applicant a college graduate aged 22-31",
    "calculation": "Census Bureau Table A-1 (hst_attain01.xlsx), 1940: persons 25-34 with 4+ years of college = 1,288k (male 744k, female 544k). Male applicants .85*675,463 = 574k = 77% of the 1940 male stock aged 25-34. 1944 ESMWT rules required only high-school graduation (Q19)",
    "result": "applicant pool equals roughly half of all U.S. college graduates of that generation and three quarters of the men, during full mobilization, and contains no non-graduates although the program admitted high-school graduates",
    "innocent_explanation": "sample restricted to the management component, which may have required a degree; cohorts not exactly aligned with the 1940 age band",
    "resolving_evidence": "single-year-of-age 1940 census tabulation; course prerequisites for management courses in RG 12.5.8"})
log_finding({"paper": H, "id": "HIST-nara-series", "category": "3",
    "location": "ESMWT WP p.98 (Appendix B): individual registries for 675,463 applicants incl. rejected ones, from NARA RG 12.5.8",
    "printed": "registries with name, birth, CV, exam score for all applicants",
    "calculation": "NARA Guide to Federal Records, RG 12.5.8 lists 'Reports, correspondence, course plans, historical files, and financial records, 1940-45'. Armsby (1946) describes registration forms of enrolled trainees sent to Washington; nothing on records of rejected applicants",
    "result": "series exists; the catalog description does not list individual applicant registries. Existence of records for 469,530 rejected applicants cannot be confirmed from catalogs",
    "innocent_explanation": "catalog descriptions are summary-level; registries may be filed under 'historical files' or held at universities",
    "resolving_evidence": "NARA College Park: RG 12 entry list (PI inventory) for ESMWT, box count and folder titles"})
print("history rows logged")
