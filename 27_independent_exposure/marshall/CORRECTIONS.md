# Correction register, JEH2023_Marshall

## C1 (found in round 4, 2026-12-06; documented in round 5): provincial variables merged into the agricultural file by prov_num

What was wrong. `code/id_res_mp_tests.do` (H1 block) and `code/id_res_mp_round2.do` (agriculture block) merged `pre_prov.dta`
(provincial numbering, 91 codes, no Brindisi) into `data_plots.dta` by `prov_num`. The agricultural file has its own 94-code numbering
(Brindisi = 15; codes from 15 onward shifted; 35 and 94 exist only 1921-1937), so from code 15 onward each agricultural province
received another province's front-line dummies, and the hard-coded global top five `inlist(prov_num,14,68,90,34,16)` selected
Bologna, Brescia, Frosinone, Ragusa and Venezia instead of Bologna, Roma, Verona, Genova and Bolzano. Industrial and provincial files
were not affected (same numbering as pre_prov).

Fix. Provincial variables are attached through `marshall/thor_by_agri_code.csv` (built by `code/indep_mp_agri_link.py` from package
coordinates and region codes, asserted one-to-one). Corrected estimates: `code/indep_mp_round4_fix.do` -> `indep_mp_round4_fix.csv`;
SE detail `code/indep_mp_round5.do` -> `indep_mp_round5.csv`. The two original do-files were patched in place (link merge; top five
= agricultural codes 14, 70, 92, 36, 17) but not rerun; their earlier output CSVs (id_res_mp_results.csv rows H1 front/top5,
id_res_mp_round2.csv rows R2-4/R2-5 wheat) are superseded by the files above.

Affected results (wheat only) and corrected values:
- Front-line controls (IDRES-mp-first-stage-frontline): was IV 7,486 (2,897), F 40.2, N 2,184, "codes 92, 93 lack front-line data";
  now IV 9,615 with SE 3,710 (ivreghdfe with the identifiable term gothic_post; gustav_post is absorbed by region x year effects),
  p 0.012, N 2,215, 73 clusters; only Brindisi lacks front-line data. RF 72.25 (25.52).
- Drop global top five (IDRES-mp-top5-bombed): was RF 90.83 (40.81), IV 15,372 (6,791), F 10.9, 70 clusters; now RF 73.79 (54.61),
  IV 13,951 (11,453), F 2.1, N 2,058, 68 clusters (identical to the within-sample exclusion).
- AR set, wheat drop top five global (IDRES-mp-ar-sets): was [1,977, 36,949]; now the whole real line.

Downstream ledger rows rewritten: IDRES-mp-first-stage-frontline, IDRES-mp-top5-bombed, IDRES-mp-ar-sets (categories unchanged:
NULL_RESULT, 4, 4). Rows using only the industrial or provincial files, and all RECON rows, were not affected; the THOR IV for wheat
(RECON-mp-iv-thor) already used the coordinate link from round 3 (deviation 4).
