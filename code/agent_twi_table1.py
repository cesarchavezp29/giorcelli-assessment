"""TWI (JPE 2022) Table 1 (pp.1646-1647, PDF pages 17-18) and appendix Table A15 (A24), Table 2, Table A2."""
import sys, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from checks import sd_bound_check, binary_sd, half_unit, num
from scipy import stats

OUT = "D:/Giorcelli_Audit/07_pdf_checks/twi/agent_twi_table1_out.txt"
lines = []
def p(*a):
    s = " ".join(str(x) for x in a); print(s); lines.append(s)

N, NT = 11575, 6056
NC = N - NT
w = NT / N
# name, mean, sd, min, max, trained, nontrained, pval, binary
T1 = [
("Plants","6.08","1.90","3","14","6.09","6.07",".588",0),
("Employees","1038.32","378.53","543","11283","1036.99","1039.77",".686",0),
("Foundation year","1931","3.73","1912","1936","1930.96","1931.05",".229",0),
("Agriculture",".03",".16","0","1",".03",".03",".678",1),
("Manufacturing",".86",".34","0","1",".86",".86",".746",1),
("Transportation",".09",".29","0","1",".09",".09",".400",1),
("Services",".02",".14","0","1",".02",".02",".624",1),
("Sales","191.78","77.12","75.74","2506.72","191.27","192.34",".444",0),
("Current assets","18.40","8.02","5.31","170.72","18.47","18.33",".341",0),
("Total assets","64.45","25.79","23.03","900.89","64.40","64.51",".808",0),
("TFP","3.87",".49","2.68","5.02","3.87","3.86",".316",0),
("ROA",".03",".01",".01",".09",".03",".03",".010",0),
("Inventory","15.37","6.24","5.21","181.02","15.36","15.38",".854",0),
("Injuries","10.40","5.09","2.40","139.78","10.33","10.47",".141",0),
("Repairs","15.37","7.26","4.04","226.42","15.28","15.48",".134",0),
("Bonus payments","8.27","3.97","1.97","118.42","8.22","8.32",".176",0),
("Share African Americans",".06",".01",".01",".12",".06",".06",".180",0),
("Share women",".05",".01",".01",".09",".05",".05",".703",0),
("Years of education","8.51","1.36","5","12","8.50","8.52",".457",0),
("Age of workforce","28.98","3.53","23","40","28.96","29.00",".611",0),
("Share drafted",".23",".03",".13",".33",".23",".23",".180",0),
("Switched 2-digit",".57",".50","0","1",".57",".57",".556",1),
("Switched 1-digit",".37",".48","0","1",".37",".38",".257",1),
("No. contracts",".68","2.61","0","152",".68",".68",".719",0),
("Value contracts","25.11","293.01","0","27145.94","23.87","26.48",".507",0),
]
p("TWI Table 1: N=11575, trained=6056 (text p.14), weight trained =", round(w,4))
pvals = []
for name, m, sd, lo, hi, mt, mc, pv, b in T1:
    r = sd_bound_check(m, sd, lo, hi, N)
    pooled = num(mt)*w + num(mc)*(1-w)
    # admissible range of pooled mean given rounding of group means
    lo_p = (num(mt)-half_unit(mt))*w + (num(mc)-half_unit(mc))*(1-w)
    hi_p = (num(mt)+half_unit(mt))*w + (num(mc)+half_unit(mc))*(1-w)
    ok_pool = (lo_p <= num(m)+half_unit(m)) and (hi_p >= num(m)-half_unit(m))
    # t-test approx using pooled SD for both groups (group SDs not printed)
    se = num(sd)*math.sqrt(1/NT+1/NC)
    dlo = abs(num(mc)-num(mt)) - half_unit(mt) - half_unit(mc)
    dhi = abs(num(mc)-num(mt)) + half_unit(mt) + half_unit(mc)
    dlo = max(dlo, 0)
    p_hi = 2*stats.norm.sf(dlo/se) ; p_lo = 2*stats.norm.sf(dhi/se)
    ok_p = p_lo - 0.0005 <= num(pv) <= p_hi + 0.0005
    s = f"{name:25s} SDub={r['sd_upper_bound']:<10} sdOK={r['possible']}  pooled={pooled:.3f} range[{lo_p:.3f},{hi_p:.3f}] printed={m} poolOK={ok_pool}  p-range[{p_lo:.3f},{p_hi:.3f}] printed={pv} pOK={ok_p}"
    if b:
        bl, bh = binary_sd(m, N)
        s += f"  binarySD[{bl:.3f},{bh:.3f}] printed={sd} binOK={bl-half_unit(sd) <= num(sd) <= bh+half_unit(sd)}"
    p(s)
    pvals.append(num(pv))
