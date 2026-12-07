"""AER 2019 Productivity Program: Table 2 balance, text-vs-Table 3/4, sample-size identities,
star checks in appendix, and dispersion of subgroup estimates in Table A.20 (by participation year) / A.18 (by region)."""
import sys, os, math
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from checks import binary_sd

def gammainc_lower_reg(a, x):
    # regularized lower incomplete gamma P(a,x) by series
    if x <= 0: return 0.0
    s = term = 1.0 / a; k = a
    for _ in range(10000):
        k += 1; term *= x / k; s += term
        if term < s * 1e-15: break
    return s * math.exp(-x + a * math.log(x) - math.lgamma(a))
def chi2_cdf(x, df): return gammainc_lower_reg(df / 2, x / 2)
def p2(t): return math.erfc(abs(t) / math.sqrt(2))

print("== Table 2 (pp.132-133) ==")
print("Ns: 146+658 =", 146+658, "; 233+945 =", 233+945, "; 386+1226 =", 386+1226)
print("6,065 eligible - (804+1,178+1,612 applicants + 30 rejected) =", 6065-(804+1178+1612+30), "= Table 5 non-applicant firms 2,441")
bins = [("Mgmt Export yes",0.14,0.34,146),("Mgmt Export no",0.13,0.34,658),("Mgmt Family yes",0.25,0.44,146),("Mgmt Family no",0.25,0.43,658),
        ("Mgmt Submit yes",0.11,0.32,146),("Mgmt Submit no",0.14,0.34,658),("Tech Export yes",0.11,0.32,233),("Tech Export no",0.12,0.32,945),
        ("Tech Family yes",0.35,0.43,233),("Tech Family no",0.33,0.47,945),("Tech Submit yes",0.18,0.39,233),("Tech Submit no",0.20,0.40,945),
        ("Comb Export yes",0.14,0.34,386),("Comb Export no",0.14,0.35,1226),("Comb Family yes",0.22,0.41,386),("Comb Family no",0.29,0.45,1226),
        ("Comb Submit yes",0.30,0.46,386),("Comb Submit no",0.26,0.44,1226)]
for lab, p, s, n in bins:
    lo, hi = binary_sd(f"{p:.2f}", n); ok = lo - 0.005 <= s <= hi + 0.005
    print(f"  {lab}: p={p} SD {s} binary [{lo:.3f},{hi:.3f}] {'OK' if ok else 'MISMATCH'}")
rows = [  # var, mgmt(yes m,s; no m,s; diff, se), tech(...), comb(...)
 ("Plants",(1.17,1.21,1.28,1.25,-0.122,0.245),(1.32,1.29,1.50,1.31,-0.17,0.298),(1.56,1.45,1.66,1.55,-0.12,0.301)),
 ("Employees",(37.06,39.87,42.52,40.63,-5.89,15.69),(57.66,44.65,61.20,46.54,-3.67,12.33),(69.26,47.85,66.30,49.82,2.33,8.76)),
 ("Assets",(1943.21,2678.91,1894.39,2741.57,47.39,98.74),(1497.58,2453.12,1581.78,2333.94,-98.58,156.01),(2037.45,2671.82,1920.07,2891.01,115.34,167.23)),
 ("Sales",(946.71,1672.39,915.69,1655.78,30.92,78.95),(958.43,1709.43,954.67,1679.19,3.45,4.94),(1263.07,1908.45,1316.72,1782.33,-55.61,89.13)),
 ("Value added",(499.39,643.12,513.22,657.90,-14.56,21.92),(567.11,601.23,563.36,610.89,3.94,5.69),(617.31,701.56,645.02,764.90,-25.49,38.21)),
 ("Age",(10.21,6.89,11.17,7.03,-1.01,2.45),(14.69,8.91,16.11,9.68,-1.56,3.45),(11.35,7.89,9.51,8.03,1.81,4.55)),
 ("log TFPR",(2.63,0.47,2.70,0.45,-0.07,0.22),(2.55,0.61,2.58,0.59,-0.05,0.12),(2.67,0.88,2.74,0.93,-0.06,0.56)),
 ("Export",(0.14,0.34,0.13,0.34,0.01,0.04),(0.11,0.32,0.12,0.32,-0.01,0.03),(0.14,0.34,0.14,0.35,0.01,0.08)),
 ("Family",(0.25,0.44,0.25,0.43,0.02,0.05),(0.35,0.43,0.33,0.47,-0.03,0.06),(0.22,0.41,0.29,0.45,-0.09,0.11)),
 ("Submit",(0.11,0.32,0.14,0.34,-0.03,0.04),(0.18,0.39,0.20,0.40,-0.02,0.05),(0.30,0.46,0.26,0.44,0.05,0.08))]
