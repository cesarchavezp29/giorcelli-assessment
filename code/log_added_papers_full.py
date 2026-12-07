"""Ledger rows that complete the matrix for the two papers added after public reports and for the historical setting of
the Darwin paper. Every check was made on the text of the PDFs on file (00_inventory/txt) and, where stated, against
secondary sources found on 7 December 2026."""
import sys
sys.path.insert(0, "D:/Giorcelli_Audit/code")
from checks import log_finding
C = "MS2024_ClosingGap"
log_finding({"paper": C, "id": "EXT-closinggap-setting", "category": "3",
    "location": "Giorcelli (2024), Manchester School, section 4.1, 'The productivity program in Italy'",
    "printed": "a pilot in five regions cut on 12 December 1951 to five provinces (Monza, Vicenza, Pisa, Salerno, Palermo); 6,065 eligible firms, 3,624 applicants, fewer than 1% rejected; sources cited are Giorcelli (2019), CNP (1960) and ICA (1958)",
    "calculation": "compared the section with the setting of the retracted AER paper and with the findings of Cantoni (2026)",
    "result": "The Italian setting of this paper is the pilot design of Giorcelli (2019), restated with the same counts and the same citations. Cantoni (2026) reports no support in the sources for the limitation to five provinces. "
              "This audit did not examine those sources again, so the cell records an inherited discrepancy and not a new one. The European background (1,500 study tours and about 24,000 visitors, 1952 to 1958) agrees with Silberman, Weiss and Dutz (1996) as quoted in a third-party working paper",
    "innocent_explanation": "the paper relies on the 2019 article, published before the comment", "resolving_evidence": "the documents cited as CNP (1960) and ICA (1958)"})
log_finding({"paper": C, "id": "EXT-closinggap-totals-arithmetic", "category": "5",
    "location": "same paper, section 2 (p. 4 and p. 6)",
    "printed": "'The E.R.P. ... granted $130 billion to 17 Western and Southern European countries'; 'The program cost $300 million dollars (in 2020 figures), amounting to a mere 1.5% of the overall Marshall Plan expenditures (Silberman et al., 1996)'",
    "calculation": "300 million / 130 billion = 0.23%; 1.5% of 130 billion is 1.95 billion. The list of recipients that follows the sentence has 17 entries when Belgium and Luxembourg are counted as one",
    "result": "The cost share of 1.5% does not follow from the two amounts printed in the paper, which differ by a factor of about 6.5 from it. One of the two amounts is probably in dollars of a different year from the one stated. "
              "The original article by Silberman et al. is not on file, so which figure is misreported is not established",
    "innocent_explanation": "a nominal figure labelled as 2020 dollars", "resolving_evidence": "Silberman, Weiss and Dutz (1996), Technology in Society 18(4)"})
log_finding({"paper": C, "id": "EXT-closinggap-sd-plants", "category": "1",
    "location": "same paper, Table 1, Panel A, Italian firms that sent managers to the US, row Plants",
    "printed": "mean 1.44, standard deviation 0.33, minimum 1, maximum 5, 532 observations",
    "calculation": "The number of plants is an integer of at least 1. For an integer variable with mean m between 1 and 2, the smallest possible standard deviation is reached when every value is 1 or 2 and equals sqrt((m-1)(2-m)). "
                   "For m between 1.435 and 1.445 this is 0.496 to 0.497, and any firm with more than two plants (the printed maximum is 5) raises it",
    "result": "The printed standard deviation of 0.33 is below the minimum of 0.496 that an integer variable with mean 1.44 can have, so the row is impossible as printed. The text also describes these firms as 'on average, multi-plant businesses', with a mean of 1.44 plants",
    "innocent_explanation": "a misprinted mean or standard deviation; a standard error printed in place of a standard deviation would be much smaller than 0.33 with 532 firms", "resolving_evidence": "the firm-level data"})
