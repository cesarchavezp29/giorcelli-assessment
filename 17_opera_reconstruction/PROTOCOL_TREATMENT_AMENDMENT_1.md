# Treatment protocol, amendment 1 (fixed 2026-12-06, after the co-author review of round 4 and before any estimate with a rebuilt treatment)

This amendment replaces the single first/last-year coding of PROTOCOL_TREATMENT.md. The original protocol is kept unchanged.
No estimate with a rebuilt treatment had been computed when this amendment was written.

## 1. Units and universe
- Canonical city identifiers in `city_crosswalk.csv`. The city universe is exactly the mapping used for B
  (code/opera_corago_reconstruction.py, PAPER + MAP_EXTRA), so that B reproduces. True aliases are merged
  (Reggio nell'Emilia / Reggio Emilia, Sinigaglia / Senigallia, Reggio Calabria / Reggio di Calabria).
  Corago places with "?" or in brackets stay excluded, as in B.
- Every scenario uses the same cities and years (1781-1820). Cities with no premiere stay in the OLS sample.
  Poisson with city fixed effects drops all-zero cities by construction; the count of dropped cities is reported.
- Each city belongs to one legal jurisdiction block (column `jur`), defined by c. 1800-1814 political history.

## 2. Legal spells
- `legal_spells.csv`: one row per jurisdiction x right type x spell, with effective_from, effective_to, status
  (P protected, U unprotected, R unresolved), law, block (for R rows), source, evidence grade, and who inspected the source.
- Right types: `pub` (printing, engraving, sale) and `perf` (public performance). The 1801 Cisalpine law has both
  (art. 1 and art. 7). Art. 7 covers only Cisalpine authors: city treatment measures exposure to a legal regime,
  not composer-level eligibility.
- Annual status = status in force on 1 July of that year (applies to start and end). Fractional exposure is a later sensitivity.
- Before 9 May 1801 every jurisdiction is U (the 1801 law is "the first acknowledgment" in Italy, paper appendix B quoting Foa; Treccani).

## 3. Scenarios (fixed now, all reported)
- PAPER: cities of the paper's states Lombardy and Venetia treated 1801-1820, others 0 (benchmark).
- H1: protection by the Cisalpine law of 19 Fiorile IX and its 1806 extension only (law == cis1801), any right.
- H2: all documented protection (status P from any law), any right. Main D.
- H2_perf and H2_pub: H2 by right type.
- H2_noNaples: H2 without the Naples 1811 regulation (its content is not verified from the primary text).
- Unresolved blocks: in every scenario R is coded 0 (low). Each block is then switched to 1 one at a time, and all
  together (H3 = all-high). Verona 1801-1806 also has an exclusion variant.

## 4. Designs
- S24: state-year, 8 paper states, treatment = equal-weight share of the 24 paper cities treated; outcomes: paper counts
  (C) and Corago counts in the same 24 cities (D).
- SW24: as S24 with weights = Corago 1781-1800 premieres by city; states with zero total weight are listed and use equal weights.
- SALL: state-year, share over all mapped cities, outcome Corago in all mapped cities (D only).
- CITY24: city-year panel, 24 paper cities, city and year fixed effects; outcomes paper raw records by city (C) and Corago (D).
- CITYALL: city-year panel, all mapped cities, Corago outcome (D).
- Estimators: OLS and Poisson, HC1 and standard errors clustered by paper state (8 clusters, reported as a rough guide).
- Benchmarks that must pass before any rebuilt treatment is estimated: PAPER on S24 with paper counts = 2.242,
  PAPER on S24 with Corago 24-city counts = 2.708, PAPER on SALL = 2.825 (B, round 3).

## 5. Tests
Synthetic spells with known answers: adoption before and after 1 July, termination before 1 July, interruption and
restoration, unresolved status, duplicate aliases, a zero-premiere city. Merges must be one-to-one with no unmatched rows,
treatment must be in [0, 1] with no missing values once R is assigned.
