"""Ledger rows for the FD work with official 1991 census data (PLAN.md addenda 5 and 7). Numbers from v5_covariate_validation.csv,
v5_mechanism.csv, v5_regs.csv, v7_size.csv and the layer regressions printed by the addendum-7 check."""
import sys
import pandas as pd
sys.path.insert(0, "D:/Giorcelli_Audit/code")
from checks import log_finding

O = "D:/Giorcelli_Audit/27_independent_exposure/"
P = "EJ2023_FD"
V = pd.read_csv(O + "v5_covariate_validation.csv").set_index("package")
SRC = "ISTAT, 13th census 1991, variables by census section (dati-cpa_1991.zip, SHA-256 archived), summed to 8,100 municipalities; total population 56,778,031; population equal to the official boundary file in all 8,100 (code/indep_census1991_build.py)"
log_finding({"paper": P, "id": "RECON-fd-census-covariates", "category": "NULL_RESULT",
    "location": "EJ 2023 matching covariates from the 1991 census (package matching_sample.dta)", "printed": "population, area, density, number of buildings, share of homeowners, share under three",
    "calculation": SRC + ". Compared with the package's matching file on the re-identified rows",
    "result": f"The package's census covariates agree with ISTAT's. Population within a relative tolerance of 0.1% in {int(V.loc['pop_1000','identical'])} of {int(V.loc['pop_1000','n'])} rows; share of homeowners within the same tolerance in "
              f"{int(V.loc['share_ab_proprieta','identical'])} (correlation {V.loc['share_ab_proprieta','pearson']:.3f}); area correlation {V.loc['superficie_census','pearson']:.4f}; the package's number of buildings "
              f"is about {V.loc['tot_abitazioni','median_ratio']:.2f} of total dwellings (correlation {V.loc['tot_abitazioni','pearson']:.3f}), consistent with occupied dwellings; share under three against ISTAT's share under five "
              f"has rank correlation {V.loc['share_sotto_3','spearman']:.2f} (different age band)",
    "innocent_explanation": "", "resolving_evidence": "n/a, check passed"})

M = pd.read_csv(O + "v5_mechanism.csv")
m0 = M[M.test.str.startswith("prewar share on asinh")]
log_finding({"paper": P, "id": "RECON-fd-mechanism-prewar-buildings", "category": "4",
    "location": "EJ 2023 section 2.1 and Table 3 / appendix Table A3: bombing lowered the share of pre-war buildings, which raised cadastral values and exposure to the 1993 property tax",
    "printed": "target-adjacent municipalities have about 2.7 points fewer pre-war buildings (package: -2.666)",
    "calculation": SRC + ". Share of occupied dwellings built before 1946. (a) Treated against control layer (package layers), non-capital municipalities, SE clustered by province; "
                   "(b) the same share on asinh(THOR tons after 3 Sept 1943), all non-capital municipalities. Region-FE and tonnage specifications fixed in addendum 5; log-population and quintile "
                   "controls for the layer comparison are post hoc (addendum 7)",
    "result": ("Mixed. The published gap reproduces from official data: -2.95 (1.34) with region FE and -2.16 (1.03), p 0.035, with the paper's controls (linear population, altitude, rural). "
               "It does not survive a flexible control for size: -0.19 (0.83) with log population, -0.42 (0.85) with population quintiles; with pair FE -3.78 (1.43), with pair FE and log population -0.20 (0.95). "
               "Treated-layer municipalities are larger (median 2,269 against 1,597 residents, mean 4,334 against 3,347) and larger municipalities have newer housing. "
               f"Across all municipalities the pre-war share falls with THOR tonnage with region FE ({m0.iloc[0].b:.2f} ({m0.iloc[0].se:.2f})) and not once log population and area are held fixed "
               f"({m0.iloc[1].b:.2f} ({m0.iloc[1].se:.2f})). The first link of the paper's chain is therefore not distinguishable from a size difference in official data. "
               "Under the fully rebuilt design C5 the layer gap is -0.40 (1.16)"),
    "innocent_explanation": "bombing may have raised later population growth, in which case size is an outcome of bombing and should not be held fixed; 1991 population is measured after the war",
    "resolving_evidence": "pre-war (1936) population by municipality, to hold size fixed before the bombing"})

