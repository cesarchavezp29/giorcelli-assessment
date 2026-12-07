"""Identification and results tests, Bianchi and Giorcelli (JEH 2023), Marshall Plan in Italy. 2026-12-06.
Plan (written before estimation): 25_id_results/JEH2023_Marshall_plan.md
Code: code/id_res_mp_tests.do, code/id_res_mp_posthoc.do, code/id_res_mp_round2.do, code/id_res_ar_sets.py, code/id_res_mp_coverage.py (round 2); code/id_res_mp_round3.do, rewritten code/id_res_ar_sets.py (round 3); RECON rows: code/indep_mp_*.py/.do, outputs 27_independent_exposure/marshall/ (Stata 17, reghdfe 6.12.3, ivreghdfe, boottest)
Outputs: 25_id_results/id_res_mp_results.csv, id_res_mp_posthoc.csv, id_res_mp_main.log, id_res_mp_posthoc_main.log
Coefficients on bombs are per ton of Italian Campaign (IC) bombs (1 SD = 1,681 tons); IV coefficients per USD 1 M of grants.
"""
import sys
sys.path.insert(0, r"D:\Giorcelli_Audit\code")
from checks import log_finding

P = "JEH2023_Marshall"
OUT = "25_id_results/id_res_mp_results.csv"
OUTB = "25_id_results/id_res_mp_posthoc.csv"
R2 = "25_id_results/id_res_mp_round2.csv"
AR = "25_id_results/id_res_mp_ar_sets.csv"
COV = "25_id_results/id_res_mp_coverage.csv"
R3 = "25_id_results/id_res_mp_round3.csv"
ARC = "25_id_results/id_res_mp_ar_archive.csv"
RM4 = "27_independent_exposure/marshall"

