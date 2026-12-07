"""Log the 80-record Corago validation (PROTOCOL.md rule 4), 2026-12-06."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from checks import log_finding
log_finding({
    "paper": "JPE2020_Opera", "id": "VALID-80-corago", "category": "4",
    "location": "Raw Data/operas_raw_data.dta, simple random sample of 80 records (seed 20261206); 17_opera_reconstruction/validation_80_results.csv",
    "printed": "raw premiere records (title, composer, city, year)",
    "calculation": "code/opera_validation_sample.py, matching rules in code/opera_validation_match.js (run in the Corago tab), tally in code/opera_validation_tally.py",
    "result": ("60 of 80 found in Corago by title and composer. Of these, 47 match the year exactly (54 within one year), 50 the city, "
               "57 the state; 40 match both year and city. Not found: 20, including all 5 Modena records (Rome 12 of 12 found). "
               "Corago is incomplete, so not found is not evidence of error by itself"),
    "innocent_explanation": "Corago coverage is thinner for small courts such as Modena",
    "resolving_evidence": "the paper's source for each Modena record",
})
log_finding({
    "paper": "JPE2020_Opera", "id": "VALID-bergamo-is-milan", "category": "2",
    "location": "operas_raw_data.dta, Bergamo records; city-level analysis (city_level_operas_1781_1820.dta)",
    "printed": "Bergamo has 52 premieres 1781-1820, the fourth city of Italy after Naples, Venice and Rome (raw file)",
    "calculation": "validation sample: every Bergamo record that Corago lists",
    "result": ("all 6 Bergamo records found in Corago premiered in Milan, the same year in 4 cases (Oreste in Tauride 1804, Chi non "
               "risica non rosica 1811, Podesta di Chioggia 1801, La rappresaglia 1819). Corago lists 8 premieres in Bergamo in the "
               "whole period, against 52 in the paper. State totals are unaffected (both cities are in Lombardy), city-level "
               "results are not. Separately, Artaserse (Nicolini, Parma 1795 in the paper) premiered in Venice in 1795, moving a "
               "record from a control state to a treated one"),
    "innocent_explanation": "a coding slip in the city field for a block of Lombard records",
    "resolving_evidence": "the source entries for the Bergamo records",
})
print("ok")