log_finding({"paper": C, "id": "EXT-closinggap-observations", "category": "4",
    "location": "same paper, Tables 2, 3 and 4 and equation (1)",
    "printed": "Table 2: 7,980 observations in all three columns, sample described as 523 Italian firms and 2,638 US firms followed 'from 5 years before to 10 years after'. Table 3 (inverse probability weighting): 3,918 observations. "
               "Table 4: columns ACF, LP, OP with 0.075 (0.025), 0.072 (0.016), 0.078 (0.021) and 7,980 observations. Table 2, column 1 (TFPR by Gandhi et al.): 0.075 (0.025)",
    "calculation": "7,980 = 532 x 15. With the US firms the panel would have (532 + 2,638) x 15 = 47,550 firm-years, or 47,415 with 523 Italian firms. 3,918 is not a multiple of 15 or 16. "
                   "The text says the triple-difference estimates are in Table 4, and Table 4 reports alternative productivity measures",
    "result": "The observation count of the main table equals exactly 532 Italian firms times 15 years, which is difficult to reconcile with a comparison that also includes the 2,638 US firms if both groups have complete panels. Without the data, which firms enter the regression is not established. "
              "The weighted estimates report fewer than half of those observations, and the paper describes no trimming rule. The column labelled ACF in the robustness table repeats the baseline estimate and standard error obtained with a different method. "
              "The triple-difference estimates described in the text are not printed in any table. None of this can be re-estimated because no data or code are posted",
    "innocent_explanation": "a table assembled from a specification on Italian firms only; an unreported trimming rule in the weighted sample; a mislabelled column", "resolving_evidence": "data and code"})
log_finding({"paper": C, "id": "EXT-closinggap-identification", "category": "4",
    "location": "same paper, sections 4.3 and 4.4, abstract and conclusions",
    "printed": "'Since US firms that hosted Italian companies were not randomly selected, these results should be interpreted as correlations'; 'In the 5 years before the start of the Productivity Program, Italian firms were losing ground relative to their US counterparts'; "
               "conclusions: the diffusion of American management 'reduced the productivity gap by 7.8% per year between 1952 and 1958'",
    "calculation": "read the design against its own description. Equation (1) has the interaction of the Italian indicator with the post indicator and sector-year effects, and no term for the Italian indicator alone or firm effects, "
                   "although the text lists year effects that do not appear in the equation. exp(0.075) - 1 = 7.8%",
    "result": "By the paper's own account the two groups were on different paths before the program, so the comparison has no parallel pre-period, and the paper says its estimates are correlations. "
              "The text reports 7.8% over the ten years after the program in one place and 7.8% per year between 1952 and 1958 in another. The pre-period estimates are shown only in a figure and cannot be tested without the data",
    "innocent_explanation": "descriptive paper for a special issue", "resolving_evidence": "data and code"})
log_finding({"paper": C, "id": "EXT-closinggap-sources", "category": "3",
    "location": "same paper, sections 2 to 4, quotations from Silberman et al. (1996), from French, German and Italian reports, from CNP (1960) and Bianchi (1993); US firm data described as 'annual surveys conducted by the Productivity Program Agency, stored at US National Archives (NARA)'",
    "printed": "quotations without page numbers; no record group or series for the NARA surveys",
    "calculation": "searched for the cited article and reports; the article by Silberman et al. is in Technology in Society 18(4), 443-460, and its figure of 1,500 trips and 24,000 Europeans is quoted in a third-party paper",
    "result": "One cited figure is confirmed through a third-party quotation of the same source. The quotations from the national reports and from CNP (1960) could not be checked because the documents are not on file and the paper gives no page or archival reference, "
              "and the surveys of 2,638 US host firms are cited without a record group. The cell stays unresolved for that reason",
    "innocent_explanation": "short article without archival appendix", "resolving_evidence": "the cited reports; a NARA record group for the host-firm surveys"})
D = "WP_DefundArts"
log_finding({"paper": D, "id": "EXT-defund-setting", "category": "4",
    "location": "Giorcelli and Moser, '(De)Funding the Arts', version of 28 August 2023, sections I and II and the identification section",
    "printed": "'Italy abolished central funding for public theaters in 1867'; 'funding cut is the share of public funding that theater i received from its municipality until 1867'; Table 2 note: 'the share of funding that a theater received from the state'; "
               "Teatro Regio in Turin: '60 percent of the Regio's dote came from the federal government'; 'Teatro Carlo Felice in Venice' and, three lines below, 'Teatro Carlo Felice in Genova'; Teatro Regio 'had capacity for 450 people'; "
               "'69.4 percent of performances were commedia dell'arte' in 1859-1866; La Boheme premiered at the Teatro Regio on 1 February 1896",
    "calculation": "read the description of the cut against the definition of the treatment variable, and checked the dated statements against reference sources (the theatre's own history page and encyclopaedia entries for the Teatro Regio; standard references for the premiere of La Boheme)",
    "result": "The premiere date of La Boheme is correct, and the withdrawal of state funding in the budget of 1867 is taken by the paper from Nicolodi (1987) and from the parliamentary record, which were not read for this audit. However, the paper describes the lost funding as central government funding in the historical section and in the table notes, "
              "and as the share received from the municipality in the definition of the treatment variable, and these are different payers. Teatro Carlo Felice is in Genoa, as the paper says in its second mention. Reference sources give the Teatro Regio of 1740 between 1,500 and 2,500 places, against 450 in the paper. "
              "The genre that makes up 69% of performances is labelled commedia dell'arte, a form that reference works usually place between the sixteenth and the eighteenth centuries. The original circular and the yearbooks were not read",
    "innocent_explanation": "loose drafting of a working paper; 'commedia dell'arte' used for spoken comedy in general", "resolving_evidence": "the 1866 circular and the parliamentary record cited"})
