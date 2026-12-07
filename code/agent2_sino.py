"""Giorcelli & Li (REStud) Sino-Soviet: PDF-level checks of Table 1 (summary stats), Table 2 (balance), Table 3 stars/text."""
import sys, os, math
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from checks import sd_upper_bound, grim, half_unit, num
from agent_common import sd_lower_bound

T1 = {  # label: (mean, sd, min, max) ; Panel A N=139, Panel B N=20
 "A": {"Approval year":("1953.42","1.48","1952","1957"),"Start year":("1955.22","1.11","1953","1958"),"Expected length":("5.64","1.39","3","9"),
       "Exp. delivery year":("1957.87","3.06","1954","1963"),"Exp. arrival experts":("1958.62","2.77","1955","1963"),
       "Planned investment":("580.34","224.14","80.03","3232.81"),"Actual investment":("549.76","215.89","91.87","3201.93"),
       "Exp. equipment value":("259.35","49.76","48.79","1340.55"),"Number of workers":("39.91","14.1","25.8","70.61"),"Number of plants":("8.69","1.57","2","22")},
 "B": {"Approval year":("1953.67","1.56","1952","1957"),"Start year":("1955.41","0.69","1952","1957"),"Expected length":("6.12","0.72","5","9"),
       "Exp. delivery year":("1957.26","2.96","1954","1963"),"Exp. arrival experts":("1958.49","2.85","1955","1963"),
       "Planned investment":("746.89","361.29","167.28","3232.81"),"Actual investment":("725.48","343.76","169.02","3201.93"),
       "Exp. equipment value":("469.39","36.78","103.71","1340.55"),"Number of workers":("46.67","11.38","31.29","70.61"),"Number of plants":("15.20","1.33","6","22")}}
NN = {"A":139, "B":20}
print("== Table 1 (p.12): SD vs bounds from mean/min/max/N ==")
bad = []
for pan in T1:
    n = NN[pan]
    for lab, (m, s, a, b) in T1[pan].items():
        ub = sd_upper_bound(m, a, b, n); lb = sd_lower_bound(m, a, b, n)
        smin, smax = num(s) - half_unit(s), num(s) + half_unit(s)
        flag = "OK" if (smin <= ub and smax >= lb) else ("SD TOO SMALL" if smax < lb else "SD TOO LARGE")
        print(f"  Panel {pan} {lab}: SD {s}; feasible [{lb:.3f}, {ub:.3f}] -> {flag}")
        if flag != "OK": bad.append((pan, lab, s, round(lb,3)))
print("== GRIM (integer years / counts, unweighted) ==")
for pan, lab in [("A","Approval year"),("A","Start year"),("A","Expected length"),("A","Number of plants"),("B","Approval year"),("B","Start year"),("B","Expected length"),("B","Number of plants")]:
    m = T1[pan][lab][0]; print(f"  Panel {pan} {lab} mean {m} N {NN[pan]}: GRIM {'pass' if grim(m, NN[pan]) else 'FAIL'}")
print("  20 x 15.20 =", 20*15.20, "plants (text: 304 plants)")
print("== Panel B (20 steel clusters) is a subset of Panel A (139): between-group variance alone ==")
for lab in ["Exp. equipment value","Number of plants","Planned investment","Actual investment","Approval year","Start year","Expected length","Number of workers"]:
    ma, sa = num(T1["A"][lab][0]), num(T1["A"][lab][1]); mb = num(T1["B"][lab][0]); sb = num(T1["B"][lab][1])
    ss = 20 * (mb - ma) ** 2 + 19 * sb ** 2  # contribution of steel subset around overall mean
    lbA = math.sqrt(ss / 138)
    print(f"  {lab}: Panel A SD >= {lbA:.2f} from steel subset alone (printed {T1['A'][lab][1]}) {'IMPOSSIBLE' if lbA > sa + half_unit(T1['A'][lab][1]) else 'ok'}")
print("Impossible Table 1 cells:", bad)

