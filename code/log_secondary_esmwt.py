import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from checks import log_finding
log_finding({"paper": "WP2024_ESMWT", "id": "SEC-historiography", "category": "4",
    "location": "ESMWT WP pp.2, 8 (central 100-point exam, 80-point cut-off, 18-month comprehensive business education)",
    "printed": "program-wide entry exam rule; 18-month courses",
    "calculation": "Ostermann, D. (2021), 'The ESMWT Program: Higher Education and the Second World War', BA Honors thesis, University of Iowa (does not cite Giorcelli). 08_history/secondary/ostermann_2021_esmwt.pdf: p.16 (thesis pp.15) program run 'of the institutions', federal control minimized, original plan average training period about 3 months; p.21 prerequisites not always required; p.22 'schools still retained autonomy when it came to admission' (citing Answers to Questions 1941 and Armsby 1946 p.45); p.27 high-school graduation the working minimum",
    "result": "independent historiography agrees with the primary sources: admission was decided by each institution, prerequisites were loosely applied, courses were short. No mention of any program-wide scored entry exam. Reinforces HIST-admission-rule and HIST-quote-comprehensive",
    "innocent_explanation": "management courses at some institutions may have used their own placement tests, not covered by this general history",
    "resolving_evidence": "university ESMWT records with trainee forms: Penn (ESMWT records), Univ. of Minnesota Archives (ESMWT records), MIT Registrar Government War Service student records, Univ. of Iowa RG10.0003.001; also Cardozier (1993) Colleges and Universities in World War II; Branson, Journal of Negro Education (1940s) on ESMWT enrollment"})
print("ok")
