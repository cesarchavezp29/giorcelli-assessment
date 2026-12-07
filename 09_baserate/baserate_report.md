# Base-rate control group for the summary-table checks

## Purpose and selection

This control group asks how often the audit's mechanical checks flag numbers that cannot be produced by any data in papers by other authors that use the same kind of data. The frame is empirical papers published between 2015 and 2023 in AER, QJE, JPE, REStud, Econometrica, AEJ Applied or JEH whose main data are hand-collected or author-digitized archival records on individuals, firms, banks, properties or contracts. Papers by Michela Giorcelli and papers with Nicola Bianchi, Petra Moser or Bo Li as coauthors were excluded. Candidates were listed by topic and data type only and ordered by publication year. The rule took the first twelve with a free PDF that downloads without login or bot check. The list and the rule were written to selection.md before any PDF was downloaded or any table was opened. No candidate was blocked outright, so no reserve was used. Where the publisher copy sat behind a bot check, the latest free author or working-paper version was used instead. The download log in selection.md records each version.

The twelve papers are Aizer, Eli, Ferrie and Lleras-Muney (AER 2016), Bleakley and Ferrie (QJE 2016), Hornbeck and Keniston (AER 2017), Xu (AER 2018), Juhász (AER 2018), Cantoni, Dittmar and Yuchtman (QJE 2018), Mitchener and Richardson (JPE 2019), Dell and Olken (REStud 2020), Ager, Bursztyn, Leucht and Voth (REStud 2022), Aneja and Xu (QJE 2022), Carlson, Correia and Luck (JPE 2022) and Gross and Sampat (AER 2023).

## What was checked

Only descriptive-statistics tables and balance or summary tables that print a mean together with an SD, min, max, N or subgroup breakdown were checked. The functions are the audit's own (sd_upper_bound, sd_bound_check, binary_sd, grim and half_unit in D:\Giorcelli_Audit\code\checks.py), called the same way the audit calls them. binary_sd receives the printed N, so the sample-SD correction n/(n-1) applies, and the printed SD may differ from the range by half a rounding unit. When a column printed only a minimum N, that minimum was used because it is the most lenient choice. Every value was typed from the rendered page image, not from the text layer, so every cell counts as verified on the image once. Each flagged cell was then checked twice more on independent high-zoom renders (zoom 3 and zoom 4, different crops). Shares printed in percent were converted to proportions at the printed precision.

Cells that fit the audit's definitions were counted toward the rate. Two kinds of cells were kept in the cell file but left out of the rate because the test does not apply unambiguously. The first is shares where the exact denominator is not printed, so GRIM has to search a range of n. The second is a variable described as a share that may be a fraction per unit rather than a 0/1 indicator.

## Results

Seven of the twelve papers have no eligible cell in the version available. Aizer et al. and Dell and Olken print means without SDs. Hornbeck and Keniston print means and SDs of continuous values without min, max or a pooled column. Juhász's comparison tables print robust standard errors, not SDs. Mitchener and Richardson, Gross and Sampat, and Ager et al. (both the 2016 working paper and the published version) have no descriptive-statistics table in the main text or appendix of the free copy. No table in the sample prints min and max, so the SD upper-bound check has no cells.

| Paper | Binary cells | Subgroup cells | GRIM cells | Total | Cat-1 violations | Per 100 cells |
|---|---|---|---|---|---|---|
| Bleakley and Ferrie 2016 | 31 | 13 | 0 | 44 | 0 | 0.0 |
| Xu 2018 | 14 | 0 | 2 | 16 | 2 | 12.5 |
| Cantoni, Dittmar and Yuchtman 2018 | 2 | 0 | 1 | 3 | 0 | 0.0 |
| Aneja and Xu 2022 | 3 | 0 | 0 | 3 | 1 | 33.3 |
| Carlson, Correia and Luck 2022 | 8 | 0 | 0 | 8 | 0 | 0.0 |
| Seven other papers | 0 | 0 | 0 | 0 | 0 | not defined |
| Pooled | 58 | 13 | 3 | 74 | 3 | 4.05 |

