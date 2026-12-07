# Pre-specified identification and results tests: Bianchi and Giorcelli (JEH 2023), Marshall Plan in Italy

Written 2026-12-06T09:07 (America/New_York), before any estimate in this folder was run.

Package: openICPSR 167821 V1.1, read only (`D:\Giorcelli_Audit\downloads\pkg_marshall\x\ICPSR_167821-V1.1`).
Code: `D:\Giorcelli_Audit\code\id_res_mp_*.do`. Logs and outputs: this folder.

## Design as stated in the paper

Province-year panel (79-82 provinces, Sicily and Sardinia dropped, `keep_regione_2==1`).
Treatment: reconstruction grants (USD M) x Post 1952, instrumented with tons of Italian Campaign (post-armistice, tactical) bombs x Post 1952 (`tonnage_prov_best_post`).
Controls: province FE, region-year FE, year FE, five prewar characteristics and the share of war deaths each interacted with a cubic trend. SE clustered by province.
Identifying claims (pp. 517-523): (i) tactical bombing is unrelated to prewar economic conditions (Table 4 col. 2, levels only); (ii) outcomes followed the same prewar trend (Table 5, agriculture 1937-1939 only); (iii) any effect not mediated by the Marshall Plan would appear immediately after the bombing, while estimated differences start only in 1952 (event studies, Fig. 2 and App. Figs. A6-A8, IV form).

Headline estimates carried into the results tests:
- H1: wheat and corn production, Table 6 Panel C col. 1: IV 9,445.833 (3,673.788), N 2,244, F 36.01; reduced form Panel B 71.220 (25.453).
- H2: industrial workers, Table 7 Panel C col. 4: IV 83.551 (28.260), N 5,443, F 47.05; reduced form Panel B 0.640 (0.202).

## Tests (fixed before running)

1. **MP-ID1 Reduced-form event study, all pre-ERP years.** Wheat-corn, wine, grapes, tractors, years 1937-1969 (published sample), bombs x year dummies with 1937 omitted, full published controls. Report the joint F test of the 1938-1950 interactions (prewar, war, and post-war pre-ERP years) and, separately, of 1945-1950. Pass if jointly insignificant at 5%.
2. **MP-ID2 Longer prewar trend.** The package holds wheat-corn data for 1929 and 1936 and wine/grapes for 1936, not used in Table 5. Re-estimate the Table 5 Panel A linear-trend test (province FE not used, as in Table 5; plus a variant with province and year FE) on 1929-1939 (wheat-corn) and 1936-1939 (wine, grapes). Pass if bombs x trend is insignificant.
3. **MP-ID3 Industrial pre-trend 1927-1937 and the 1951 lead.** Table 4 tests only levels. Using the Table 7 industry-province panel, estimate bombs x 1927 and bombs x 1951 (1937 omitted) for firms and industrial workers with the full Table 7 controls; also the simple first-difference regression of the 1927-1937 change on bombs with region and industry FE. Pass if insignificant.
4. **MP-ID4 First-stage strength and front-line exclusion.** Report the first stage (grants on bombs x post) and the Kleibergen-Paap F under province clustering (published) and region clustering. Then add Above-Gustav x Post and Above-Gothic x Post (front-line exposure, a channel other than grants) to the RF and IV for H1 and H2. Pass if the estimates keep sign and significance and the F stays above 10.
5. **MP-RES1 Few-cluster inference.** H1 and H2 reduced forms with SE clustered by region (18 clusters) and wild cluster restricted bootstrap p-values (boottest, Webb weights, 9,999 reps) at region level. For a just-identified IV the bootstrap of the reduced form is the Anderson-Rubin test of the IV coefficient.
6. **MP-RES2 Leave-one-region-out and influential provinces.** H1 and H2 RF and IV dropping each region in turn (report min, max, number of runs significant at 5%), and dropping the five most-bombed provinces.
7. **MP-RES3 Alternative instrument definitions and samples.** The package carries two other bombing measures (`tonnage_prov_best_vero`, `tonnage_prov_lax`) that the paper does not discuss. Re-estimate H1 and H2 with each; re-estimate with Sicily and Sardinia included (fn. 18 claims robustness); re-estimate with FE only (no cubic trend controls).

Classification rule: a test that passes is logged NULL_RESULT. A specification under which a headline estimate loses significance or changes materially is logged as category 4 with the exception stated, unless it shows something impossible as printed. No further specifications will be added after seeing results, except to diagnose a failure of the code itself.

## Addendum (2026-12-06T09:40:31-05:00), deviations after the first run

