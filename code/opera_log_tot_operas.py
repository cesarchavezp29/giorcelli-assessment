import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from checks import log_finding
P = "JPE2020_Opera"
log_finding({"paper": P, "id": "tot-operas-lifetime", "category": "1",
    "location": "Dataverse package (2026) Raw Data/composer_roster.dta, tot_operas; README: 'lifetime output'; used in Dofiles/GM20_composer_level_analysis.do lines 147-206 (Table 5 rows B-C: tot_operas<30, <20)",
    "printed": "tot_operas: Rossini 29, Generali 36, Farinelli 33, Nicolini 25, Orlandi 13, Pavesi 18",
    "calculation": "code/opera_tot_operas.py: count premiere records per composer in operas_raw_data.dta (1781-1821), excluding repeated_premiere and duplicate titles",
    "result": "44 of 192 composers have 'lifetime output' below their own number of distinct premieres recorded in 1781-1821 (e.g., Generali 36 vs 42, Rossini 29 vs 32, Nicolini 25 vs 30, Orlandi 13 vs 24). Reference list of Rossini's operas gives 39 (1806-1829). Consequence: Rossini and Nicolini (both 'returning', i.e., treated-side composers) remain in the row-B sample meant to exclude the most prolific composers",
    "innocent_explanation": "tot_operas counts something narrower than lifetime output (e.g., operas in an earlier source list), mislabelled in the README",
    "resolving_evidence": "authors' definition and source of tot_operas; rerun Table 5 rows B-C with record-based thresholds"})
log_finding({"paper": P, "id": "T5-top-pct-label", "category": "5",
    "location": "JPE 128(11) 2020, Table 5 rows B and C and note (p. 4193); text p. 4193-4194: 'excluding composers in the top 10% and 20% of opera output'",
    "printed": "top 10% / top 20%",
    "calculation": "tot_operas>=30 excludes 3 of 192 composers (1.6%) holding 18.6% of output; >=20 excludes 9 (4.7%) holding 40.8%",
    "result": "implemented cutoffs correspond neither to 10%/20% of composers nor to 10%/20% of output",
    "innocent_explanation": "labels describe an earlier cutoff choice",
    "resolving_evidence": "authors' description of the cutoff rule"})
print("ok")