print("\n== Table 2 (p.19) balance: Welch t-test p-values (unclustered) vs printed ==")
G = [("Exp. equipment value",(188.67,206.41),(190.23,207.96),(193.18,210.44),(0.506,0.496,0.572)),
     ("Exp. arrival capital",(1957.31,3.45),(1957.44,3.59),(1957.08,3.12),(0.731,0.610,0.581)),
     ("Exp. arrival experts",(1958.56,2.96),(1958.78,2.71),(1958.21,2.88),(0.689,0.572,0.532)),
     ("Share existing plants",(0.08,0.12),(0.09,0.11),(0.12,0.15),(0.646,0.661,0.615)),
     ("Dist coal",(5.77,2.58),(6.03,2.41),(5.82,2.98),(0.663,0.560,0.549)),
     ("Dist coke",(7.59,3.48),(7.68,3.87),(7.21,3.09),(0.504,0.556,0.499)),
     ("Output",(602.06,19.43),(604.24,18.67),(602.85,23.67),(0.689,0.623,0.655)),
     ("log TFPQ",(1.21,0.32),(1.28,0.55),(1.25,0.25),(0.578,0.651,0.678)),
     ("Crude steel",(153.49,13.98),(152.82,14.18),(154.62,14.23),(0.569,0.486,0.642)),
     ("Pig iron",(96.08,15.18),(101.04,15.70),(99.31,15.12),(0.254,0.761,0.555)),
     ("Capital stock",(57.92,8.04),(58.18,7.81),(58.40,7.54),(0.608,0.624,0.516)),
     ("Employees",(3.49,1.03),(3.60,0.72),(3.44,0.83),(0.453,0.532,0.492)),
     ("Engineers",(0.38,0.04),(0.36,0.05),(0.37,0.05),(0.801,0.853,0.827)),
     ("HS technicians",(0.51,0.14),(0.57,0.36),(0.52,0.33),(0.497,0.563,0.647)),
     ("Unskilled",(2.60,1.05),(2.64,0.75),(2.62,0.91),(0.578,0.489,0.542))]
n1, n2, n3 = 98, 91, 115
def p2(t): return math.erfc(abs(t) / math.sqrt(2))
def anova_p(groups):
    # one-way ANOVA F; p via F->chi2 approx using scipy-free Wilson-Hilferty on F(2, N-3) ~ chi2_2/2 for large N
    N = sum(n for n,_,_ in groups); gm = sum(n*m for n,m,_ in groups)/N
    ssb = sum(n*(m-gm)**2 for n,m,_ in groups); ssw = sum((n-1)*s**2 for n,_,s in groups)
    F = (ssb/2)/(ssw/(N-3)); return math.exp(-F)  # chi2_2 tail = exp(-x/2) with x=2F
allp = []
for lab, g1, g2, g3, pr in G:
    t12 = (g1[0]-g2[0])/math.sqrt(g1[1]**2/n1+g2[1]**2/n2); t23 = (g2[0]-g3[0])/math.sqrt(g2[1]**2/n2+g3[1]**2/n3)
    pa = anova_p([(n1,)+g1,(n2,)+g2,(n3,)+g3])
    allp += list(pr)
    print(f"  {lab}: 1-2 t={t12:+.2f} p={p2(t12):.3f} (printed {pr[0]}); 2-3 t={t23:+.2f} p={p2(t23):.3f} (printed {pr[1]}); joint p~{pa:.3f} (printed {pr[2]})")
allp.sort(); k = len(allp)
D = max(max((i+1)/k - p, p - i/k) for i, p in enumerate(allp))
pks = 2 * sum((-1)**(j-1) * math.exp(-2 * j*j * D*D * k) for j in range(1, 101))
print(f"  printed p-values: n={k}, min {allp[0]}, max {allp[-1]}, below 0.25: {sum(p<0.25 for p in allp)}; KS D={D:.3f}, p~{pks:.2e} (ignores strong dependence across the 45 tests)")
print(f"  P(all 45 > 0.25) under independent uniform = {0.75**45:.1e}; for 15 joint tests only: {0.75**15:.3f}")
print("  Employees = engineers + HS technicians + unskilled? KH: 0.38+0.51+2.60 =", round(0.38+0.51+2.60,2), "vs 3.49; Capital: ", round(0.36+0.57+2.64,2), "vs 3.60; No transfer:", round(0.37+0.52+2.62,2), "vs 3.44")
print("  Share existing plants: if plant-level 0/1, SD would be", [round(math.sqrt(p*(1-p)),3) for p in (0.08,0.09,0.12)], "vs printed 0.12, 0.11, 0.15")
print("\n== Table 3 (p.26) ==")
print("  Pig iron Physical capital*Year5 -0.106*** (0.047): t=", round(0.106/0.047,2), "p_norm=", round(p2(0.106/0.047),4))
for c in (0.055,0.209,-0.048,-0.189,-0.075,-0.178):
    print(f"  exp({c})-1 = {100*(math.exp(c)-1):.1f}%")

