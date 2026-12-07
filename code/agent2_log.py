"""Append a finding row to 07_pdf_checks/agent2_findings.csv (dedupe by paper+id)."""
import csv, os, sys
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "07_pdf_checks", "agent2_findings.csv")
COLS = ["paper","id","category","location","printed","calculation_result","png"]
def log(**row):
    rows = []
    if os.path.exists(F):
        with open(F, newline="", encoding="utf-8") as f:
            rows = [r for r in csv.DictReader(f) if not (r["paper"] == row["paper"] and r["id"] == row["id"])]
    rows.append({k: row.get(k, "") for k in COLS})
    with open(F, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS); w.writeheader(); w.writerows(rows)