log_finding({"paper": D, "id": "EXT-defund-theater-counts", "category": "4",
    "location": "same paper, sections I to III, Tables 1 to 3",
    "printed": "'a survey of all 1,132 Italian theaters' and 'all 1,132 publicly funded theaters' in the text; 'the Circolare lists 1,164 publicly funded theaters' and 1,164 observations in Tables 1 and 3; average share of public funding 44.3% (s.d. 15.2, median 44.4, range 5.2 to 86.9) in the data section, "
               "'around 58 percent on average' and 'exposure ranged from 0 to 85 percent, with a median of 44.20, an average of 44.47 and a standard deviation of 15.12' in the identification section; abstract of the introduction: 'between 5 to 87 percent'",
    "calculation": "compared the counts inside the paper and with the official survey of theatres of the same years as reported by Sorba (2001, p. 26), quoted in two independent secondary sources found on 7 December 2026",
    "result": "The paper gives two totals for the same list of theatres, 1,132 and 1,164, and three descriptions of the distribution of the treatment variable. The official survey of Italian theatres carried out by the prefects in those years counted 942 theatres, "
              "according to Sorba (2001) as quoted in a University of Cagliari essay and in the introduction to a volume on the theatre of Feltre, which is described there as the count of the theatres surveyed. "
              "The two totals inside the paper are an established internal discrepancy. The comparison with 942 is conditional, because Sorba's book and the circular were not read directly, the two secondary sources quote the same book, and the three figures may not refer to the same list of theatres",
    "innocent_explanation": "a different list from the one summarised by Sorba; halls and minor venues counted as theatres", "resolving_evidence": "Sorba (2001); the circular of 31 March 1866 in the Archivio Centrale dello Stato"})
log_finding({"paper": D, "id": "EXT-defund-means-observations", "category": "4",
    "location": "same paper, Table 1 (means in 1866), Table 2 (mean of the dependent variable), text of section III, data section",
    "printed": "Table 1, mean in 1866: year of foundation 1637; total productions 97.77; premieres 13.44 (13.68%); new productions 18.07 (18.39%); repertory works 66.74 (67.93%). Table 2, mean of the dependent variable: 86.53; 21.20 (24.49%); 12.98 (15.01%); 52.34 (60.49%). "
               "Text: 'Compared with a mean of 86.5 productions in 1866' and 'the 1866 mean of 13.0 new productions'; 'The average theater opened in 1733' and 'the first theater opening in our data is the Teatro San Cassiano in 1637'; "
               "the Teatro Regio 'staged a total of 233 pieces in 1896, including 5 premieres, 50 new productions and 15 revivals'; Table 2: 31,964 observations for 'theaters that remained in operation between 1859 and 1913'; "
               "introduction: 'total productions declined by 29 percent per year for each additional 10 percentage points'; section III: 'fell by 2.8 performances (or 3.2 percent)'",
    "calculation": "13.44 + 18.07 + 66.74 = 98.25 against 97.77; 21.20 + 12.98 + 52.34 = 86.52 against 86.53; 5 + 50 + 15 = 70 against 233; 31,964 / 54 = 591.9, / 55 = 581.2, / 56 = 570.8; "
                   "the arithmetic that links the coefficients of Table 2 to the percentages in the text was checked and holds (7.09 / 86.53 = 8.2%, 0.709 x 44.2 / 86.53 = 36.2%, 0.306 x 44.2 = 13.53, 0.51 / 12.98 = 3.9%)",
    "result": "The paper reports two different sets of 1866 means for the same variables, one in Table 1 and one in the text and Table 2, and the composition differs as well (premieres are 13.7% of productions in one and 24.5% in the other). "
              "The mean year of foundation in Table 1 equals the earliest opening year in the data and not the average of 1733 given in the text. The example for the Teatro Regio does not add up, since its three categories sum to 70 of 233 pieces. "
              "The number of observations is not a whole number of theatres for any panel length between 54 and 56 years, although the sample is described as theatres in operation throughout. "
              "The introduction and section III give effects of 29% and 3.2% for the same estimate. The percentages derived from Table 2 are computed correctly from its coefficients",
    "innocent_explanation": "Table 2 means computed over all years and described as 1866 in the text; an unbalanced panel; a misprint of 2.9", "resolving_evidence": "data and code"})
