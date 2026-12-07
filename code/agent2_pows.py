"""Ballabio-Giorcelli-Labanca POWs WP: Table 1, A.1, Table 2/3 cross-checks, text claims."""
import sys, os, math
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from checks import binary_sd, sd_upper_bound, half_unit

print("== Table A.1 panel (a) ==")
fr = {"NSW":7262,"VIC":7071,"WA":2354,"Other":602,"SA":412,"TAS":353,"QLD":329}
tot = sum(fr.values()); print("sum", tot, "printed 18,383")
pct = {"NSW":"39.504","VIC":"38.465","WA":"12.805","Other":"3.275","SA":"2.241","TAS":"1.920","QLD":"1.790"}
for k,v in fr.items(): print(f"  {k}: {100*v/tot:.3f} vs {pct[k]}")
print("== Table 1 panel (a) vs A.1 panel (b) ==")
T1 = {"Age":(18269,"29.437","6.061"),"Unmarried":(18261,"0.612","0.487"),"Captured":(18083,"0.998","0.042"),"EmpAgri":(18411,"0.474","0.499"),"Weight":(17522,"64.799","7.236"),"Height":(17697,"167.386","7.497")}
V = {"Age":(7031,29.918,5.579),"Unmarried":(6957,0.602,0.490),"Captured":(7000,0.998,0.040),"EmpAgri":(7071,0.514,0.500),"Weight":(6821,65.298,7.083),"Height":(6957,166.120,6.549)}
O = {"Age":(11238,29.136,6.325),"Unmarried":(11278,0.618,0.486),"Captured":(11057,0.998,0.044),"EmpAgri":(11313,0.449,0.497),"Weight":(10676,64.474,7.306),"Height":(10714,168.213,7.944)}
for k in T1:
    n1,m1,s1 = V[k]; n2,m2,s2 = O[k]; N = n1+n2
    m = (n1*m1+n2*m2)/N
    ss = (n1-1)*s1**2+(n2-1)*s2**2 + n1*(m1-m)**2 + n2*(m2-m)**2
    sd = math.sqrt(ss/(N-1))
    print(f"  {k}: N {n1}+{n2}={N} vs T1 {T1[k][0]} (diff {T1[k][0]-N}); wmean {m:.3f} vs {T1[k][1]}; pooled SD {sd:.3f} vs {T1[k][2]}")
    # extra unknown-state obs needed to move the mean
    extra = T1[k][0]-N
    if extra > 0:
        need = (float(T1[k][1])*T1[k][0] - m*N)/extra
        print(f"     -> the {extra} extra obs would need mean {need:.3f}")
print("Binary SDs:")
for k,(n,p,s) in {"Unm T1":(18261,"0.612","0.487"),"Capt T1":(18083,"0.998","0.042"),"Emp T1":(18411,"0.474","0.499")}.items():
    print(f"  {k}: printed {s}, binary range {binary_sd(p,n)}")
for lab,(n,p,s) in {"Unm VIC":(6957,"0.602","0.490"),"Unm oth":(11278,"0.618","0.486"),"Capt VIC":(7000,"0.998","0.040"),"Capt oth":(11057,"0.998","0.044"),"Emp VIC":(7071,"0.514","0.500"),"Emp oth":(11313,"0.449","0.497")}.items():
    print(f"  {lab}: printed {s}, binary range {tuple(round(x,4) for x in binary_sd(p,n))}")
print("Other-states N for Employed in Agriculture 11,313 vs panel (a) other-states count", tot-7071)

print("== Table 1 panel (b) ==")
for lab,m,s in [("At least one tractor",'0.720','0.391'),("Two or more",'0.555','0.442')]:
    print(f"  {lab}: printed SD {s}; if 0/1 parish indicator SD would be {tuple(round(x,4) for x in binary_sd(m,1680))}; [0,1]-bounded max {sd_upper_bound(m,'0','1',1680):.4f}")
for lab,m,s in [("maize acres","16.742","68.178"),("potato acres","30.128","161.989"),("grape acres","25.668","605.922"),("beet acres","1.279","20.195"),("maize %","0.092","0.323"),("potato %","0.214","0.995"),("grapes %","0.075","1.367"),("beet %","0.004","0.066"),("tractors/100ha","0.113","0.515"),("workers/100ha","0.907","3.717")]:
    mm, ss = float(m), float(s); n=1680
    implied_max = ((n-1)*ss**2 + n*mm**2)/(n*mm)
    print(f"  {lab}: nonneg max-SD m*sqrt(n)={mm*math.sqrt(n):.2f} >= {s}; implied minimum of the max obs = {implied_max:.1f}")
