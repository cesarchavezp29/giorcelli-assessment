"""Ledger row for the cross-paper scan of repeated tables (code/cross_paper_table_scan.py and cross_paper_table_scan2.py)."""
import sys
sys.path.insert(0, "D:/Giorcelli_Audit/code")
from checks import log_finding
log_finding({"paper": "JPE2022_TWI", "id": "XPAPER-repeated-table-scan", "category": "NULL_RESULT",
    "location": "40 documents on file (published papers, appendices and working-paper versions of 16 papers by the author, text layer of the PDFs), every pair of pages from different papers",
    "printed": "all numbers printed on 1,603 pages with at least twelve numbers",
    "calculation": "Five tests. Exact runs of at least 8 consecutive decimals or 10 consecutive standard errors shared by two papers. Page pairs sharing at least four numbers with three or more significant digits that occur in at most three papers. "
                   "Aligned windows of 16 numbers (14 for standard errors) with at least 12 equal positions. Aligned windows of 16 numbers of any kind with at least 10 equal. Shared fragments of four consecutive numbers with at least two decimals, "
                   "which tolerates inserted columns. Every candidate was read on the page. Outputs in 26_cross_paper/",
    "result": "The scan recovers the two repetitions reported by D. Elton, the production-function table (96 consecutive standard errors shared by the TWI supplement and the first NBER version of the Sino-Soviet paper) and "
              "the summary statistics shared by the TWI appendix and 'Closing the Productivity Gap'. It finds no other repeated table. The remaining candidates are reference lists, axis ticks and chance agreement between dense tables "
              "at different positions (for example eight four-decimal values shared by a TWI and a STEM appendix table, none in corresponding cells). The scan reads text layers only, so tables stored as images are not covered, "
              "and a table copied with every cell edited would not be detected",
    "innocent_explanation": "not applicable", "resolving_evidence": "not applicable"})
print("logged")
