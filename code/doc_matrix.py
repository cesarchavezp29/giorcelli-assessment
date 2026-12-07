"""Cross-paper matrix in words. One row per paper, eight verification questions. Every cell carries one of eight statuses, a short
verdict and the ledger ids it rests on; ids are checked against the ledger. Writes 24_github_doc/tables/matrix_cells.csv and
matrix.tex."""
import pandas as pd

R = "D:/Giorcelli_Audit/"
COLS = ["Historical setting", "Official totals", "Source accuracy", "Provenance", "Computation", "Data validity", "Identification", "Robustness"]
CO, RE, DI, MI, UN, NT, NTA, NA = ("Corroborated", "Reproduces", "Discrepancy", "Mixed", "Unresolved", "Not tested", "Not testable from available materials", "Not applicable")
STATUSES = {CO, RE, DI, MI, UN, NT, NTA, NA}
P = {
 "AER2019": ("Productivity Program (AER 2019, retracted)", [
  (DI, "Cantoni (2026) finds no support in the sources for the pilot design; the Vicenza check is consistent with him", "SEC-vicenza-pilot;SEC-vicenza-count;HIST-aer-budget-cut"),
  (MI, "regional and industry counts differ across the paper's own tables; independent historical counts need a separate comparison", "PKG-region-N;PKG-industry-totals"),
  (DI, "documents reproduced in the paper are questioned by Cantoni and the retraction notice; revenue disclosure in pre-1974 accounts is open", "EXT-aer-revenue-in-balance-sheets;SEC-ceccato-size"),
  (UN, "firm-level balance sheets are not public", "EXT-aer-revenue-in-balance-sheets"),
  (NTA, "incomplete package, so full reproduction is not established", "PKG-a23-dofile;PKG-transfer-N"),
  (DI, "five ledger entries document infeasible or mutually inconsistent printed statistics", "T1-plants-sd;A1-shares-sum;A1-combined-vs-T1;PDF2-A1;T2-plants-sd"),
  (NTA, "the assignment itself is disputed", "SEC-vicenza-pilot"),
  (NTA, "data not available", "PKG-adoption-N")]),
 "WP2024_ESMWT": ("Wartime management training (ESMWT, working paper)", [
  (UN, "official administrative sources describe selection by institutions and do not corroborate the universal scored examination; specific dated statements are contradicted", "HIST-admission-rule;HIST-course-vs-end;HIST-wmc-anachronism"),
  (MI, "budget, enrolment and demographic comparisons raise discrepancies, some conditional on population definitions", "HIST-mgmt-budget-1941;HIST-black-trainees;HIST-women-employed"),
  (DI, "a quotation and a dated agency reference do not match the sources", "HIST-quote-comprehensive;HIST-wmc-anachronism"),
  (UN, "the archive series exists; individual applicant and examination records have not been located", "HIST-nara-series;HIST-mba-1930s"),
  (NTA, "no replication package", ""),
  (DI, "printed statistics violate feasibility bounds and two appendix figures are the same image under different labels", "PDF-E1;PDF-E2;PDF-E3;PDF-E4;PDF-E5;FIG-esmwt-A16-A17"),
  (UN, "the scored admission mechanism that the design needs is not corroborated", "HIST-admission-rule;RD-fig-underdispersion;RD-fuzzy-identical"),
  (NTA, "no data", "RD-N-bandwidth")]),
 "JPE2022_TWI": ("Training Within Industry (JPE 2022)", [
  (MI, "the programme is documented; the stated queue and the instructor allocation are not fully corroborated", "HIST-twi-allocation;SEC-subdistricts;ID-twi-instructor-count"),
  (MI, "the census benchmark and the programme mix differ from official figures", "HIST-census1939;HIST-twi-program-mix"),
  (MI, "sales of four firms differ from Moody's manuals; the comparison is conditional on the accounting scope being the same", "MOODYS-exact-firmyear"),
  (UN, "the report series exists; individual applications, instructor rosters and survey records remain unverified", "ARCH-twi-pdr-series;HIST-twi-surveys-undescribed"),
  (RE, "main event-study coefficients reproduce from the released materials", "CODE-review-dofiles;T1-twi-pvalues-all"),
  (MI, "anomalous patterns: few nominal sales falls and unusually concentrated yearly growth; their historical explanation is unresolved", "PKG-no-nominal-falls;PKG-lockstep-growth;PKG-growth-dispersion;PDF-T1"),
  (MI, "balance and pre-trend tests reject in some specifications and not in others", "ID-twi-first-come;ID-twi-pretrend-balance;ID-twi-calendar-balance"),
  (MI, "long-run effects hold in every specification; the first-year sales effect is small and not significant in same-day comparisons", "RES-twi-robustness")]),
 "JPE2020_Opera": ("Copyright and opera (JPE 2020)", [
  (MI, "the 1801 statute is confirmed; its territorial reach, later extensions and end dates differ under the reconstructed legal scenarios", "RECON-treatment-CD;R6b-legal-corrections"),
  (DI, "population and city counts differ from the sources, subject to geographical and definitional reconciliation", "T2-panelA-state-pop;T2-panelA-cities"),
  (MI, "selected premiere records conflict with external references; other candidate discrepancies remain unresolved", "raw-anachronistic-titles;raw-theater-anachronisms;rossini-records;VALID-bergamo-is-milan"),
  (MI, "selected records compared with Corago; that does not verify the whole original source collection", "VALID-80-corago;RAW-niccolo-de-lapi"),
  (MI, "baseline estimates reproduce; the printed event-study figure comes from a do-file with incomplete fixed effects, and the released coefficient file does not hold the interaction coefficients", "sens-suspect-records;CODE-nocon-two-fe;CODE-opera-figure3-coefficients"),
  (DI, "two impossible values and a panel without zero cells", "T2-theaters-swap;tot-operas-lifetime;PANEL-no-zero-cells"),
  (MI, "two treated states, and inference depends on the method", "RECON-inference-design;R6-inference-battery"),
  (MI, "rebuilt from Corago the static effect stays positive, smaller and imprecise; with the rebuilt treatment the dynamic estimates are imprecise and vary across designs", "RECON-corago-table3;RECON-R6b-sign-robustness;RECON-R6b-state-influence;RECON-opera-dynamics")]),
 "RES2026_SinoSoviet": ("Sino-Soviet technology transfer (REStud 2026)", [
  (MI, "the 1960 withdrawal is confirmed; project counts and composition are not matched to sources", "HIST-sino-withdrawal;HIST-sino-counts;HIST-sino-composition"),
  (DI, "plant output in the summary table is infeasible against the verified national series under the printed unit; the intended scaling is unresolved", "T2-sino-output-scale"),
  (UN, "a plausible retrospective steel compilation is identified; the exact plant records and other cited materials remain unverified", "SRC-sino-steel-association;SRC-sino-clark-visits"),
  (UN, "plant-level archive data are not public", "HIST-sino-counts"),
  (NTA, "restricted plant-level records prevent verification", ""),
  (DI, "two printed statistics violate bounds and figure panels are repeated", "PDF2-S1;PDF2-S2;FIG-sino-duplicate-panels;FIG-sino-fig4-F-repeats-C"),
  (NTA, "plant-level assignment and diagnostics cannot be examined", "T2-sino-pvalues"),
  (NTA, "no data", "")]),
 "JEEA2020_STEM": ("STEM reform (JEEA 2020)", [
  (CO, "the 1961 law and its implementation are confirmed", "HIST-stem-law;HIST-stem-reform-implementation"),
  (CO, "the enrolment jump is visible in official ISTAT series", "HIST-stem-reform-implementation"),
  (MI, "principal legal provisions and enrolment counts verified; narrower descriptive discrepancies remain", "HIST-stem-law;PDF-S1;HIST-stem-figA3B-industrial"),
  (NTA, "individual records are restricted", ""),
  (NTA, "the journal site refuses automated download of the supplement (HTTP 403), and the outcomes use restricted social security records in any case", ""),
  (MI, "two small inconsistencies in printed tables and one figure label", "PDF-S1;PDF-S2;PDF-S3;HIST-stem-figA3B-industrial"),
  (MI, "eligibility and the aggregate enrolment response are corroborated; individual-level identification is not testable", "HIST-stem-reform-implementation"),
  (NTA, "restricted data", "")]),
 "EJ2023_FD": ("Fiscal decentralisation (EJ 2023)", [
  (MI, "bombing exposure is corroborated from the cited source; the building-age mechanism is sensitive to pre-war municipality size", "RECON-fd-thor-bombing;HIST-fd-target-count;RECON-fd-mechanism-prewar-buildings;RECON-fd-prewar-size-1936"),
  (CO, "population and homeownership closely match the official census; some other matching variables differ in definition", "census-anchor;RECON-fd-census-covariates"),
  (CO, "tonnage by municipality is substantially corroborated by the mission records, with some geographical disagreements; one misprinted year", "RECON-fd-thor-bombing;PDF-fd-armistice-year"),
  (MI, "exposure layers are rebuilt from official geography; the published matched pairs are not reproduced exactly", "RECON-fd-adjacency-layers;RECON-fd-matching-procedure"),
  (RE, "public-data tables reproduce; two nursery standard errors match pair clustering, not the posted code", "reproduction;IDRES-fd-T5-nursery-SE"),
  (CO, "no major discrepancy in the independently validated bombing and census inputs", "RECON-fd-thor-bombing;RECON-fd-census-covariates;T2-coef-version;T3-col4-panelB"),
  (MI, "published pre-trend and placebo tests pass; treated towns were already larger in 1936, the building-age gap attenuates with size, and some rebuilt designs reject pre-trends", "IDRES-fd-leads;IDRES-fd-placebo-date;RECON-fd-prewar-size-1936;RECON-fd-mechanism-prewar-buildings;RECON-fd-fully-independent-design"),
  (MI, "tax revenue is comparatively robust; nursery pupils are sensitive to size; women's labour force is sensitive to the classification of targets and to regional inference", "RECON-fd-rebuilt-treatment;RECON-fd-size-by-year-controls;IDRES-fd-H3-women-LF;RECON-fd-fully-independent-design;RECON-fd-prewar-size-1936;RECON-fd-regional-bootstrap")]),
 "JEH2023_Marshall": ("Marshall Plan in Italy (JEH 2023)", [
  (MI, "tactical bombing is corroborated; the grant-allocation process and its records are not fully verified", "RECON-mp-table1-aggregates;HIST-mp-channel;HIST-mp-allocation-law"),
  (CO, "the campaign bombing total is closely reproduced and its transport component within about 2 percent; 1937 wheat and maize match by compartment", "RECON-mp-table1-aggregates;RECON-mp-wheat-1937"),
  (MI, "bombing and 1955 outcomes match the sources; agricultural year labels, the province set, populations and coordinates show discrepancies", "RECON-mp-instrument-province;RECON-mp-outcomes-postwar;RECON-mp-province-set-historical;RECON-mp-covariate-typos"),
  (UN, "bombing and selected outcome sources are identified; the original reconstruction-grant records are not located", "PKG-mp-project-count;PKG-mp-share-regularity;RECON-mp-grants-source"),
  (RE, "baseline agricultural and industrial estimates reproduce", "IDRES-mp-baseline"),
  (MI, "1955 crops agree within 50 quintals and tractors exactly; the 1958 row carries 1960 figures; grant shares are unusually regular", "RECON-mp-outcomes-postwar;PKG-mp-share-regularity;PDF-M1;PDF-M2;PDF-M3"),
  (MI, "instrument relevance is corroborated; earlier differential trends and concentration of the identifying variation remain", "IDRES-mp-first-stage-frontline;IDRES-mp-leads-tractors;IDRES-mp-leads-crops;IDRES-mp-industry-pretrend;IDRES-mp-prewar-trend-1929"),
  (MI, "estimates survive the rebuilt instrument, corrected coordinates and dropping the disputed years; weak-instrument inference is uninformative without the five most-bombed provinces", "RECON-mp-iv-thor;RECON-mp-outcomes-postwar;GEO-mp-coordinates;IDRES-mp-leave-one-region-out;IDRES-mp-top5-bombed;IDRES-mp-ar-sets;IDRES-mp-few-clusters")]),
 "JoEG2022_Culture": ("Darwin and culture (JoEG 2022)", [
  (CO, "eight dated statements about Darwin's publications and their reception agree with the standard chronology; the causal reading of the diffusion was not audited as history", "HIST-culture-dates"),
  (NA, "the paper uses word frequencies and reports no aggregate count that an official statistic could confirm", ""),
  (CO, "word frequencies rebuilt from the public Ngram corpus", "RES-culture-ngram-table1;RES-culture-ngram-table2-fiction"),
  (CO, "public source", "RES-culture-ngram-table1"),
  (RE, "all but one slope and slope difference of Table 1 reproduce within 0.003, and the fiction columns of Table 2 within 0.001", "RES-culture-ngram-table1;RES-culture-ngram-table2-fiction"),
  (MI, "typographical errors and one pair of coefficients that cannot both hold", "PDF2-G1;PDF2-G3;PDF2-G2"),
  (MI, "the best-fitting break is close to 1859, and nearby dates give similar slope changes", "ID-culture-placebo-knots"),
  (MI, "signs hold in the 2019 general corpus and change for three terms in fiction", "RES-culture-corpus-sensitivity")]),
 "MS2024_ClosingGap": ("Closing the productivity gap (Manchester School 2024)", [
  (DI, "the Italian setting restates the pilot design of AER 2019, for which Cantoni (2026) finds no support in the sources; this audit did not examine those sources again", "EXT-closinggap-setting"),
  (MI, "the 1,500 study tours and 24,000 visitors agree with the cited source as quoted elsewhere; the cost share of 1.5% does not follow from the two amounts printed", "EXT-closinggap-setting;EXT-closinggap-totals-arithmetic"),
  (UN, "quotations from national reports carry no page or archival reference and the documents are not on file", "EXT-closinggap-sources"),
  (UN, "the statistics for the 2,638 US host firms cannot be traced without the firm-level source, and the surveys are cited without a record group", "EXT-closinggap-table1-panelB;EXT-closinggap-sources"),
  (NTA, "no data or code are posted and the article has no data statement", ""),
  (DI, "sixteen cells of the host-firm table equal a table for other firms in 1939 in the TWI appendix; the standard deviation of plants for the Italian firms is below the minimum that its mean allows", "EXT-closinggap-table1-panelB;EXT-closinggap-table1-counts;EXT-closinggap-sd-plants"),
  (MI, "the paper calls its estimates correlations and reports that Italian firms were losing ground before the program; the pre-period cannot be tested without the data", "EXT-closinggap-identification"),
  (DI, "the observations of the main table equal exactly the Italian firms times fifteen years, which is hard to reconcile with a sample that includes the US firms; one robustness column repeats the baseline estimate; the triple difference is not printed; nothing can be re-estimated", "EXT-closinggap-observations")]),
 "WP_DefundArts": ("(De)Funding the arts (working paper)", [
  (MI, "the premiere date used as example is correct; the cut is described as central funding and the treatment as the municipal share; one theatre is placed in two cities and another has a capacity far below reference sources", "EXT-defund-setting"),
  (DI, "1,132 theatres in the text and 1,164 in the tables; a total of 942 is attributed to the official survey in secondary sources, which may not refer to the same list; three different descriptions of the public share", "EXT-defund-theater-counts"),
  (UN, "two cited yearbooks and two theater dates could not be confirmed; secondary sources disagree with the paper on the dates", "EXT-defund-sources"),
  (UN, "the theater-level sources are not located", "EXT-defund-sources"),
  (NTA, "no data or code are public", ""),
  (DI, "an accounting identity that holds in the main table fails in nine rows of the appendix tables, conditional on the stated common specification; two tables share all R-squared values", "EXT-defund-adding-up;EXT-defund-A4-A5-duplicate;EXT-defund-means-observations"),
  (MI, "the printed pre-trend tests are insignificant and internally consistent; they cannot be re-estimated, and the claim that each theatre's public share was fixed since its opening rests on a cross-section", "EXT-defund-identification"),
  (DI, "the heterogeneity tables fail the adding-up identity and their magnitudes are quoted on a different scale; nothing can be re-estimated because the data are not public", "EXT-defund-adding-up;EXT-defund-heterogeneity-scale")]),
}
L = pd.read_csv(R + "findings_ledger.csv", keep_default_na=False, dtype=str)
have = set(zip(L.paper, L.id))
rows = []
for pid, (label, cells) in P.items():
    assert len(cells) == 8, pid
    for col, (status, verdict, ids) in zip(COLS, cells):
        assert status in STATUSES, status
        for i in [x for x in ids.split(";") if x]:
            assert (pid, i) in have, (pid, i)
        rows.append(dict(paper=pid, label=label, question=col, status=status, verdict=verdict, evidence=ids))
