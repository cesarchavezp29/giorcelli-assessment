import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from checks import log_finding
SRC = ("Schiavo, C. (2021) 'Alte Ceccato: da cittadella industriale a zona residenziale multietnica', MA thesis in History, Universita Ca' Foscari Venezia "
       "(does not cite Giorcelli), pdf pp.36-37, citing Bortoloso, L., 'Produttivita con l'E.R.P. nelle P.M.I. Vicentine', pp.76-77, and Ceccato S.p.A. company newsletter 1953. "
       "File 08_history/secondary/raw/unive_thesis.pdf")
log_finding({"paper": "AER2019", "id": "SEC-vicenza-pilot", "category": "NULL_RESULT",
    "location": "AER 109(1) p.126: Vicenza selected as treatment province for Veneto; Lanificio Sartori (Schio) cited as participant",
    "printed": "Vicenza chosen as representative SME province; program 1952-1958",
    "calculation": SRC,
    "result": "corroborated: Vicenza was chosen as the pilot province for its small and medium firms; Lanificio Sartori was in the first group of participants (Sept. 1952); participation in staggered groups 1952, 1953, 1955",
    "innocent_explanation": "n/a", "resolving_evidence": "n/a"})
log_finding({"paper": "AER2019", "id": "SEC-vicenza-count", "category": "4",
    "location": "AER 109(1) p.127 Fig. 2: 765 treated firms (146 study trips, 233 machines, 386 both) across five treatment provinces; no province breakdown printed",
    "printed": "765 treated firms in Monza, Vicenza, Pisa, Salerno, Palermo",
    "calculation": SRC + ": 'Dodici aziende vicentine aderirono al programma'. 765/5 = 153 per province on average",
    "result": "local historiography counts 12 participating firms in Vicenza; possible only if treatment was very unequal across provinces (other four averaging about 188)",
    "innocent_explanation": "Bortoloso's 12 may be the CNP pilot firms with in-plant training only, while study-trip or machine recipients were counted separately",
    "resolving_evidence": "replication data (openICPSR 113184): treated firms by province; Bortoloso (Vicenza) full list; CNP 1960 report; Archivio Centro Produttivita Vicenza"})
log_finding({"paper": "AER2019", "id": "SEC-ceccato-size", "category": "4",
    "location": "AER 109(1) p.126 eligibility rule (iii) 10-250 employees; Table 1 employees max 250",
    "printed": "eligible firms had 10-250 employees in 1949-1951",
    "calculation": SRC + ": the largest of the twelve Vicenza participants was Officine Ceccato 'con 435 dipendenti', starting 23 Sept. 1952",
    "result": "a participant in the treatment province exceeded the stated employee ceiling",
    "innocent_explanation": "employee count measured at a different date (1952 vs 1949-51) or a CNP component with different rules from the US-funded transfers",
    "resolving_evidence": "CNP 1960 report eligibility rules; Bortoloso; Ceccato employee count in 1949-1951 (Camera di Commercio Vicenza registry)"})
print("ok")
