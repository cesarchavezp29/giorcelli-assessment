# Opera reconstruction, dynamics protocol (round 7, fixed 2026-12-06 before any round 7 estimate)

Goal: the event-study (dynamic) counterpart of the static R6b estimates for Giorcelli and Moser (2020), under the
published treatment and under the reconstructed treatment (scenario H2 | low, version R6b), with the paper's counts
("paper (C)") and the Corago counts restricted to the 24 paper cities ("Corago (D)").

What had been seen before this file was written (disclosure): the R6b static estimates and inference battery, the round 3
five-year-bin event study under the published treatment (event_study.csv, reference 1796-1800, HC1 only), the H2 | low
city-year treatment matrix (a regressor, not an estimate), the authors' Figure 3 do-file, the saved coefficient file
regsave_1790_1820.dta in the original package, and the paper's text on Figure 3 (p. 4186). No dynamic estimate under the
reconstructed treatment had been computed.

Inputs: legal_spells_r6b.csv, city_jurisdiction_r6b.csv, the city panel and state panel built by
code/opera_round6_treatment.py load() (unchanged), operas_1781_1820.dta from the package. Outputs: round7_dynamics/.
Code: code/opera_dynamics_est.py, code/log_opera_dynamics.py. OLS only, as in the paper's Figure 3.

## A. Reproduction of the paper's Figure 3

Specification from orig/dofiles/JPE_ MS_20180234_Figure3.do: operas on L&V x year indicators for 1791-1820, state and
year fixed effects, 1781-1790 excluded, robust (HC1) standard errors, 320 state-years. Compare (1) with the paper's text
(p. 4186: pre-1801 coefficients close to zero and not significant, about one opera in 1801, positive and significant in
all later years except 1806, 1808 and 1811) and (2) with the coefficient file shipped in the original package
(regsave_1790_1820.dta), whose variable labels and values are reported as found.

## B. Published treatment (state level, 8 states x 40 years, L&V from 1801)