M = pd.DataFrame(rows)
M.to_csv(R + "24_github_doc/tables/matrix_cells.csv", index=False)


def esc(s):
    return s.replace("&", r"\&").replace("%", r"\%").replace("_", r"\_")


def sent(v):
    return ". ".join(x[0].upper() + x[1:] for x in v.split("; "))


ADDED = set()
HEADROW = "Paper & " + " & ".join(COLS) + r" \\"
BEGIN = r"\begin{longtable}{>{\raggedright\arraybackslash}p{2.25cm}" + r">{\raggedright\arraybackslash}p{2.1cm}" * 8 + "}"
def table(ids):
    o = [BEGIN, r"\toprule", HEADROW, r"\midrule", r"\endhead"]
    for pid in ids:
        label, cells = P[pid]
        o.append(esc(label) + " & " + " & ".join((r"\textbf{" + esc(s) + "}" + (". " + esc(sent(v)) if v else "")) for s, v, _ in cells) + r" \\ \addlinespace")
    return "\n".join(o + [r"\bottomrule", r"\end{longtable}"]) + "\n"
open(R + "24_github_doc/tables/matrix_nine.tex", "w", encoding="utf-8").write(table([p for p in P if p not in ADDED]))
open(R + "24_github_doc/tables/matrix_added.tex", "w", encoding="utf-8").write(table([p for p in P if p in ADDED]))
out = [BEGIN, r"\toprule",
       "Paper & " + " & ".join(COLS) + r" \\", r"\midrule", r"\endhead"]
