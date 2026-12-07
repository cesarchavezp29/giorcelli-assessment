"""Giorcelli AER P&P 2024 'Creating the American Way of Business': numbers vs the source papers it summarizes."""
import sys, os
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
rows = [("TWI productivity 6% within 1 yr, 27% cumulative after 10 yrs","JPE TWI p.? line 127: '6% increase within 1 year... 27% increase'","match"),
        ("TWI ~11,000 war contractors","JPE: 11,575 applicant firms","consistent ('around')"),
        ("ESMWT 0.025 percent of WWII spending; ~1.8 million trained; 40% of 1940 college population","ESMWT WP p.7: same three numbers","match"),
        ("ESMWT trained ... 'in a mere six years'","ESMWT WP p.7: 'Over a five years'","mismatch (5 vs 6 years)"),
        ("Managers' training lasted 18 months; science courses three months","ESMWT WP: 18-month MBA-style; three-month-long courses","match"),
        ("Firm productivity up to 7 percent in the 18 months after","ESMWT WP: 7.7 percent higher one and a half year after (VA 8.0)","consistent (7.7 described as 'up to 7')"),
        ("J-R taught 'make improvements methodically by assigning workers ... best use of machines'; J-I 'reduce production disruptions'","JPE TWI: J-I standard procedures; J-R manage and motivate workers; J-M improvements to processes","descriptions differ")]
for r in rows: print(" | ".join(r))
from agent2_log import log
log(paper="AERPP2024", id="P1", category="5", location="AER P&P 2024 p.4 (PDF p.4) sec II; p.3 sec I",
    printed="ESMWT 'trained almost 1.8 million workers in a mere six years'; firm productivity 'up to 7 percent'; J-R module described as making improvements methodically by assigning workers to tasks and using machines",
    calculation_result="ESMWT working paper (p.7) says the program ran 'over five years' (1.8 million, 0.025%, 40% match); its 18-month estimate is 7.7% (productivity) / 8.0% (value added), so 'up to 7 percent' understates slightly; JPE TWI paper defines J-R as managing/motivating workers and J-M as process improvement, so the P&P module descriptions are shifted. Presentation/summary inconsistencies only.",
    png="07_pdf_checks/aerpp/pp_p3.png; 07_pdf_checks/aerpp/pp_p4.png; 07_pdf_checks/aerpp/esmwt_p7.png")
