"""Sino-Soviet figure duplication, 2026-12-06 (code/sino_figure_duplicates.py, code/sino_figure_digitize.py, 22_sino_checks/)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from checks import log_finding
log_finding({
    "paper": "RES2026_SinoSoviet", "id": "FIG-sino-duplicate-panels", "category": "4",
    "location": "RES 2026 Figure 2 p. 16 (key performance indicators) Panels A and B; Online Appendix Figure A.2 p. A2 (independent decision-making) Panels B and D",
    "printed": ("Fig. 2 Panel A 'Profits' and Panel B 'Product Quality'; Fig. A.2 Panel B 'Output Quotas' and Panel D 'Share Independent Output Selling'; each an event "
                "study of beta_tau and gamma_tau for t = -5..20 with CIs"),
    "calculation": ("73 raster panels extracted from both PDFs (PyMuPDF); red (Know-How) and blue (Physical Capital) series digitized on a common 800x600 canvas, "
                    "26 event-time bins each; all 990 pairs correlated (22_sino_checks/digitized_pairs.csv); page renders in 22_sino_checks/figs/page_fig2.png, page_figA2.png"),
    "result": ("Fig. 2 Panel A (Profits) and Fig. A.2 Panel B (Output Quotas) plot the same 52 point positions: correlation 1.000, mean absolute difference 0.13 px; "
               "Fig. 2 Panel B (Product Quality) and Fig. A.2 Panel D (Share Independent Output Selling): correlation 1.000, 0.19 px. Robustness variants of the main "
               "output result, which should look alike, differ by 3-9 px. Two different outcome variables cannot produce identical coefficient paths and intervals "
               "by chance; the panels are the same graph at different resolutions. Convergent with K. Tadepalli (X, 2 Dec 2026, 'duplicated regression figures'), "
               "found here by an all-pairs scan without knowing which figures he meant"),
    "innocent_explanation": "a graph file inserted in the wrong figure, so one of the two figures does not show the variable its title names",
    "resolving_evidence": "the authors' figure files and estimation logs for Figures 2 and A.2",
})
log_finding({
    "paper": "RES2026_SinoSoviet", "id": "FIG-sino-A7-A9-repeat", "category": "5",
    "location": "Online Appendix Figures A.7 = A.9 and A.8 = A.10 (pp. A7-A10)",
    "printed": "A.9 and A.10 carry the same titles and notes as A.7 and A.8 (alternative clustering level, output and TFPQ)",
    "calculation": "pixel SHA-1 of the 6 panels on each page; the PDF reuses the same image objects",
    "result": "all 12 panels identical, with identical captions: the same two figures are printed twice. Presentation error, no conflicting claim",
    "innocent_explanation": "duplicated pages in the appendix",
    "resolving_evidence": "-",
})
