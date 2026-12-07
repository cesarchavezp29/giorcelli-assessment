"""FD (EJ 2023): census_8mila municipal population vs ISTAT official anchors."""
import sys, pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
c = pd.read_stata(sys.argv[1], convert_categoricals=False)
print("rows", len(c), "municipalities", c.pro_com.nunique(), "years", sorted(c.year.unique()))
print("rows per year:", c.groupby("year").size().to_dict())
tot = c.groupby("year").popolazione_residente.sum()
official = {1951: 47515537, 1961: 50623569, 1971: 54136547, 1981: 56556911, 1991: 56778031, 2001: 56995744, 2011: 59433744}
for y, v in tot.items():
    o = official.get(int(y))
    print(int(y), f"{v:,.0f}", "official", f"{o:,}" if o else "-", f"diff {100*(v-o)/o:+.3f}%" if o else "")
print("missing popolazione_residente by year:", c.groupby("year").popolazione_residente.apply(lambda s: s.isna().sum()).to_dict())
print("pop_residente vs popolazione_residente identical share:", (c.pop_residente == c.popolazione_residente).mean())
w = c.pivot_table(index="pro_com", columns="year", values="popolazione_residente")
same = w[(w[2001] == w[2011])].index.tolist()
print("municipalities with identical 2001 and 2011 population in file:", len(same), same[:40])
