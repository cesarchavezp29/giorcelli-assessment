import sys, pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
P = sys.argv[1]
pj = pd.read_stata(P + "/projects.dta")
cpi = {1948: 24.1, 1949: 23.8, 1950: 24.1, 1951: 26.0, 1952: 26.5}; c10 = 218.056
T = Pb = H = 0; Tc = Pc = Hc = 0
for y in range(1948, 1953):
    g = pj[f"n_projects_{y}"] * pj[f"average_project_cost_{y}"]
    t = (g * pj[f"transp_grants_ratio_{y}"]).sum()
    T += t; Tc += t * cpi[y] / c10
    tot = g.sum(); Pb += tot - t; Pc += (tot - t) * cpi[y] / c10
print(f"transport grants: 2010USD {T/1e6:.1f}M ; current USD (year-specific CPI) {Tc/1e6:.1f}M")
print(f"non-transport grants: 2010USD {Pb/1e6:.1f}M ; current USD {Pc/1e6:.1f}M")
rec = (pj.n_projects * pj.average_project_cost)
print("overall share transport (time-aggregated, via share_transportation):", (pj.share_transportation * rec).sum() / rec.sum())
print("transport vs official 348.9M:", Tc/1e6/348.9, " deflator needed to match:", T/348.9e6)
print("non-transport vs official housing+public bldgs 172.7 (+other 45.9 = 218.6):", Pc/1e6/172.7, Pc/1e6/218.6)