- MP-ID4, tot_ad IV with Gustav/Gothic x Post: ivreghdfe returned an all-omitted fit (code failure). Re-estimated by FWL partialling plus ivreg2 in id_res_mp_posthoc.do, validated on the baseline (83.551).
- MP-ID1: post-hoc inference check. The cluster-robust Wald joint tests (13 restrictions, 74 clusters) rejected while most single leads were insignificant, so the joint tests were repeated with a wild cluster restricted bootstrap (id_res_mp_posthoc.do). Both versions are reported.
- MP-RES1: boottest does not run after reghdfe with several absorbed FE. The bootstrap was run after an equivalent areg (province FE absorbed, region-year dummies), which gives the same coefficient.

## Addendum 2 (2026-12-06T09:59:07-05:00), round 2, written before any round-2 estimate

Code: code/id_res_mp_round2.do (+ code/id_res_ar_sets.py for AR sets). Tests:
- R2-1 Lead bootstrap on the identical regression: run the reghdfe event study, freeze e(sample), re-estimate with areg (province FE absorbed, region-year dummies, same bx list including bx_1951) on that sample, check coefficients equal one by one, then conventional Wald and WCR (Webb, 9,999, seed 12345, null imposed) joint p on the same regression; archive restriction names and df.
- R2-2 Same, joint test restricted to estimable 1938-1943 leads.
- R2-3 Region WCR for the wheat reduced form on the frozen reghdfe e(sample).
- R2-4 Baseline wheat IV and RF on the 2,184-obs sample that has front-line data.
- R2-5 List which of the five most-bombed province codes are in each estimation sample; drop the five most-bombed within each regression's own sample.
- R2-6 Anderson-Rubin 95% confidence sets (cluster by province), inverting the test of Y - b0*G on the instrument over a grid: wheat and workers; baseline, drop-top-five (both definitions), lax and best_vero measures.
- R2-7 Leave-one-region-out count: which runs are informative.
- R2-8 Coverage of 1929 and 1936 vs 1937-39 (provinces per year, means).
- R2-9 1927-37 industrial first difference adding each predetermined control one at a time, then all together.
- R2-10 Reclassify IDRES-mp-leads-crops given R2-1/R2-2.
- R2-1b (added 2026-12-06T10:08:02-05:00, before rerun): the 1945-1950 lead subset (cited in round 1 for tractors from the mismatched sample) is re-tested on the frozen sample; the whole round-2 file is rerun.

## Addendum 3 (2026-12-06T17:49:44-05:00), round 3, written before any round-3 computation

Part A (code/id_res_ar_sets.py rewritten, code/id_res_mp_round3.do):
- R3-1 IDRES-mp-ar-sets reclassified to 4; text adds that AR sets are valid only conditional on instrument validity and do not address exclusion violations.
- R3-2 AR numerics: explicit discriminant; linear case when |A| is negligible relative to the scale of B and C; complex roots raise an error; endpoints must satisfy | |t| - crit | < 1e-6; unbounded sets checked by acceptance at sample points and, for unions of rays, rejection inside the gap; calibration factor k cross-checked by reproducing the first-stage t (Stata reghdfe of G on Z on the same sample) with the same k.
- R3-3 Per-spec archive CSV: S, alpha, beta, sum sY^2, sum sY*sG, sum sG^2, A, B, C, discriminant, roots, set type, N, clusters.
- R3-4 1927-37 industrial first difference without controls on the identical 666-observation sample used with all six controls (firms and workers).

Part B (independent rebuild of the instrument from THOR) is pre-specified in 27_independent_exposure/PLAN.md, "Addendum Marshall".

## Addendum 4 (Round 4, 2026-12-06), pointer added at the end of the round
The round-4 pre-declaration was written before any computation in 27_independent_exposure/PLAN.md ("Addendum Marshall, Round 4"): e(sample) assertions; THOR AR
sets (baseline, own-sample top five); lax test against the appendix A18 Panel D list from 1944-03-01; vero from 1943-09-03 and 09-08;
Trieste/Brindisi (G6, G7); coordinates G1-G5 with Wikidata capitals and province centroids, published numbers reproduced first;
population reruns; postwar outcomes for 1955 and 1960 from the Annuario di statistica agraria; grants source search.
Deviations found during the round (post hoc, labelled in the ledger): (i) own-code error: rounds 1-3 attached provincial variables
(front-line dummies, global top-five codes) to the agricultural file by prov_num; corrected in code/indep_mp_round4_fix.do, and the
round-1/2 do-files patched; (ii) after the 1960 mismatch, the 1958 and 1959 volumes were added; (iii) wheat IV dropping 1958 / 1958+1960.