NS = {"M":(146,658),"T":(233,945),"C":(386,1226)}
ps = []
print("  var/transfer: raw diff | printed diff | printed SE | unadjusted Welch SE | ratio | t | p")
for var, *blocks in rows:
    for tag, (m1,s1,m2,s2,d,se) in zip("MTC", blocks):
        n1, n2 = NS[tag]; wse = math.sqrt(s1**2/n1 + s2**2/n2)
        t = d/se; ps.append(p2(t))
        print(f"  {var}/{tag}: {m1-m2:+.3f} | {d:+} | {se} | {wse:.3f} | {se/wse:.2f} | {t:+.2f} | {p2(t):.3f}")
ps.sort(); k = len(ps)
D = max(max((i+1)/k - p, p - i/k) for i, p in enumerate(ps))
pks = 2 * sum((-1)**(j-1) * math.exp(-2*j*j*D*D*k) for j in range(1, 101))
print(f"  30 difference p-values: min {ps[0]:.3f}, max {ps[-1]:.3f}; all |t|<0.75; KS D={D:.3f} p~{pks:.1e}; P(all 30 > {ps[0]:.2f}) indep = {(1-ps[0])**30:.1e} (variables are correlated within firm; text counts 27 tests)")
print("  Implied residual SD needed for printed SE (SE / sqrt(1/n1+1/n2)) vs raw SD:")
for var, tag, se, sd in [("Sales","T",4.94,1690),("Value added","T",5.69,606),("Assets","T",156.01,2390),("Sales","M",78.95,1660),("Value added","M",21.92,655),("Assets","M",98.74,2730)]:
    n1, n2 = NS[tag]; r = se / math.sqrt(1/n1+1/n2)
    print(f"    {var}/{tag}: residual SD {r:.1f} vs raw ~{sd} -> region FE would need R2 ~ {1-(r/sd)**2:.3f}")

print("\n== Text vs Table 3 / Table 4 (exp(b)-1) ==")
for lab, b, txt in [("sales M yr1",0.059,6.1),("sales C yr1",0.090,9.4),("sales M yr15",0.336,39.9),("sales C yr15",0.455,57.6),("sales T yr15",0.069,7.1),
                    ("TFPR M yr1",0.140,15.0),("TFPR C yr1",0.196,21.7),("TFPR M yr15",0.401,49.3),("TFPR C yr15",0.622,86.3),("TFPR T yr10",0.109,11.5),
                    ("compl sales",0.455-(0.336+0.069),5.1),("compl emp",0.497-(0.300+0.078),12.6),("compl TFPR",0.622-(0.401+0.107),12.1),
                    ("plants M yr15",0.122,13.0),("plants C yr15",0.172,18.8)]:
    print(f"  {lab}: {100*(math.exp(b)-1):.1f} vs text {txt}")
print("  Obs/firms: 11,298/538 =", 11298/538, "; 15,708/748 =", 15708/748, "; 22,722/1,082 =", 22722/1082, "; 42,146/1,621 =", 42146/1621)
print("  Lee bounds (cols 2,6,10) below balanced estimates (cols 1,5,9) in all 36 cells: checked by eye -> OK")

print("\n== Appendix star mismatches (visually confirmed) ==")
for lab, b, se, st in [("A.18 Toscana mgmt sales yr1",0.051,0.027,"**"),("A.18 Campania mgmt sales yr1",0.043,0.027,"**"),("A.24 combined wages yr1",0.141,0.035,"**"),
                       ("D.2 tech employees yr21",0.095,0.054,"**"),("D.4 tech markups yr15",0.014,0.008,"**"),("A.20 1956 tech TFPR yr1",0.020,0.010,"")]:
    print(f"  {lab}: {b}{st} ({se}) t={b/se:.2f} p={p2(b/se):.3f}")