p("Table 1 p-values: n=", len(pvals), " <.05:", sum(x<.05 for x in pvals), " <.10:", sum(x<.10 for x in pvals), " KS vs U(0,1):", stats.kstest(pvals,'uniform'))
# value of contracts: implied trained share from pooled
p("Implied trained share from Value contracts:", (26.48-25.11)/(26.48-23.87), " vs 6056/11575 =", w)
p("Implied pooled value contracts with printed group means:", 23.87*w+26.48*(1-w))
# outlier z for value of contracts
p("Value contracts max z =", (27145.94-25.11)/293.01, " max possible z for n=11575: sqrt(n-1)=", math.sqrt(N-1))
p("Single obs at max contributes SD:", math.sqrt((27145.94-25.11)**2/(N-1)))
p("Text: 12,018,503 workers / 60,521 establishments =", 12018503/60521, "; 11575*1038.32 =", 11575*1038.32, "; .86*11575*6.08 =", .86*11575*6.08)
p("Text: 25,393 eligible - 11,575 applicants =", 25393-11575, " (text p.15 says 13,857 nonapplicants; A15 note says 13,818)")

# Table 2 and A2 p-value distributions
T2 = [.32,.76,.69,.55,.92,.14,.76,.65,.35,.60,.77,.40,.94,.14,.86,.55,.48,.25,.36,.21,.45,.47,.86,.51,.08,.44,.26,.34,.07,.11,.69,.66,.45,.32,.32,.35,.15,.46,.68,.50]
A2 = [0.46,0.93,0.45,0.49,0.40,0.77,0.38,0.70,0.59,0.64,0.53,0.65,0.66,0.40,0.78,0.73,0.15,0.57,0.32,0.17,0.97,0.21,0.97,0.47,0.40,0.91,0.82,0.90,0.80,0.49,0.79,0.46,
0.60,0.98,0.59,0.54,0.30,0.84,0.47,0.67,0.70,0.46,0.59,0.70,0.47,0.49,0.66,0.81,0.19,0.66,0.41,0.23,0.98,0.22,0.96,0.52,0.41,0.75,0.88,0.87,0.82,0.59,0.85,0.11,
0.99,0.62,0.05,0.61,0.79,0.09,0.13,0.82,0.06,0.51,0.38,0.07,0.55,0.67,0.17,0.12,0.64,0.34,0.55,0.13,0.80,0.44,0.63,0.84,0.04,0.95,0.84,0.52,0.84,0.22,0.14,0.18,
0.72,0.70,0.04,0.79,0.87,0.27,0.05,0.67,0.01,0.64,0.18,0.09,0.39,0.38,0.55,0.06,0.28,0.32,0.42,0.06,0.45,0.73,0.86,0.84,0.07,0.64,0.64,0.91,0.41,0.07,0.06,0.79,
0.91,0.67,0.04,0.74,0.39,0.21,0.46,0.71,0.31,0.50,0.21,0.02,0.49,0.39,0.39,0.14,0.55,0.03,0.77,0.35,0.80,0.95,0.39,0.82,0.02,0.70,0.60,0.70,0.36,0.34,0.14,0.27]
for nm, v in [("Table 2", T2), ("Table A2 all", A2), ("A2 panels A-B", A2[:64]), ("A2 panels C-E", A2[64:])]:
    n=len(v); k05=sum(x<.05 for x in v); k10=sum(x<.10 for x in v)
    p(f"{nm}: n={n} <.05={k05} (exp {n*.05:.1f}, binom P(<=k)={stats.binom.cdf(k05,n,.05):.3f}, P(>=k)={stats.binom.sf(k05-1,n,.05):.3f}) <.10={k10} >.90={sum(x>.90 for x in v)} KS={stats.kstest(v,'uniform').pvalue:.3f}")
p("A2 count of rows with 8 values:", len(A2)/8)
open(OUT,"w").write("\n".join(lines))
