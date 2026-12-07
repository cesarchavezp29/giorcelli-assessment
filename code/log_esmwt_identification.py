"""ESMWT (WP Jan 2024): identification-existence checks and RD figure checks, 2026-12-05.

Sources: 1940 Census Vol. IV "Characteristics of the Nonwhite Population by Race" (downloaded to
08_history/census1940/nonwhite/population-nonwhite.pdf, Table 6 p. 34 and Table 8 p. 47); U.S. Office of
Education, Armsby, ESMWT Final Report, Bulletin 1946 No. 9 (08_history/esmwt_final_report_1946.txt);
code/esmwt_rd_digitize.py for the figures.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from checks import log_finding

P = "WP2024_ESMWT"
log_finding({
    "paper": P, "id": "HIST-nonwhite-pool", "category": "2",
    "location": "ESMWT WP Jan 2024 pp. 10-11 (applicants: college graduates working as managers or production supervisors in war facilities, aged 22-31; nonwhite 8 percent of 675,463)",
    "printed": "nonwhite 8 percent of 675,463 applicants = about 54,000; Afro-American 10 percent of 205,933 admitted = about 20,600",
    "calculation": "1940 Census Vol. IV Nonwhite Population by Race, Table 6 p. 34 and Table 8 p. 47 (page images 08_history/census1940/nonwhite/p40_top.png, p53_t8.png)",
    "result": ("the whole 1940 nonwhite population aged 25 and over with 4+ years of college was 87,546 (Negro 80,842), all ages; "
               "nonwhite employed proprietors, managers and officials (non-farm) were 63,380 (Negro 48,154), all ages and education. "
               "54,000 nonwhite college-graduate managers aged 22-31 would be 62 percent of every nonwhite college graduate of any age "
               "and 85 percent of every nonwhite non-farm manager or proprietor. ESMWT Final Report printed p. 46: 25,158 Negro trainees in all "
               "fields over the whole program"),
    "innocent_explanation": "race coded with error in the registries, or the 8 percent refers to another base (e.g., all fields)",
    "resolving_evidence": "the applicant registries (NARA RG 12) or any ESMWT management enrolment count by race",
})
log_finding({
    "paper": P, "id": "HIST-women-employed", "category": "4",
    "location": "ESMWT WP pp. 10-11 (female 15 percent of applicants, all employed managers with 2.61 years tenure in the war facility on average)",
    "printed": "about 101,000 female applicant managers",
    "calculation": "ESMWT Final Report (Armsby 1946) printed pp. 46-47 (page image 12_identification/report_p56.png)",
    "result": ("the report counts 282,235 women trainees (about one-sixth of all trainees) in all fields over six years and states that most of them had not been "
               "previously employed and that ESMWT jobs were not the kind women had customarily filled; the paper requires every "
               "female applicant to be an employed manager or production supervisor with a degree"),
    "innocent_explanation": "management courses may have drawn a different, employed group of women than engineering and science courses",
    "resolving_evidence": "ESMWT management enrolment by sex and employment status",
})
log_finding({
    "paper": P, "id": "HIST-wmc-anachronism", "category": "2",
    "location": "ESMWT WP p. 10 and fn 4 ('as determined by the regional Manpower Commission (ESMWT Administration, 1941)'); applications from July 1941; Figure A.1 'Manpower Commission Regions'",
    "printed": "eligibility determined by the regional Manpower Commission from July 1941",
    "calculation": "ESMWT Final Report (Armsby 1946) pp. 28-29 and table of contents",
    "result": ("the program was named ESMDT in 1941-42 and became ESMWT only in July 1942; the War Manpower Commission was created by "
               "executive order in 1942 and named ESMWT part of its Bureau of Training in December 1942, when ESMWT regions were "
               "revised to fit the 12 WMC regions. No Manpower Commission could classify applicants from July 1941 to 1942, and "
               "'ESMWT Administration, 1941' names a program that did not yet exist under that name"),
    "innocent_explanation": "loose wording for the Office of Education regional advisers of ESMDT, and a citation year referring to the program family",
    "resolving_evidence": "the cited 'ESMWT Administration, 1941' document",
})
log_finding({
    "paper": P, "id": "HIST-mgmt-budget-1941", "category": "4",
    "location": "ESMWT WP p. 11 (675,463 applicants July 1941 - January 1945)",
    "printed": "applications to the management component from July 1941",
    "calculation": "ESMWT Final Report (Armsby 1946), section on the 1941-42 ESMDT program: Public Law 166, 77th Congress, approved July 1, 1941",
    "result": ("of the $17.5 million appropriated for 1941-42 the Bureau of the Budget allocated $500,000 (2.9 percent) to training "
               "production supervisors; course length was most commonly 12-16 weeks. A management component of that size in its "
               "first year is hard to reconcile with a centrally scored applicant pool of the size implied"),
    "innocent_explanation": "funds were later transferred between fields (the report says so), and applicants need not be funded",
    "resolving_evidence": "ESMDT 1941-42 enrolment in production supervision courses",
})
log_finding({
    "paper": P, "id": "HIST-mba-1930s", "category": "3",
    "location": "ESMWT WP p. 22 (Section 5.4): commencement books of the 25 business schools, 1930-1939",
    "printed": "5,139 MBAs, of whom 25 nonwhite and 39 female",
    "calculation": "none possible: commencement programs list names and degrees, not race",
    "result": "how race was assigned is not described; the count cannot be checked from the cited source type",
    "innocent_explanation": "race inferred from other records (yearbook photographs, alumni files)",
    "resolving_evidence": "the coding protocol and the commencement books",
})
log_finding({
    "paper": P, "id": "RD-fig-se", "category": "4",
    "location": "ESMWT WP Figures 4 (p. 41) and 5 (p. 42), 10 panels, gamma coefficient and SE printed in each panel",
    "printed": "e.g. Promotion 0.256 (0.078), Top executive 0.037 (0.009), Owner 0.109 (0.029)",
    "calculation": "code/esmwt_rd_digitize.py: digitized bin means (88-97 of 100 bins per side recovered), linear fit per side, SE of the intercept difference from the bin scatter (bins are the clusters)",
    "result": ("the plotted jumps match the printed gammas (Promotion 0.252 vs 0.256, Top executive 0.040 vs 0.037, Owner 0.112 vs 0.109), "
               "but the printed SEs are 2.7 to 16.4 times the SE the plotted bins support (Promotion 0.078 vs 0.0048, Top executive "
               "0.009 vs 0.0007, Owner 0.029 vs 0.0026). With residual SDs of 0.002-0.03 across 100 bins per side no bandwidth of at "
               "least 10 bins gives the printed SEs"),
    "innocent_explanation": "the printed SEs come from a different specification or clustering than the notes state",
    "resolving_evidence": "the estimation code and data",
})
log_finding({
    "paper": P, "id": "RD-fig-underdispersion", "category": "1",
    "location": "ESMWT WP Figure 4 panels D (Top executive) and E (CEO), Figure 5 panel E (SBIC), right of the threshold; notes: 'Average manager career outcomes by decimal-point entry exam score bins'",
    "printed": "binned means of 0/1 outcomes; 421,794 managers within 10 points; 675,463 applicants in total",
    "calculation": ("code/esmwt_rd_digitize.py: residual variance of digitized bin means around the side-specific line divided by the "
                    "binomial variance p(1-p)/n_bin, with n_bin set to ALL applicants in the 0.1-point bin (the most favourable case)"),
    "result": ("bin means scatter less than binomial sampling permits: variance ratio 0.15 (Top executive, chi2 lower-tail P = 1e-21), "
               "0.41 (CEO, P = 2e-7), 0.37 (SBIC, P = 6e-9); right of the cutoff all 10 panels have ratio below 1 (0.15-0.86) while "
               "left of the cutoff all 10 are above 1 (1.8-12.7), and the residual SD is nearly equal on both sides of each panel although "
               "the right side has up to 2.7 times fewer applicants per bin. Averages of binary outcomes over the stated bins cannot "
               "be this smooth"),
    "innocent_explanation": "the plotted points are not raw bin averages (e.g. smoothed or model-predicted values), contrary to the notes",
    "resolving_evidence": "the plotting code and the bin-level data",
})
# extend RD-N-normal with the density figures
import csv
from checks import LEDGER, FIELDS
rows = list(csv.DictReader(open(LEDGER, newline="", encoding="utf-8")))
for r in rows:
    if r["paper"] == P and r["id"] == "RD-N-normal" and "Figure 1" not in r["result"]:
        r["result"] += ("; [Added 2026-12-05] the density in Figure 1 (p. 38) and Figure A.2 (p. A2) follows the same fitted truncated "
                        "normal: per 0.1-point bin 0.00352 at 70, 0.00393 at the mode, 0.00348 at the cutoff, 0.00131 at 90 (plotted about "
                        "0.0035, 0.004, 0.0036, 0.0013), and the normal predicts 419,711 managers within 10 points against 421,794 in the notes")
with open(LEDGER, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=FIELDS); w.writeheader(); w.writerows(rows)
print("logged")
