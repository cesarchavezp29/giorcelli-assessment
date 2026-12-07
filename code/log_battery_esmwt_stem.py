"""ESMWT residual-scatter overlap and STEM reform audit, 2026-12-06."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from checks import log_finding
log_finding({
    "paper": "WP2024_ESMWT", "id": "FIG-esmwt-cia-scatter-overlap", "category": "4",
    "location": "ESMWT WP Jan 2024, Figure A.6 Panel D (Top Executive, p. A5) and Figure A.7 Panels C (Innovative Business) and E (SBIC) (p. A6): Angrist-Rokkanen CIA residual scatters",
    "printed": "residuals of three different outcomes on the ESMWT score, same sample, each with its own CIA test statistics",
    "calculation": ("code/esmwt_residual_overlap.py: gray circle ink in the 18 CIA panels of Figures A.6-A.12, gray-ink overlap (smaller of the two directional pixel overlaps after 1-px dilation; pixels, not matched observations); "
                    "panel identity from title-line positions; side-by-side image 23_stat_battery/cand_aer_esmwt.png"),
    "result": ("Gray-ink overlap 98.2-98.6% pairwise among the three panels; by eye the differences are a handful of circles, the fit lines and the CIA text. Other pairs of "
               "different outcomes on the same sample: 24-42% (median of all 153 pairs 0.37); overlapping subsamples of one outcome (white vs male managers, Figs. A.11-A.12): 92%. "
               "Near-identical plotted residual clouds for distinct outcomes; whether markers are individuals or score-bin means is not stated, so no probability is attached"),
    "innocent_explanation": "one residual cloud reused across panels with only the fit and test text regenerated, i.e. a graph-production error",
    "resolving_evidence": "the authors' figure code and data for Figures A.6-A.7",
})
log_finding({
    "paper": "JEEA2020_STEM", "id": "HIST-stem-reform-implementation", "category": "NULL_RESULT",
    "location": "STEM JEEA 2020: reform description, treated cohorts, quota 1961-62 to 1964-65, 1969 liberalization, headline enrollment counts",
    "printed": "industrial-school graduates admitted to science and engineering from 1961 with a quota until 1965; STEM freshmen 12,222 (1960) and 38,627 (1968)",
    "calculation": ("research agent, 19_stem_identification/stem_reform_audit.md and verify_numbers.py: Law 685/1961 (GU scan) arts. 2, 3, 5; Law 910/1969; 1933 Testo unico "
                    "art. 143; ISTAT yearbook scans read twice"),
    "result": ("Consistent: access, majors, quota with exam (art. 3) and its end in 1965, the 1969 law timing, treated cohorts (the paper treats 1961-64 as a separate capped phase, "
               "fn. 16). 12,222 = 6,941 - 1,034 + 5,676 + 639 (AY 1960-61) and 38,627 = 23,301 - 1,484 - 91 + 14,991 + 1,910 (AY 1968-69) reproduce exactly from ISTAT; "
               "STEM freshmen rose 36.2% during the quota years and 64.4% in the year the cap ended. Discrepancies are descriptive: fn. 1 and Fig. A.1 omit that the law also opened "
               "STEM to nautical, agrarian and surveyor graduates and language faculties to all technical graduates; Fig. A.1's 19% industrial share (national 7-14%) and the "
               "industrial share of STEM freshmen (1.4-1.6x ISTAT industrial-diploma counts) have unidentified bases"),
    "innocent_explanation": "-",
    "resolving_evidence": "quota decrees (yearly places); basis of Fig. A.1 and A.3B",
})
log_finding({
    "paper": "JEEA2020_STEM", "id": "HIST-stem-figA3B-industrial", "category": "4",
    "location": "STEM JEEA 2020 Online Appendix Figure A.3B: share of industrial-school students among STEM freshmen; text 'did not decrease through 1973'",
    "printed": "industrial share of STEM freshmen by year",
    "calculation": "research agent, verify_numbers.py: implied industrial counts vs ISTAT freshmen by diploma type (1964-65, 1967-68, 1968-69)",
    "result": ("implied industrial counts are 1.4-1.6x ISTAT industrial-diploma freshmen (about 1.8x the unadjusted 1964-65 survey count); pooling industrial, nautical and "
               "surveyor graduates fits within 1.5 points in 3 of 4 years. The text says the share did not decrease through 1973 while the figure shows 1973 (~.062) below 1965 (.068)"),
    "innocent_explanation": "'industrial' pools several technical diplomas; text rounding",
    "resolving_evidence": "the paper's ISTAT source tables for Fig. A.3B",
})
