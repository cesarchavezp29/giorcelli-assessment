# An honest assessment of Giorcelli's work

This folder holds the code, plans, intermediate outputs and documents of an audit of eleven empirical papers (nine fixed at the start and two that entered
after public reports and were then read in full) and seven others that received partial checks. The audit classifies discrepancies by what the
evidence shows and makes no statement about intent.

## Where to start

- `24_github_doc/audit_documentation.pdf` is the report. `24_github_doc/findings_ledger.pdf` is the ledger grouped by paper.
- `findings_ledger.csv` is the authoritative ledger, one row per finding (paper, id, category, location, printed, calculation,
  result, innocent explanation, resolving evidence). `findings_ledger_metadata.csv` adds scope group, evidence family, status
  and direction. Use `scope_group == "CORE_ELEVEN"` and `active == True` for any summary of the eleven papers.
- `24_github_doc/tables/matrix_cells.csv` holds the cross-paper matrix with the ledger ids behind each cell.
- `DATA_AVAILABILITY.md` says which data are in the repository and where to obtain the replication packages and papers that are not redistributed here.
- `RUN_ORDER.md` gives the execution order. `INPUT_MANIFEST.csv` lists external inputs with URL and checksum.
- `27_independent_exposure/PLAN.md` holds the plan of the independent reconstructions and its dated addenda, each written
  before the estimates it governs.

## Folders

| Folder | Content |
|---|---|
| `00_inventory` | papers and their text |
| `01_AER2019` to `12_identification` | first-stage checks by paper |
| `14_frozen_blind` | the blind stage, frozen with checksums |
| `15_retraction_docs` | Cantoni (2026), the retraction notice, notes on public commentary |
| `17_opera_reconstruction` | Opera: legal treatment, Corago outcomes, dynamics |
| `18_twi_checks` | TWI: sales series, Moody's, alternative specifications |
| `22_sino_checks`, `23_stat_battery` | Sino-Soviet checks, figure scans |
| `24_github_doc` | report, figures, tables |
| `25_id_results` | identification and robustness tests for FD and Marshall |
| `26_culture_ngram` | Ngram reconstruction |
| `27_independent_exposure` | THOR, ISTAT geography and censuses, rebuilt treatments, Marshall instrument and outcomes |
| `code` | all scripts |

## What can and cannot be rerun

The reconstructions from public sources (THOR, ISTAT, Ngram) can be rerun from the files in `INPUT_MANIFEST.csv`. The
regressions need the authors' replication packages, which are not redistributed here and must be obtained from the journals.
Scripts use the absolute root `D:/Giorcelli_Audit/`, so the folder has to be placed there or the root edited in each script.
Stata 17 with the packages in `stata_packages.txt` is required for the `.do` files. Scanned historical pages are referenced by
URL, page and checksum and are not all stored.
