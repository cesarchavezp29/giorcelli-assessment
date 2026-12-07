# Execution order

Python is run as `python -I <script>`; Stata do-files in batch mode. Each logging script rewrites its own ledger rows.

## 1. Printed tables, figures and packages (first stage)
Scripts named by paper in `code/` (`aer2019_*`, `agent_*`, `agent2_*`, `fd_*`, `opera_*`, `twi_*`, `sino_*`, `figure_*`,
`vector_compare.py`), each followed by its `log_*.py`.

## 2. Identification and robustness on the packages
1. `id_res_fd_tests.do`, `id_res_fd_posthoc.do`, `id_res_fd_round2.do`, `id_res_fd_wcr_direct.py`, `log_id_res_fd.py`
2. `id_res_mp_tests.do`, `id_res_mp_posthoc.do`, `id_res_mp_round2.do`, `id_res_mp_round3.do`, `id_res_ar_sets.py`, `log_id_res_mp.py`
3. `twi_round7_results.py`, `log_twi_round7_results.py`, `log_twi_moodys_exact.py`
4. `culture_ngram_test.py`, `culture_placebo_knots.py`, `log_culture_ngram.py`

## 3. Independent reconstruction, Fiscal Decentralization
1. `indep_exposure_fd_v3.py` (THOR to municipalities on ISTAT 1991 boundaries)
2. `indep_exposure_fd_v3_compare.py` (comparison with the package, adjacency layers)
3. `indep_exposure_fd_variants.py`, `indep_exposure_fd_match_pub.py`, `indep_exposure_fd_v6.py`, `indep_exposure_fd_v9.py` (treatment variants)
4. `indep_census1991_build.py`, `indep_exposure_fd_c5.py` (official census, fully official design, mechanism)
5. `indep_pop1936_parse.py`, `indep_exposure_fd_size1936.py` (1936 population)
6. `indep_exposure_fd_regs.do` and its `_v4`, `_v5`, `_v6`, `_v9` copies, `indep_exposure_fd_cluster.do`, `indep_exposure_fd_size.do`,
   `indep_exposure_fd_size36.do`, `indep_exposure_fd_size36_validated.do`, `indep_exposure_fd_nursery.do`
7. `indep_exposure_fd_wcr.do`, `indep_exposure_fd_wcr2.do`, then `indep_exposure_fd_wcr.py` (regional wild bootstrap)
8. `log_recon_fd.py`, `log_recon_fd2.py`, `log_recon_fd3.py`, `log_recon_fd4.py`, `log_recon_fd5.py`

## 4. Independent reconstruction, Marshall
`indep_mp_thor_aggregates.py`, `indep_mp_province_tonnage.py`, `indep_mp_census1961_parse.py`, `indep_mp_crosswalk.py`,
`indep_mp_compare.py`, `indep_mp_agri_link.py`, `indep_mp_iv.do`, `indep_mp_round4.do`, `indep_mp_round4_fix.do`,
`indep_mp_outcomes_postwar.py`, `indep_mp_round5.do`, `log_id_res_mp.py`

## 5. Opera dynamics and Sino-Soviet benchmark
`opera_dynamics_est.py`, `opera_figure3_digitize.py`, `log_opera_dynamics.py`, `log_opera_figure3.py`, `log_sino_output_verified.py`

## 6. Third-party reports checked
`log_external_threads.py`

## 7. Documents
`doc_figures.py`, `doc_figures_recon.py`, `doc_figures_sd.py`, `doc_figures_opera.py`, `doc_figure_synthesis.py`, `doc_figures_added.py`, `doc_figures_r10.py`, `doc_matrix.py`, `doc_tables.py`,
`ledger_metadata.py`, then `xelatex` twice on `24_github_doc/audit_documentation.tex` and `findings_ledger.tex`,
and `release_manifest.py`.