from agent2_log import log
P = "GiorcelliLi_REStud"
log(paper=P, id="S1", category="1", location="REStud advance article p.12, Table 1 'Summary statistics for the 156 projects', Panels A (N=139) and B (N=20)",
    printed="A: Planned inv. 580.34 SD 224.14 [80.03, 3,232.81]; Actual inv. 549.76 SD 215.89 [91.87, 3,201.93]; Exp. equipment 259.35 SD 49.76 [48.79, 1,340.55]. B: Start year 1955.41 SD 0.69 [1952, 1957]; Planned 746.89 SD 361.29 [167.28, 3,232.81]; Actual 725.48 SD 343.76 [169.02, 3,201.93]; Exp. equipment 469.39 SD 36.78 [103.71, 1,340.55]; Number of plants 15.20 SD 1.33 [6, 22]",
    calculation_result="Minimum SD with one observation at min and one at max (rest at the mean): A 230.3, 229.7, 94.0; B 0.87, 594.6, 591.5, 218.5, 2.63 - all above the printed SDs (8 cells). Panel B is a subset of Panel A: the 20 steel clusters alone force Panel A SD >= 81.1 for equipment value (printed 49.76) and >= 2.53 for number of plants (printed 1.57). GRIM: Panel B approval year 1953.67 and start year 1955.41 are not attainable as means of 20 integer years (also expected length 6.12 if integer). 20 x 15.20 = 304 plants matches the text. Min '195l2' is garbled. Innocent: SD column (or min/max) taken from a different variable/sample/version (e.g. SD of a transformed variable, weighted statistics).",
    png="07_pdf_checks/sino/main_p12.png")
log(paper=P, id="S2", category="1", location="p.19 Table 2 Panel C, column 3 (No transfer, N=115)",
    printed="Employees (k) 3.44 with SD printed '0.83' without parentheses; Engineers 0.37, High-skilled technicians 0.52, Unskilled 2.62",
    calculation_result="Sub-categories sum to 3.51 (>= 3.495 with rounding) > Employees 3.44 (<= 3.445); a sum of employee subgroups cannot exceed total employees. Column 1 sums exactly (0.38+0.51+2.60 = 3.49); column 2 sums to 3.57 vs 3.60. Innocent: typo in the Employees cell (e.g. 3.54) or different non-missing samples per variable.",
    png="07_pdf_checks/sino/main_p19.png")
log(paper=P, id="S3", category="4", location="p.19 Table 2 balance p-values (columns 4-6)",
    printed="45 p-values, all between 0.254 and 0.853; e.g. Pig iron 96.08 (15.18) n=98 vs 101.04 (15.70) n=91, p(1-2)=0.254; Engineers 0.38 (0.04) vs 0.36 (0.05), p(1-2)=0.801",
    calculation_result="Unclustered Welch tests from printed moments: Pig iron t=-2.20, p=0.027; Engineers t=3.02, p=0.003 (t>=1.51 even at the rounding extreme, needing >36x variance inflation to reach p=0.80, more than clustering at 20 clusters of ~15 plants can produce absent controls); several others differ widely (equipment value 0.96 vs 0.506). Distribution: none of 45 below 0.25; KS vs U(0,1) D=0.44, p~5e-8, P(all>0.25)=2.4e-6 under independence (tests are strongly dependent; for the 15 joint tests alone P=0.013). 'Share of existing plants' SDs (0.11-0.15) are below the 0/1 value (0.27-0.33), so it is not a plant-level indicator. Possible innocent explanation: tests include unreported controls/cluster fixed effects or bootstrap; method is not described.",
    png="07_pdf_checks/sino/main_p19.png")
log(paper=P, id="S4", category="5", location="p.26 Table 3 col 2 (Pig iron), Physical capital * Year 5",
    printed="-0.106*** (0.047)",
    calculation_result="t=2.26, p=0.024 -> ** under normal approx; block-bootstrap p could differ but *** needs p<0.01. All other 63 starred cells in Table 3 consistent; text percentages (5.7-23.2%, 4.7-17.2%, 7.2-16.3%) equal exp(b)-1 of the printed coefficients. Innocent: star typo.",
    png="07_pdf_checks/sino/main_p26.png")
log(paper=P, id="S5", category="5", location="Online Appendix p.A16 Table A.7 col 2; p.A18 Table A.10 col 2; p.A20 Table A.13 col 3; text pp.20, 24, 33 fn 35",
    printed="A.7 Know-How*Post (steel investment) 0.013 (0.003) no stars; A.10 Know-How (TF investments) 0.009 (0.003) no stars; A.13 Physical Capital (unrelated) 0.018 (0.009) no stars. Text: investments 'were not statistically different' (A.7 cols 1-3); counties 'did not receive more TF investments' (A.10 col 2)",
    calculation_result="t=4.33 (p<0.001), t=3.00 (p=0.003), t>=1.84 at rounding extreme (p<0.07): all should carry stars under the stated legends; as printed, two cells contradict the 'no difference' statements. Magnitudes are small (1.3% and 0.9%). Innocent: misprinted SEs (e.g. 0.030) or omitted stars.",
    png="07_pdf_checks/sino/appx_p16.png; 07_pdf_checks/sino/appx_p18.png; 07_pdf_checks/sino/appx_p20.png")
print("logged")
