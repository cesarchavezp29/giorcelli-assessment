"""ESMWT: course length and application windows against the program's closing date (Armsby 1946)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from checks import log_finding
log_finding({
    "paper": "WP2024_ESMWT", "id": "HIST-course-vs-end", "category": "2",
    "location": "ESMWT WP pp. 3 and 9-10: management courses 'lasted 18 months'; 'Application windows were established every six months from August 1941 to January 1945'",
    "printed": "18-month courses, last application window January 1945",
    "calculation": "ESMWT Final Report (Armsby 1946), list of tables: programs 'from October 9, 1940, through June 30, 1945'; most common course length 12-16 weeks",
    "result": ("the program closed on June 30, 1945. A cohort admitted in the January 1945 window would finish an 18-month course in "
               "mid-1946, and the August 1944 cohort in early 1946, both after the program ended; the report's typical course lasted "
               "12-16 weeks"),
    "innocent_explanation": "late cohorts finished under university auspices without federal funding, or 18 months is the span of a multi-course sequence",
    "resolving_evidence": "ESMWT course records for 1944-45 cohorts",
})
log_finding({
    "paper": "WP2024_ESMWT", "id": "window-start", "category": "5",
    "location": "ESMWT WP p. 10 (windows from August 1941) vs p. 11 (applied between July 1941 and January 1945)",
    "printed": "August 1941 vs July 1941",
    "calculation": "text comparison", "result": "start of the application period differs by one month",
    "innocent_explanation": "slip", "resolving_evidence": "none needed",
})
print("ok")
