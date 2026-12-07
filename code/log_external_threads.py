"""Ledger rows for three public threads sent by the owner on 2026-12-06 (X posts by D. Elton, L. Palatucci and the account
'Mad Milton'). Each claim was re-checked by us against the documents; what is ours and what is theirs is stated in each row."""
import sys
sys.path.insert(0, "D:/Giorcelli_Audit/code")
from checks import log_finding

P1 = "MS2024_ClosingGap"
log_finding({"paper": P1, "id": "EXT-closinggap-table1-panelB", "category": "4",
    "location": "Giorcelli, 'Closing the Productivity Gap with the US' (Manchester School 2024; NBER WP Dec 2023), Table 1 Panel B, 'US firms that hosted Italian managers', 1951, N 2,638, source stated as US NARA",
    "printed": "Plants 2.61 / 0.73 / 1 / 4; Employees 118.26 / 8.90 / 65 / 170; Foundation year 1923 / 2.03 / 1916 / 1930; Sales 10.05 / 3.41 / 8.95 / 24.15; TFP 4.09 / 0.37 / 3.30 / 4.74; ROA 0.07 / 0.01 / 0.05 / 0.09 (mean / SD / min / max)",
    "calculation": "Compared cell by cell with Bianchi and Giorcelli (JPE 2022) appendix Table A15, 'Summary Statistics for 11,536 Nonapplicant War Contractors', Panel A, data from 1939 financial statements: "
                   "Plants 2.61 / 0.73 / 1 / 4; Employees 618.26 / 98.90 / 265 / 970; Foundation year 1923 / 2.03 / 1916 / 1930; Sales 90.00 / 0.01 / 89.95 / 90.05; TFP 4.09 / 0.37 / 3.30 / 4.74; ROA 0.07 / 0.01 / 0.05 / 0.09. "
                   "Text files 00_inventory/txt/giorcelli_closingproductivitygapwithus.txt (lines 494-535) and bianchi_giorcelli_twi_appendix.txt (line 4299 on). First reported publicly by D. Elton (X, 2026-12-06); verified here independently",
    "result": "Confirmed. Sixteen cells (all four statistics for plants, foundation year, TFP and ROA) are identical between a table described as 2,638 US host firms in 1951 and a table "
              "described as 11,536 US war contractors that did not apply to TWI, measured in 1939. The four employee cells differ from the TWI table only in the leading digit "
              "(618.26 and 118.26, 98.90 and 8.90, 265 and 65, 970 and 170). Sales differ. Identical summary statistics for two populations are not impossible, so this does not show which table is wrong; it shows that the "
              "Panel B statistics need the firm-level source to be trusted. The NBER revision's text gives 138.26 employees where the table prints 118.26 (to be "
              "checked in the journal version). The paper is outside the nine in scope; comparison first made public by D. Elton",
    "innocent_explanation": "a table template reused from the earlier paper and not fully overwritten; in that case the Panel B statistics for the 2,638 host firms are not the ones printed",
    "resolving_evidence": "the firm-level data for the 2,638 US host firms"})

P2 = "WP_DefundArts"
log_finding({"paper": P2, "id": "EXT-defund-adding-up", "category": "1",
    "location": "Giorcelli and Moser, '(De)Funding the Arts' (working paper; copy archived by the Wayback Machine 2026-03-02, SHA-256 930f1925...; the file now returns 404 on the author's site), Table 2 and appendix Tables A3, A4, A5",
    "printed": "seven columns per table, same 31,964 observations, theater and year fixed effects: total productions; premieres, new productions and repertory works, each as number and as share",
    "calculation": "With identical samples and regressors, OLS coefficients on the three component counts sum to the coefficient on the total, and coefficients on three shares that add to 100 sum to zero. "
                   "Checked on every row. Table 2: counts -0.090 - 0.051 - 0.568 = -0.709 (printed -0.709); shares -0.306 - 0.172 + 0.478 = 0.000. Both hold. "
                   "A3 top / middle / bottom tertile: counts sum to -0.367 / -0.710 / -1.396 against printed totals -0.156 / -0.830 / -1.124; shares sum to -0.080 / 0.053 / 0.163. "
                   "A4: counts -0.469 / -0.796 / -1.181 against -0.528 / -0.723 / -0.996; shares 0.021 / -0.257 / -0.253. "
                   "A5 one / two / more theaters: counts -0.523 / -0.399 / -0.113 against -0.928 / -0.423 / -0.096; shares -0.497 / -0.248 / -0.011. First raised publicly by the X account 'Mad Milton' (2026-12-06); recomputed here",
    "result": "Confirmed. The identities hold exactly in Table 2 and fail in all nine rows of Tables A3 to A5, by far more than rounding (three coefficients rounded to three decimals can miss zero by 0.0015 for shares and, with the total also rounded, by 0.002 for counts). "
              "In A5, for cities with one theater, all three share coefficients are negative (-0.055, -0.351, -0.091), which cannot happen for shares that sum to a constant. "
              "The identities are exact under the stated common linear design (same observations, regressors, fixed effects, no outcome-specific weights or transformations, exhaustive categories); "
              "they would not bind if any of those differed across columns, which the tables do not state. Category 1A is conditional on the stated design",
    "innocent_explanation": "columns estimated on different samples or with different interaction sets than stated; transcription errors when the tables were assembled",
    "resolving_evidence": "data and code, which are not public"})
