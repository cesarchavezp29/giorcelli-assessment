"""TWI appendix Table A15 (p. A24, verified on 07_pdf_checks/twi/appx_p24.png): symmetry signature
of the 11,536 nonapplicant firms, compared with applicants (Table 1). Pattern raised by an external
reviewer after seeing the data, so it is exploratory and needs a base rate."""
import sys, os, math
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(__file__))
from checks import log_finding
A15 = [("Employees",618.26,98.90,265,970),("Foundation year",1923,2.03,1916,1930),("Sales",90.00,0.01,89.95,90.05),
       ("ROA",0.07,0.01,0.05,0.09),("Repairs",1.35,0.26,0.90,1.80),("Bonus",2.25,0.78,0.90,3.60),
       ("Years educ",7,1.05,3,11),("Age workforce",23.02,5.02,4,42)]
for nm, m, sd, lo, hi in A15:
    print(f"{nm:16s} (mean-min)/sd={(m-lo)/sd:5.2f} (max-mean)/sd={(hi-m)/sd:5.2f} uniform SD={(hi-lo)/math.sqrt(12):.3f} printed SD={sd}")
log_finding({"paper": "JPE2022_TWI", "id": "A15-symmetry", "category": "4",
    "location": "JPE 2022 appendix p.A24 Table A15 (nonapplicants, N=11,536) vs paper Table 1 (applicants)",
    "printed": "e.g. Employees 618.26 / 98.90 / 265 / 970; Repairs 1.35 / 0.26 / 0.90 / 1.80; Bonus 2.25 / 0.78 / 0.90 / 3.60; Age 23.02 / 5.02 / 4 / 42",
    "calculation": "code/twi_a15_symmetry.py: 8 of 19 continuous variables have the mean at the midpoint of [min,max] within rounding; min and max are equidistant in SD units for employees (3.57/3.56), education (3.81/3.81), age (3.79/3.78), foundation year, sales, ROA, repairs, bonus; Repairs and Bonus SDs equal the uniform SD (hi-lo)/sqrt(12) = 0.260 and 0.779. Applicants in Table 1: 0 of 14 at the midpoint, size variables right-skewed with (max-mean)/(mean-min) of 12 to 21",
    "result": "nonapplicant distributions are symmetric, often exactly, while the same variables for applicants (and in AER 2019) are strongly skewed as firm-size data usually are. The age minimum of 4 is the mirror of the maximum 42 around the mean 23",
    "innocent_explanation": "trimming or winsorizing of the nonapplicant sample at symmetric quantiles; variables imputed for nonapplicants",
    "resolving_evidence": "JPE replication package nonapplicant file; NARA RG 211 and financial manuals for a sample of nonapplicant firms"})
print("logged")
