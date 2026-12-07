import csv, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from checks import log_finding
RECAT = {"F9": "4", "F10": "3"}  # LoC Country Study 1994 is secondary, not a primary source
for r in csv.DictReader(open("07_pdf_checks/agent3_findings.csv", encoding="utf8")):
    log_finding({"paper": "WP_FaithInterrupted", "id": "PDF3-" + r["id"], "category": RECAT.get(r["id"], r["category"]),
                 "location": r["location"], "printed": r["printed"], "calculation": "code/agent3_faith_tables.py; " + r.get("png", ""),
                 "result": r["calculation_result"], "innocent_explanation": "see report sheet",
                 "resolving_evidence": "replication data / archival register"})
log_finding({"paper": "WP_LeanProduction", "id": "column-only", "category": "NULL_RESULT",
    "location": "No paper PDF; VoxEU column (Wayback 20260211044936), Giorcelli, Higuchi, Takayasu, Tanaka",
    "printed": "3,986 participants in 393 study trips 1955-61; JPC founded 1955; productivity centres Taiwan 1955, Korea 1957, India 1958, Pakistan 1961; APO 1961",
    "calculation": "no tables; descriptive claims only", "result": "partially audited: no arithmetic possible; dates not contradicted by sources consulted",
    "innocent_explanation": "-", "resolving_evidence": "working paper; Japan Productivity Center annual reports 1955-61"})
print("ok")