The pooled rate is 3 cat-1 violations in 74 cells, or 4.05 per 100 cells, with an exact (Clopper-Pearson) 95% interval of 0.84 to 11.39. By check type, the binary-SD check flags 3 of 58 cells (5.17 per 100, interval 1.08 to 14.38). The subgroup-consistency check flags 0 of 13 (interval 0 to 24.7). GRIM flags 0 of 3 (interval 0 to 70.8). The SD upper-bound check has no cells. At the paper level, 2 of the 5 papers with eligible cells have at least one cat-1 violation.

Aneja and Xu, NBER w27798 (revised August 2021), PDF page 69, Table AX, non-black column, prints "High school" with mean 0.419 and SD 0.429 for N = 39,219. The notes define the variable as 11 to 14 years of schooling, which makes it an individual 0/1 indicator. A 0/1 variable with that mean has SD 0.493, so 0.429 cannot come from such data. The two other indicators in the same table (College 0.171/0.376 and Elementary 0.142/0.349) are consistent. A slip in typing the SD would produce this pattern, but the table alone cannot settle it. This cell misses by a wide margin.

Xu, January 2017 job market paper, PDF page 43, Table 1 Panel A pooled column, prints Civil servant 0.843/0.363 and Military 0.439/0.496 against Observations 456 (minimum 330). Under the audit's rule the smallest admissible SDs are 0.3639 and 0.4970, so both miss, but only by 0.0004 and 0.0005. Both pass if the SD uses the population divisor or if the unit is governor-years with n above about 1,100. The same paper's Table B7 (page 65) reports different shares for the same two variables (0.274/0.446 and 0.360/0.480) for the 456 governors, and those pass. That suggests Table 1 uses a different unit than Table B7. Excluding these two marginal misses, the pooled rate is 1 in 74 cells, or 1.35 per 100, with an interval of 0.03 to 7.30. For the binary check alone it is 1 in 58, or 1.72 per 100, with an interval of 0.04 to 9.24.

Twenty-nine cells were checked but left out of the rate. In Xu Table 1, the by-year shares for 1860, 1900, 1930 and 1960 print only a total N and a minimum N. Ten of the 28 cannot be any fraction k/n for any n between the printed minimum and maximum (for example Eton 0.068 in both 1900 and 1930). This suggests the by-year columns are not simple shares over the printed counts, but the denominator is not stated, so these were not counted. "Award received" in Xu Table B7 (mean 0.020, SD 0.058) would need SD of about 0.14 if it were a governor-level 0/1 variable, but the text calls it a share and it may be a fraction per governor, so it was not counted either. All 11 of these failures were confirmed on the page image.

## Caveats

The sample of checkable cells is small and concentrated. Bleakley and Ferrie supply 44 of the 74 cells, and seven papers contribute none, so the intervals are wide and the pooled rate depends heavily on which papers happen to print SDs for indicator variables. The check mix also differs from a typical audit target. There are no min and max cells at all, so this group says nothing about how often the SD upper-bound check fires in comparable papers. Most cells are free working papers or author versions, not the journal versions, and published tables can differ from working-paper tables, including the flagged Aneja and Xu and Xu tables. A target's counts should therefore be compared with this norm only by check type and with the version difference in mind. The two marginal Xu cells show how much the rate depends on the SD divisor convention, so a comparison should apply the same convention and the same handling of borderline misses to the target papers. The selection was by topic from memory and is not a random draw from the frame, although it was fixed before any table was seen.

## Files

The cell-level results are in baserate_cells.csv and the per-paper counts in baserate_summary.csv. The hand-entered printed values are in cells_input.csv, and the page renders used for verification are in pages/. The scripts are code/run_checks.py, which writes baserate_cells_raw.csv, and code/summarize.py, which writes the two output files and the rates. Both run with python -I.
