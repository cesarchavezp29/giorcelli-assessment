"""Sidecar metadata for the ledger (fields agreed in round 8). Family, method and consequence follow from the id; status and
direction were reviewed entry by entry for categories 3 and 4 on 2026-12-06, with the exceptions listed in OVERRIDE and MIXED4. Output: findings_ledger_metadata.csv keyed by paper and id."""
import pandas as pd
R = "D:/Giorcelli_Audit/"
L = pd.read_csv(R + "findings_ledger.csv", keep_default_na=False, dtype=str)
SCOPE = {"AER2019", "WP2024_ESMWT", "JPE2022_TWI", "JPE2020_Opera", "RES2026_SinoSoviet", "JEEA2020_STEM", "EJ2023_FD", "JEH2023_Marshall", "JoEG2022_Culture", "MS2024_ClosingGap", "WP_DefundArts"}
FAM = [("RECON-fd", "FD independent reconstruction (THOR, ISTAT)"), ("RECON-mp", "Marshall independent reconstruction (THOR, ISTAT)"), ("GEO-mp", "Marshall independent reconstruction (THOR, ISTAT)"),
       ("RECON", "Independent reconstruction"), ("IDRES", "Identification and robustness tests on the package"), ("ID-", "Identification and robustness tests on the package"),
       ("RES-", "Identification and robustness tests on the package"), ("R6", "Independent reconstruction"), ("MOODYS", "External financial records"), ("EXT-", "Third-party report verified by the audit"),
       ("HIST", "Historical sources"), ("SEC-", "Historical sources"), ("SRC-", "Historical sources"), ("ARCH", "Historical sources"), ("FIG", "Figures"),
       ("PKG", "Replication package"), ("CODE", "Replication package"), ("PDF", "Printed tables"), ("T1", "Printed tables"), ("T2", "Printed tables"), ("T3", "Printed tables"), ("T5", "Printed tables"),
       ("A1", "Printed tables"), ("RD-", "Printed tables"), ("VALID", "Independent reconstruction"), ("raw", "Replication package"), ("RAW", "Replication package")]
DIRN = {"NULL_RESULT": "Favourable", "1": "Adverse", "2": "Adverse", "3": "Inconclusive", "4": "Mixed", "5": "Presentation", "SUPERSEDED": "Superseded"}
OVERRIDE = {("JPE2022_TWI", "MOODYS-exact-firmyear"): ("Conditional", "conditional on the accounting perimeter"), ("JPE2022_TWI", "ID-twi-instructor-count"): ("Conditional", "conditional on both counts being persons"),
            ("RES2026_SinoSoviet", "T2-sino-output-scale"): ("Confirmed", "external feasibility (1B); national series verified on original pages"), ("JEH2023_Marshall", "RECON-mp-outcomes-postwar"): ("Conditional", "conditional on the archived year crosswalk"),
            ("WP_DefundArts", "EXT-defund-adding-up"): ("Conditional", "internal impossibility (1A) under the stated common design"), ("EJ2023_FD", "RECON-fd-matching-procedure"): ("Unresolved", "published pairs not reproduced")}
