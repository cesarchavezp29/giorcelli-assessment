"""Agarwal-Giorcelli-Mittal-Patterson (Research Policy 2021): text-number coherence (no statistical tables)."""
import sys, os
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from agent2_log import log
print("e-participation 25%->76%: ratio", round(76/25, 2), "('tripled' OK)")
print("phase lengths (end-start):", {"P1": 1970-1955, "P2": 2002-1970, "P3 (2002-2012)": 10, "P3 (2003-2011)": 8, "P4": 2013-2012}, "text: 'from two to 32 years'")
print("Rs 210 trillion saved vs stated subsidy burden ~USD 0.9 bn/yr: at any INR/USD rate in 45-75, Rs 210 tn = USD 2.8-4.7 tn, i.e. >3,000 years of the stated annual burden")
P = "LPG_RP2021"
log(paper=P, id="L1", category="5", location="Research Policy 50 (2021) 104196, p.10 sec 4.3 (vs p.5 Phase 3 text)",
    printed="'remove over 36 million duplicate... accounts and save Rs. 210 trillion'; 'over Rs. 400 trillion had been transferred by 2017'; p.5: 'LPG subsidy burden ballooned to approximately USD $900 million by 2012'",
    calculation_result="Rs 210 trillion is USD ~2.8-4.7 trillion at any plausible exchange rate, i.e. thousands of times the annual subsidy burden the paper itself reports (USD 0.9 bn). Internally incoherent magnitudes. Innocent: unit slip (crore/billion rendered as trillion).",
    png="07_pdf_checks/lpg/lpg_p10.png; 07_pdf_checks/lpg/lpg_p5.png")
log(paper=P, id="L2", category="5", location="p.5 sec 3.5 phase list vs phase headings (p.5) and p.7 text",
    printed="List: 'Period 3 (2003-2011)'; heading: 'Phase 3, 2002-2012'; Period 4 2012-2013; 'phases differ in length, from two to 32 years'",
    calculation_result="Phase 3 boundaries differ (2003-2011 vs 2002-2012); Phase 4 (2012-2013) is one year by the same end-minus-start count that makes Phase 2 32 years. Presentation inconsistency only.",
    png="07_pdf_checks/lpg/lpg_p5.png")
print("logged")
