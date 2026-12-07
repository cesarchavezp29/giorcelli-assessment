"""Marshall Plan (JEH 2023): Table 1 (p.510), Table 2 (p.514), Table 3 (p.516), Table 4 (pp.518-519); appendix A2 (A17), A3 (A18)."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from checks import grim
from scipy import stats
OUT = "D:/Giorcelli_Audit/07_pdf_checks/marshall/agent_marshall_tables_out.txt"
L = []
def p(*a):
    s = " ".join(map(str, a)); print(s); L.append(s)
p("T1 firms <=10 + >10: before", 667 + 36, "vs 704 ; after", 747 + 42, "vs 863 (gap", 863 - 789, ")")
p("T1 text shares: 44308/57722 =", 44308/57722, "; 38212/74332 =", 38212/74332, "; 82520/1045 provinces =", 82520/1045)
for nm, c, se, st in [("T2A c1",5232.004,909.744,"***"),("T2A c3",.0005,.0001,"***"),("T2A c4",10108.637,1740.011,"***"),("T2A c5",6917.717,4266.533,""),
  ("T2A c6",323.085,154.548,"**"),("T2A c7",3667.318,9866.659,""),("T2B c1",4555.520,671.283,"***"),("T2B c3",.0006,.0003,"**"),("T2B c4",6776.236,1327.345,"***"),
  ("T2B c5",11589.643,5051.757,"**"),("T2B c6",37.339,94.113,""),("T2B c7",16078.844,10196.982,""),
  ("T4 popdens c1",3.244,1.632,"*"),("T4 blue c1",.040,.020,"*"),("T4 gothic c2",715.747,363.529,"*"),("T4 tractors c2",1.242,.540,"**"),("T4 mountains c1",972.341,501.866,"*")]:
    t = c/se
    p(f"{nm:16s} t={t:.2f} p_norm={2*stats.norm.sf(t):.4f} p_t(df=77)={2*stats.t.sf(t,77):.4f} printed '{st}'")
p("T2 text: 5232.004*1681 =", 5232.004*1681, " share of mean", 5232.004*1681/42127685, "; 10108.637*1681 =", 10108.637*1681, " share", 10108.637*1681/78745789)
# Table 3 weighted averages
Nq = [16,10,19,18,18]
rows = {"transport":(.52,[.52,.52,.53,.53,.53]),"hygiene":(.15,[.16,.12,.16,.16,.16]),"buildings":(.32,[.31,.36,.31,.32,.32]),
 "new 48-52":(.48,[.02,.17,.50,.74,.80]),"new 48":(.43,[0,0,.32,.74,.87]),"new 49":(.41,[0,0,.35,.66,.81]),"new 50":(.52,[0,.21,.53,.81,.84]),
 "new 51":(.47,[0,.19,.53,.72,.73]),"new 52":(.61,[.24,.42,.74,.69,.83]),"newT 48-52":(.47,[.02,.17,.48,.72,.77]),"newT 48":(.42,[0,0,.31,.71,.84]),
 "newT 49":(.39,[0,0,.34,.64,.78]),"newT 50":(.50,[0,.21,.51,.78,.82]),"newT 51":(.46,[0,.18,.52,.70,.71]),"newT 52":(.59,[.24,.42,.71,.67,.80])}
p("T3 N sum:", sum(Nq))
for k,(a,q) in rows.items():
    w = sum(n*x for n,x in zip(Nq,q))/81
    p(f"T3 {k:11s} weighted={w:.4f} (+-0.005) printed={a} ok={abs(w-a)<=0.0100001}")
for i in range(5):
    p("T3 quintile", i+1, "shares sum:", round(rows['transport'][1][i]+rows['hygiene'][1][i]+rows['buildings'][1][i],2))
p("T3 text: 96% =", .77/.80)
# A2 GRIM on count means
for nm, m in [("projects 48-52","77.04"),("projects 1948","5.716"),("projects 1949","21.79"),("projects 1950","23.04"),
              ("transp 48-52","37.80"),("transp 1948","3.778"),("transp 1949","9.654"),("transp 1950","11.80")]:
    p(f"A2 GRIM {nm:15s} mean {m}: n=79 {grim(m,79)}  n=81 {grim(m,81)}")
p("A3 text check: grants-for-transport coef col2 -1570.916 m per $M; 22 km implies sigma =", 22000/1570.916, "$M; text says $15M -> 15*1570.916 =", 15*1570.916, "m; SD dep var 22,095 m")
open(OUT,"w").write("\n".join(L))