log_finding({
    "paper": P, "id": "IDRES-mp-baseline", "category": "NULL_RESULT",
    "location": "Table 6 Panels B-C col. 1 (wheat and corn); Table 7 Panels B-C col. 4 (industrial workers)",
    "printed": "RF 71.220 (25.453), IV 9,445.833 (3,673.788), F 36.01; RF 0.640 (0.202), IV 83.551 (28.260), F 47.05",
    "calculation": f"package do-file specification re-estimated with reghdfe/ivreghdfe ({OUT}, H1-repro, H2-repro)",
    "result": "RF 71.220 (25.461), IV 9,445.833 (3,673.788), KP F 36.01, N 2,244; RF 0.640 (0.202), IV 83.551 (28.260), KP F 47.05, N 5,443. Baselines for the tests below reproduce (RF SE differs in the third decimal)",
    "innocent_explanation": "-", "resolving_evidence": "-",
})
log_finding({
    "paper": P, "id": "IDRES-mp-leads-crops", "category": "4",
    "location": "pp. 522-526: 'amount of reconstruction funds does not predict differences ... during the war or in the postwar years preceding the Marshall Plan' (Fig. 2, App. Fig. A6-A7)",
    "printed": "no pre-1952 differences",
    "calculation": f"reduced-form event study, bombs x year 1938-1969 (1937 omitted, 1963 dropped as in Fig. 2), full published controls, cluster province. Round 2: reghdfe e(sample) frozen, re-estimated by areg on it (province FE absorbed, region-year dummies, same bx list incl. bx_1951, which is zero in sample and omitted by both); bx coefficients equal to reghdfe (max abs diff < 1e-7); conventional cluster Wald and wild cluster restricted bootstrap (Webb, 9,999, seed 12345) on that identical regression ({R2}, R2-1, R2-1b, R2-2)",
    "result": ("Identical regressions: wheat N 2,242, wine and grapes 2,267, 74 clusters. Leads 1938-1950 (13 restrictions): wheat Wald F 5.85 p < 0.001 vs bootstrap p = 0.175; wine F 5.64 p < 0.001 vs 0.344; grapes F 4.85 p < 0.001 vs 0.450. "
               "Leads 1938-1943 (6 restrictions): wheat Wald p = 0.180 vs bootstrap 0.527; wine p = 0.012 vs 0.325; grapes p = 0.013 vs 0.345. Leads 1945-1950: wheat Wald p < 0.001 vs bootstrap 0.079; wine 0.574 vs 0.779; grapes 0.632 vs 0.811. "
               "Single leads insignificant except wheat 1945 = -51.49 per ton (23.75), p = 0.033. The conventional test rejects and the bootstrap does not; with 6-13 restrictions and 74 clusters the bootstrap is the more reliable, but the two disagree. "
               "(Round 1 had run the bootstrap on a sample that kept two singleton provinces, 76 clusters; p-values changed little.)"),
    "innocent_explanation": "cluster-robust Wald tests with many restrictions over-reject; the 1945 dip in heavily bombed provinces is a direct war effect the paper discusses",
    "resolving_evidence": "-",
})
log_finding({
    "paper": P, "id": "IDRES-mp-leads-tractors", "category": "4",
    "location": "p. 528: 'the surge in the number of tractors did not happen immediately after the end of the war, but only after the full disbursement' (App. Fig. A8 A); Table 6 col. 6 IV 67.456",
    "printed": "tractor effect starts after 1952; Table 5 col. 4: no 1937-39 differential trend",
    "calculation": f"same reduced-form event study for tractors (trattrici; 1944 and 1947 not observed); joint tests on the identical frozen-sample regression, N 2,144, 74 clusters ({OUT}; {R2}, R2-1, R2-1b, R2-2)",
    "result": ("Bombs x year is positive and significant from 1940: 1940 0.0445 (0.0183) p = 0.018; 1942 0.0614 (0.0198) p = 0.003; 1945 0.0896 (0.0271) p = 0.001; 1948 0.0836 (0.0289); 1950 0.1012 (0.0378) p = 0.009; "
               "1952 0.1369 (0.0551); 1965 0.9643 (0.3386). Joint tests, Wald vs bootstrap: 1938-1950 p < 0.001 vs 0.180; 1938-1943 p < 0.001 vs 0.326; 1945-1950 p = 0.003 vs 0.020. "
               "At 1 SD of bombs the 1950 gap is 170 tractors (37% of the prewar mean of 454), against 1,621 in 1965. A differential rise in tractors in more-bombed provinces precedes the ERP; it is small relative to the post-1952 divergence"),
    "innocent_explanation": "war-time requisition/replacement patterns or reporting differences; Table 4 already shows tractors are the one prewar level correlated with IC bombing",
    "resolving_evidence": "annual tractor counts by province from the Annuario di Statistica Agraria 1938-1951",
})
log_finding({
    "paper": P, "id": "IDRES-mp-prewar-trend-1929", "category": "4",
    "location": "Table 5 Panel A (prewar trends 1937-1939 only); p. 522: 'we have three consecutive observations before WWII'",
    "printed": "Tons of IC bombs x linear trend, wheat-corn 4.942 (5.409), wine 2.203 (4.141), grapes 3.307 (4.956), N 235",
    "calculation": f"Table 5 Panel A specification re-run on all prewar years in data_plots.dta: wheat-corn 1929, 1936-1939; wine and grapes 1936-1939; also with province and year FE ({OUT}, MP-ID2)",
    "result": ("Package holds wheat-corn for 1929 and 1936 (78 provinces each) and wine/grapes for 1936. Wheat-corn 1929-1939: bombs x trend = 3.640 (1.671), p = 0.032, N 391; with province+year FE 3.666 (1.679), p = 0.032. "
               "Wine 1936-39: 5.945 (3.879) p = 0.13; grapes 7.671 (5.111) p = 0.14. Table 5 reproduces on 1937-39 (4.942, 2.203, 3.307). "
               "The 1929-1939 differential slope is not visible in the 1938-1950 event-study leads (IDRES-mp-leads-crops), so it does not continue linearly into the war years. "
               "Coverage check: 1929 and 1936 wheat data cover the same 78 provinces as 1937-1938 (1939 adds one); means 1.036M, 1.006M, 1.294M, 1.220M, 1.189M (100 kg) for 1929, 1936-1939; "
               "province-level 1936/1929 ratio median 0.97 (p10 0.73, p90 1.28), no sign of a unit break. Wine and grapes 1936 also cover the same 78. Variable definitions for 1929/1936 are not documented in the package, so comparability is supported by coverage and magnitudes only ({COV})"),
    "innocent_explanation": "1929 is a single distant year; agricultural output is volatile; prewar-characteristic trend controls in the main specification may absorb part of it",
    "resolving_evidence": "annual 1929-1936 provincial wheat series",
})
log_finding({
    "paper": P, "id": "IDRES-mp-industry-pretrend", "category": "4",
    "location": "Table 4 (levels only); Table 7 (industrial census 1927, 1937 pre; 1951 pre-ERP); App. Fig. A8 C-F",
    "printed": "IC bombing uncorrelated with prewar industrial levels; no difference in 1951",
    "calculation": f"(a) Table 7 panel with bombs x 1927, bombs x 1951, bombs x 1961+ (1937 omitted), full controls; (b) 1927-1937 change on bombs with region and industry FE, cluster province ({OUT}, MP-ID3)",
    "result": ("(a) with the paper's controls: firms x1927 -0.0146 (0.0189) p = 0.44, x1951 -0.0063 (0.0134) p = 0.64; workers x1927 0.0243 (0.1204) p = 0.84, x1951 -0.164 (0.119) p = 0.17. "
               "(b) without trend controls the 1927-37 change is positively related to IC bombing: firms 0.0322 (0.0120) p = 0.009, workers 0.313 (0.134) p = 0.022, N 684 cells, "
               "about half the post-1952 reduced form for workers (0.640). The industrial results rely on the prewar-characteristic x cubic-trend controls to remove a prewar growth differential; "
               "note the FE-only variant (IDRES-mp-sample-controls) keeps 0.623. "
               "Round 2, adding the paper's predetermined controls (province level, measured before WWII) one at a time to (b), workers: density 0.176 (0.098) p = 0.078; employment rate 0.324 p = 0.024; horsepower 0.171 (0.101) p = 0.093; industry share 0.244 p = 0.043; "
               "agriculture share 0.132 (0.093) p = 0.16; war deaths 0.322 p = 0.017; all six 0.136 (0.070) p = 0.058, N 666. Firms: density 0.0167 p = 0.18; horsepower 0.0168 p = 0.13; agriculture share 0.0212 p = 0.11; others p < 0.02; all six 0.0306 (0.0116) p = 0.010. "
               "Density, horsepower and agricultural share each remove most of the workers association; for firms the association remains with all six controls together ({R2}, R2-9). "
               "Round 3: the no-control regression rerun on the identical 666-cell, 74-cluster sample used with all six controls gives workers 0.313 (0.134) p = 0.022 and firms 0.0322 (0.0120) p = 0.009 "
               "(full sample 0.313 and 0.0322), so the drop to 0.136 for workers is due to the controls, not to the 18 cells (provinces 77 and 83) lost when they enter ({R3}, R3-4)"),
    "innocent_explanation": "prewar growth tracks industrial horsepower and sector shares, which the paper's trend controls include",
    "resolving_evidence": "-",
})
log_finding({
    "paper": P, "id": "IDRES-mp-first-stage-frontline", "category": "NULL_RESULT",
    "location": "Table 6-7 F-statistics; p. 520 (Gustav/Gothic lines predict bombing); exclusion restriction p. 522",
    "printed": "F 36.01 (wheat), 47.05 (workers)",
    "calculation": f"first stage; KP F with region clustering; adding Above-Gustav x Post and Above-Gothic x Post to RF and IV. tot_ad IV with these controls failed numerically in ivreghdfe and was re-estimated by FWL partialling + ivreg2 (validated: baseline 83.551) ({OUT}, {OUTB})",
    "result": ("First stage 0.0075 (0.0013) USD M per ton; KP F 66.1 (wheat) and 75.9 (workers) with region clusters. "
               "Front-line controls, wheat (round 4 correction: rounds 1-2 attached the provincial front-line dummies to the agricultural file by prov_num, but that file has its own codes, so the wheat front-line numbers of rounds 1-2 (IV 7,486; codes 92, 93 missing) were wrong; now linked through code/indep_mp_agri_link.py): "
               "RF 72.25 (25.52) p = 0.006; IV 9,615. Round 5: Above-Gustav x Post is fully absorbed by region x year effects (residual SD 0), which is why ivreghdfe with both terms returned an all-omitted fit; ivreghdfe with the identifiable term (Above-Gothic x Post) gives 9,615 (3,710) p = 0.012, KP F 35.1, N 2,215, 73 clusters. "
               "Same SE from the residualised ivreg2 fit with the exact degrees-of-freedom correction (K = 20 regressors + 482 absorbed): 3,709.7; raw residualised SE 3,263.8; the round-4 ratio approximation gave 3,709 (labels in {RM4}/indep_mp_round5.csv; the correction reproduces the baseline ivreghdfe SE 3,661.417 exactly). "
               "the same sample without the controls gives 9,488 (3,661) p = 0.012, F 35.8. Only Brindisi (agricultural code 15; no row in pre_prov.dta) lacks front-line data. "
               "Workers RF 0.633 (0.188-0.191), IV 82.82 (26.92) p = 0.003, F 47.7, sample unchanged. The front-line dummies come pre-built; they are separable by package latitude (Gothic: 0 up to 43.72 N, 1 from 43.77 N) and the four mis-coordinated provinces are on the same side of both lines with corrected coordinates ({R2}, R2-4; {RM4}/indep_mp_round4_fix.csv; code/indep_mp_round4_fix.do)"),
    "innocent_explanation": "-", "resolving_evidence": "-",
})
log_finding({
    "paper": P, "id": "IDRES-mp-few-clusters", "category": "4",
    "location": "Tables 6-7 (SE clustered by province, 74-76 clusters)",
    "printed": "wheat RF p < 0.01; workers RF p < 0.01",
    "calculation": f"RF and IV clustered by region; wild cluster restricted bootstrap (Webb, 9,999) at region level on the frozen reghdfe e(sample) (round 2); weak-IV-robust Anderson-Rubin sets in IDRES-mp-ar-sets ({OUT}; {R2}, R2-3)",
    "result": ("Wheat: RF 71.22 (27.08) p = 0.019, N 2,244, 16 regions (reghdfe drops the single-province regions 11 and 19 as singletons); IV 9,445.8 (3,841.4) p = 0.027; region bootstrap on the identical sample p = 0.053 "
               "(round 1, with 18 clusters incl. the singletons: 0.051). Workers: RF 0.640 (0.242) p = 0.017, 18 regions; IV 83.55 (32.45) p = 0.020; bootstrap p = 0.018. "
               "The wheat reduced form is not significant at 5% under the region-level bootstrap (p = 0.053); the workers estimate is"),
    "innocent_explanation": "16 region clusters give a conservative test; province clustering is the paper's stated choice",
    "resolving_evidence": "-",
})
log_finding({
    "paper": P, "id": "IDRES-mp-leave-one-region-out", "category": "NULL_RESULT",
    "location": "Tables 6-7 headline estimates",
    "printed": "wheat IV 9,445.833; workers IV 83.551",
    "calculation": f"drop each of the 18 regions in turn ({OUT}, MP-RES2-LORO); provinces per region in each sample ({R2} log)",
    "result": ("18 runs per outcome. Regions 11 and 19 have one province each. In the wheat sample their observations (29 and 30) are dropped by reghdfe as singletons in the baseline, so those two runs reproduce the baseline exactly: 16 informative runs. "
               "In the workers sample those provinces stay in (N 5,443 to 5,371) but their bombing variation is absorbed by region-year FE, and the IV moves only from 83.5510 to 83.5512 / 83.5509: also 16 informative runs. "
               "Wheat RF 45.63-101.14, IV 6,255-12,607, all p < 0.05 (max 0.024), min KP F 20.2. Workers RF 0.535-1.012, IV 67.5-122.4, all p < 0.05 (max 0.017), min KP F 27.4"),
    "innocent_explanation": "-", "resolving_evidence": "-",
})
log_finding({
    "paper": P, "id": "IDRES-mp-top5-bombed", "category": "4",
    "location": "Table 7 col. 4 (industrial workers), Table 6 col. 1 (wheat)",
    "printed": "workers IV 83.551 (28.260); wheat IV 9,445.833 (3,673.788)",
    "calculation": f"(a) drop the five most-bombed provinces of the full 79-province sample (codes 14, 68, 90, 34, 16; 9,522 to 3,561 tons); (b) drop the five most-bombed provinces within each regression's own estimation sample; AR sets in IDRES-mp-ar-sets ({OUT}; {R2}, R2-5)",
    "result": ("Round 4 correction: rounds 1-3 applied the provincial codes 14, 68, 90, 34, 16 to the agricultural file, whose codes differ (Bologna 14, Roma 70, Verona 92, Genova 36, Bolzano 17); the earlier wheat (a) result (IV 15,372, F 10.9) dropped the wrong provinces and is withdrawn. "
               "Corrected: all five are in both samples, and the global top five equal the within-sample top five for wheat. "
               "(a) Wheat RF 73.79 (54.61) p = 0.18, IV 13,951 (11,453) p = 0.23, KP F 2.1, N 2,058, 68 clusters ({RM4}/indep_mp_round4_fix.csv); 68 rather than 69 because dropping Bolzano leaves Trento (agricultural code 81, 32 complete observations) alone in its region, so all its observations are singletons in the region x year effects and are dropped (round 5). Workers RF 0.702 (0.595) p = 0.24, IV 125.4 (103.6) p = 0.23, KP F 3.2: the point estimate rises from 83.55 to 125.45 while precision and the first-stage F collapse. "
               "(b) Within-sample top five: workers identical to (a); wheat drops codes 14, 17, 36, 70, 92, identical to (a). "
               "Without the most-bombed provinces the point estimates stay positive and similar or larger, but neither estimate is significant and the instrument is weak; AR sets become the whole real line"),
    "innocent_explanation": "skewed instrument (mean 1,045, max 9,522 tons); dropping the tail removes most first-stage variation",
    "resolving_evidence": "-",
})
log_finding({
    "paper": P, "id": "IDRES-mp-alt-bomb-measures", "category": "4",
    "location": "package data_plots.dta / data_ind_year.dta: tonnage_prov_best_vero_post, tonnage_prov_lax_post (not described in the paper)",
    "printed": "paper uses one IC bombing measure (tonnage_prov_best)",
    "calculation": f"RF and IV with each alternative measure ({OUT}, MP-RES3)",
    "result": ("'vero': wheat RF 61.32 (22.86), IV 10,652 (4,260) p = 0.015, F 16.3; workers RF 0.613 (0.165), IV 104.3 (37.6) p = 0.007, F 22.1. "
               "'lax': wheat RF 60.79 (17.28) p < 0.001 but IV 19,529 (11,716) p = 0.10, F 4.7; workers RF 0.371 (0.116), IV 115.6 (60.0) p = 0.058, F 6.1. "
               "Reduced forms hold with all three measures; with the 'lax' measure the first stage is weak and the conventional IV loses 5% significance, but the weak-IV-robust AR 95% sets exclude zero: "
               "wheat lax [5,988, 284,497], vero [2,923, 22,989]; workers lax [36.8, 630.0], vero [43.6, 216.7]. The construction of the three measures is undocumented ({AR})"),
    "innocent_explanation": "alternative target-classification rules for 'tactical' strikes kept from earlier drafts",
    "resolving_evidence": "author documentation of the three THOR-based bombing measures",
})
log_finding({
    "paper": P, "id": "IDRES-mp-sample-controls", "category": "NULL_RESULT",
    "location": "fn. 18 (robust to including Sicily and Sardinia); Eq. (1)-(2) trend controls",
    "printed": "results robust to including Sicily and Sardinia",
    "calculation": f"include Sicily and Sardinia; drop all trend controls (FE only) ({OUT}, MP-RES3)",
    "result": ("With Sicily+Sardinia: wheat IV 7,987 (3,432) p = 0.022, F 38.4; workers IV 79.34 (26.73) p = 0.004, F 49.0. "
               "FE only: wheat IV 6,945 (2,369) p = 0.004, F 58.5; workers IV 65.80 (16.90) p < 0.001, F 73.9"),
    "innocent_explanation": "-", "resolving_evidence": "-",
})
log_finding({
    "paper": P, "id": "IDRES-mp-ar-sets", "category": "4",
    "location": "Tables 6-7 IV estimates (wheat col. 1, workers col. 4); weak-instrument tests p. 526 and App. Table A5",
    "printed": "F 36.01 and 47.05; IV 9,445.833 and 83.551",
    "calculation": f"Anderson-Rubin 95% sets (inputs for THOR specs and the corrected wheat_drop5g from code/indep_mp_round4.do and indep_mp_round4_fix.do), cluster-robust by province: invert the test of (Y - b0*G) on the instrument with all FE and controls, solved exactly from FWL residuals (k calibrated to Stata's reduced-form t, cross-checked against the first-stage F; critical value t(G-1)) ({AR}, {ARC}; code/id_res_ar_sets.py)",
    "result": ("Baseline: wheat [2,688, 18,369] (N 2,244, 74 clusters); workers [30.9, 149.3] (N 5,443, 76). Both bounded and exclude zero. Drop top five (global = within-sample after the round-4 code correction): wheat whole real line (F 2.1); workers whole real line (F 3.2); the round-3 wheat global set [1,977, 36,949] came from dropping the wrong agricultural codes and is withdrawn. "
               "THOR instrument (round 4): baseline wheat [2,517, 18,477] (N 2,244, 74 clusters, F 34.8) next to package [2,688, 18,369]; workers [30.2, 150.0] (N 5,443, 76, F 45.8) next to [30.9, 149.3]; "
               "dropping the five largest-THOR provinces of each sample (Bologna, Bolzano, Roma, Trento, Verona): wheat IV 11,922 (11,367) F 1.9, whole real line (N 2,089, 69); workers IV 132.9 (112.5) F 2.9, whole real line (N 5,083, 71). lax: wheat [5,988, 284,497], workers [36.8, 630.0]; vero: wheat [2,923, 22,989], workers [43.6, 216.7]. "
               "Mixed: the baseline sets are bounded and exclude zero, but without the five most-bombed provinces the sets are unbounded (whole real line) and the data are uninformative about the IV coefficient. "
               "AR sets are valid only conditional on instrument validity; they are robust to weak instruments but do not address violations of the exclusion restriction. "
               "Round 3 numerics: explicit discriminant, linear case for negligible A, complex roots rejected, |t| at each endpoint equal to the critical value within 1e-6, acceptance checked at 51 points across the line for unbounded sets; "
               "the calibration factor k reproduces the KP first-stage F to within 0.06% (F_implied / F = 0.9994-0.9998); per-spec S, alpha, beta, cluster-score sums, A, B, C, discriminant, roots archived ({ARC}), including the THOR specs (thor_wheat_base, thor_wheat_drop5own, thor_workers_base, thor_workers_drop5own) and the corrected wheat_drop5g (round 5)"),
    "innocent_explanation": "-", "resolving_evidence": "-",
})

