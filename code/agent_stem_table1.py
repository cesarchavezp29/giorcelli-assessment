"""STEM (JEEA 2020) Table 1 (p.2616, PDF p9), Table 2 (pp.2620-21), App. A3 (A12), A15 (A24), A18 (A27)."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from checks import grim, num, half_unit
from scipy import stats
OUT = "D:/Giorcelli_Audit/07_pdf_checks/stem/agent_stem_table1_out.txt"
L = []
def p(*a):
    s = " ".join(map(str, a)); print(s); L.append(s)
n1, n0 = 869, 45604
p("N sum:", n1 + n0, "(note: 46,473)")
T1 = [("Male",".962",".721",".241","***",1),("Academic",".320",".409","-.089","***",1),("Industrial",".641",".351",".290","***",1),
("Home schooled",".043",".102","-.059","***",1),("Nonrepeater",".959",".930",".028","***",1),("Enrolled",".653",".568",".084","***",1),
("Enrolled STEM",".490",".192",".299","***",1),("Univ degree",".479",".343",".136","***",1),("Univ STEM degree",".392",".125",".267","***",1),
("Private employees",".936",".885",".051","***",1),("Researchers",".026",".015",".011","**",1),("Manufacturing(a)",".838",".521",".317","***",0),
("R&D(a)",".023",".009",".014","**",0),("Managers(a)",".556",".292",".264","***",0),("HSWC(a)",".209",".154",".055","***",0),
("HS exit score",".256","-.005",".261","***",None),("Score HS peers",".009",".000",".009","",None)]
for nm, a, b, d, st, full in T1:
    diff = num(a) - num(b); ok = abs(diff - num(d)) <= half_unit(a) + half_unit(b) + half_unit(d) + 1e-9
    s = f"{nm:18s} diff={diff:+.3f} printed={d} ok={ok}"
    if full is not None:
        se = math.sqrt(num(a)*(1-num(a))/n1 + num(b)*(1-num(b))/n0)
        t = abs(diff)/se; pv = 2*stats.norm.sf(t)
        s += f"  iid binary t={t:.2f} p={pv:.4f} stars printed '{st}'"
        if full == 1:
            s += f"  GRIM(n=869)={grim(a, n1)}"
        else:
            # for subset variables, find n range in which printed stars hold (iid)
            ok_n = [n for n in range(50, 870) if {3:'***',2:'**',1:'*',0:''}[sum(2*stats.norm.sf(abs(diff)/math.sqrt(num(a)*(1-num(a))/n + num(b)*(1-num(b))/(n0*0.9)))<c for c in (.1,.05,.01))]==st]
            s += f"  inventor-n range consistent with stars: {min(ok_n) if ok_n else None}-{max(ok_n) if ok_n else None}"
    p(s)
p("GRIM number of patents 4.010, n=869:", grim("4.010", n1), "; fields 1.478:", grim("1.478", n1))
# birth year: SD needed for ** rather than *** under iid
d = 0.855
p("Birth year: SE needed for p>0.01 (two-sided):", d/2.5758, "-> SD of birth year among inventors needed if noninventor term negligible:", d/2.5758*math.sqrt(n1))
p("Birth year: SE needed for p<0.05:", d/1.96, "-> SD", d/1.96*math.sqrt(n1))
p("With SD=4.6 (uniform 16 cohorts) iid t =", d/(4.6/math.sqrt(n1)))
# Table 2 stars
for nm, c, se, st in [("T2 B col8 Ind x 1960", -.4704, .2670, "*"), ("T2 B col7 LT", -.2119, .1665, ""), ("T2 A col4 1960", -.0789, .0801, ""),
                     ("A18 A col4 1959", -.0299, .0181, "*"), ("A18 A col2 1959", -.0209, .0151, ""), ("A18 B col1 LT", .0003, .0001, "**"),
                     ("A18 B col7 LT", -.0001, .0001, "*"), ("A15 mother public emp", .1366, .0949, ""), ("A15 mother blue collar", -.0382, .0281, ""),
                     ("A15 father HS", -.0467, .0316, ""), ("A3 ind other peers", -.0528, .0371, ""), ("A3 ind top home", -.0034, .0024, "")]:
    t = abs(c)/se; pv = 2*stats.norm.sf(t)
    p(f"{nm:24s} t={t:.2f} p={pv:.3f} printed stars '{st}'")
# A18 B col1 rounding range
lo_t = 0.00025/0.00015; hi_t = 0.00035/0.00005
p("A18 B col1 t range under rounding:", lo_t, hi_t, "-> stars from none to *** possible")
# A3 diffs
A3 = [("1.6829","1.7466","-0.0637"),("0.1858","0.1340","0.0518"),("0.0000","0.0034","-0.0034"),("0.9882","0.9949","-0.0067"),
("-0.1704","-0.2234","0.0530"),("-0.0389","0.0139","-0.0528"),("0.0704","0.0279","0.0425"),("0.9718","0.9834","-0.0116"),
("1.6643","1.6469","0.0174"),("0.0561","0.0676","-0.0115"),("0.0182","0.0166","0.0016"),("0.9909","0.9923","-0.0014"),
("-0.3063","-0.2948","-0.0115"),("0.0093","-0.0111","0.0204"),("0.0228","0.0191","0.0037"),("0.9577","0.9631","-0.0054")]
p("A3 col3/col6 = pre - post all ok:", all(abs(num(a)-num(b)-num(c)) <= 0.00015 for a,b,c in A3))
A3p = [2*stats.norm.sf(abs(c)/s) for c,s in [(-.0637,.0933),(.0518,.0447),(-.0034,.0024),(-.0067,.0121),(.0530,.0894),(-.0528,.0371),(.0425,.0727),(-.0116,.0118),
     (.0174,.0504),(-.0115,.0282),(.0016,.0123),(-.0014,.0071),(-.0115,.0282),(.0204,.0198),(.0037,.0090),(-.0054,.0180)]]
p("A3 implied p-values:", [round(x,3) for x in A3p], " min", round(min(A3p),3), " KS", round(stats.kstest(A3p,'uniform').pvalue,3))
A15 = [(.0079,.0287),(.2136,.1925),(-.0467,.0316),(-.0091,.0229),(.0064,.0261),(-.0075,.0218),(-.0056,.0093),(-.0119,.0336),(-.0382,.0281),
       (.0006,.0129),(-.0051,.0223),(.0186,.0474),(.1366,.0949),(-.0494,.0386),(-.1065,.0864),(.0099,.0102),(-.0131,.0092)]
A15p = [2*stats.norm.sf(abs(c)/s) for c,s in A15]
p("A15 implied p-values (excl. 0/0 cell):", [round(x,3) for x in A15p], " min", round(min(A15p),3), " KS", round(stats.kstest(A15p,'uniform').pvalue,3))
open(OUT, "w").write("\n".join(L))
