"""Bertazzini-Giorcelli civilian victimization WP: Table 1 binary SDs, bounds, Table 1 vs Table 3 subset, text claims."""
import sys, os, math
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from checks import binary_sd, sd_bound_check
N = 2330790
for lab, p, s in [("Collective","0.0006","0.0246"),("NoPartisan","0.0003","0.0167"),("Vulnerable","0.0002","0.0135"),("IndiscHC","0.0004","0.0208"),("Single","0.0005","0.0220"),("SelectHC","0.0005","0.0216"),("Treated*Day0","0.0012","0.0351"),("Elite","0.0666","0.2493"),("Bombing","0.0011","0.0324"),("Composite","0.0135","0.1153")]:
    lo, hi = binary_sd(p, N); ok = lo - 5e-5 <= float(s) <= hi + 5e-5
    print(f"{lab}: SD {s} binary range [{lo:.4f},{hi:.4f}] {'OK' if ok else 'MISMATCH'}")
for lab, m, s, a, b in [("Division number","31.9104","90.5363","0","715"),("Dist. to Enemy","115.9825","237.5615","0","1127"),("No. Sub-units","0.2908","0.5030","0","4")]:
    print(lab, sd_bound_check(m, s, a, b, N))
f = 0.2908 % 1; print("No. Sub-units integer-valued: min SD", round(math.sqrt(f*(1-f)),4), "<= 0.5030 OK")
print("Table 3 (402,591 obs) as subset of Table 1 (2,330,790 obs): totals")
for lab, m3, n3, m1, n1 in [("Composite",0.0521,402591,0.0135,N),("Sub-units",1.0773,402591,0.2908,N),("Elite",0.2700,402591,0.0666,N),("Div No.",105.3842,399432,31.9104,2320218),("Dist. Enemy",473.0849,402591,115.9825,N)]:
    print(f"  {lab}: subset total {m3*n3:,.0f} <= Table1 total {m1*n1:,.0f}: {m3*n3 <= m1*n1}")
print("Text claims: 0.0081/0.0006 =", round(.0081/.0006,1), "(13-fold); 0.0031/0.0003 =", round(.0031/.0003,1), "(10-fold); 0.0058/0.0004 =", round(.0058/.0004,1), "(14.5-fold)")
print("  0.1344/0.0521 =", round(.1344/.0521,2), "(more than twice); 0.2314/1.0773 =", round(.2314/1.0773,3), "(~20%)")
print("  18/5300 =", round(100*18/5300,2), "% (0.34%); hand-coded indiscriminate share 4/(4+5) =", round(4/9,2), "(45/55%); 73+22.7+3.9 =", 73+22.7+3.9)
print("A.1 balance p-values (normal):")
from math import erfc, sqrt
for c, s in [(0.0011,0.0012),(-0.0025,0.0018),(0.0012,0.0015),(0.0007,0.0011),(0.0024,0.0016),(0.0017,0.0012),(0.0003,0.0008),(0.0,0.0007)]:
    print("  ", round(erfc(abs(c/s)/sqrt(2)),3))
print("A.2: 5 of 10 cross-sectional differences significant at 1% (reported as such; imbalance disclosed)")
from agent2_log import log
log(paper="CivVictim_WP", id="C1", category="5", location="Notes to Tables 2, 3, A.1, A.2 (PDF pp.45-46, 55-56) and Table 1 note (p.44)",
    printed="'*** p < 0.01, ** p < 0.5, * p < 0.1'; Table 1 note: 'The sample is the same employed for the main regressions' (N=2,330,790) while Table 3 regressions use 402,591 obs with very different means (Composite 0.0521 vs 0.0135; No. sub-units 1.0773 vs 0.2908; Elite 0.27 vs 0.0666)",
    calculation_result="Significance legend typo (0.5 for 0.05); stars actually follow p<0.05. Table 3 sample is a subset consistent with Table 1 totals (all subset sums <= Table 1 sums), so only the note wording is inaccurate. Presentation only.",
    png="07_pdf_checks/civvic/cv_p44.png; 07_pdf_checks/civvic/cv_p45.png; 07_pdf_checks/civvic/cv_p46.png")
