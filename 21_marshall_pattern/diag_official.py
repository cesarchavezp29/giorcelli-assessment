import sys, pandas as pd, numpy as np
sys.stdout.reconfigure(encoding="utf-8")
P = sys.argv[1]
pj = pd.read_stata(P + "/projects.dta", convert_categoricals=False)
pp = pd.read_stata(P + "/pre_prov.dta", convert_categoricals=False)
# BLS CPI-U annual averages (1982-84=100)
cpi = {1948: 24.1, 1949: 23.8, 1950: 24.1, 1951: 26.0, 1952: 26.5, 2010: 218.056}
f = {y: cpi[2010]/cpi[y] for y in range(1948, 1953)}
print("2010/yr CPI factors:", {y: round(v, 3) for y, v in f.items()})
tot10 = 0; totcur = 0
for y in range(1948, 1953):
    v = (pj[f"n_projects_{y}"] * pj[f"average_project_cost_{y}"]).sum()
    tv = (pj[f"n_projects_{y}"] * pj[f"average_project_cost_{y}"] * pj[f"share_transp_{y}"]).sum() if f"share_transp_{y}" in pj else np.nan
    tot10 += v; totcur += v / f[y]
    print(f"{y}: projects={int(pj[f'n_projects_{y}'].sum()):5d}  grants 2010USD={v/1e6:9.1f}M  current USD={v/f[y]/1e6:7.1f}M  lire@575={v/f[y]*575/1e9:6.1f}bn lire@625={v/f[y]*625/1e9:6.1f}bn")
print(f"sum by year 2010USD={tot10/1e6:.1f}M; current={totcur/1e6:.1f}M")
print("projects.dta rows", len(pj), " check: sum n*avg overall", (pj.n_projects*pj.average_project_cost).sum()/1e6)
print("pre_prov reconstruction_grants sum (91 prov) 2010USD M:", pp.reconstruction_grants.sum()/1e6)
R = pp.reconstruction_grants.sum()
for lab, fac in [("1948", f[1948]), ("1951", f[1951]), ("1952", f[1952])]:
    c = R/fac/1e6
    print(f"deflated with {lab} factor: {c:.1f}M current; transport (x0.526)={c*0.526:.1f}M; public bldg (x0.322)={c*0.322:.1f}M; hygiene (x0.152)={c*0.152:.1f}M")
# official MSA 1952 report, Tables C-1, C-8, C-11, C-12 (millions current USD)
off = dict(total_allot=1475.0, msa_eca=1437.9, mdap=37.1, loans=95.6, grant_req_cp=1059.1, cp_avail=1132.2,
           cp_approved=1042.4, cp_transport=348.9, cp_housing_pub=172.7, cp_agri=204.8, cp_other_prod=246.5, cp_other=45.9, cp_manuf=22.6, cp_power=1.0)
print("check C-12 Italy row sum:", off['cp_power']+off['cp_transport']+off['cp_agri']+off['cp_manuf']+off['cp_other_prod']+off['cp_housing_pub']+off['cp_other'])
print("grant requiring counterpart / MSA-ECA allotment:", off['grant_req_cp']/off['msa_eca'])
print("loans / MSA-ECA:", off['loans']/off['msa_eca'], " loans / total:", off['loans']/off['total_allot'])
print("Italy total in 2010 USD at 1948..1952 factors:", [round(off['total_allot']*f[y]/1e3, 2) for y in range(1948, 1953)], "bn")
print("Paper: 74% of $12bn =", 0.74*12, "bn 2010; package sum =", R/1e9, "bn; ratio", R/(0.74*12e9))
print("Paper loans 2% of 12bn =", 0.02*12e9/1e6, "M 2010; package loans sum", pp.loans.sum()/1e6, "M 2010")
print("Paper in-kind 24% of 12bn =", .24*12e9/1e6, "M 2010; package food_drugs sum", pp.food_drugs.sum()/1e6, "M 2010 (Mar-Dec 1948 only)")
print("food_drugs 2010 -> 1948 current:", pp.food_drugs.sum()/f[1948]/1e6, "M")
