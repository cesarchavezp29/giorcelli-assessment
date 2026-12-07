"""TWI (JPE 2022) round 7, archival cell C4 and plant surveys, 2026-12-06.

Sources read directly by the auditor: NARA Guide to Federal Records, RG 211 (08_history/nara_rg211.html); The Training Within
Industry Report 1940-1945 (Dooley 1945; 08_history/secondary/twi_report_1945_full.txt, PDF page markers <<<Pn>>>); the paper and
appendix text (downloads/pkg_twi_jpe/719277.txt lines 470-520, appendix.txt lines 5005-5045); the package file survey_data.dta.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from checks import log_finding

log_finding({
    "paper": "JPE2022_TWI", "id": "ARCH-twi-pdr-series", "category": "3",
    "location": "Appendix (supplement) p. 'Data': applicant list from 'monthly program development reports' in NARA RG 211; text p. 1640",
    "printed": "11,575 applications with application date, district and subdistrict, training status, J-modules and year of each module; list of 48,424 instructors with name, prior employment, full/part time, module, subdistrict",
    "calculation": "NARA Guide RG 211 sec. 211.22.3-211.22.4 read in full; Dooley (1945) searched for 'program development', 'monthly', 'report'",
    "result": ("The series exists: 211.22.3 lists 'Records of assistant directors, including general correspondence; program development "
               "reports' (1941-45). The Guide does not describe their content and lists no applicant files, service registers or instructor "
               "rosters for TWIS. In Dooley (1945) 'Program Development' is the name of TWI's fourth program, an institute for in-plant training "
               "directors (1,820 certified, PDF p. 136; 2,347 men from 1,027 companies), and the results forms carry a P.D. box next to J.I., "
               "J.M. and J.R. (PDF pp. 103-104). So 'program development reports' may be reports on that program rather than monthly applicant "
               "registers. District reporting described by Dooley is a weekly minimum of one results report per district and quarterly "
               "operating reports with district totals (certificates, plants served; sample at PDF p. 307), not firm-level application records"),
    "innocent_explanation": "the program development reports may include district lists of plants served or requesting service; the Guide describes series only at a high level",
    "resolving_evidence": "box and folder list for RG 211 entry holding TWIS assistant directors' program development reports (NARA College Park), or the authors' box citations",
})
log_finding({
    "paper": "JPE2022_TWI", "id": "PKG-twi-survey-units", "category": "4",
    "location": "Appendix 'Plant-level Surveys (1940-1945)': 'this dataset contain information about 38,241 surveyed establishments'; package survey_data.dta (Table A8)",
    "printed": "38,241 surveyed establishments, surveyed before each J-module, 3 months after, then yearly until 1945, only in trained firms",
    "calculation": ("survey_data.dta: 116,668 rows, no establishment id. Wave from post_2..post_5 (none = pre). Analysis sample (second_treatment == '', "
                    "used by tableA8.do) has 28,947 rows, 9,118 in the pre wave, all with a first-module indicator. 116,668 / 38,241 = 3.05 rows per unit. "
                    "Dooley (1945, PDF p. 136): trained 'in 16,511 plants and unions'; PDF p. 143: 'more than 16,000 plants were served by TWI'"),
    "result": ("The 38,241 matches the full stacked file (rows with second_treatment = HR/IO/OP are copies for later modules: 87,721 rows), not the "
               "analysis sample of about 9,118 establishments (1.5 per trained firm). 9,118 is below Dooley's 16,511 plants. Read as distinct "
               "establishments, 38,241 would exceed every plant TWI served. Wave coverage in the analysis sample is consistent with the firms' first "
               "training years: +1 year 67.8% of units vs 66.5% of firms trained by 1944, +2 years 38.1% vs 36.7% by 1943, +3 years 11.5% vs 8.4% by 1942"),
    "innocent_explanation": "the appendix counts establishment x module spells across the stacked file, not distinct establishments",
    "resolving_evidence": "establishment identifier in the survey file; definition of the 38,241 count",
})
log_finding({
    "paper": "JPE2022_TWI", "id": "HIST-twi-surveys-undescribed", "category": "3",
    "location": "Text p. 1640 and appendix: TWI administration surveyed 11 managerial practices in trained plants before training, 3 months after and yearly to 1945",
    "printed": "systematic before/after plant surveys of 11 managerial practices",
    "calculation": "Dooley (1945) searched for 'survey', 'questionnaire', 'results reporting'",
    "result": ("Dooley describes 'plant surveys' only as early (1940-41) diagnoses of training needs in individual plants (PDF pp. 33-34), an August 1941 "
               "questionnaire on supervisory needs, and results reports in 'before and after' terms submitted at a minimum of one a week per district "
               "(PDF p. 103), where headquarters had to remind districts and plants to quantify results. No systematic survey of managerial practices in "
               "every trained plant at fixed intervals is described"),
    "innocent_explanation": "the 1945 report is a narrative history and may omit routine follow-up forms",
    "resolving_evidence": "blank survey form or filled surveys in RG 211",
})
log_finding({
    "paper": "JPE2022_TWI", "id": "HIST-twi-program-mix", "category": "4",
    "location": "Text p. 1640: of 6,056 trained firms, 24% one J-module, 62% two, 14% three (fig. 2A)",
    "printed": "24% / 62% / 14%",
    "calculation": ("Dooley (1945, PDF p. 143): of 'more than 16,000 plants', 60% used one program, 22% two, 14% three, 4% all four (four programs "
                    "including Program Development). Paper: 0.757 x 6,056 = 4,584 firms with two or more modules. Nationally (0.22+0.14+0.04) x 16,511 = 6,604 "
                    "plants with two or more programs"),
    "result": ("Feasible: the sample's multi-module firms would be 69% of all multi-program plants in the country while trained sample firms are 37% of "
               "plants served (6,056 / 16,511). Firms aggregate plants and war contractors were larger, so the gap is unusual but not impossible"),
    "innocent_explanation": "multi-plant firms combine modules delivered in different plants; large contractors took more programs",
    "resolving_evidence": "plant-level service records",
})