Outcomes: paper (C) and Corago (D, 24 paper cities summed by state). Three parameterisations, same fixed effects:
- annual: 30 coefficients 1791-1820, reference 1781-1790 (the paper's)
- binned: 1791-95, 1796-1800 (leads), 1801-05, 1806-10, 1811-15, 1816-20, reference 1781-1790
- collapsed: one lead (1791-1800) and one post (1801-1820) coefficient, reference 1781-1790
Bridge to the city-level designs of section C: the same three parameterisations on the 24-city panel with city and year
fixed effects, treated cities = the nine paper cities of Lombardy and Venetia, event date 1801.

## C. Reconstructed treatment H2 | low

Facts about the treatment (from round6/R6b/treatment_H2_low_paper_cities.csv, counts to be re-derived in code and saved to
round7_dynamics/adoption_table.csv): adoption is staggered (1801, 1802, 1807, 1811, 1812), treatment ends in 1814 for
every treated city except Naples, and at state level all eight states have a positive treated share in some year, so
there is no never-treated state. A state-level event study with never-treated controls is therefore not estimable. At
city level four of the 24 cities are never treated (Ancona, Roma, Messina, Palermo, in two states).

C1. City-level event study in event time (principal dynamic specification for the reconstructed treatment).
Unit: the 24 paper cities x 1781-1820. E_c = first year the city is treated on 1 July. Event time k = year - E_c.
- annual: indicators for k = -10..-1 and k = 0..12, reference k <= -11 (the analogue of the paper's excluded decade)
- binned: leads [-10,-6], [-5,-1], lags [0,4], [5,9], [10,12], reference k <= -11
- collapsed: one lead [-10,-1], one lag [0,12], reference k <= -11
City and year fixed effects. Never-treated cities have all indicators zero and serve as controls in every year.
Not-yet-treated cities serve as controls through their reference period. City-years after a treated city's treatment
ends (1814-1820 for all treated cities but Naples) are dropped: they are neither treated nor clean controls.
Variant C1b: those city-years kept with a single "after repeal" indicator.

C2. Stacked version (so that already-treated cities never act as controls). One stack per adoption cohort (1801, 1802,
1807, 1811, 1812). Each stack holds the cohort's cities (their own post-repeal years dropped) and clean controls: the
never-treated cities in all years, and the not-yet-treated cities only in years before their own adoption. Stack x city and
stack x year fixed effects, event-time indicators as in C1 defined for the stack's cohort only, common coefficients across
stacks. Variant C2b: controls restricted to the four never-treated cities. Cohort-specific version: binned and collapsed
specifications estimated stack by stack for the cohorts 1801, 1807 and 1811 (the 1802 and 1812 cohorts are single cities,
Turin and Naples, reported and flagged as such).

C3. State-level estimate that remains feasible (secondary). Window 1781-1810, before the 1811 wave, so that the states with
zero treated share through 1810 are not-yet-treated controls. Dose D_s = the state's treated share in 1802. Venetia's
state-years 1807-1810 are dropped (its share changes in 1807). Regress the state count on D_s x year indicators 1791-1810
(annual), on D_s x bins 1791-95, 1796-1800, 1801-05, 1806-10 (binned), and collapsed, reference 1781-1790, state and year
fixed effects.

## Inference (all specifications)

- HC1 standard errors (the paper's) and CR1 standard errors clustered by the paper's eight states.
- Because there are eight clusters: null-restricted wild cluster bootstrap-t p-value for each coefficient, all 2^8 = 256
  Rademacher sign vectors enumerated, and Webb six-point weights with 9,999 draws (seed 20261206). Same algebra as
  code/opera_r6_inference.py, re-implemented for several regressors (the bootstrap is linear in the cluster weights). The
  implementation is validated by reproducing the R6b static p-values for PAPER S24 (0.0546875 and 0.6875) before use.
- Joint pre-trend tests: (T1) HC1 Wald test that all annual leads are zero (10 restrictions). A cluster-robust version of T1
  does not exist with eight clusters (the cluster covariance of 10 coefficients has rank at most 7), which is stated rather
  than worked around. (T2) cluster-robust Wald test of the two binned leads, analytic F(2, 7) p-value and wild cluster
  bootstrap p-value with the null imposed. (T3) the collapsed lead coefficient with CR1 t and wild bootstrap p-value.
- The bootstrap keeps the treatment fixed. It does not address uncertainty in the legal coding.

## Reporting and classification rule (fixed now)

All coefficients are saved, whatever they show. Ledger entry JPE2020_Opera / RECON-opera-dynamics:
NULL_RESULT if, in all four cells (published or reconstructed treatment x paper or Corago counts), the binned pre-trend
test T2 has a wild bootstrap p-value of at least 0.10 and the collapsed post coefficient is positive with a wild
bootstrap p-value below 0.10. Category 4 (sensitivity, mixed) otherwise. For the reconstructed treatment the cell is
judged on C1 and the stacked C2 is reported next to it.

## Post hoc deviations

Appended 2026-12-06, after the run. None of the items below changes a specification, a sample or the classification rule.

1. Implementation. Two runs were stopped before any dynamic estimate had been written or read (only the bootstrap validation,
   the Figure 3 reproduction and the adoption table existed): the first looped over bootstrap draws in Python, the second
   was slowed by multithreaded linear algebra on a busy machine. The final run evaluates all draws at once and uses one
   thread. Same algebra, same seed, same order of draws.
2. Bootstrap validation. Coefficients, CR1 t statistics and the enumerated Rademacher p-values equal the R6b battery
   exactly for all six cells checked (three more cells than planned: H2 | low, S24 and CITY24). Webb p-values equal R6b for
   PAPER S24 and differ in the second or third decimal for H2 | low because the random draws are taken in another order.
3. Figure 3. Three models were added to understand the package files, after seeing that the do-file as written has no
   constant and omits one state and one year indicator: (i) the do-file literally, (ii) the two-way fixed effects model of
   the paper's equation (2), (iii) checks of what the shipped regsave_1790_1820.dta contains (its variables are named y_11 to
   y_40 and its 30 coefficients equal the yearly mean of operas across the eight states minus one constant). The published
   figure itself was not digitised: no PDF of the published article is in the project folder, only its text.
4. C2 cohort-specific version: the event-time bins are truncated at each cohort's last treated year (1807: k up to 6,
   1811: k up to 2), and the number of clusters falls below eight in the stacks of the later cohorts (6, 6, 5 and 2 for
   1802, 1807, 1811, 1812), with one treated cluster in the 1802, 1807 and 1812 stacks. Wild bootstrap p-values with one
   treated cluster or with two clusters are not informative and are reported only for completeness.
5. Side product: opera_round6_treatment.load() writes a copy of corago_unmatched_places.csv into round7_dynamics/.
6. T1 uses an F(10, n - k) reference distribution with the HC1 covariance. It is not a cluster-robust test (stated in the plan).
