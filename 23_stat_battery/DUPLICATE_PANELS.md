# Duplicate and near-duplicate figure panels, all 9 papers (2026-12-06)

Method. Raster panels: pixel hash, mean absolute difference, ink-overlap (Dice) across every pair of panels within a paper
(code/figure_scan_all.py, code/figure_ink_scan.py). Vector figures: every drawn item compared after aligning frames on the axis ticks,
and plotted values recovered in data units (code/figure_vector_scan.py, vector_compare.py, sino_fig4_series.py). Each flagged pair was
then read against its caption, panel title and notes to ask whether the two panels are supposed to show the same thing.

| Paper | Pair | What each panel says it shows | Same variable or specification? | Degree of identity | Ledger |
|---|---|---|---|---|---|
| Sino-Soviet | Fig. 2 A vs Fig. A.2 B | Profits vs Output Quotas | No | coefficient paths identical (digitized r = 1.00), only titles differ | FIG-sino-duplicate-panels (4) |
| Sino-Soviet | Fig. 2 B vs Fig. A.2 D | Product Quality vs Share Independent Output Selling | No | identical | FIG-sino-duplicate-panels (4) |
| Sino-Soviet | Fig. 4 F vs Fig. 4 C | single differences of log TFPQ vs of log output | No | all three series within 0.009 at 46 years; D and E differ from the differences F implies by up to 0.048 and 0.028, while for output the same identity holds within 0.005-0.010; exact only if C and F are group coefficients of the same regression | FIG-sino-fig4-F-repeats-C (4) |
| Sino-Soviet | Figs. A.7-A.8 vs A.9-A.10 | same captions | Yes | whole pages repeated | FIG-sino-A7-A9-repeat (5) |
| ESMWT | Fig. A.17 (8 panels) vs Fig. A.16 (8 panels) | war-facility traits (plants, value added, sales, employees, TFP, manufacturing, applicants) vs manager traits (education, tenure, employment, econ BA, age, gender, race, marital status) | No | same embedded image objects (xref 828-831, 835-838) | FIG-esmwt-A16-A17 (4) |
| ESMWT | Fig. A.6 D vs A.7 C vs A.7 E | CIA residuals for Top Executive, Innovative Business, SBIC | No | gray-ink overlap 98.2-98.6% (pixels, not matched observations); other outcome pairs 24-42%; overlapping subsamples of one outcome (Fig. A.11 white vs male) 92%; circle-center matching pending | FIG-esmwt-cia-scatter-overlap (4) |
| TWI | Fig. B1 A vs B | GNR vs LP, GNR vs OP | GNR series: Yes (same benchmark in both). LP vs OP: No | GNR identical (legitimate); LP and OP differ by at most about 0.0015 | not logged (legitimate) |
| FD | appendix p. 6, p. 15 panels | robustness variants with a common baseline | baseline: Yes | baseline identical, alternative series differ | NULL |
| AER 2019 | Fig. A.4 D vs K | population 1951 vs 1937 | No, but persistent variable | similar shading, different bins | NULL |
| Marshall, Opera, STEM, Culture | top pairs | maps, cards, different series | - | visually different | NULL |

Controls. Each triptych carries a control pair from the same figure: Sino Fig. 2 A vs A.2 A (Input Share), Fig. 4 B vs E,
TWI Fig. A4 panels 1 vs 2. Images: 22_sino_checks/figs/side_by_side.png, 22_sino_checks/fig4_triptych.png, 22_sino_checks/fig4_identity.png,
23_stat_battery/esmwt/pages62_64.png, 23_stat_battery/trip_vector.png, 23_stat_battery/cand_*.png.
