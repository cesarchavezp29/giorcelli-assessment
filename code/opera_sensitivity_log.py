import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from checks import log_finding
log_finding({"paper": "JPE2020_Opera", "id": "sens-suspect-records", "category": "NULL_RESULT",
    "location": "Package rerun, GM20_state_level_analysis.do, Table 3 (11_opera_sensitivity/*/Output/table3.txt)",
    "printed": "Table 3 col 1 copyright_post1801 2.201 (0.404), Poisson col 5 1.287 (0.313), N 320",
    "calculation": "code/opera_sensitivity_setup.py drops from operas_raw_data.dta (a) 67 Rome records at theater 'duse', (b) 21 titles flagged non-Italian, (c) both (87), (d) the 160 records of composers with tot_operas == 1 (the alphabet-year records); state-years emptied by the drop re-enter with zero operas (fillin), so N stays 320; the do-file is otherwise unchanged, Stata 17",
    "result": "col 1: 2.394 (0.392) without duse; 2.190 (0.406) without flagged titles; 2.392 (0.394) without both; 2.287 (0.403) without one-opera composers. OLS columns 1-4 stay significant at 1% in all variants. Poisson col 5: 1.270, 1.168, 1.159, and 0.922 (0.372, 5%) without one-opera composers. The flagged records do not drive the main estimate. This shows robustness to removing them, not that the remaining records are accurate",
    "innocent_explanation": "n/a", "resolving_evidence": "n/a"})
print("ok")
