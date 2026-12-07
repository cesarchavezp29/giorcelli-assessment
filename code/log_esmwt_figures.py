"""ESMWT duplicate figures, 2026-12-06 (code/figure_scan_all.py, 23_stat_battery/esmwt/)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from checks import log_finding
log_finding({
    "paper": "WP2024_ESMWT", "id": "FIG-esmwt-A16-A17", "category": "4",
    "location": "ESMWT WP Jan 2024, Figure A.16 (pp. A15-A16, p-values for manager characteristics) and Figure A.17 (pp. A17-A18, p-values for war-facility characteristics)",
    "printed": ("A.16 Panels A-H: years of education, tenure in war facility, years of employment, economics and business BA, age, gender, race, marital status; "
                "A.17 Panels A-H: number of plants, value added, sales, employees, productivity, manufacturing, applicant managers, other applicants; "
                "each a histogram of 1,744 within-university-window p-values with its mean"),
    "calculation": "pixel SHA-1 of the 16 embedded panels (code/figure_scan_all.py); page renders 23_stat_battery/esmwt/pages62_64.png",
    "result": ("Each A.17 panel is the same image object as the A.16 panel in the same position (8 of 8), including the printed means (0.496, 0.504, 0.496, 0.510, ...). "
               "The eight A.16 panels differ from each other. Sixteen different variables cannot share eight identical p-value histograms, so A.17 does not show "
               "the balance tests its title and notes describe (or A.16 does not)"),
    "innocent_explanation": "the A.16 graph files were inserted in A.17 by mistake",
    "resolving_evidence": "the authors' figure files for A.17",
})
