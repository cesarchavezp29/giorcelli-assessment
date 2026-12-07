"""ESMWT (WP 2024): Table 1 (p.43), Table A.2 (p.67/A20), Table A.3 (p.68/A21), Table A.33 (p.95/A48)."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from checks import sd_bound_check, binary_sd, grim, num, half_unit
from agent_common import sd_lb_check
from scipy import stats
OUT = "D:/Giorcelli_Audit/07_pdf_checks/esmwt/agent_esmwt_tables_out.txt"
L = []
def p(*a):
    s = " ".join(map(str, a)); print(s); L.append(s)
N, NA, NB = 675463, 205933, 469530
w = NA / N
p("T1 group N sum:", NA + NB, "(printed 675,463; note text says 468,530 below)")
T1 = [("Age","26.54","1.88","22","31","27.29","26.21","0.000",0),("Education","17.03","0.61","16","20","17.69","16.74","0.000",0),
("Tenure","2.61","0.53","1.50","5.00","3.36","2.28","0.000",0),("Employment","4.39","1.19","1.50","9.50","5.18","4.04","0.000",0),
("Econ&Bus","0.47","0.50","0","1","0.48","0.47","0.351",1),("STEM","0.45","0.49","0","1","0.46","0.45","0.298",1),
("Other degree","0.08","0.27","0","1","0.06","0.08","0.274",1),("Gender","0.85","0.36","0","1","0.86","0.85","0.432",1),
("White","0.92","0.27","0","1","0.88","0.93","0.000",1),("Afro-American","0.06","0.24","0","1","0.10","0.04","0.000",1),
("Other race","0.02","0.14","0","1","0.02","0.02","0.453",1),("Marital","0.54","0.49","0","1","0.53","0.54","0.509",1),
("Entry exam","74.70","9.92","37","100","58.45","90.05","0.000",0)]
for nm, m, sd, lo, hi, ma, mb, pv, b in T1:
    ub = sd_bound_check(m, sd, lo, hi, N)
    lo_p = (num(ma)-half_unit(ma))*w + (num(mb)-half_unit(mb))*(1-w); hi_p = (num(ma)+half_unit(ma))*w + (num(mb)+half_unit(mb))*(1-w)
    okp = lo_p <= num(m)+half_unit(m) and hi_p >= num(m)-half_unit(m)
    s = f"{nm:13s} SDub={ub['sd_upper_bound']:<8} ok={ub['possible']} pooled=[{lo_p:.3f},{hi_p:.3f}] printed={m} ok={okp}"
    if b:
        bl, bh = binary_sd(m, N)
        s += f" | binSD=[{bl:.4f},{bh:.4f}] printed {sd} ok={bl - half_unit(sd) <= num(sd) <= bh + half_unit(sd)}"
        # smallest |diff| compatible with rounding and the largest p-value it permits (two-sample z, pooled binary SE)
        dmin = max(0.0, abs(num(ma)-num(mb)) - half_unit(ma) - half_unit(mb))
        se = math.sqrt(num(m)*(1-num(m))*(1/NA+1/NB))
        pmax = 2*stats.norm.sf(dmin/se); dneed = stats.norm.isf(num(pv)/2)*se
        s += f" | min|diff|={dmin:.4f} SE={se:.5f} max p={pmax:.3f} printed p={pv}; |diff| implied by printed p={dneed:.5f}"
    p(s)
p("Entry exam: weighted mean with printed group means =", 58.45*w + 90.05*(1-w), "; with groups swapped =", 90.05*w + 58.45*(1-w), "; printed 74.70")
p("Entry exam: above-80 group mean must be >=80, below-80 group mean <80; printed 58.45 (above) and 90.05 (below)")
z = (80-74.70)/9.92; lam = stats.norm.pdf(z)
p("Normal approx: share above 80 =", stats.norm.sf(z), "; E[above] =", 74.70 + 9.92*lam/stats.norm.sf(z), "; E[below] =", 74.70 - 9.92*lam/stats.norm.cdf(z))
p("Implied below-80 mean if admitted mean = 86.52 (Table A.33):", (74.70*N - 86.52*NA)/NB)
p("Above 80 share:", NA/N, " binary SD:", math.sqrt(NA/N*(1-NA/N)))
p("Text 5.22% of 469,530 =", .0522*NB)
p("--- Table A.2 (N=53,674) ---")
A2 = [("Plants","2.55","0.67","1","6"),("Value Added","2190.13","938.64","1478.49","2890.67"),("Sales","3216.64","1134.52","2673.12","3733.98"),
("Employees","349.62","115.32","100","687"),("TFP","1.85","0.39","1.43","3.71"),("Applicant Managers","12.58","1.44","1","25"),
("Machine repairs","27.33","1.98","12","41"),("Worker injuries","46.53","3.48","25","88"),("Scraped output","0.12","0.06","0.05","0.21"),
("Absenteeism","0.06","0.02","0.01","0.12"),("Inventory/CA","0.75","0.06","0.63","0.824"),("Late orders","0.22","0.09","0.15","0.35")]
for nm, m, sd, lo, hi in A2:
    p(f"{nm:18s}", sd_bound_check(m, sd, lo, hi, 53674), sd_lb_check(m, sd, lo, hi, 53674))
for nm, m, sd in [("Agriculture","0.06","0.24"),("Manufacturing","0.75","0.43"),("Services","0.11","0.31"),("Transportation","0.08","0.27"),
                  ("Maintenance","0.05","0.22"),("Stat ctrl output","0.04","0.20"),("Stat ctrl inputs","0.05","0.22"),("Bonus workers","0.06","0.24"),
                  ("Bonus managers","0.04","0.20"),("Stock monitoring","0.07","0.26"),("Stat records","0.06","0.24"),("Prod planning","0.06","0.24"),("Order prior.","0.08","0.27")]:
    bl, bh = binary_sd(m, 53674); p(f"{nm:18s} binSD=[{bl:.4f},{bh:.4f}] printed {sd} ok={bl-0.005 <= num(sd) <= bh+0.005}")
p("Facilities x applicant managers per facility: 53674*12.58 =", 53674*12.58, " range", 53674*12.575, 53674*12.585)
p("--- Table A.3 (n=218) ---")
A3 = [("Students","205933","944.65","102.21","202","10120"),("Students/yr","41187","188.93","25.69","40","2024"),
("Students/section","40","39.88","2.33","37","42"),("Sections","5148","23.61","12.45","5","253"),("Sections/yr","1030","4.72","2.27","1","52"),
("Faculty","1716","7.88","16.71","3","175")]
for nm, tot, m, sd, lo, hi in A3:
    p(f"{nm:17s} total/218={num(tot)/218:.3f} printed mean {m} GRIM(total-consistent)={abs(round(num(tot)/218, 2)-num(m))<1e-9}",
      sd_bound_check(m, sd, lo, hi, 218), sd_lb_check(m, sd, lo, hi, 218))
p("Students/section check 205933/5148 =", 205933/5148, "; 205933/5 =", 205933/5, "; 5148/5 =", 5148/5, "; 253/5 =", 253/5)
p("--- Table A.33 vs Table 1 col 5 (both 205,933 admitted managers) ---")
for nm, a33, t1 in [("Age","27.61","27.29"),("Education","18.34","17.69"),("Tenure","2.98","3.36"),("Employment","4.87","5.18"),("Econ","0.49","0.48"),
                    ("STEM","0.46","0.46"),("Other deg","0.07","0.06"),("Gender","0.86","0.86"),("White","0.91","0.88"),("Afro","0.07","0.10"),
                    ("Other race","0.02","0.02"),("Marital","0.53","0.53"),("Entry exam","86.52","58.45")]:
    p(f"{nm:11s} A.33={a33} Table1 col5={t1} diff={num(a33)-num(t1):+.2f}")
bl, bh = binary_sd("0.49", 205933); p("A.33 Econ&Bus mean .49 SD .51: max SD for a [0,1] variable =", bh, "-> impossible:", 0.505 > bh)
for nm, m, sd, lo, hi in [("A.33 Value Added vs A.2 range","2367.11","1098.72","1478.49","2890.67"),("A.33 Sales vs A.2 range","3468.91","1346.29","2673.12","3733.98")]:
    p(nm, sd_bound_check(m, sd, lo, hi, 37654))
open(OUT, "w").write("\n".join(L))