print("\n== Dispersion of subgroup estimates: Table A.20 (7 participation cohorts 1952-58, pp.A34-A35) ==")
A20 = {
 "c1 y1":[(.060,.020),(.061,.015),(.059,.022),(.058,.015),(.057,.016)],"c1 y15":[(.335,.062),(.333,.071),(.340,.087),(.335,.049),(.334,.081)],
 "c2 y1":[(.008,.008),(.009,.008),(.011,.009),(.012,.008),(.009,.006)],"c2 y15":[(.306,.089),(.301,.065),(.303,.092),(.309,.056),(.295,.079)],
 "c3 y1":[(.142,.030),(.139,.034),(.141,.034),(.138,.024),(.140,.033)],"c3 y15":[(.401,.091),(.409,.068),(.402,.096),(.411,.052),(.395,.088)],
 "c4 y1":[(.009,.010),(.005,.006),(.007,.009),(.008,.009),(.009,.009)],"c4 y15":[(.063,.025),(.071,.035),(.073,.036),(.066,.036),(.072,.039)],
 "c5 y1":[(.016,.013),(.014,.017),(.011,.012),(.012,.014),(.019,.017)],"c5 y15":[(.077,.036),(.082,.040),(.079,.035),(.078,.039),(.081,.042)],
 "c6 y1":[(.024,.015),(.017,.019),(.021,.016),(.016,.011),(.020,.010)],"c6 y15":[(.105,.046),(.109,.050),(.108,.053),(.111,.049),(.112,.049)],
 "c7 y1":[(.065,.020),(.067,.013),(.071,.017),(.072,.013),(.068,.017)],"c7 y15":[(.454,.094),(.456,.088),(.451,.102),(.456,.108),(.458,.092)],
 "c8 y1":[(.038,.011),(.035,.008),(.042,.008),(.043,.010),(.044,.007)],"c8 y15":[(.495,.099),(.499,.091),(.496,.099),(.494,.089),(.496,.086)],
 "c9 y1":[(.195,.034),(.198,.037),(.199,.029),(.191,.054),(.197,.029)],"c9 y15":[(.628,.103),(.623,.094),(.618,.111),(.619,.104),(.617,.109)]}

# cohorts VI (1957) and VII (1958) from p.A35
_extra = {"c1 y1":[(.061,.021),(.060,.023)],"c2 y1":[(.008,.005),(.009,.008)],"c3 y1":[(.142,.034),(.141,.032)],"c4 y1":[(.010,.008),(.009,.006)],
 "c5 y1":[(.018,.015),(.013,.015)],"c6 y1":[(.018,.014),(.019,.012)],"c7 y1":[(.073,.020),(.071,.019)],"c8 y1":[(.038,.007),(.036,.007)],"c9 y1":[(.195,.039),(.193,.029)],
 "c1 y15":[(.339,.087),(.338,.066)],"c2 y15":[(.299,.092),(.301,.076)],"c3 y15":[(.408,.099),(.399,.078)],"c4 y15":[(.063,.029),(.068,.033)],
 "c5 y15":[(.082,.042),(.078,.035)],"c6 y15":[(.107,.045),(.105,.056)],"c7 y15":[(.452,.088),(.451,.112)],"c8 y15":[(.498,.099),(.499,.103)],"c9 y15":[(.619,.112),(.620,.129)]}
for _k in A20: A20[_k] = A20[_k] + _extra[_k]
Qtot = 0; dft = 0
for lab, L in A20.items():
    w = [1/s**2 for _, s in L]; bb = sum(wi*b for wi, (b, _) in zip(w, L))/sum(w)
    Q = sum(wi*(b-bb)**2 for wi, (b, _) in zip(w, L)); Qtot += Q; dft += len(L) - 1
    print(f"  {lab}: range {min(b for b,_ in L):.3f}-{max(b for b,_ in L):.3f}, Cochran Q={Q:.3f} (df {len(L)-1}), P(Q<=obs)={chi2_cdf(Q,len(L)-1):.2e}")
print(f"  Sum over 18 rows: Q={Qtot:.2f}, df={dft}, lower-tail P={chi2_cdf(Qtot,dft):.2e} (treats cohort estimates as independent)")
for f in (0.5, 0.25, 0.1, 0.05):
    print(f"    if only {f:.0%} of each SE^2 were cohort-specific (rest shared comparison-group noise): Q={Qtot/f:.1f}, P(lower)={chi2_cdf(Qtot/f,dft):.2e}")
y15 = [k for k in A20 if k.endswith("y15")]
Q15 = 0
for lab in y15:
    L = A20[lab]; w = [1/s**2 for _, s in L]; bb = sum(wi*b for wi,(b,_) in zip(w,L))/sum(w); Q15 += sum(wi*(b-bb)**2 for wi,(b,_) in zip(w,L))
print(f"  Year-15 rows only: Q={Q15:.3f}, df=54, P(lower)={chi2_cdf(Q15,54):.2e}")

