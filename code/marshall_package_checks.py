"""JEH 2023 (Bianchi and Giorcelli), openICPSR 167821: resolve PDF-M1, PDF-M2 and the FD cross-paper aid item.

PDF-M1: Table 1 Panel A firms <=10 (747) + >10 (42) = 789 vs total 863 (post-1950).
PDF-M2: Appendix Table A2 col 2 count means with N = 79 fail GRIM (pass at 81).
MP-aid: province aid values in the JEH package vs the FD (EJ 2023) package.
"""
import sys, glob, os
import numpy as np
import pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
pd.set_option("display.width", 220)
B = "D:/Giorcelli_Audit/downloads/pkg_marshall/x/ICPSR_167821-V1.1/"

print("== PDF-M1 ==")
d = pd.read_stata(B + "sum_stat_ind.dta", convert_categoricals=False)
s = d[(d.keep_industry_3 == 1) & (d.keep_regione_2 == 1)]
for lab, m in [("pre-1950", s.year < 1950), ("post-1950", s.year >= 1950)]:
    x = s[m]
    both = x.es_less_equal_10.notna() & x.es_more_10.notna()
    only_tot = x.tot_es.notna() & ~both
    gap = (x.tot_es - x.es_less_equal_10 - x.es_more_10)[both & x.tot_es.notna()]
    print(f"  {lab}: N tot {x.tot_es.notna().sum()}, N size {both.sum()}, obs with total but no size split {only_tot.sum()}")
    print(f"     mean tot_es {x.tot_es.mean():.2f}; on common obs {x.tot_es[both].mean():.2f}; <=10 {x.es_less_equal_10.mean():.2f}; >10 {x.es_more_10.mean():.2f}")
    print(f"     tot - (<=10 + >10) on common obs: nonzero in {int((gap.abs() > 1e-6).sum())}, mean gap {gap.mean():.2f}, sum gap {gap.sum():.0f}")
    if only_tot.sum():
        cols = [c for c in ["province", "provincia", "prov", "industry", "industria", "year"] if c in x.columns]
        print("     obs with total only:\n", x.loc[only_tot, cols + ["tot_es"]].to_string())
print("  columns:", list(d.columns)[:40])
