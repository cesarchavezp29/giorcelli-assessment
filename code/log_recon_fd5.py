"""Ledger row for the closing FD checks (PLAN.md addendum 9). Numbers from v9_nursery.csv, v9_regs.csv, v9_size1936_sensitivity.csv,
v9_layer_balance.csv, v9_variants_info.csv."""
import sys
import pandas as pd
sys.path.insert(0, "D:/Giorcelli_Audit/code")
from checks import log_finding
O = "D:/Giorcelli_Audit/27_independent_exposure/"
N = pd.read_csv(O + "v9_nursery.csv"); R = pd.read_csv(O + "v9_regs.csv"); S = pd.read_csv(O + "v9_size1936_sensitivity.csv"); B = pd.read_csv(O + "v9_layer_balance.csv")
def n(v, o, sp):
    x = N[(N.vid == v) & (N.outcome == o) & (N.spec == sp)].iloc[0]; return f"{x.b:.2f} ({x.se:.2f}) p={x.p:.3f}"
def r(v, o, t):
    x = R[(R.vid == v) & (R.outcome == o) & (R.term.astype(str) == t)].iloc[0]; return f"{x.b:.2f} ({x.se:.2f}) p={x.p:.3f}"
def s(sm, t):
    x = S[(S["sample"] == sm) & (S.test == t)].iloc[0]; return f"{x.b:.2f} ({x.se:.2f}) p={x.p:.3f}"
def b(d, v):
    return f"{B[(B.design == d) & (B.variable == v)].std_diff.iloc[0]:.2f}"
log_finding({"paper": "EJ2023_FD", "id": "RECON-fd-closing-checks", "category": "4",
    "location": "EJ 2023 Table 5 (nursery pupils), Figure 3 (women in the labour force) and the building-age mechanism",
    "printed": "2.475 pupils; about 15 and 23; -2.7 points of pre-war buildings",
    "calculation": "PLAN.md addendum 9, fixed before running (code/indep_exposure_fd_nursery.do, indep_exposure_fd_v9.py, indep_exposure_fd_regs_v9.do). N1 nursery pupils per child; T1 target classification "
                   "with a common exclusion rule for the layers; P1 sensitivity of the 1936 population results; B1 balance in the layers that enter the regressions",
    "result": ("N1, package layers. Pupils per 100 children under three in 1991: " + n(0, "rate_u3fix", "base") + "; on the 1936 sample " + n(0, "rate_u3fix", "s36base") + " and with log 1936 population x year "
               + n(0, "rate_u3fix", "s36lpop") + ". Per 100 children under five in the official 1991 census: " + n(0, "rate_u5off", "s36base") + " and " + n(0, "rate_u5off", "s36lpop")
               + ". Per 100 children under three in the same year: " + n(0, "rate_u3cont", "base") + " and " + n(0, "rate_u3cont", "s36lpop") + ". Any pupil: " + n(0, "any", "s36base") + " and " + n(0, "any", "s36lpop")
               + ". Under C3 (B) the fixed-denominator rate goes from " + n(18, "rate_u3fix", "s36base") + " to " + n(18, "rate_u3fix", "s36lpop")
               + ". So the per-child estimates are positive in the published specification and are also sensitive to size-dependent trends. "
               "T1. With the exclusion set fixed at the union of THOR-hit and package-flagged municipalities, THOR targets (C3x, 253 pairs): revenue " + r(29, "rev_tax", "post") + ", nursery " + r(29, "nursery", "post")
               + ", women 2001 " + r(29, "attivi_f", "2001") + ", 2011 " + r(29, "attivi_f", "2011") + "; package flag (C4x, 289 pairs): revenue " + r(30, "rev_tax", "post") + ", nursery " + r(30, "nursery", "post")
               + ", women 2001 " + r(30, "attivi_f", "2001") + ", 2011 " + r(30, "attivi_f", "2011")
               + ". In the matching universe the package flags 685 targets, THOR gives positive tonnage to 588, 581 are common, 104 are package-only and 7 THOR-only. "
               "P1. On municipalities whose OCR'd 1951 value equals the census exactly: 1936 log size gap " + s("validated 1951 exact", "log 1936 pop gap, region FE") + ", pre-war dwelling gap "
               + s("validated 1951 exact", "prewar share, region FE") + " and with log 1936 population " + s("validated 1951 exact", "prewar share, region FE + l36") + "; within pairs "
               + s("validated 1951 exact", "prewar share, pair FE") + " and " + s("validated 1951 exact", "prewar share, pair FE + l36") + ". Without the ratio restriction the results are unchanged. "
               "Coverage of the 1936 value: 1,032 of 1,370 treated-layer and 855 of 1,028 control-layer municipalities. Twenty pre-drawn entries read on the page image (p. 380 of the volume): 19 identical, one differs by 6 persons "
               "(Canosa di Puglia 28,377 printed, 28,371 read by OCR). "
               "B1. Standardised differences between treated and control layers, package layers / C3 (B) / C5 (B): log 1936 population " + b("P0", "log pop1936") + " / " + b("C3B", "log pop1936") + " / " + b("C5B", "log pop1936")
               + "; log 1991 population " + b("P0", "log pop") + " / " + b("C3B", "log pop") + " / " + b("C5B", "log pop") + "; share owners " + b("P0", "share_owner") + " / " + b("C3B", "share_owner") + " / " + b("C5B", "share_owner")
               + "; pre-war dwelling share " + b("P0", "share_prewar") + " / " + b("C3B", "share_prewar") + " / " + b("C5B", "share_prewar")
               + ". Matching balances the cities, not the neighbouring municipalities that enter the regressions"),
    "innocent_explanation": "level differences are absorbed by municipality fixed effects; the question is whether trends differ by size",
    "resolving_evidence": "yearly counts of eligible children and nursery places by municipality"})
print("logged 1")