MIXED4 = {"T1-emp-min", "HIST-twi-program-mix", "PKG-twi-survey-units", "VALID-80-corago", "PKG-mp-grants-track-damage", "ID-twi-pretrend-balance", "ID-twi-instructor-composition", "PDF-S2", "PDF-S3", "PDF-T6"}
FINE = [  # narrower families, so that related diagnostics are not counted as independent evidence (first match wins)
    ("RECON-fd-thor", "FD-THOR"), ("HIST-fd-target-count", "FD-THOR"), ("RECON-fd-adjacency", "FD-GEOGRAPHICAL-LAYERS"), ("RECON-fd-matching", "FD-MATCHING"),
    ("RECON-fd-rebuilt", "FD-MATCHING"), ("RECON-fd-fully", "FD-MATCHING"), ("RECON-fd-census", "FD-CENSUS-INPUTS"), ("RECON-fd-prewar", "FD-PREWAR-SIZE"),
    ("RECON-fd-mechanism", "FD-PREWAR-SIZE"), ("RECON-fd-size", "FD-PREWAR-SIZE"), ("IDRES-fd-size", "FD-PREWAR-SIZE"), ("RECON-fd-closing", "FD-NURSERY"),
    ("IDRES-fd-T5", "FD-NURSERY"), ("RECON-fd-regional", "FD-REGIONAL-INFERENCE"), ("IDRES-fd-H3", "FD-REGIONAL-INFERENCE"), ("IDRES-fd-H1H2", "FD-REGIONAL-INFERENCE"),
    ("IDRES-fd-leads", "FD-PRETRENDS"), ("IDRES-fd-placebo", "FD-PRETRENDS"),
    ("RECON-mp-table1", "MP-THOR"), ("RECON-mp-instrument", "MP-THOR"), ("RECON-mp-iv-thor", "MP-THOR"), ("RECON-mp-alt", "MP-THOR"), ("IDRES-mp-alt", "MP-THOR"),
    ("RECON-mp-grants", "MP-GRANT-PROVENANCE"), ("PKG-mp", "MP-GRANT-PROVENANCE"), ("HIST-mp", "MP-GRANT-PROVENANCE"),
    ("RECON-mp-outcomes", "MP-OUTCOME-YEARS"), ("RECON-mp-wheat", "MP-OUTCOME-YEARS"), ("IDRES-mp-top5", "MP-INSTRUMENT-SUPPORT"), ("IDRES-mp-ar", "MP-INSTRUMENT-SUPPORT"),
    ("IDRES-mp-few", "MP-INSTRUMENT-SUPPORT"), ("IDRES-mp-leave", "MP-INSTRUMENT-SUPPORT"), ("IDRES-mp-first", "MP-INSTRUMENT-SUPPORT"),
    ("IDRES-mp-leads", "MP-PRETRENDS"), ("IDRES-mp-prewar", "MP-PRETRENDS"), ("IDRES-mp-industry", "MP-PRETRENDS"),
    ("RECON-mp-province", "MP-GEOGRAPHY"), ("GEO-mp", "MP-GEOGRAPHY"), ("RECON-mp-covariate", "MP-GEOGRAPHY"), ("RECON-mp-population", "MP-GEOGRAPHY"),
    ("CODE-opera-figure3", "OPERA-FIGURE3"), ("CODE-nocon", "OPERA-FIGURE3"), ("RECON-opera-dynamics", "OPERA-DYNAMICS"), ("R6b-legal", "OPERA-LEGAL-SCOPE"),
    ("RECON-treatment", "OPERA-LEGAL-SCOPE"), ("RECON-corago", "OPERA-STATIC-RECONSTRUCTION"), ("RECON-R6b", "OPERA-STATIC-RECONSTRUCTION"), ("R6-inference", "OPERA-STATIC-RECONSTRUCTION"),
    ("RECON-inference", "OPERA-STATIC-RECONSTRUCTION"), ("VALID-", "OPERA-RECORD-VALIDATION"), ("raw-", "OPERA-RECORD-VALIDATION"), ("RAW-", "OPERA-RECORD-VALIDATION"),
    ("rossini", "OPERA-RECORD-VALIDATION"), ("PANEL-no-zero", "OPERA-RECORD-VALIDATION"),
    ("MOODYS", "TWI-MOODYS"), ("PKG-no-nominal", "TWI-SALES-DYNAMICS"), ("PKG-lockstep", "TWI-SALES-DYNAMICS"), ("PKG-growth", "TWI-SALES-DYNAMICS"),
    ("ID-twi-first-come", "TWI-QUEUE"), ("HIST-twi-allocation", "TWI-QUEUE"), ("ID-twi-instructor", "TWI-INSTRUCTORS"), ("SEC-subdistricts", "TWI-INSTRUCTORS"),
    ("SEC-delivery", "TWI-INSTRUCTORS"), ("ID-twi-pretrend", "TWI-PREAPPLICATION-BALANCE"), ("ID-twi-calendar", "TWI-PREAPPLICATION-BALANCE"), ("RES-twi", "TWI-RESULTS"),
    ("HIST-admission", "ESMWT-ADMISSION-RULE"), ("HIST-course-vs-end", "ESMWT-ADMISSION-RULE"), ("SEC-historiography", "ESMWT-ADMISSION-RULE"),
    ("FIG-esmwt", "ESMWT-FIGURES"), ("RD-", "ESMWT-RD-TABLES"), ("FIG-sino", "SINO-FIGURES"), ("T2-sino-output", "SINO-OUTPUT-UNITS"),
    ("RES-culture", "CULTURE-NGRAM"), ("ID-culture", "CULTURE-NGRAM")]
rows = []
for x in L.itertuples():
    fam = next((f for p, f in FAM if x.id.startswith(p)), "Other")
    fine = next((f for pat, f in FINE if pat in x.id), fam)
    st = {"NULL_RESULT": "Confirmed", "1": "Confirmed", "2": "Confirmed", "3": "Unresolved", "4": "Confirmed", "5": "Confirmed", "SUPERSEDED": "Superseded"}.get(x.category, "Confirmed")
    note = ""
    if (x.paper, x.id) in OVERRIDE:
        st, note = OVERRIDE[(x.paper, x.id)]
    elif "not yet verified" in x.result or "Open" == x.result[:4] or "Partly verified" in x.result[:20]:
        st = "Partial"
    sub = "1A internal" if x.category == "1" and x.id != "T2-sino-output-scale" else ("1B external feasibility" if x.category == "1" else "")
    cons = {"Printed tables": "Reported statistic", "Figures": "Reported figure", "Historical sources": "Setting or source", "Replication package": "Released data or code",
            "External financial records": "Outcome measurement"}.get(fam, "Estimates and their interpretation")
    # direction for category 4, set after reading every category 3 and 4 entry (2026-12-06): an anomaly or a conflict with a source
    # that is not an impossibility is adverse; tests with results on both sides are mixed
    dirn = DIRN.get(x.category, "")
    if x.category == "4":
        mixed = x.id.startswith(("IDRES-", "RECON-", "R6", "RES-", "ID-culture")) or x.id in MIXED4
        dirn = "Mixed" if mixed else "Adverse, not an impossibility"
    rows.append(dict(paper=x.paper, id=x.id, category=x.category, scope_group="CORE_ELEVEN" if x.paper in SCOPE else ("POST_PUBLIC_REPORT" if x.paper in ("MS2024_ClosingGap", "WP_DefundArts") else "PARTIAL_OTHER"), core_audit=x.paper in SCOPE, active=x.category != "SUPERSEDED", selection_basis="original scope" if x.paper in SCOPE else ("publicly reported discrepancy" if x.paper in ("MS2024_ClosingGap", "WP_DefundArts") else "partial check in the first stage"), category1_subtype=sub, evidence_family=fine, evidence_group=fam, result_direction=dirn,
                     verification_status=st, status_note=note, consequence=cons, verification_method="document comparison" if fam in ("Printed tables", "Figures", "Historical sources") else "computation",
                     source_inspected_by="third party first, then this audit" if x.id.startswith("EXT-") else "this audit"))
M = pd.DataFrame(rows); M.to_csv(R + "findings_ledger_metadata.csv", index=False)
print(len(M), M[M.active].scope_group.value_counts().to_dict(), M.verification_status.value_counts().to_dict())
