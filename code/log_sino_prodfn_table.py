"""Ledger row for the production-function table of the first NBER version of the Sino-Soviet paper, compared with
Table B2 of the TWI supplement. First reported publicly by D. Elton (X, 2026-12-06); recomputed here from the two PDFs
with 22_sino_checks/prodfn_table_compare.py."""
import sys
sys.path.insert(0, "D:/Giorcelli_Audit/code")
from checks import log_finding

log_finding({"paper": "RES2026_SinoSoviet", "id": "EXT-sino-prodfn-table-twi", "category": "4",
    "location": "Giorcelli and Li, NBER Working Paper 29455, first version (November 2021, file w29455.rev0.pdf, SHA-256 378e5f347df97eb9...), "
                "appendix Table C.1 'Estimation of the Production Function', p. 72 of the PDF. The table is not in the later NBER revision, which covers steel plants only, nor in the published article",
    "printed": "eight Chinese industries (steel, electricity, machinery, coal, nonferrous metals, chemicals and pharma, oil, light industry), each with labour, capital and materials coefficients "
               "under four estimators (GNR, LP, OP, OLS), a standard error under each coefficient, and factor shares",
    "calculation": "Parsed the text layer of this table and of Table B2 'Estimation of Production Function' in the supplement of Bianchi and Giorcelli (JPE 2022, p. B6), which reports the same layout for eleven US "
                   "two-digit sectors (food, textile, wood, paper, machinery, metals, chemicals, construction, service, transportation, communication). Compared sector block k of one table with sector block k of the other, cell by cell. "
                   "Script 22_sino_checks/prodfn_table_compare.py, output prodfn_table_compare.csv. Benchmark: the 55 pairs of different sectors inside Table B2",
    "result": "Confirmed. All 96 standard errors of the eight Chinese industries are identical, position by position, to the standard errors of the first eight US sectors of Table B2 (12 of 12 in each of the eight blocks). "
              "Of the 96 coefficients, 26 are identical, and of the 24 factor shares, 15 are identical to the expenditure shares of the corresponding US sector. Among pairs of different sectors inside Table B2, "
              "the average is 3.8 of 12 equal standard errors and the maximum is 8, so two unrelated sectors do share some two-decimal standard errors, but never all twelve. "
              "Many of the coefficients that differ do so in one digit (for example 0.21 against 0.31, 0.26 against 0.16, 0.52 against 0.62). The comparison does not establish which table, if either, "
              "reports the estimates of its own data. The table belongs to an early version that estimated production functions for several industries, and the published article is restricted to steel, "
              "so the finding bears on the working paper and not on a table of the published version",
    "innocent_explanation": "a table template carried over from the earlier paper and only partly overwritten; standard errors printed to two decimals take few distinct values",
    "resolving_evidence": "the plant-level data and estimation code of the multi-industry version"})
print("logged")