print("  wheat% vs acres ratio of means:", round(100*1616.452/23517.43,2), "vs 5.825; maize", round(100*16.742/23517.43,3), "potato", round(100*30.128/23517.43,3), "grapes", round(100*25.668/23517.43,3), "beet", round(100*1.279/23517.43,4))
print("  text: beet 0.008% of area pre-war; Table 1 beet % all-years mean 0.004")
print("  277 parishes with >=1 POW /1680 =", round(277/1680,3), "/1360 =", round(277/1360,3), "(text: 19% of all parishes)")
print("== sample sizes: 1,680 parishes x 5 = 8,400 (App. C); Table 3 N 6,800 = 1,360 x 5; Table 2a 2,720 = 1,360 x 2; Table 2b 1,360 ==")
print("== Table 1 overall means vs Table 3 'Mean D.V.' (est. sample, 1,360 parishes) ==")
for lab, t1, c, y39 in [("All grains",1125.312,1947.631,1626.271),("All grains/worker",30.889,57.069,54.729),("Total prod",1357.081,2001.541,1938.436),("Total prod/worker",34.395,58.593,61.374)]:
    bound = t1*1680/1360
    print(f"  {lab}: Table1 mean {t1} over 8,400 obs -> est.-sample all-year mean <= {bound:.1f} (if excluded 320 parishes were all zero); control mean {c}, 1939 mean {y39}")
print("Control post-period mean implied (all grains): ", round((5*1947.631-2*2491.199)/3,1))
print("== text vs Table 3 ==")
for lab,a,b,txt in [("prod/worker static",11.631,57.069,"~20%"),("total prod 1944",546.171,2001.541,"~27%"),("total prod/worker 1944",23.125,58.593,"~40%"),("total prod/worker 1950",10.357,58.593,"~18%"),("grains/worker 1950",11.605,57.069,"?")]:
    print(f"  {lab}: {a}/{b} = {100*a/b:.1f}% (text {txt})")
print("text 18,432/25,727 =", round(100*18432/25727,1), "% (text 71%)")
print("A.5 col2 1.883/(1.128) t=", round(1.883/1.128,2), "unstarred; SEs clustered at ~45 POW camps (t_44 p~0.10)")

from agent2_log import log
P = "POWs_WP"
log(paper=P, id="W1", category="5", location="Appendix p.A-7 (PDF p.52) Table A.1 panel (a) vs panel (b), Employed in Agriculture",
    printed="Panel (a): total 18,383, Victoria 7,071 (others 11,312); panel (b) Employed in Agriculture Obs: Victoria 7,071, Other States 11,313",
    calculation_result="Other-states N (11,313) exceeds the number of POWs held in other states in panel (a) (18,383-7,071=11,312) by one. Also Table 1 panel (a) Ns exceed Victoria+Other by 25-27 for five of six variables (Age matches exactly); the pooled means/SDs reproduce Table 1 to 3 decimals, so the extra obs are POWs without a state. Innocent: panels built from slightly different extracts.",
    png="07_pdf_checks/pows/pows_p52.png; 07_pdf_checks/pows/pows_p38.png")
log(paper=P, id="W2", category="4", location="p.37 (PDF p.38) Table 1 panel (b) vs p.38-39 Tables 2-3 'Mean D.V.' rows",
    printed="Table 1 (1,680 parishes, 1935-51): grains 1,125.3, grains/worker 30.889, total 1,357.1, total/worker 34.395. Table 3 (1,360 parishes): control mean 1,947.6 / 57.069 / 2,001.5 / 58.593; 1939 mean 1,626.3 / 54.729 / 1,938.4 / 61.374. Table 2 pre-period control mean 2,491.2 / 86.325",
    calculation_result="With nonnegative outcomes in the 320 excluded parishes, the estimation-sample all-year mean is <= 1680/1360 x Table 1 mean (grains 1,390; grains/worker 38.2; total 1,676; total/worker 42.5), below both the control mean and the 1939 mean in every column. Implied control grains/worker falls from 86.3 (1935-39) to 37.6 (post-1943 avg). Reconcilable only if treated parishes are far less productive than controls and post-war levels fall sharply (1944-45 drought). Not impossible; worth a data-level check.",
    png="07_pdf_checks/pows/pows_p38.png; 07_pdf_checks/pows/pows_p39.png; 07_pdf_checks/pows/pows_p40.png")
log(paper=P, id="W3", category="5", location="p.14 sec 3 text vs Table 1 panel (b) (PDF p.38); p.21 sec 6.2",
    printed="'parishes that reported employing at least one prisoner in 1944-45 (19% of all parishes)'; Table 1 'POWs relative to 1939 employment (parishes with >=1 POW)' Obs 277; text 'most (72% of) parishes having at least one tractor in 1939... 55% of parishes having more than one'; Table 1 shares 0.720 (SD 0.391), 0.555 (SD 0.442)",
    calculation_result="277/1,680=16.5% (277/1,360=20.4%), not 19% (innocent: ratio needs positive 1939 employment). If the tractor rows were parish-level 0/1 indicators SD would be 0.449 and 0.497; printed SDs are lower, so the variables are fractional (e.g. averaged over 1935 and 1939 or over census entries), and the text's '72% of parishes' wording is loose.",
    png="07_pdf_checks/pows/pows_p38.png")
print("logged")