log_finding({"paper": D, "id": "EXT-defund-identification", "category": "3",
    "location": "same paper, 'Tests of the Identification Assumption', Table 1 columns 2 and 3, Appendix Table A1, Figure 1 and Figure A1",
    "printed": "balance coefficients of theatre characteristics on the public share, all insignificant; linear pre-trend interacted with the funding cut 0.003 (0.012), 0.001 (0.003), 0.001 (0.002), 0.002 (0.007); linear pre-trend 3.805, 0.943, 0.534, 2.329; "
               "'The composition of the dote was set in the opening year for all theaters and remained unchanged until 1866'; Figure 1 plots the ratio of public endowment to its 1866 value from 1750 to 1914",
    "calculation": "0.943 + 0.534 + 2.329 = 3.806 against 3.805, and 0.001 + 0.001 + 0.002 = 0.004 against 0.003, so the pre-trend table satisfies the adding-up identity that the heterogeneity tables violate; "
                   "looked for the source of annual funding data before 1859, the first year of the performance sources",
    "result": "The printed pre-trend tests are insignificant and internally consistent. They cannot be re-estimated because the data are not public. The design rests on the statement that each theatre's public share was fixed at its opening and unchanged until 1866, "
              "for which the paper cites the 1866 circular, a cross-section. The annual funding series from 1750 that is plotted in Figure 1 has no stated source",
    "innocent_explanation": "source described elsewhere", "resolving_evidence": "the data; the source of the annual endowment series"})
log_finding({"paper": D, "id": "EXT-defund-heterogeneity-scale", "category": "5",
    "location": "same paper, section on heterogeneous effects and Appendix Table A3",
    "printed": "text: theatres in the bottom tertile 'lose 1.12 performances per year for each 10 percent loss in funding, more than 7 times more than theaters in the top tertile who just lose 0.16'; Table A3 totals -1.124 and -0.156 per percentage point; "
               "main text for Table 2: -0.709 per point described as '7.1 per theater and year' for 10 points; '1913, the last year before World War II'",
    "calculation": "the heterogeneity coefficients are quoted per point and described as per 10 points, while the main coefficient is multiplied by ten",
    "result": "The magnitudes in the heterogeneity paragraph are on a different scale from the one used for the main result, by a factor of ten. The tables themselves fail the adding-up identity (entry EXT-defund-adding-up)",
    "innocent_explanation": "drafting", "resolving_evidence": "not needed"})
log_finding({"paper": "JoEG2022_Culture", "id": "HIST-culture-dates", "category": "NULL_RESULT",
    "location": "Giorcelli, Lacetera and Marinoni (2022), sections 2 and 5, dated statements about Darwin's work and its reception",
    "printed": "On the Origin of Species published in 1859 with largely unplanned timing; joint paper with Wallace at the Linnean Society in 1858; British Association meeting of 1860; Spencer's Principles of Biology, 1864; "
               "Chambers's Vestiges in the 1840s, anonymous until 1884; Tennyson's In Memoriam, 1850; The Descent of Man, 1871; the word evolution used in the 1872 edition of the Origin",
    "calculation": "checked each date against standard reference dates for these publications and events",
    "result": "All eight dated statements agree with the standard chronology (Origin, 24 November 1859, brought forward after Wallace's letter of 1858; Linnean Society reading, 1 July 1858; Oxford meeting, 1860; Principles of Biology, 1864; Vestiges, 1844, authorship acknowledged in 1884; "
              "In Memoriam, 1850; Descent of Man, 1871; sixth edition of the Origin, 1872). One sentence prints 1989 for 1859. The causal reading of the diffusion of the terms was not audited as history",
    "innocent_explanation": "not applicable", "resolving_evidence": "not applicable"})
print("logged")
