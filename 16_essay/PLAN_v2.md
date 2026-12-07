# Proposed structures for discussion with the coauthor (Round 8, 2026-12-06). Nothing written or published yet.

## A. GitHub documentation PDF (draft exists: 24_github_doc/audit_documentation.pdf)

Purpose: complete record. Reader = someone who wants to check every number.

1. Scope and rules (papers, five categories plus nulls, blind stage with hashes, then public analyses read; credit; AI assistance).
2. Summary: Table 1 counts by category per paper; Table 2 matrix in words (columns: rule that creates the variation is documented
   by sources / counts agree with official totals / cited sources say what the paper says / archives hold the records /
   code runs and reproduces / data behave like historical records / identification works in the data / results survive
   reconstruction). One paragraph reading of the matrix.
3. One section per paper (AER 2019, ESMWT, TWI, Opera, Sino-Soviet, STEM, FD, Marshall, Culture), each covering the same
   eight columns in prose.
4. Checks run across all nine (duplicate panels, p-values from moments, SD/GRIM).
5. Limits.
6. Appendix A reproducibility (scripts per result). Appendix B full ledger.

Figures in the PDF (one file per panel, subcaption):
- AER rounding test vs 15 control papers.
- ESMWT Fig. A.16 vs A.17 first panels (same embedded image).
- ESMWT CIA residual plots, three outcomes plus one comparison outcome.
- TWI event study, published spec vs same cell-day-year comparison, sales and TFP.
- Sino-Soviet Fig. 2 Panel A vs Fig. A.2 Panel B.
- Sino-Soviet Fig. 4 identity: output, TFPQ, single differences C vs F.
Candidates to add: Culture Table 1 rebuilt from public Ngram data (printed vs rebuilt slopes); Opera reconstruction
(published vs rebuilt estimates across scenarios); FD and Marshall identification tests (results pending).

## B. Substack essay (about 4,500 words, 4-5 figures, 1 table)

Working title: "Does the pattern repeat? Checking nine papers after a retraction"

1. Opening, concrete. Two options: (a) the two ESMWT figures that are the same image file under different titles; (b) the
   54,000 nonwhite college-graduate managers against the 1940 Census line that contains them.
2. What happened to AER 2019, from the notice and Cantoni in their words. The four elements of his comment, stated in words.
3. The question and how I checked it: nine papers, the same eight questions for each, a blind stage frozen before reading
   anyone else, categories that describe evidence and not intent, nulls reported.
4. ESMWT: admission rule vs program records, applicant pool vs census, the repeated figures. Levy reached most of the
   arithmetic first, credited.
5. TWI: the queue the official history does not describe, pre-application growth that predicts training, sales series
   without falls vs Moody's (Baek credited). Then the long-run results survive every specification, and why that does not
   settle the data questions.
6. Sino-Soviet: duplicated panels (Tadepalli credited) and the Figure 4 identity that fails only for TFPQ.
7. What checks out, with equal weight: STEM (reform and counts exact in ISTAT), FD (reproduces, census exact), Culture
   (Table 1 rebuilt from public Ngram data), Opera (positive but smaller and imprecise after legal and outcome reconstruction).
8. Answer to the question: elements recur, the full set has not been shown together outside AER 2019; ESMWT closest.
9. Limits, and what journals could ask of archival papers. No references in the close. Further reading list.

Figures in the essay: (1) ESMWT A.16 vs A.17; (2) Sino Fig. 2 vs A.2; (3) TWI published vs same-day event study;
(4) AER rounding vs control; (5) matrix as a table in words, simplified to one line per paper.
Stays only in the PDF: GRIM/SD details, Opera record-level errors, Marshall share regularities, rounding test mechanics,
Sino Table 2 units, ESMWT RD bin dispersion.

## C. Candidate figures, cross-paper and within-paper (to agree with the coauthor; data source in brackets)

Cross-paper (the same question asked of all nine papers):
X1. Matrix as a heat map: paper x eight questions, colour = graded verdict (contradicted / not corroborated / unresolved /
    corroborated / reproduces / not testable). One glance answers "does the pattern repeat". [PATTERN_MATRIX + ledger]
X2. Printed SD as a share of the largest SD the printed mean, min, max and N allow, every bounded variable in all nine papers,
    one dot per variable, line at 1. Dots above 1 are impossible as printed; shows which papers have them and which have none.
    [PDF/PDF2 SD sweeps]
X3. Balance-table p-values against the uniform: QQ plot or strip plot per table (AER T2, ESMWT T1, Sino T2, TWI T1, plus
    control tables by other authors). Concentration in the middle is visible at once. Exploratory label.
X4. "Published vs rebuilt" forest plot: for each paper where an independent rebuild exists, published estimate and rebuilt
    estimate side by side (Opera legal + Corago, TWI same-day comparison, Culture Ngram, FD package, Marshall tests). Shows
    where results survive, shrink or reproduce exactly.
X5. Sample as a share of the population that could supply it: ESMWT applicants vs 1940 census college graduates (all, men,
    nonwhite), TWI applicants vs 1939 census establishments and wage earners, AER treated firms in Vicenza vs local
    historiography, STEM freshmen vs ISTAT (exact, the favourable case). Bars with a line at 100%.
X6. Duplicate-panel scan: for each paper, distribution of pairwise similarity of all figure panels with different variables;
    only ESMWT and Sino-Soviet have pairs near 1. [23_stat_battery]
X7. Rounding test, AER vs FD vs 15 control papers (exists).

Within-paper:
W1. TWI: share of firms with a nominal sales fall by year, trained after training vs never trained vs Moody's firms. The
    trained line sits at zero for nine years. [PKG-no-nominal-falls, Baek/Moody's pages]
W2. TWI: cross-firm distribution of sales growth in one year (e.g. 1943 or 1948), package vs Moody's firms. [PKG-growth-dispersion]
W3. TWI: the queue, for mixed cells, share of trained firms by within-cell application-day quintile, against the paper's
    rule (100% then 0%). [ID-twi-first-come]
W4. ESMWT: score density as printed vs truncated normal fitted only to the printed mean and SD. [RD-N-normal]
W5. ESMWT: program timeline Oct 1940 - June 1945 with the paper's application windows and 18-month courses drawn on it;
    WMC creation and ESMDT->ESMWT renaming marked. [HIST-course-vs-end, HIST-wmc-anachronism]
W6. ESMWT: RD bin scatter vs binomial band. [RD-fig-underdispersion]
W7. Opera: premieres per year in the Duchy of Modena, package (exactly one every year) vs Corago (zero in 28 of 40 years).
    [PANEL-no-zero-cells]
W8. Opera: published estimate vs 600 rebuilt specifications (histogram of estimates). [R6b]
W9. Sino-Soviet: Fig. 2 vs A.2 overlay, and Fig. 4 identity (exist).
W10. Culture: printed Table 1 slopes vs slopes rebuilt from public Ngram data (45-degree plot). [RES-culture-ngram-table1]
W11. AER: regional counts printed vs package, and rounding p with each set. [PKG-region-N]
W12. Marshall: histogram of the transport share of grants by province (six whole-percent values). [PKG-mp-share-regularity]
