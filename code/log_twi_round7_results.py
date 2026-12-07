"""TWI round 7 result robustness (S0-S6c), 2026-12-06. Numbers read from 18_twi_checks/T13_results_*.csv."""
import os, sys, glob
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from checks import log_finding
r = pd.concat([pd.read_csv(f) for f in glob.glob("D:/Giorcelli_Audit/18_twi_checks/T13_results_*.csv")]).drop_duplicates(["spec", "outcome"])
def g(spec, y, k): x = r[r.spec.str.startswith(spec) & (r.outcome == y)].iloc[0]; return f"{x[f'b{k}']:.3f} ({x[f'se{k}']:.3f})"
def p(spec, y): x = r[r.spec.str.startswith(spec + " ") & (r.outcome == y)].iloc[0]; return f"{x.pre_p:.3f}"
specs = [s for s in ["S0", "S1", "S5", "S6b", "S6c", "S6d", "S6e", "S6f", "S6g"] if r.spec.str.startswith(s + " ").any()]
res = "; ".join(f"{s}: sales k1 {g(s+' ','ln_annual_sales',1)} k8 {g(s+' ','ln_annual_sales',8)} k10 {g(s+' ','ln_annual_sales',10)}, TFP k10 {g(s+' ','ln_tfpr',10)}, ROA k10 {g(s+' ','ln_roa',10)}, pre-test p sales {p(s,'ln_annual_sales')} TFP {p(s,'ln_tfpr')}" for s in specs)
print(res)
log_finding({
    "paper": "JPE2022_TWI", "id": "RES-twi-robustness", "category": "NULL_RESULT",
    "location": "JPE 2022 Figure 3 and text pp. 1636, 1650 (sales +5.3% within a year, 21.7% period 8; TFP 6% to 27%; ROA up to 11%)",
    "printed": "event-study effects of TWI training on sales, TFP, ROA",
    "calculation": ("code/twi_round7_results.py on the authors' data, run list fixed before estimates: S0 published spec; S1 application clock + firm + cell x year FE; "
                    "S5 + pre-application growth x year; S6b firm + cell x application-day x calendar-year FE (same cell, same application day, same year); S6c S6b on mixed cell-days "
                    "(estimation sample 756 firms, 497 cell-days, 287 clusters, 12,096 firm-years; the 1,898 firms and 636 mixed cell-days quoted earlier describe the applicant "
                    "universe before the balanced-panel restriction); S6d S6b plus the standalone event-time indicators (post_16 absorbed and dropped); S6e the same fixed effects "
                    "with the common application clock (S6d and S6e added after Round 8 review, before their estimates were seen). S2 and S6 (firm-invariant cell and cell-day FE) "
                    "were numerically identical to S0 in this sample (max difference 4e-15) and are not robustness evidence. S6f and S6g restrict S6e and S6b to cell-days that hold both trained and untrained firms within the final balanced sample: 314 firms, 127 cell-days, 85 clusters, which is the set of firms that actually identifies every same-day comparison (their coefficients equal S6e and S6b almost exactly). S3 and S8 were listed but never completed and are not reported"),
    "result": ("Mixed, mostly favourable. The long-run sales and TFP coefficients remain positive and significant under every specification examined. The first-year sales "
               "coefficient is substantially smaller and not statistically significant in the same-day comparisons (S6b to S6e); it is not shown to be zero or significantly "
               "different from the published one. The joint pre-test for sales rejects in S6b and S6c, not in S6d (p 0.15), and is borderline in S6e. Robustness across "
               "specifications using the same outcome records cannot by itself establish their historical accuracy. " + res),
    "innocent_explanation": "same-day comparisons identify from fewer firms with larger SEs; early effects may be imprecisely estimated there",
    "resolving_evidence": "the underlying assignment records and independent financial statements",
})
