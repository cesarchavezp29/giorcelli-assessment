"""ESMWT WP Jan 2024: N vs bandwidth across Tables 2, 3, A.14, A.15, A.20, A.21 (pages 44, A31-A32, A37).
Values typed from page images 07_pdf_checks/esmwt_rd/esmwt_p44.png and esmwt_p84.png."""
import sys, os
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(__file__))
from checks import log_finding
import numpy as np
rows = [  # table, outcome, bw, N, coef
 ("T2","Promotion",2.69,124579,.256),("T2","PlantMgr",2.15,101372,.201),("T2","GenMgr",2.31,110753,.168),
 ("T2","TopExec",2.48,115414,.037),("T2","CEO",2.56,120432,.024),
 ("T3","Owner",2.71,127362,.109),("T3","Founder",2.65,124579,.098),("T3","Innov",2.46,115887,.038),
 ("T3","Consult",2.51,118143,.055),("T3","SBIC",2.49,117222,.029),
 ("A20","Promotion",2.73,128267,.257),("A20","PlantMgr",2.59,121851,.203),("A20","GenMgr",2.35,110753,.165),
 ("A20","TopExec",2.43,114485,.038),("A20","CEO",2.60,122304,.022),
 ("A21","Owner",2.72,127813,.109),("A21","Founder",2.64,124172,.098),("A21","Innov",2.49,117222,.038),
 ("A21","Consult",2.57,120876,.055),("A21","SBIC",2.53,119054,.029),
 ("A14","all",1.0,47571,None),("A14","all",2.0,94403,None),("A14","all",3.0,140599,None)]
bw = np.array([r[2] for r in rows]); N = np.array([r[3] for r in rows])
b = np.linalg.lstsq(np.c_[np.ones_like(bw), bw], N, rcond=None)[0]
print(f"fit N = {b[0]:.0f} + {b[1]:.0f}*bw")
for r in sorted(rows, key=lambda r: r[2]):
    print(f"{r[0]:4s} {r[1]:10s} bw={r[2]:.2f} N={r[3]:7d} fitted={b[0]+b[1]*r[2]:9.0f} resid={r[3]-(b[0]+b[1]*r[2]):7.0f}")
print("\nSharp vs fuzzy, same outcome:")
sharp = {r[1]: r for r in rows if r[0] in ("T2", "T3")}
for r in rows:
    if r[0] in ("A20", "A21"):
        s = sharp[r[1]]
        print(f"{r[1]:10s} sharp {s[4]:.3f} (bw {s[2]}, N {s[3]}) fuzzy {r[4]:.3f} (bw {r[2]}, N {r[3]}) expected fuzzy if FS=0.97: {s[4]/0.97:.3f}")

log_finding({"paper": "WP2024_ESMWT", "id": "RD-fuzzy-identical", "category": "4",
    "location": "ESMWT WP Jan 2024, p.44 Table 3 vs p.A37 Table A.21 (verified on page images 07_pdf_checks/esmwt_rd/)",
    "printed": "Table 3 sharp RD: .109 .098 .038 .055 .029, SE .029 .026 .006 .015 .005, bw 2.71 2.65 2.46 2.51 2.49. Table A.21 fuzzy RD: .109 .098 .038 .055 .029, SE .029 .026 .010 .015 .009, bw 2.72 2.64 2.49 2.57 2.53, different N",
    "calculation": "fuzzy = reduced form / first stage; text p.24 reports >97% compliance above and 0% below, so on a common sample fuzzy would be about 3% larger (.112 .101 .039 .057 .030). Table A.20 vs Table 2: General Manager and CEO fuzzy estimates are smaller than sharp (.165 vs .168, .022 vs .024)",
    "result": "all five fuzzy coefficients equal the sharp ones to three decimals despite different bandwidths and samples, and three SEs repeat exactly. Possible only if reduced-form changes from the bandwidth shift exactly offset the 1/0.97 scaling in every column",
    "innocent_explanation": "Table 3 coefficients pasted into A.21 by mistake, with bandwidth and N rows updated",
    "resolving_evidence": "no data released; author's code and data"})
log_finding({"paper": "WP2024_ESMWT", "id": "RD-N-bandwidth", "category": "4",
    "location": "ESMWT WP Jan 2024, pp.44, A31, A37: Observations and Bandwidth rows of Tables 2, 3, A.14, A.20, A.21",
    "printed": "General Manager N = 110,753 at bw 2.31 (Table 2) and at bw 2.35 (Table A.20); bw 2.46 N 115,887 > bw 2.48 N 115,414; Founder bw 2.65 and Promotion bw 2.69 both 124,579",
    "calculation": "OLS of N on bandwidth over 23 columns: N = 1,711 + 46,342*bw. 20 columns lie within 180 of the line. The three exceptions are all in Table 2: Promotion (bw 2.69) -1,793, General Manager (bw 2.31) +1,991, Top Executive (bw 2.48) -1,226. Two of them repeat another column's N exactly: Promotion = Table 3 Founder (124,579), General Manager = Table A.20 General Manager (110,753)",
    "result": "three Observations cells in Table 2 are inconsistent with the bandwidth-sample relation that every other column follows, two of them duplicating another cell",
    "innocent_explanation": "Observations cells copied from neighbouring columns or tables when the table was assembled",
    "resolving_evidence": "no data released; author's code and data"})
log_finding({"paper": "WP2024_ESMWT", "id": "match-period", "category": "5",
    "location": "ESMWT WP Jan 2024 p.12 vs p.B1 (PDF p.99)",
    "printed": "'matched 74.6 percent of applicant students at least once between 1950 and 1975' vs 'matched 74.6 percent of applicant managers at least once between 1950 and 1970'",
    "calculation": "text comparison", "result": "same rate with two different end years",
    "innocent_explanation": "typo", "resolving_evidence": "none needed"})
