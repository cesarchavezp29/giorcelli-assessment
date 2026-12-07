"""AER 2019 Appendix Table A.1 (p. A6): regional means weighted by N vs Table 1 (p. 129)."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from checks import log_finding
N = [2301, 1207, 1038, 556, 963]
assert sum(N) == 6065
rows = {  # region means (Lombardia, Veneto, Toscana, Campania, Sicilia), Table 1 total
 "Plants": ([1.54, 1.23, 1.24, 1.13, 1.17], 1.33), "Employees": ([55.65, 46.87, 43.47, 37.89, 39.78], 47.67),
 "Assets": ([1873.49, 1546.73, 1567.89, 1289.28, 1432.55], 1632.59), "Sales": ([1278.90, 1345.98, 978.90, 357.21, 392.26], 1015.63),
 "Value added": ([567.88, 489.76, 398.58, 409.32, 459.10], 491.55), "Age": ([12.58, 13.57, 11.69, 10.38, 12.50], 12.41),
 "log TFPR": ([2.71, 2.44, 2.39, 2.25, 2.21], 2.48), "Export": ([.15, .13, .12, .09, .12], .13), "Family managed": ([.36, .41, .48, .48, .54], .43),
 "Submit": ([.63, .61, .65, .47, .47], .59), "Management": ([.13, .16, .16, .11, .07], .13), "Technology": ([.19, .19, .26, .16, .19], .20),
 "Combined": ([.31, .27, .28, .20, .12], .27)}
for k, (m, tot) in rows.items():
    w = sum(a * b for a, b in zip(m, N)) / sum(N)
    print(f"{k:15s} weighted {w:10.3f}  Table 1 {tot:10.2f}  diff {w - tot:+.3f} ({100*(w-tot)/tot:+.1f}%)")
s = [a + b + c for a, b, c in zip(rows["Management"][0], rows["Technology"][0], rows["Combined"][0])]
print("mgmt+tech+comb by region:", [round(x, 2) for x in s], "vs submit", rows["Submit"][0])
