"""Log anachronistic English titles in the opera raw data (2026-12-06)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from checks import log_finding
log_finding({
    "paper": "JPE2020_Opera", "id": "RAW-anachronistic-titles", "category": "2",
    "location": "opera package, Raw Data/operas_raw_data.dta, rows for Bergamo 1781 and 1786 and Padova 1786 (treated states, pre-period)",
    "printed": "'The Geisha' (Fenaroli, Bergamo 1781), 'The Bride of Dionysus' (Fontemaggi, Bergamo 1786), 'Pierrot and Pierrette' (Manna, Padova 1786)",
    "calculation": "search of English-language titles in the raw records, then lookup in Corago and IMSLP",
    "result": ("each title is a later English work: The Geisha by Sidney Jones, London 25 April 1896 (Corago); The Bride of Dionysus "
               "by Donald Tovey, Edinburgh 23 April 1929; Pierrot and Pierrette by Joseph Holbrooke, London 11 November 1909 (IMSLP). "
               "They cannot be Italian premieres of 1781-1786"),
    "innocent_explanation": "placeholder or mistyped titles in the transcription, with the composer, year and city correct",
    "resolving_evidence": "the source record behind each row",
})
print("ok")
