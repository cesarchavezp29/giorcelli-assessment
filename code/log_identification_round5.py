"""Identification-existence checks for TWI, AER 2019, Sino-Soviet, STEM and Marshall, 2026-12-05.

Source: 12_identification/agent_identification_history.md (research agent, primary sources only, no
commentary on the author). Items whose primary-source quotes were re-read by the auditor in a local copy are
categorised on the merits (TWI: 08_history/secondary/twi_report_1945.txt). Items resting on sources the auditor
has not re-read are logged as cat 3 with the citation needed to settle them.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from checks import log_finding

SRC = "12_identification/agent_identification_history.md"
log_finding({
    "paper": "JPE2022_TWI", "id": "HIST-twi-allocation", "category": "2",
    "location": "TWI JPE 2022 PDF pp. 7-8 and fn 3: ten application windows by district, eligible firms trained 'in the order in which they had applied'",
    "printed": "first-come allocation within district and application window",
    "calculation": "The Training Within Industry Report 1940-1945 (1945), quotes re-read in 08_history/secondary/twi_report_1945.txt",
    "result": ("the report describes allocation by war-production urgency, not by application order: WMC Area and State Directors "
               "'have the responsibility for telling TWI what plants should have priority of attention (when and where)'; the August "
               "1945 policy reads 'Serve WMC referrals in order of urgency and accept no other new accounts. (No change)'; from 1943 "
               "TWI solicited plants through 'the management contact approach'. The report never mentions application windows, "
               "district targets or a queue. About 92 percent of the paper's treated firms were trained in 1943-1945"),
    "innocent_explanation": "a queue may have operated inside the WMC priority lists without being described in the report",
    "resolving_evidence": "NARA RG 211 TWI district records (applications and service dates)",
})
log_finding({
    "paper": "JPE2022_TWI", "id": "HIST-twi-module-timing", "category": "4",
    "location": "TWI JPE 2022, application windows in 1940 and 1941",
    "printed": "windows in 1940 and 1941 for TWI training",
    "calculation": f"{SRC} (TWI Report 1945 chronology)",
    "result": ("Job Instruction ran nationally only from late 1941, Job Methods had 'just started' in November 1942 and Job Relations "
               "was about to be launched then; in 1940-41 TWI offered a consulting service it dropped in August 1941"),
    "innocent_explanation": "1940-41 applicants were served later with the J programs",
    "resolving_evidence": "service dates in NARA RG 211",
})
log_finding({
    "paper": "AER2019", "id": "HIST-aer-budget-cut", "category": "3",
    "location": "AER 109(1) p. 126: 'on December 12, 1951 ... the United States cut the budget for the pilot phase' (Korean War, citing Chille 1993); five pilot regions, applications January-June 1951",
    "printed": "unexpected US budget cut of 12 December 1951 reducing the program from five regions to five provinces",
    "calculation": f"{SRC}",
    "result": ("no primary source for the cut was found. Leads to confirm: Public Law 400 of 20 June 1952 (66 Stat. 150) added a "
               "$100 million earmark for productivity loans, the opposite direction; Romero 1988 (Italia contemporanea 170, p. 90) and "
               "Musso 2015 place the Italian productivity demonstration in Vicenza (and Como) only, with the CNP instituted on 1 "
               "November 1951"),
    "innocent_explanation": "the cut affected the Italian pilot allocation only and is recorded in archival files (ICA 1958, CNP 1960) not available online",
    "resolving_evidence": "Chille 1993; ICA 1958; CNP 1960; FOA/MSA Italy mission records (NARA RG 469)",
})
log_finding({
    "paper": "RES2026_SinoSoviet", "id": "HIST-sino-counts", "category": "3",
    "location": "Sino-Soviet RES PDF p. 11: 'the final number [of civilian projects] was 139'; 20 steel projects; PDF p. 8: Baotou, Tangshan and Taiyuan as Red October blast-furnace copies",
    "printed": "139 civilian projects, 20 steel projects",
    "calculation": f"{SRC}",
    "result": ("lead to confirm: Zhao Xuejun (2021, Zhongguo jingjishi yanjiu no. 4, citing Dong Zhikai 1999) counts 150 implemented "
               "projects, 106 civilian and 44 defence, with 7 iron and steel projects, and lists neither Tangshan nor Taiyuan among them"),
    "innocent_explanation": "a different project definition (plants rather than projects, or including later additions)",
    "resolving_evidence": "Dong Zhikai 1999; the project list in the authors' restricted archive data",
})
log_finding({
    "paper": "RES2026_SinoSoviet", "id": "HIST-sino-withdrawal", "category": "NULL_RESULT",
    "location": "Sino-Soviet RES: July-August 1960 withdrawal of Soviet experts as the shock",
    "printed": "Soviet experts withdrawn in 1960",
    "calculation": f"{SRC}",
    "result": "consistent: CPC letter of 29 February 1964 (Seven Letters, Foreign Languages Press, p. 26) records 1,390 experts withdrawn and 257 projects cut 'within the short span of a month'",
    "innocent_explanation": "n/a", "resolving_evidence": "resolved",
})
log_finding({
    "paper": "JEEA2020_STEM", "id": "HIST-stem-law", "category": "NULL_RESULT",
    "location": "STEM JEEA 2020: Law 685 of 21 July 1961 opening university STEM programs to technical high-school graduates",
    "printed": "1961 reform and its phases",
    "calculation": f"{SRC} (Gazzetta Ufficiale n. 191, 3 August 1961, pp. 3050-3051; Law 910/1969 art. 1)",
    "result": "consistent: art. 2 opens science and engineering faculties, art. 3 sets a competitive quota for 1961-62 to 1964-65, Law 910/1969 opens all courses; the law also covered nautical, agrarian and surveyor graduates, which the paper omits without consequence",
    "innocent_explanation": "n/a", "resolving_evidence": "resolved",
})
log_finding({
    "paper": "JEH2023_Marshall", "id": "HIST-mp-channel", "category": "3",
    "location": "Marshall JEH 2023 PDF p. 8: projects approved by the ECA 'without further' 'influence from the Italian government', grant money transferred within 20 days; PDF p. 6: 'the country did not get pre-Marshall-Plan aid for reconstruction'",
    "printed": "ECA project-by-project approval and transfer of grant money; no pre-Marshall reconstruction aid",
    "calculation": f"{SRC}",
    "result": ("leads to confirm: ECA Act 1948 sec. 115(b)(6) (62 Stat. 151-152) makes counterpart-fund uses those 'agreed to between "
               "such country and the Administrator'; Law 3 August 1949 n. 508 had the Italian Minister of Transport allocate 20 billion "
               "lire to the railways; Sliger (1950, Michigan State College thesis, pp. 96-98) reports 28 billion lire of first-year "
               "releases paid from pre-ERP (Public Laws 84 and 389) lira funds"),
    "innocent_explanation": "the paper's description may refer to the project-approval stage only",
    "resolving_evidence": "the primary texts above; ACS CIR-ERP series",
})
log_finding({
    "paper": "JEH2023_Marshall", "id": "HIST-mp-country-study-date", "category": "5",
    "location": "Marshall JEH 2023 PDF p. 13 ('according to both the 1947 and 1949 Italy Country Study by the ECA'); reference list: ECA, Italy: Country Study, GPO, 1951",
    "printed": "1947 and 1949 ECA country studies",
    "calculation": "the ECA was created by the Economic Cooperation Act of April 1948",
    "result": "an ECA study cannot date from 1947; the reference list gives 1951",
    "innocent_explanation": "year of the data rather than of the study, or a slip",
    "resolving_evidence": "none needed",
})
print("logged")
