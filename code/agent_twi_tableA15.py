"""TWI appendix Table A15 (p. A24) plus SD lower-bound checks on TWI Table 1."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from checks import sd_bound_check, binary_sd, num, half_unit
from agent_common import sd_lb_check
OUT = "D:/Giorcelli_Audit/07_pdf_checks/twi/agent_twi_tableA15_out.txt"
L = []
def p(*a):
    s = " ".join(map(str, a)); print(s); L.append(s)
A15 = [("Plants","2.61","0.73","1","4","-3.47","6.08"),("Employees","618.26","98.90","265","970","-420.06","1038.32"),
("Foundation year","1923","2.03","1916","1930","-8.01","1931"),("Agriculture","0.03","0.17","0","1","0.01",".03"),
("Manufacturing","0.86","0.35","0","1","-0.01",".86"),("Transportation","0.09","0.29","0","1","0.01",".09"),
("Services","0.02","0.15","0","1","0.01",".02"),("Sales","90.00","0.01","89.95","90.05","-101.78","191.78"),
("Current assets","1.18","0.29","0.66","1.74","-17.22","18.40"),("Total assets","3.64","0.35","2.95","4.39","-60.81","64.45"),
("TFP","4.09","0.37","3.30","4.74","0.22","3.87"),("ROA","0.07","0.01","0.05","0.09","0.04",".03"),
("Inventory","0.54","0.07","0.28","0.84","-14.83","15.37"),("Injuries","0.88","0.24","0.44","1.62","-9.52","10.40"),
("Repairs","1.35","0.26","0.90","1.80","-14.02","15.37"),("Bonus","2.25","0.78","0.90","3.60","-6.02","8.27"),
("Share AA","0.05","0.01","0.04","0.07","-0.01",".06"),("Share women","0.04","0.01","0.03","0.05","-0.01",".05"),
("Years educ","7","1.05","3","11","-1.51","8.51"),("Age workforce","23.02","5.02","4","42","-5.96","28.98"),
("Share drafted","0.20","0.09","0","0.35","-0.03",".23"),("Switched 2-digit","0.54","0.50","0","1","-0.02",".57"),
("Switched 1-digit","0.35","0.48","0","1","-0.02",".37"),("No. contracts","1.90","7.30","0","123","1.22",".68"),
("Value contracts","18.26","250.76","0","38771","-6.85","25.11")]
N = 11536
for nm, m, sd, lo, hi, d5, mapp in A15:
    ub = sd_bound_check(m, sd, lo, hi, N); lb = sd_lb_check(m, sd, lo, hi, N)
    diff = num(m) - num(mapp); slack = half_unit(m) + half_unit(mapp) + half_unit(d5)
    s = f"{nm:18s} SDub={ub['sd_upper_bound']:<9} ok={ub['possible']}  SDlb={lb['sd_lower_bound']:<9} ok={lb['possible']}  col5 recomputed={diff:.2f} printed={d5} ok={abs(diff-num(d5))<=slack+1e-9}"
    if lo == "0" and hi == "1":
        bl, bh = binary_sd(m, N); s += f"  binSD[{bl:.3f},{bh:.3f}] printed {sd}"
    p(s)
p("Sector col5 diffs sum (must be 0 up to rounding +-0.02 for four half-units):", 0.01-0.01+0.01+0.01)
p("--- TWI Table 1 SD lower bounds (N=11575) ---")
T1 = [("Employees","1038.32","378.53","543","11283"),("Sales","191.78","77.12","75.74","2506.72"),("Current assets","18.40","8.02","5.31","170.72"),
("Total assets","64.45","25.79","23.03","900.89"),("Inventory","15.37","6.24","5.21","181.02"),("Injuries","10.40","5.09","2.40","139.78"),
("Repairs","15.37","7.26","4.04","226.42"),("Bonus","8.27","3.97","1.97","118.42"),("No. contracts",".68","2.61","0","152"),("Value contracts","25.11","293.01","0","27145.94"),
("Plants","6.08","1.90","3","14"),("Foundation","1931","3.73","1912","1936"),("Age","28.98","3.53","23","40"),("Educ","8.51","1.36","5","12")]
for nm, m, sd, lo, hi in T1:
    p(nm, sd_lb_check(m, sd, lo, hi, 11575))
open(OUT, "w").write("\n".join(L))