for pid, (label, cells) in P.items():
    out.append(esc(label) + " & " + " & ".join((r"\textbf{" + esc(s) + "}" + (". " + esc(sent(v)) if v else "")) for s, v, _ in cells) + r" \\ \addlinespace")
out += [r"\bottomrule", r"\end{longtable}"]
open(R + "24_github_doc/tables/matrix.tex", "w", encoding="utf-8").write("\n".join(out) + "\n")
print(M.status.value_counts().to_dict())
print("cells:", len(M), "| semicolons in tex:", "\n".join(out).count(";"))


# compact summary of the same cells for the main text: one row per paper, status only
SHORT = {"AER2019": "Productivity Program (AER 2019, retracted)", "WP2024_ESMWT": "Wartime management training (working paper)", "JPE2022_TWI": "Training Within Industry (JPE 2022)",
         "JPE2020_Opera": "Copyright and opera (JPE 2020)", "RES2026_SinoSoviet": "Sino-Soviet transfers (REStud 2026)", "JEEA2020_STEM": "STEM degrees (JEEA 2020)",
         "EJ2023_FD": "Fiscal decentralization (EJ 2023)", "JEH2023_Marshall": "Marshall Plan (JEH 2023)", "JoEG2022_Culture": "Science and culture (JoEG 2022)",
         "MS2024_ClosingGap": "Productivity Program in Europe (MS 2024)", "WP_DefundArts": "Public funding of the arts (working paper)"}
WORD = {CO: "Corroborated", RE: "Reproduces", DI: r"\textbf{Discrepancy}", MI: "Mixed", UN: "Unresolved", NTA: "Not testable", NA: "n.a."}
HEADS = ["Historical setting", "Official totals", "Source accuracy", "Provenance", "Computation", "Data validity", "Identification", "Robustness"]
o = [r"\begin{tabular}{@{}>{\raggedright\arraybackslash}p{3.0cm}" + r">{\centering\arraybackslash}p{1.5cm}" * 8 + "@{}}", r"\toprule",
     " & " + " & ".join(r"\rotatebox{60}{" + h + "}" for h in HEADS) + r" \\", r"\midrule"]
for pid in P:
    o.append(SHORT[pid] + " & " + " & ".join(WORD[c[0]] for c in P[pid][1]) + r" \\ \addlinespace[2pt]")
o += [r"\bottomrule", r"\end{tabular}"]
open(R + "24_github_doc/tables/matrix_summary.tex", "w", encoding="utf-8").write("\n".join(o) + "\n")
