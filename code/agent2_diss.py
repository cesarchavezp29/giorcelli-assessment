"""JEH 2018 dissertation summary vs AER 2019 (Productivity Program chapter)."""
import sys, os, math
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
e = lambda b: 100*(math.exp(b)-1)
rows = [
 ("Eligible firms", "6,065", "6,065 (Table 1 title, Table 5 identity)", "match"),
 ("Panel window", "5 years before to 15 after", "5 years before to 15 after (Table 3 notes; 21 obs/firm)", "match"),
 ("Treated provinces", "five provinces, one per region", "five pilot regions (Table A.18)", "match"),
 ("Mgmt TFPR, year 1", "11 percent", f"15.0 percent (Table 3 col 9, b=0.140; exp-1={e(0.140):.1f}); col 11 unbalanced b=0.109 ({e(0.109):.1f}%); Lee bound 0.099", "MISMATCH vs headline"),
 ("Mgmt TFPR, year 15", "37 percent", f"49.3 percent (col 9 b=0.401); col 11 b=0.373 (x100=37.3, exp-1={e(0.373):.1f}); Lee bound 0.281 ({e(0.281):.1f})", "MISMATCH vs headline"),
 ("Tech TFPR, 10 years", "11 percent", f"11.5 percent (col 9 b=0.109)", "consistent"),
 ("Complementarity, 15 years", "additional 14.5 percent", f"12.1 percent (0.622-0.401-0.107=0.114 -> {e(0.114):.1f}); col 11: 0.668-0.373-0.120={0.668-0.373-0.120:.3f}", "MISMATCH"),
 ("Adoption of US practices", ">90 percent within three years, still 15 years later", "95 and 97 percent within three years (AER p.148 text; Table A.23)", "consistent"),
]
for r in rows: print(" | ".join(r))
from agent2_log import log
log(paper="JEH2018_Dissertation", id="D1", category="5", location="JEH 78(2) 2018 dissertation summary p.599 (PDF p.2) vs AER 2019 abstract/intro p.123, sec IV and Table 3",
    printed="Diss: management productivity +11% within one year, cumulative +37% after 15 years; complementarity 'additional 14.5 percent in 15 years'; technology +11% in ten years",
    calculation_result="AER 2019 reports 15.0% and 49.3% (exp(0.140)-1, exp(0.401)-1, Table 3 col 9) and 12.1% complementarity (exp(0.114)-1); technology 11.5% consistent. The dissertation's 11%/37% match AER Table 3 col 11 (unbalanced panel) coefficients x100 (0.109, 0.373), but 14.5% matches no AER combination. Innocent: summary written from an earlier draft with different sample/specification; same claims carry different magnitudes across the two publications.",
    png="07_pdf_checks/diss/diss_p2.png; 07_pdf_checks/aer2019/main_p17.png")
print("logged")
