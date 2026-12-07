"""Identification and results tests, Bianchi, Giorcelli and Martino (EJ 2023), fiscal decentralisation. 2026-12-06.
Plan (written before estimation): 25_id_results/EJ2023_FD_plan.md
Code: code/id_res_fd_tests.do, code/id_res_fd_posthoc.do, code/id_res_fd_round2.do, code/id_res_fd_wcr_direct.py (round 2) (Stata 17, reghdfe 6.12.3, boottest)
Outputs: 25_id_results/id_res_fd_results.csv, id_res_fd_posthoc.csv, id_res_fd_main.log, id_res_fd_posthoc_main.log
Sample: municipalities adjacent to the 314 targeted cities (Near targets) vs adjacent to the 314 matched cities, capitals dropped.
'pair' = target-matched city pair (pro_com_bombed_layer_match, 314 groups).
"""
import sys
sys.path.insert(0, r"D:\Giorcelli_Audit\code")
from checks import log_finding

P = "EJ2023_FD"
OUT = "25_id_results/id_res_fd_results.csv"
OUTB = "25_id_results/id_res_fd_posthoc.csv"
R2 = "25_id_results/id_res_fd_round2.csv"
WCR = "25_id_results/id_res_fd_wcr_direct.csv"

log_finding({
    "paper": P, "id": "IDRES-fd-leads", "category": "NULL_RESULT",
    "location": "Figure 3, Table 3 (pre-reform trends 1951-1991)",
    "printed": "pre-LPT coefficients small and insignificant",
    "calculation": f"Figure 3 event study (figure_3.do spec) for women in labour force, employed women, men in labour force, gender gap; joint F of 1951-1981 leads with SE clustered by municipality and by target-matched pair ({OUT}, FD-ID1)",
    "result": ("Joint lead p-values 0.81-0.98 under both clusterings (women LF: p = 0.907 municipality, 0.924 pair). Women LF leads: 1951 -1.25 (17.87), 1961 -2.37 (15.96), 1971 3.00 (11.14), 1981 1.90 (5.40). "
               "Figure 3(a) post coefficients reproduce: 2001 15.30 (6.92), 2011 22.78 (11.01)"),
    "innocent_explanation": "-", "resolving_evidence": "-",
})
log_finding({
    "paper": P, "id": "IDRES-fd-placebo-date", "category": "NULL_RESULT",
    "location": "Section 2.3 (parallel trends 1951-1991)",
    "printed": "-",
    "calculation": f"1951-1991 only; Near x (year >= 1971) and Near x (year >= 1981), Figure 3 controls, municipality and pair clusters ({OUT}, FD-ID2)",
    "result": "All 16 placebo estimates insignificant (p 0.56-0.95). Women LF: post>=1971 3.15 (12.10) p = 0.79; post>=1981 1.00 (12.54) p = 0.94",
    "innocent_explanation": "-", "resolving_evidence": "-",
})
log_finding({
    "paper": P, "id": "IDRES-fd-size-imbalance", "category": "4",
    "location": "p. 1754 and Table 2 col. 2: 'target-adjacent and target-distant municipalities were similar in terms of observable characteristics'",
    "printed": "46 variables in 1991, one significant at 5%; women LF differ by 11.5 (1.1% of mean)",
    "calculation": f"1951 levels and 1951-1991 changes on Near targets with region and pair FE, altitude and rural controls, pair-clustered ({OUT}, FD-ID3a); raw group means from census_8mila.dta",
    "result": ("Near-target municipalities are larger: raw mean population 4,323 vs 3,362 in 1991 and 4,067 vs 3,286 in 1951. Within pairs, 1951 population +556 (190) p = 0.004, women in LF +56.1 (25.4) p = 0.028, "
               "men in LF +189 (56) p < 0.001; 1951-91 change in women in LF +64.5 (38.3) p = 0.093, population +212 (188) p = 0.26. "
               "Table 2's balance regressions control for 1991 population, so this size gap does not appear there. The main specification absorbs year x 1991-population-decile effects and the leads are flat (IDRES-fd-leads), "
               "so the gap is handled by design, but the balance statement holds only conditional on size. "
               "Note: 1951 and 1991 population are predetermined relative to the 1993 reform but are measured after the wartime bombing, so they may themselves reflect bombing"),
    "innocent_explanation": "propensity-score matching was on targeted cities, not on their neighbours; size is controlled through population-decile x year FE",
    "resolving_evidence": "-",
})
log_finding({
    "paper": P, "id": "IDRES-fd-variation-exists", "category": "NULL_RESULT",
    "location": "Table 2 Panel A col. 2: share of pre-WWII buildings -2.670 (0.974); change in local-tax revenue 1990-94 23.994 (6.263)",
    "printed": "-2.670 (0.974); 23.994 (6.263)",
    "calculation": f"Table 2 col. 2 specification (pair FE) re-estimated, then with pair-clustered SE ({OUT}, FD-ID3b)",
    "result": ("Pre-WWII buildings -2.666 (0.974; pair cluster 1.097, p = 0.016) [my merge keeps only census_8mila rows, N 2,396; package gives -2.670]; "
               "local-tax revenue change 23.994 (6.263; pair cluster 7.262, p = 0.001). The source of variation exists within pairs as described. "
               "This is a within-package test: the bombing-target list, adjacency and propensity-score matching were taken from the package and not rebuilt independently"),
    "innocent_explanation": "-", "resolving_evidence": "-",
})
log_finding({
    "paper": P, "id": "IDRES-fd-H1H2-robust", "category": "NULL_RESULT",
    "location": "Table 5 Panel A col. 1 (revenue from local taxes 12.321 (4.481)); Panel B col. 1 (pupils in nursery schools 2.475 (0.746))",
    "printed": "12.321 (4.481); 2.475 (0.746)",
    "calculation": f"alternative clustering (pair 314, province 104-105, region 20 + wild cluster restricted bootstrap; H1 bootstrap also implemented directly in Python), pair-year FE, leave-one-region-out (20), drop top 1% by 1991 population ({OUT}, {OUTB})",
    "result": ("Local-tax revenue: pair p = 0.036, province p = 0.045, region-clustered conventional p = 0.0500668 (not below 0.05). Region wild bootstrap (Webb, null imposed, N 47,157, 20 clusters): "
               "direct implementation re-projecting the bootstrap outcome on all nuisance FE in each draw p = 0.023 (0.0228-0.0234 over three seeds, 99,999 draws each); FWL-residual bootstrap with the same draws p = 0.018-0.0186; "
               "boottest after areg 0.0245, boottest on FWL residuals 0.0181 ({WCR}; code/id_res_fd_wcr_direct.py). pair-year FE 27.89 (8.27); LORO 9.58-15.34, all 20 p < 0.05; drop top 1% 12.77 (4.50). "
               "Nursery pupils: pair 2.475 (0.746) p = 0.001, province (0.840) p = 0.004, region bootstrap p < 0.001; pair-year FE 2.936 (0.857); LORO 2.35-3.00 all p <= 0.001; drop top 1% 1.919 (0.506)"),
    "innocent_explanation": "-", "resolving_evidence": "-",
})
log_finding({
    "paper": P, "id": "IDRES-fd-H3-women-LF", "category": "4",
    "location": "Figure 3(a) (women in the labour force +15 in 2001, +23 in 2011); Section 3.7 and App. Fig. A17 A: 'treatment effects retain their statistical significance if standard errors are clustered at the province level'",
    "printed": "15 (2001) and 23 (2011), significant; robust to province clustering",
    "calculation": f"Figure 3 event-study coefficients under alternative clustering, wild bootstrap at region level, pair-year FE, leave-one-region-out, drop top 1%, outcome as women in LF per 100 female residents; and the pre-specified pooled Near x Post(2001, 2011) form ({OUT}, {OUTB})",
    "result": ("2001 / 2011: municipality cluster p = 0.027 / 0.039; pair cluster p = 0.048 / 0.077; province p = 0.089 / 0.107; region p = 0.16 / 0.23, region bootstrap p = 0.155 / 0.233. "
               "Pair-year FE 23.04 (10.20) / 38.18 (17.00), p = 0.025 / 0.025; drop top 1% 12.44 (5.12) / 22.77 (8.94); LORO 2001: 16/20 runs p < 0.05, all p < 0.10; 2011: 11/20 p < 0.05, max p 0.163. "
               "Scale-free share (women LF / female population x 100): 0.21 (0.17) p = 0.20 / 0.55 (0.20) p = 0.006. Pooled Near x Post: 18.77 (14.55) p = 0.20 at baseline and not significant at 5% in any variant (largest: pair-year FE 44.24 (24.13) p = 0.068; share form -0.007)."
               "The point estimates are stable and grow within pairs, but significance depends on the clustering level. "
               "Round 2: the appendix figure is Figure A17 panel A in this appendix version (no Figure A20 in this PDF); running the exact figure_a17.do panel A specification (census_8mila, capitals dropped, cluster cod_pro, N 16,675, 105 provinces) "
               "reproduces 15.30 (8.92) and 22.78 (14.03); 90% CIs [0.50, 30.10] for 2001 (excludes zero) and [-0.50, 46.06] for 2011 (includes zero). "
               "Decomposition of the pooled contrast: lincom mean(2001, 2011) minus mean(1951, 1961, 1971, 1981, 1991=0) = 18.79 (14.62), equal to the pooled 18.77 (14.55); against 1991 only 19.04 (8.69) p = 0.029; "
               "against 1981-1991 18.09 (10.04) p = 0.072; against 1951-1961 20.85 (20.43). The point estimate is the same in all contrasts; the pooled SE is large because the 1951 and 1961 leads (SE 17.9 and 16.0) enter the reference period ({R2})"),
    "innocent_explanation": "treatment is spatially clustered around 314 targets; municipality clustering is a defensible but least conservative choice; the effect is a count in a heavy-tailed size distribution",
    "resolving_evidence": "-",
})
log_finding({
    "paper": P, "id": "IDRES-fd-T5-nursery-SE", "category": "5",
    "location": "Table 5 Panel B, 'Pupils in nursery schools', cols. 1 and 4",
    "printed": "2.475 (0.746); 2.774 (0.775)",
    "calculation": f"table_5.do clusters by municipality (pro_com); re-estimated with municipality, pair, province and robust SE ({OUTB}, T5-SE); package rerun 06_FD/work/rerun/table_5.xls",
    "result": ("Package code gives 2.475 (0.637) and 2.774 (0.766), as does the earlier rerun (rerun/table_5.xls). Matched-pair clustering reproduces the printed values: 0.7456 and 0.7751. "
               "All other Table 5 SEs match municipality clustering (e.g. 12.321 (4.481)). The printed SEs for this row differ from what the package code produces and are reproduced by a more conservative clustering; significance is unaffected. "
               "This corrects the 'reproduction' entry, which recorded all Table 5 SEs as reproducing"),
    "innocent_explanation": "row taken from an earlier run with pair-level clustering",
    "resolving_evidence": "-",
})
print("logged EJ2023_FD IDRES entries")