# ---------------- Round 3, Part B: independent reconstruction of the instrument from THOR (27_independent_exposure/PLAN.md, Addendum Marshall)
RM = "27_independent_exposure/marshall"
log_finding({
    "paper": P, "id": "RECON-mp-table1-aggregates", "category": "NULL_RESULT",
    "location": "Table 1 Panel B; pp. 509-511 (instrument definition)",
    "printed": "all attacks 402,045 t (5,771 attacks with province information); Italian Campaign 82,520 t (1,332 attacks); support to ground operations 57,722 / 44,308 t; transport infrastructures 74,332 / 38,212 t (totals, not province means: text p. 510-511, and 44,308 + 38,212 = 82,520)",
    "calculation": f"THOR WWII public file (SHA-256 4802943d...), Italy rows assigned to a municipality; filters fixed before computing any total: window from 1944-03-01 (text: 'after February 1944'), ground = TGT_INDUSTRY direct cooperation, troop concentrations, radio and radar, gun emplacements, V-weapon sites, tactical targets, supply dumps; transport = RR installations/marshalling yards, moving trains, highways and vehicles, transportation facilities; bridges excluded; no air-force filter; tons = TOTAL_TONS ({RM}/thor_table1_panelB.csv; code/indep_mp_thor_aggregates.py)",
    "result": ("Pre-declared definition: Italian Campaign 82,970 t (printed 82,520, +0.5%); ground 43,921 (44,308, -0.9%); transport 39,049 (38,212, +2.2%); all bombing 394,607 (402,045, -1.9%); ground all dates 57,192 (57,722, -0.9%); transport all dates 74,191 (74,332, -0.2%). "
               "The tables' wording 'after March 1944' (Table 1 and Figure 1 notes) gives 73,326 t (-11%); the text's 'after February 1944' is the definition that matches. "
               "Attack counts: 21,779 THOR rows / 4,873 unique date-location pairs vs 5,771 printed; campaign 5,695 rows / 1,208 pairs vs 1,332. This is a definition problem (the paper does not document what counts as one attack, and THOR rows are neither date-location pairs nor missions), not a shown counting error. "
               "Secondary (pre-declared) 12th AF only: 49,704 t (-40%), so the printed total is not a 12th-AF-only figure"),
    "innocent_explanation": "THOR versions differ slightly in rows with coordinates and tonnage; 'after March' in the notes is a wording slip relative to the text",
    "resolving_evidence": "-",
})
log_finding({
    "paper": P, "id": "RECON-mp-instrument-province", "category": "NULL_RESULT",
    "location": "instrument tonnage_prov_best (data_prov_year.dta, data_ind_year.dta, data_plots.dta); Fig. 1 Panel B",
    "printed": "province tons of Italian Campaign bombing from THOR",
    "calculation": f"THOR tons per 1951 province (current municipalities mapped to 1951 provinces by parent of later provinces and pre-declared municipal exceptions) under the pre-declared Table-1 definition, compared with the package on the frozen crosswalk (91 of 91 resolved from non-bombing variables only; crosswalk SHA-256 1ce0d0c3...) ({RM}/compare_summary.csv, compare_province.csv; code/indep_mp_compare.py)",
    "result": ("Zero/non-zero: 65 bombed in both, 26 unbombed in both, 0 disagreements (agreement 100%; THOR precision and recall of the package's bombed set both 1.00). "
               "Pearson 0.997, Spearman 0.997 (0.992 among the 65 bombed); 62 of 91 provinces identical to the ton (these include the 26 jointly unbombed provinces, so 36 of the 65 bombed provinces are identical), 75 within 5%. Totals 82,520 (package) vs 82,970 (THOR). "
               "Top five: package Bologna 9,522, Roma 7,862, Verona 5,928, Genova 3,563, Bolzano 3,561; THOR shares the first four, its fifth is Trento 3,733 (package 3,478; Genova 3,558 in THOR). Top-five share 36.9% vs 37.3%. "
               "Largest gaps (THOR - package): Bolzano +730, Ravenna +420, Ferrara -420 (equal and opposite, a target placed in the neighbouring province), Roma -351, Trento +255, Lucca -211, Parma +211. "
               "Reading rule (fixed in advance): corroborated. With the 'after March 1944' window, Spearman 0.986, 49 identical"),
    "innocent_explanation": "-", "resolving_evidence": "-",
})
log_finding({
    "paper": P, "id": "RECON-mp-province-set-historical", "category": "2",
    "location": "p. 502 and p. 509: 'the 91 provinces existing in 1952' / 'that existed in Italy in 1951'; package provincial and industrial files",
    "printed": "91 provinces existing in 1951-52",
    "calculation": f"crosswalk from non-bombing variables only (package 1951/1961 population vs ISTAT 1961 census Vol. I Tav. 1A, capital coordinates, region codes; {RM}/crosswalk_frozen.csv; code/indep_mp_crosswalk.py) checked against primary sources on the administrative status of Trieste and Brindisi",
    "result": ("The package's 91 provinces include Trieste and exclude Brindisi. Trieste: under the Allied (US-UK) Military Government of Zone A of the Free Territory until the London Memorandum of Understanding of 5 October 1954, with the military government terminated in Zone A on 26 October 1954 "
               "(FRUS 1952-1954 vol. VIII doc. 293, editorial note; UN Security Council documents S/3301 and S/3351), so it was not an Italian province in 1951-52. "
               "Brindisi: established as a province by R.D.L. 2 January 1927 n. 1, art. 1, item 3 ('Provincia di Brindisi con capoluogo Brindisi', Normattiva), and enumerated by ISTAT in 1951 (313,006 residents). "
               "The package's 1951 total 47,223,531 equals ISTAT's 47,515,537 minus Brindisi plus the two digit discrepancies, exactly. The agricultural file has its own 94-code numbering that includes Brindisi (code 15)"),
    "innocent_explanation": "Trieste was Italian before 1947 and from 1954 and has census data; the omission of Brindisi from the provincial files may come from a merge step",
    "resolving_evidence": "-",
})
log_finding({
    "paper": P, "id": "RECON-mp-province-set-consequences", "category": "NULL_RESULT",
    "location": "Table 6 Panel C col. 1 (wheat), Table 7 Panel C col. 4 (workers)",
    "printed": "IV 9,445.833 (3,673.788); 83.551 (28.260)",
    "calculation": f"G6: headline IVs excluding Trieste (provincial 83, agricultural 85), package and THOR instruments; G7: Brindisi (agricultural code 15) in the wheat sample, values reported as stored ({RM4}/indep_mp_round4.csv; code/indep_mp_round4.do)",
    "result": ("G6: excluding Trieste leaves both IVs identical (wheat 9,445.83 (3,673.79), N 2,244, 74 clusters; THOR 9,363.69; workers 83.551 (28.260), N 5,443, 76; THOR 83.585) because Trieste is already outside both estimation samples: 3 of its 18 prewar trend controls are missing. "
               "G7: Brindisi is in the wheat estimation sample with 29 observations; its tonnage_prov_best is 0 (THOR also 0 in the window) and rec_grants_mil is 79.867 (USD M, 2010), a value that matches no province in pre_prov.dta, so its grant source cannot be traced in the package; nothing is missing or filled by us. "
               "Brindisi is absent from the provincial and industrial files, so it is in the wheat regressions only"),
    "innocent_explanation": "-", "resolving_evidence": "-",
})
log_finding({
    "paper": P, "id": "RECON-mp-covariate-typos", "category": "5",
    "location": "package pre_prov_year.dta (pop_residente), data_prov_year.dta / data_plots.dta (latitudine, longitudine)",
    "printed": "census population and province coordinates (controls and robustness trends)",
    "calculation": f"package values vs ISTAT census 1961 Vol. I Tav. 1A read from the page images; coordinates vs current capital municipality centroid ({RM}/crosswalk_frozen.csv)",
    "result": ("Population, otherwise exact: Vercelli 1951 397,768 vs official 379,768; Terni 1951 225,595 vs 222,595; L'Aquila 1961 238,989 vs 328,989; Lucca 1961 202,981 (Massa-Carrara's 1961 value) vs 365,540. "
               "Coordinates more than 30 km from the provincial capital: Trento carries Udine's coordinates (164 km off), Brescia 44.53 N (111 km off; capital at 45.54 N), Napoli 40.35 N (57 km off), Massa-Carrara (31 km). "
               "These variables enter only controls and robustness trends (latitude/longitude trends), not the instrument or outcomes"),
    "innocent_explanation": "transcription slips in hand-entered covariates",
    "resolving_evidence": "-",
})
log_finding({
    "paper": P, "id": "RECON-mp-alt-measures", "category": "NULL_RESULT",
    "location": "Online Appendix Table A18 Panels C and D (appendix PDF numbering A19); main text pp. 530-531 ('from September 8, 1943 instead of from March 1944'; 'robust to the inclusion of bridges, tunnels, airports, and waterways'); package tonnage_prov_best_vero, tonnage_prov_lax",
    "printed": "A18 C (vero) RF: workers 0.613 (0.165), wheat 61.318 (22.852); A18 D (lax) RF: workers 0.371 (0.116), wheat 60.789 (17.271), agricultural workers -4.900 (1.157) N 439",
    "calculation": f"Round 4, definitions fixed in the addendum before computing: lax = THOR ground + transport + bridges + tunnels + waterways and boats + air fields and airdromes from 1944-03-01 (appendix note to Panel D; secondary from 1943-09-03); vero = ground + transport from 1943-09-03 (appendix note) and 1943-09-08 (text) ({RM}/altdef_test.csv; code/indep_mp_altdef_test.py). Construction traced in temporary_make_datasets_JEH.do: tonnage_prov_lax arrives from an external file (bombs_province.dta, not in the package), is zero-filled ('replace ... = 0 if missing') in the agricultural and industrial builds, and tonnage_prov_lax_post = tonnage_prov_lax * post; data_prov_year.dta keeps it missing for 16 provinces",
    "result": ("lax corroborated: the appendix definition from 1944-03-01 gives 42 of 75 provinces identical, 60 within 5%, Pearson 0.998, Spearman 0.996, total 198,568 vs 198,149; the 16 provinces with missing lax are those with no such bombing (THOR positive in 1 of 16). "
               "From 1943-09-03 the same list fits worse (14 identical, Pearson 0.935); round 3's ground + transport + bridges gave 29 identical, Pearson 0.968. "
               "vero corroborated: from 1943-09-08 56 of 91 identical, Pearson 0.995, totals 117,563 vs 117,551; from 1943-09-03 50 identical, 118,246 (the text's September 8 date fits better than the appendix note's September 3). "
               "Samples of the lax regressions: wheat N 2,244, 74 clusters, RF 60.789 (17.276); workers N 5,443, 76 clusters, RF 0.371 (0.116), the same as baseline because lax is zero-filled there; "
               "agricultural workers (data_prov_year) N 439, 63 clusters vs 516, 74 with the baseline instrument: the provinces with missing lax drop out of that column only ({RM4}/indep_mp_round4.csv)"),
    "innocent_explanation": "-", "resolving_evidence": "-",
})
log_finding({
    "paper": P, "id": "RECON-mp-iv-thor", "category": "NULL_RESULT",
    "location": "Table 6 Panel C col. 1 (wheat and corn); Table 7 Panel C col. 4 (industrial workers)",
    "printed": "IV 9,445.833 (3,673.788), F 36.01; IV 83.551 (28.260), F 47.05",
    "calculation": f"same specification with the instrument replaced by THOR tons (pre-declared definition) x post; agricultural codes linked by package coordinates + region (the agricultural file has its own numbering) ({RM}/indep_mp_iv.csv; code/indep_mp_iv.do)",
    "result": ("Wheat: package instrument IV 9,445.8 (3,673.8), first stage 0.00754 (0.00126), KP F 36.0; THOR IV 9,363.7 (3,729.3) p = 0.014, first stage 0.00756 (0.00128), KP F 34.8; N 2,244, 74 clusters, identical samples. "
               "Workers: package 83.55 (28.26), F 47.1; THOR 83.59 (28.56) p = 0.005, first stage 0.00769 (0.00114), KP F 45.8; N 5,443, 76 clusters. "
               "'After March 1944' window: wheat 9,587.9 (3,778.3) F 33.9; workers 65.20 (22.78) F 45.2. "
               "Round 4: the e(sample) equality with the package instrument is asserted (count of differing observations = 0) for both regressions; the agricultural link is built by code/indep_mp_agri_link.py"),
    "innocent_explanation": "-", "resolving_evidence": "-",
})
log_finding({
    "paper": P, "id": "RECON-mp-wheat-1937", "category": "NULL_RESULT",
    "location": "outcome produzione_due (wheat and corn, 100 kg), 1937; Table 1 Panel A",
    "printed": "Annuari di Statistica Agraria as source",
    "calculation": f"ISTAT Annuario statistico italiano 1938 (public scan, SHA-256 36fdafa9...), p. 59 wheat by province 1937 and p. 54 wheat and maize by compartment 1937, transcribed visually ({RM}/asi1938_transcription.csv, wheat1937_compare.csv; code/indep_mp_wheat1937.py); pre-declared sample = first 25 mainland 1951 ISTAT codes",
    "result": ("The Annuario prints maize only by compartment, so the province check is a bound: in all 25 provinces package wheat+maize >= official wheat (Imperia 25,980 q vs wheat 26 thousand q, implied maize about 0). "
               "Compartment sums (package wheat+maize vs official wheat+maize, thousand quintals): Piemonte 10,613 vs 10,718 (0.990), Liguria 399 vs 401 (0.995), Lombardia 17,657 vs 17,406 (1.014), Venezia Tridentina 564 vs 564 (1.000), Veneto 15,851 vs 15,799 (1.003). "
               "Units match (quintals). Round 4: provincial maize for 1937-39 is not printed in the Annuario statistico italiano 1939 (wheat by province for 1938 only, maize by compartment) nor 1940 (wartime edition without agriculture tables); the 1944 agriculture supplement covers 1940-43. The exact 1937 province test is therefore blocked by the sources; see RECON-mp-outcomes-postwar for exact postwar tests"),
    "innocent_explanation": "differences of 1-1.5% are consistent with provisional (Annuario 1938) vs revised (Annuario di statistica agraria) figures",
    "resolving_evidence": "-",
})
# ---------------- Round 4 (27_independent_exposure/PLAN.md, Addendum Marshall Round 4)
log_finding({
    "paper": P, "id": "GEO-mp-coordinates", "category": "NULL_RESULT",
    "location": "Online Appendix Table A12 Panel A (Brenner >= 500 km), A13 Panel C (coordinate x time trends), A15 (spatial HAC); appendix PDF numbering +1; variables latitudine, longitudine",
    "printed": "A12A: workers 0.968 (0.257) N 2,725; wheat 32.271 (37.823) N 1,034. A13C: workers 0.584 (0.210); wheat 66.544 (19.503). A15: tot_es 0.0536 (0.0249), workers 0.6403 (0.1969), wheat 71.220 (16.951)",
    "calculation": f"Coordinates are described as province centroids (appendix) and come from an external coordinate.dta; they enter only A13 Panel C (lat, lon and squares x cubic trend) and A15 (reg2hdfespatial, Bartlett kernel 5,000 km, lag 20); brennero_roads is a road distance from a separate file. "
                   f"G1 = package with Trento, Brescia, Napoli, Massa-Carrara set to the capital; G2 = all capitals from Wikidata (P635/P625; Nuoro missing there, taken from its municipal polygon centroid; SHA-256 3bed629d...); G2b = 1951 province polygon centroids. A15 recomputed with an own Conley implementation validated on the published log ({RM4}/coords_alt.csv, conley_a15.csv, indep_mp_round4.csv; code/indep_mp_coords_fetch.py, indep_mp_coords_build.py, indep_mp_conley.py, indep_mp_round4.do)",
    "result": ("Negative control: the baseline IVs do not use the coordinates and are unchanged. "
               "A15 reproduced: tot_es SE 0.024922 (published 0.024922), workers 0.196943 (0.196945), wheat 16.9506 (16.9506); with G1/G2/G2b the SEs change in the fourth digit (workers 0.196956 / 0.196957 / 0.196931; wheat 16.9508 / 16.9508 / 16.9497). "
               "A13C reproduced (wheat 66.544 (19.509), workers 0.5843 (0.2097)); rebuilt trends with G1: wheat 60.00 (20.43) p = 0.004, workers 0.569 (0.212) p = 0.009; G2: 58.59 (20.37) p = 0.005, 0.569 (0.213) p = 0.009; G2b: 67.77 (22.60) p = 0.004, 0.634 (0.210) p = 0.003; N and clusters unchanged (2,244/74, 5,443/76). "
               "A12A reproduced (workers 0.968 (0.257) N 2,725, 38 clusters; wheat 32.27 (37.85) N 1,034, 35); it uses road distance, so the coordinate errors do not enter; a great-circle >= 500 km rule from the capitals (not the paper's definition) gives workers 1.20 (0.37) N 1,647, 23 clusters and wheat 13.8 (57.2) N 608, 21. "
               "The front-line dummies are unaffected (see IDRES-mp-first-stage-frontline). Conclusions of these appendix tables are unchanged by the coordinate errors"),
    "innocent_explanation": "-", "resolving_evidence": "-",
})
log_finding({
    "paper": P, "id": "RECON-mp-population-consequences", "category": "NULL_RESULT",
    "location": "pop_residente (1951, 1961): Table 1 province-year summary, Table 4 Panel C, Online Appendix Table A6 col. 1; normalisations (share_industria, share_agricoltura, employment_rate, ton_best_pop, share_dead)",
    "printed": "A6 col. 1: 14.378 (21.042), N 588",
    "calculation": f"traced every use of pop_residente in the package do-files; normalisations use the 1937 population (population_data_3, keep if year==1937); Table 4 Panel C uses year < 1950; reran A6 col. 1 with the census values for the four cells ({RM4}/indep_mp_round4.csv)",
    "result": ("The four wrong cells (Vercelli 1951, Terni 1951, L'Aquila 1961, Lucca 1961) enter only the A6 col. 1 outcome and the Table 1 postwar summary. "
               "A6 col. 1: 14.378 (21.066 in our run; printed 21.042) becomes 14.602 (21.108), p 0.49, N 588, 74 clusters. Table 1 postwar mean of pop_residente: 588,300 becomes 588,887 (SD 599,678 to 599,372). No normalisation, control or weight uses them"),
    "innocent_explanation": "-", "resolving_evidence": "-",
})
log_finding({
    "paper": P, "id": "RECON-mp-outcomes-postwar", "category": "2",
    "location": "outcomes produzione_due (wheat and corn, quintals) and trattrici, package years 1958-1960 (post period of Table 6 and Figure 2)",
    "printed": "Annuari di Statistica Agraria as source",
    "calculation": f"Pre-declared years 1955 and 1960 and 25 provinces (first 25 mainland 1951 ISTAT codes); after the 1960 mismatch (post hoc) also reference years 1958 and 1959. ISTAT Annuario di statistica agraria (ebiblio public scans, SHA-256 in download_log.csv): 1957 volume (1955), vol. 7 ed. 1960 (1958; tractors 'situazione al 31 dicembre 1958'), 1961 volume (1959), vol. 9 ed. 1962 (1960); reference year read on part titles, running heads or notes, crops in annagr_heading_crops/. "
                   f"Transcription: {RM4}/official_postwar_transcription.csv (300 rows, edition, heading, evidence, unit, PDF/printed page); matrix official year x package year 1946-1969: {RM4}/outcomes_postwar_matrix.csv (code/indep_mp_outcomes_postwar.py)",
    "result": ("Provinces in agreement (of 25), crops within 50 quintals and tractors exactly. Wheat+maize: official 1955 = package 1955 (25); official 1960 = package 1958 (25); official 1958 and official 1959 match no package year (at most 1, by coincidence). "
               "Tractors: official 1955 = package 1955 (25), official 1959 = package 1959 (25), official 1960 = package 1958 (25), official 1958 matches no package year. "
               "So the package's 1958 row carries the 1960 figures for both crops and tractors (the tractor series then falls from 1958 to 1959), while the package's 1960 crop and tractor values match no transcribed year (median ratios to official 1960: 1.050 and 1.232; exploratory: official 1961 tractors for Piemonte match no package year either). "
               "Consequences (fixed in the round-5 addendum; {RM4}/indep_mp_round5.csv, indep_mp_round5_eventstudy.csv; code/indep_mp_round5.do): baseline IV 9,446 (3,674); (a) without 1958-1960 9,792 (3,833) p = 0.013, N 2,022, 74 clusters, F 36.3; "
               "(e) same with THOR 9,757 (3,900) p = 0.015, F 35.2 (THOR all years 9,364); (b) package 1958 value moved to 1960, 1958 and original 1960 dropped: 9,446 (3,699) p = 0.013, N 2,170; "
               "(c) 25 validated provinces (24 clusters, Aosta is a singleton region), package values IV 20,458 (5,716) vs official values substituted in 96 cells 20,142 (5,528), F 9.0; RF 133.0 (38.0) vs 131.0 (36.7); full sample with the substitution 9,423 (3,633); "
               "(d) year-by-year reduced form: the low 1958 coefficient (43.6 vs 77-90 in 1955-1957 and 1959-1960) moves to 1960 (43.8) under the relabel; all other coefficients change by less than 1; timing of the post-1952 rise unchanged. Conclusions unchanged"),
    "innocent_explanation": "a year label slip when entering volumes whose edition year differs from the data year (vol. 9, edition 1962, holds 1960 data)",
    "resolving_evidence": "the package's source sheet for 1958-1960",
})
log_finding({
    "paper": P, "id": "RECON-mp-grants-source", "category": "3",
    "location": "p. 508 ('Data on financial grants ... come from the Mutual Security Agency bulletins ... used to finance 14,912 projects'); Table 2 and Figure notes",
    "printed": "14,912 projects; sources: Mutual Security Agency bulletins, 'Missione Americana ERP in Italia', IMI historical archive",
    "calculation": f"search for public provincial or regional totals of ERP reconstruction grants / lira counterpart funds for Italy; package regional sums of rec_grants_mil from pre_prov.dta ({RM4}/grants_regional_sums.csv)",
    "result": ("Package: 91 provinces, total 7,118.5 (USD M, 2010), regional sums archived. Sources tried, none with provincial or regional totals: FRUS 1948 and 1951 ECA documents (history.state.gov), CVCE ECA lira-fund material (300 billion lire planning total, national only), "
               "PSL Quarterly Review / Banca Nazionale del Lavoro articles on the lira counterpart fund (national budget totals), a 1950 MSU thesis on Italian counterpart funds (national), the Giessen occasional paper on Italian reconstruction (qualitative), Italian regional studies listed in Spagnolo (Italia contemporanea 1999) without public tables; "
               "the MSA bulletins and the 'Missione Americana' report are not available as public scans found. The grant variable cannot be checked against an official total"),
    "innocent_explanation": "archival source not digitised publicly", "resolving_evidence": "the digitised MSA bulletins or the project-level file",
})
print("logged JEH2023_Marshall IDRES and RECON entries")