from agent2_log import log
P = "AER2019"
log(paper=P, id="A1", category="1", location="AER 109(1) p.132 Table 2 col 4 (Technology, treatment provinces = Yes, N=233), Family-managed",
    printed="Family-managed 0.35 (0.43)",
    calculation_result="Family-managed is defined in the note as an indicator; a 0/1 variable with mean 0.345-0.355 has SD 0.476-0.479 (n/(n-1) adj.), not 0.43. All other 17 binary mean/SD pairs in Table 2 are consistent. Innocent: typo in mean (e.g. 0.25 gives SD 0.43) or SD (0.48).",
    png="07_pdf_checks/aer2019/main_p12.png")
log(paper=P, id="A2", category="4", location="p.132-133 Table 2 difference columns (3, 6, 9)",
    printed="30 regression-adjusted differences with block-bootstrap SEs; e.g. Technology Sales 958.43 (1,709.43) vs 954.67 (1,679.19), diff 3.45 (4.94); VA 567.11 vs 563.36, diff 3.94 (5.69); Management Assets diff 47.39 (98.74)",
    calculation_result="All 30 |t|<0.75 (p from 0.45 to 0.80; KS vs U(0,1) p~1e-4; correlated tests; text counts 27). Printed SEs range from 0.04x to 5x the unadjusted Welch SE: Tech sales SE 4.94 vs 124.6 unadjusted implies pilot-region FE R2~0.998 for sales while Tech assets in the same column imply R2~0.2; Mgmt sales/VA/assets SEs are 0.36-0.52x unadjusted while Mgmt age/TFPR SEs are 3.9-5x. Not arithmetically impossible with FE + province block bootstrap, but internally hard to reconcile; Tech sales/VA SEs may be misprinted (e.g. 49.4/56.9).",
    png="07_pdf_checks/aer2019/main_p12.png; 07_pdf_checks/aer2019/main_p13.png")
log(paper=P, id="A3", category="4", location="Online Appendix p.A34 Tables A.20 (pp.A34-A35, heterogeneity by year of participation, 7 disjoint cohorts: notes say the sample is stratified by year of participation) and p.A32 Table A.18 (by region)",
    printed="e.g. Management log sales Year15: 0.335 (0.062), 0.333 (0.071), 0.340 (0.087), 0.335 (0.049), 0.334 (0.081); Combined log TFPR Year15: 0.628, 0.623, 0.618, 0.619, 0.617 (SEs 0.094-0.111)",
    calculation_result="Across 18 rows the five cohort estimates differ by far less than their SEs: Cochran Q summed = see agent2_aer2019_out.txt, lower-tail P astronomically small if cohort estimates were independent, and still tiny if only 5-10% of each SE^2 were cohort-specific. Cohorts of treated firms are disjoint subsets, so their treated-side sampling noise cannot be shared. A.18 regional estimates are monotone Lombardia>Veneto>Toscana>Campania>Sicilia in 16 of 18 columns (consistent with the text's north-south claim). Innocent explanations: subgroup coefficients from a specification where cohort/region enter only as small interactions on a common slope (not described), or SEs not comparable; requires data to resolve. Also stars: A.18 Campania 0.043** (0.027) t=1.59 and Toscana 0.051** (0.027) t=1.89.",
    png="07_pdf_checks/aer2019/appx_p34.png; 07_pdf_checks/aer2019/appx_p35.png; 07_pdf_checks/aer2019/appx_p32.png")
log(paper=P, id="A4", category="5", location="Online Appendix Tables A.24 (p.A39), D.2 (p.D10), D.4 (p.D12), A.20 (p.A34); main Table 5 note (p.146)",
    printed="A.24 0.141** (0.035) [t=4.0]; D.2 0.095** (0.054) [t=1.76]; D.4 0.014** (0.008) [t=1.75]; A.20 1956 Tech TFPR yr1 0.020 (0.010) unstarred [t=2.0]; Table 5 note refers to columns 1-3/4-6/7-9 for a 6-column table",
    calculation_result="Star levels inconsistent with coef/SE under normal approximation (one under-starred, three over-starred by one level, one missing); province block-bootstrap p-values could differ slightly but not for t=4.0. Presentation only.",
    png="07_pdf_checks/aer2019/appx_p39.png; 07_pdf_checks/aer2019/appx_p56.png; 07_pdf_checks/aer2019/appx_p58.png; 07_pdf_checks/aer2019/main_p26.png")
print("logged")
