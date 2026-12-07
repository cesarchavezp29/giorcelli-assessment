# Pre-specified identification and results tests: Bianchi, Giorcelli and Martino (EJ 2023), fiscal decentralisation

Written 2026-12-06T09:07 (America/New_York), before any estimate in this folder was run.

Package copy: `D:\Giorcelli_Audit\06_FD\work` (read only; the published tables already reproduce from it, not redone here).
Code: `D:\Giorcelli_Audit\code\id_res_fd_*.do`. Logs and outputs: this folder.

## Design as stated in the paper

Municipality panel. Treatment: `Near targets` (layer1_matched_bomb), municipalities adjacent to the 314 cities targeted by post-armistice Allied bombing; control: municipalities adjacent to the 314 propensity-score-matched non-targeted cities. Provincial capitals dropped. Source of variation claimed: bombing made the building stock younger, raising cadastral values, so the 1993 local property tax (LPT) raised more revenue in near-target municipalities (pp. 1746-1752). Spec (2): municipality FE, region-year FE, year x (population decile, altitude decile, rural) trends; SE clustered by municipality (`pro_com`), described in the text as "city level". The 314 target-matched pairs are identified by `pro_com_bombed_layer_match` (used as FE in the balance table).

Headline estimates carried into the results tests:
- H1: revenue from local taxes per capita, Table 5 Panel A col. 1: 12.321 (4.481), N 47,157.
- H2: pupils in nursery schools, Table 5 Panel B col. 1: 2.475 (0.746), N 7,277.
- H3: women in the labour force, Figure 3(a): +15 in 2001, +23 in 2011 (census, 1951-2011, 1991 omitted). Pooled version here: Near x Post (2001, 2011) on the same spec.

## Tests (fixed before running)

1. **FD-ID1 Census pre-trends with a pair-level cluster.** Re-estimate the Figure 3 event study for women in the labour force, employed women, men in the labour force and the gender gap. Joint F test of the 1951-1981 leads, with SE clustered (a) by municipality as published and (b) by target-matched pair (314 clusters), the level at which treatment is assigned. Pass if leads jointly insignificant at 5% under both.
2. **FD-ID2 Placebo reform date.** Using 1951-1991 only, estimate Near x (year >= 1981) and Near x (year >= 1971) on the same outcomes. Pass if insignificant.
3. **FD-ID3 Pre-period balance and does the variation exist.** (a) Balance in 1951 levels and in the 1951-1991 change of women and men in the labour force, population and female population, with region FE and pair FE (the paper balances only 1991 levels). (b) Does the "first stage" exist within pairs: Near targets on the share of pre-WWII buildings and on the 1990-94 change in local-tax revenue with pair FE and pair-clustered SE. Pass if (a) balanced and (b) significant in the stated direction.
4. **FD-RES1 Alternative clustering.** H1, H2, H3 with SE clustered by pair, by province (105) and by region (20), the last with a wild cluster restricted bootstrap p-value (Webb, 9,999 reps).
5. **FD-RES2 Within-pair comparison.** H1, H2, H3 replacing region-year FE with pair-year FE (each treated cluster compared only with its own matched control cluster).
6. **FD-RES3 Leave-one-region-out and influential units.** H1, H2, H3 dropping each region in turn (report range and count significant at 5%); dropping the 1% largest municipalities by 1991 population; H3 expressed as women in the labour force per female resident (scale-free).

Classification rule: a test that passes is logged NULL_RESULT. A specification under which a headline estimate loses significance or changes materially is logged as category 4 with the exception stated. No further specifications will be added after seeing results, except to diagnose a failure of the code itself.

## Addendum (2026-12-06T09:40:31-05:00), deviations after the first run

- H3: the pre-specified pooled Near x Post(2001, 2011) form is imprecise even at baseline (p = 0.20), because it averages over the noisy 1951-1961 years. The same alternatives were therefore also applied to the 2001 and 2011 event-study coefficients that the paper reports. Both forms are reported.
- FD-RES1: boottest does not run after reghdfe with several absorbed FE. The bootstrap was run after areg (municipality FE absorbed, other FE as dummies). For H1 that areg has a singular VCV, so the bootstrap was cross-checked by FWL. The FWL method was validated on a case where areg works (p 0.350 vs 0.348).
- FD-RES3, H1: the top-1% flag was all zero because 1991 population is missing in balance_sheets.dta (code failure). It was rebuilt from census population (id_res_fd_posthoc.do).
- Not planned: the printed Table 5 SEs for nursery pupils did not match the package code. Which clustering reproduces them was checked in id_res_fd_posthoc.do.

## Addendum 2 (2026-12-06T09:59:07-05:00), round 2, written before any round-2 estimate

Code: code/id_res_fd_round2.do (+ code/id_res_fd_wcr_direct.py). Tests:
- R2-11 Run the exact figure_a17.do panel A specification (cluster cod_pro) and compare with the round-1 numbers; report 90% CIs for 2001 and 2011.
- R2-12 Direct wild cluster restricted bootstrap for the revenue regression at region level: the bootstrap outcome is re-projected on all nuisance FE in every draw (implemented in Python from per-region projections computed with reghdfe), Webb weights, null imposed, same sample; report next to the FWL-residual bootstrap computed with the same draws.
- R2-13 Decompose the pooled H3 contrast: lincom of event-study coefficients (mean of 2001, 2011 minus mean of 1951-1991 including the omitted 1991) and its SE; contrasts against 1981-1991 only.
- R2-14 Ledger wording changes only.
