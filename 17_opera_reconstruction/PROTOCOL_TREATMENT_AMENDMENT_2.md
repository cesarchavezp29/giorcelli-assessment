# Treatment protocol, amendment 2 (2026-12-06, after the round 5 co-author review; implementation only, version R6a)

Round 5 outputs (17_opera_reconstruction/round5/) are frozen. R6a changes the implementation and the representation of
legal uncertainty, not any legal coding of the low scenarios. Outputs: 17_opera_reconstruction/round6/R6a/.

Corrections to amendment 1:
- Section 2 said every jurisdiction is U before 9 May 1801. Nice (French from 1793) is coded R from 19 July 1793 in
  legal_spells.csv (block FRENCH_NIZZA). Nice is outside the 24 paper cities, so the S24 and SW24 weights (1781-1800) are
  unaffected, but they are not predetermined for the FRENCH_NIZZA high variant of the all-city designs.
- The research agent's current focus (Tuscany, Austrian Venetia, Lombardy-Venetia after 1814) was chosen after seeing the
  round 5 estimates. Any coding that results will follow the sources only.

Representation changes (legal_spells_r6a.csv, city_jurisdiction_r6a.csv):
- LV_RESTORATION is split into LV_TRANSITION_CIS (1814-04-26 to 1815-12-31, possible continuation of the 1801 law, law cis1801)
  and LV_ABGB_PUB / LV_ABGB_PERF (from 1816, Austrian civil code, law abgb).
- RESTORATION_TRANSITION (Modena, Legations 1814-15) is labelled law cis1801 (continuation question).
- VERONA_SPLIT now ends on 26 June 1806. The reunited city's 1806 status joins block VEN1806_EFFECTIVE.
- H1 = law cis1801 only. Successor law (abgb) can enter H2 and H3, never H1.
- Back-references in the source column are written out, and each spell has a spell_id.
- City membership in a jurisdiction is now date-dependent (city_jurisdiction_*.csv). R6a reproduces the round 5 mapping.
  Novara, Massa and Guastalla move in R6b, with sources.

Implementation changes: the Verona exclusion rebuilds the paper's outcome from the restricted city panel; an end-to-end toy test
(identical outcomes give identical C and D, a zero-premiere city stays in OLS); PAPER treatment equals copyright_post1801 cell by
cell; Poisson benchmark 0.627; outer merges; unmatched Corago places saved; deduplication after alias harmonization reported
(0 extra duplicates); warnings and convergence of both Poisson fits recorded; Poisson intervals built on the coefficient scale;
treatment-vector hashes flag scenarios with identical regressors.