S = pd.read_csv(O + "v7_size.csv")
def g(v, spec, o, t):
    x = S[(S.vid == v) & (S.spec == spec) & (S.outcome == o) & (S.term.astype(str) == t)].iloc[0]
    return f"{x.b:.2f} ({x.se:.2f}) p={x.p:.3f}"
log_finding({"paper": P, "id": "RECON-fd-size-by-year-controls", "category": "4",
    "location": "EJ 2023 Table 5 and Figure 3, published specification plus size-by-year controls",
    "printed": "12.321 (4.481); 2.475; about 15 and 23",
    "calculation": "Post hoc, fixed in addendum 7 before running: package layers and published specifications, adding log 1991 population x year FE, or 1991 population quintile (decile) x year FE "
                   "(code/indep_exposure_fd_size.do). The revenue and labour-force specifications already include a linear population trend; the nursery specification has none",
    "result": ("Local-tax revenue: unchanged, " + g(0, "lpop", "rev_tax", "post") + " with log population x year, " + g(0, "quint", "rev_tax", "post") + " with quintiles. "
               "Women in the labour force: " + g(0, "lpop", "attivi_f", "2001") + " (2001) and " + g(0, "lpop", "attivi_f", "2011") + " (2011) with log population x year; unchanged with quintiles. "
               "Nursery pupils: from 2.48 to " + g(0, "lpop", "nursery", "post") + " with log population x year, " + g(0, "quint", "nursery", "post") + " with quintiles, " + g(0, "decile", "nursery", "post")
               + " with deciles. The nursery result is largely a differential trend by municipality size; revenue is not"),
    "innocent_explanation": "the nursery outcome is a count of pupils, which scales with size; a per-capita version would be the natural check",
    "resolving_evidence": "nursery pupils per child under three"})

R5 = pd.read_csv(O + "v5_regs.csv")
def h(v, o, t):
    x = R5[(R5.vid == v) & (R5.outcome == o) & (R5.term.astype(str) == t)].iloc[0]
    return f"{x.b:.2f} ({x.se:.2f}) p={x.p:.3f}"
log_finding({"paper": P, "id": "RECON-fd-fully-independent-design", "category": "4",
    "location": "EJ 2023 Table 5 and Figure 3, design rebuilt with no package input other than outcomes",
    "printed": "12.321; 2.475; about 15 and 23",
    "calculation": "C5 (addendum 5): targets from THOR, geography and covariates from ISTAT (population and square, area and square, density, dwellings, share owners, share under five, region FE), "
                   "logit, caliper 0.2 SD, optimal one-to-one without replacement over all 1991 municipalities; 504 pairs (B), 506 (A); standardised differences of all covariates below 0.04 in absolute value",
    "result": ("Assignment B: revenue " + h(21, "rev_tax", "post") + ", nursery " + h(21, "nursery", "post") + ", women 2001 " + h(21, "attivi_f", "2001") + ", 2011 " + h(21, "attivi_f", "2011")
               + f", joint leads p {R5[(R5.vid == 21) & (R5.term == 'leads_p')].p.iloc[0]:.3f}. Assignment A: revenue " + h(22, "rev_tax", "post") + ", nursery " + h(22, "nursery", "post")
               + ", women 2001 " + h(22, "attivi_f", "2001") + ", 2011 " + h(22, "attivi_f", "2011")
               + ". All signs for revenue and nursery match the paper with about half the published size; the labour-force leads reject, so this wider design is not cleaner than the published one. "
                 "It changes the study population and is not an estimate of the same parameter"),
    "innocent_explanation": "a wider universe and different matched sample", "resolving_evidence": "the authors' matching script"})
print("logged 4")