log_finding({"paper": P2, "id": "EXT-defund-A4-A5-duplicate", "category": "5",
    "location": "same paper, appendix Tables A4 (by city size, theater level) and A5 (city-level results by number of theaters)",
    "printed": "R-squared row in both tables: 0.855, 0.873, 0.854, 0.850, 0.876, 0.851, 0.853",
    "calculation": "direct comparison of the two tables in the PDF text",
    "result": "The seven R-squared values are identical in A4 and A5, which estimate different models; most standard errors in columns (1), (2) and (7) also coincide; A5 is described as city-level but reports the same "
              "31,964 observations and theater fixed effects, and its note repeats A4's sentence about tertiles of city size. In A4 the middle-tertile coefficient -0.055 (0.006) carries no stars and in A5 0.035 (0.023) carries one. "
              "The text gives 1,164 theaters in most places and 1,132 on p. 9",
    "innocent_explanation": "A5 built by editing a copy of A4", "resolving_evidence": "data and code"})
log_finding({"paper": P2, "id": "EXT-defund-sources", "category": "3",
    "location": "same paper, data section: Circolare of 1866 listing 1,164 publicly funded theaters; Annuario Teatrale Italiano (Ministero degli Interni, 1859-1882); Annuario dello Spettacolo (SIAE, 1883-1913)",
    "printed": "'The first theater opening in our data is the Teatro San Cassiano in 1637, and the last is the Teatro Toniolo in 1814'",
    "calculation": "claims made by the X account 'Mad Milton' (2026-12-06), not yet verified by us against primary sources: the only Annuario Teatrale Italiano traced is an 1886-87 publication; SIAE dates its statistical "
                   "yearbook to 1936; Teatro San Cassiano was demolished in 1812; Teatro Toniolo (Mestre) was inaugurated in 1913; Sorba counts 942 theaters in the 1868 survey, 613 built after 1814, and did not reproduce its subsidy figures. "
                   "What we verified: the quoted sentences are in the paper",
    "result": "Partly verified. Secondary sources (list of Venetian theatres; Carthalia theatre database) give Teatro San Cassiano as 1637-1812, demolished in 1812, and Teatro Toniolo in Mestre as built 1912-13 and opened on 30 August 1913, so the paper's 'last opening, Teatro Toniolo in 1814' and a publicly funded San Cassiano in 1866 do not match them; not yet checked in an archival source. The paper's text does name a theater demolished in 1812 as operating with public funding in 1866 and dates the Toniolo to 1814; the bibliographic claims need checking in library catalogues (OPAC SBN) and in Sorba (2001). "
              "A ministry yearbook starting in 1859 would predate the Kingdom of Italy (1861)",
    "innocent_explanation": "sources cited under an approximate title; homonymous theaters", "resolving_evidence": "catalogue records for both yearbooks; the 1866 circular; Sorba, Teatri (2001)"})

P3 = "AER2019"
log_finding({"paper": P3, "id": "EXT-aer-monza-province", "category": "NULL_RESULT",
    "location": "AER 2019 p. 126 and footnote 6: pilot provinces Monza, Vicenza, Pisa, Salerno, Palermo",
    "printed": "'Although Monza was a very well defined geographical area, with 50 municipalities, it was officially recognized as a province in 2004 (Legge n.146, June 11, 2004)'",
    "calculation": "claim by L. Palatucci (X, 2026-12-05) that no Province of Monza existed until 2004; checked against the paper",
    "result": "The fact is right and the paper states it itself in footnote 6. What stays open is how a 1950s programme was assigned to an area that was then part of the province of Milan and which administrative record defines the 50 municipalities",
    "innocent_explanation": "", "resolving_evidence": "the programme's own list of eligible municipalities"})
log_finding({"paper": P3, "id": "EXT-aer-revenue-in-balance-sheets", "category": "3",
    "location": "AER 2019 section II.A: yearly balance sheets 1946-1973 for 6,065 firms, used for sales and TFP",
    "printed": "sales taken from firm balance sheets",
    "calculation": "claim by L. Palatucci (X, 2026-12-05), an Italian lawyer, not yet verified by us: before the reform of 1974 (law 216/1974) Italian company accounts were not required to disclose revenue, only a profit and loss "
                   "statement that could be netted; he shows Alfa Romeo's 1954 accounts as an example. He also notes that the firm application reproduced in the paper is not on stamped paper (carta bollata), required for applications to the administration since 1923",
    "result": "Open. As far as could be established without reading the statute, law 216 of 7 June 1974 introduced art. 2425-bis, which requires sales and service revenues to be shown separately in the profit and loss account; we have not yet read the "
              "statute ourselves. That supports the narrow claim (disclosure of revenue was not standardised before 1974) and does not show that firms lacked revenue records or that the programme's files lacked them. "
              "To be verified in the historical text of the Civil Code of 1942 (art. 2214-2217, 2423-2425, 2435) and law 216/1974, and in a sample of deposited accounts. If right, sales for small firms in 1946-1973 could not come from deposited balance sheets alone, which bears on the provenance of the outcome data",
    "innocent_explanation": "the files held by the programme may have included fuller accounts than the statutory minimum", "resolving_evidence": "statutory texts; a sample of deposited accounts from a Chamber of Commerce archive"})
log_finding({"paper": P1, "id": "EXT-closinggap-table1-counts", "category": "5",
    "location": "same paper, Table 1 Panel A and note", "printed": "Observations 532; note: '523 Italian firms'",
    "calculation": "read from the text file", "result": "The table and its note give different numbers of Italian firms (532 and 523)",
    "innocent_explanation": "transposed digits", "resolving_evidence": "none needed"})
print("logged 7")
