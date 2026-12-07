import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from checks import log_finding
est, wage = 184230, 7886567
pe, pw = 60521, 12018503
print("implied totals:", round(pe / .098), round(pw / .40), "| actual shares:", round(pe / est, 4), round(pw / wage, 4))
log_finding({"paper": "JPE2022_TWI", "id": "HIST-census1939", "category": "2",
    "location": "JPE 130(6) 2022, PDF p.15 (Section on sample representativeness, fn 13; same text in NBER w28833)",
    "printed": "applicants: 60,521 manufacturing establishments = 9.8% of all US establishments in the 1939 Manufacturing Census; 12,018,503 workers = 40% of the US manufacturing labor force; 49 employees per establishment in the Census",
    "calculation": f"implied Census totals: {pe/.098:,.0f} establishments and {pw/.40:,.0f} workers. Statistical Abstract of the United States 1941 (63rd ed.), Table 859, p.845, 1939 Census of Manufactures: 184,230 establishments, 7,886,567 wage earners (average for year). Image: 08_history/statab/sa63_p65_table859.png",
    "result": f"applicant establishments would be {pe/est:.1%} of all 1939 establishments (not 9.8%), and applicant workers ({pw:,}) exceed all manufacturing wage earners in 1939 ({wage:,}) by 52%. Printed figures are internally consistent with each other (617,561 x 49 = 30.0M) but not with the official census totals",
    "innocent_explanation": "the digitized census file (Lee 2015) may contain duplicated or county-industry cells; applicant employment may be measured at wartime peak rather than 1939",
    "resolving_evidence": "TWI replication data: year of the 12,018,503 employment figure; the Lee (2015) file totals"})
print("ok")
