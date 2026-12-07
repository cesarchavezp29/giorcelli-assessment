# Culture (JoEG 2022) results test, plan fixed before estimates (2026-12-06)

Published Table 1 (p. 18 of the JoEG PDF): spline regressions of yearly frequency per million words of six Darwinian terms
(Natural selection, Evolution, Selection, Competition, Survival, Adaptation) on t = 20..99 (1820-1899), one knot at 59,
robust SEs.

Test R1. Rebuild the series from the public Google Books Ngram JSON endpoint, English corpus, no smoothing, for each term,
in four variants: corpus en-2012 and en-2019, case-sensitive capitalised and case-insensitive. Fit the same spline with
HC1 SEs. Compare slopes and slope differences with the printed values.
Reading rule: the result is corroborated if, in at least one variant (the paper does not state corpus version or case), the
sign and significance of every slope difference match, and the magnitudes are of the same order. Exact equality is not
expected because the paper does not state the corpus vintage.

Test R2. Fiction corpus (en-fiction-2012 and en-fiction-2019), same spline, compare with Table 2 fiction column signs.

Test R3. Control words: the paper's claim that the 99 most frequent nouns of the Origin show no break. Using the six control
words shown in Appendix Figure A3 (Nature, Number, Life, Animals, Flowers, Plants), compare slope differences with the
Darwinian terms.

Output: ngram_series.csv, spline_results.csv. Code: code/culture_ngram_test.py.

Addendum (identification, written before running it): Test I1, placebo knots. For the index of the six Darwinian terms
(average per-million frequency, en-2012 case-insensitive, and its log), fit the one-knot spline with the knot at every year
1835-1885 and record R2 and the slope change. Supports the design if the best-fitting knot lies within a few years of 1859
and knots before 1855 give clearly smaller slope changes. Same for the log of the six control words' average.
