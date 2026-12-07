"""Log agent-2 PDF findings (visually verified for cat 1) plus own extension on AER Table 2 plants."""
import csv, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from checks import log_finding, sd_upper_bound
sys.stdout.reconfigure(encoding="utf-8")
PAPER = {"GLM": "JoEG2022_Culture", "LPG": "RP2021_LPG", "POWS": "WP_POW_Australia", "CIVVIC": "WP_CivilianVictimization",
         "AERPP": "AERPP2024_AmericanWay", "SINO": "RES2026_SinoSoviet", "AER2019": "AER2019", "DISS": "JEH2018_Summary"}
rows = list(csv.DictReader(open("07_pdf_checks/agent2_findings.csv", encoding="utf8")))
print(sorted({r["paper"] for r in rows}))
for r in rows:
    p = PAPER.get(r["paper"].upper(), r["paper"])
    log_finding({"paper": p, "id": "PDF2-" + r["id"], "category": r["category"], "location": r["location"],
                 "printed": r["printed"], "calculation": "code/agent2_*.py; page image " + r.get("png", ""),
                 "result": r["calculation_result"], "innocent_explanation": "see report sheet",
                 "resolving_evidence": "replication data / author correction"})
ub = {c: sd_upper_bound(m, "1", "5", n) for c, m, n in [("col1", "1.17", 146), ("col2", "1.28", 658), ("col4", "1.32", 233), ("col5", "1.50", 945)]}
log_finding({"paper": "AER2019", "id": "T2-plants-sd", "category": "1",
    "location": "AER 109(1), p.132, Table 2, row 'Plants per firm', cols 1, 2, 4",
    "printed": "1.17 (1.21); 1.28 (1.25); 1.32 (1.29); 1.50 (1.31); range [1,5] from Table 1 p.129",
    "calculation": "max SD of a variable in [1,5] with the printed mean: " + ", ".join(f"{k} {v:.3f}" for k, v in ub.items()),
    "result": "cols 1, 2, 4 printed SD exceeds the maximum possible (0.81, 1.02, 1.09); col 5 at the limit. Same pattern as Table 1 (finding T1-plants-sd)",
    "innocent_explanation": "plants variable has a wider range than Table 1's max of 5, or the SDs are of a different variable",
    "resolving_evidence": "openICPSR 113184: distribution of plants in 1951"})
log_finding({"paper": "RES2026_SinoSoviet", "id": "T2-output-units", "category": "SUPERSEDED",
    "location": "RES advance article, p.19, Table 2, 'Output (m tons)' ~602 per plant; note: 'quantities (in million tons)'",
    "printed": "602.06 / 604.24 / 602.85 million tons per plant",
    "calculation": "304 plants x ~603 million tons = ~183 billion tons per year",
    "result": "Superseded by T2-sino-output-scale (same evidence, unit comparison by year, cat 1 for the table as printed, cat 5 if a mislabelled unit is confirmed). as labelled, plant output would exceed any recorded national or world steel output by orders of magnitude; unit label cannot be right",
    "innocent_explanation": "units are thousand tons (or a different scale)",
    "resolving_evidence": "authors' variable definitions; Steel Association Reports units"})
print("ok")
