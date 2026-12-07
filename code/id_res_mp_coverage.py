"""Coverage of the prewar agricultural years in data_plots.dta (Marshall package): provinces per year and means,
estimation sample keep_regione_2==1. Run: python -I id_res_mp_coverage.py"""
import sys, pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
d = pd.read_stata(r"D:\Giorcelli_Audit\downloads\pkg_marshall\x\ICPSR_167821-V1.1\data_plots.dta", convert_categoricals=False)
k = d[(d.keep_regione_2 == 1) & d.year.isin([1929, 1936, 1937, 1938, 1939])]
rows = []
base = set(k[(k.year == 1937) & k.produzione_due.notna()].prov_num)
for v in ["produzione_due", "vino", "uva", "superficie_due"]:
    for y in [1929, 1936, 1937, 1938, 1939]:
        s = k[(k.year == y) & k[v].notna()]
        ps = set(s.prov_num)
        rows.append(dict(var=v, year=y, n_prov=len(ps), mean=s[v].mean(), median=s[v].median(),
                         same_set_as_1937_wheat=(ps == base), not_in_1937=len(ps - base), missing_vs_1937=len(base - ps)))
out = pd.DataFrame(rows)
pd.set_option("display.width", 250)
print(out.to_string())
# year-to-year ratio of province values (wheat), to spot unit/definition breaks
w = k.pivot_table(index="prov_num", columns="year", values="produzione_due")
for a, b in [(1929, 1936), (1936, 1937), (1937, 1938), (1938, 1939)]:
    r = (w[b] / w[a]).dropna()
    print(f"wheat ratio {b}/{a}: n={len(r)} median={r.median():.3f} p10={r.quantile(.1):.3f} p90={r.quantile(.9):.3f}")
out.to_csv(r"D:\Giorcelli_Audit\25_id_results\id_res_mp_coverage.csv", index=False)
