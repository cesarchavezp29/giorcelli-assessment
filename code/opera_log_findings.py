import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from checks import log_finding as L
P = "JPE2020_Opera"
L({"paper": P, "id": "T2-panelA-state-pop", "category": "2",
   "location": "JPE 128(11), p. 4183, Table 2 panel A; data orig/datasets/state_level_data_1800.dta",
   "printed": "Population (millions) L&V 3.18, others 2.98; per state in data: Parma 2.88, Modena 2.95, Tuscany 3.10, 'sicily' 3.01, Papal 3.03",
   "calculation": "Table reproduces exactly from state_level_data_1800.dta (code/opera_table2.py). Compare state totals with independent figures: Tuscany 1,096,641 in 1801; Parma-Piacenza 466,000 in 1852 (en.wikipedia infobox sources, revids in 05_Opera/refs)",
   "result": "Duchies of Parma and Modena recorded at ~2.9 million each; independent figures ~0.4-0.5 million. All eight states lie in 2.88-3.35 million, while their actual populations differed by roughly an order of magnitude (Two Sicilies vs Parma).",
   "innocent_explanation": "variable is not total population (e.g., a density, log, or a regional aggregate) and the label is wrong",
   "resolving_evidence": "authors' source file for state_level_data_1800; Malanima regional population tables; Beloch/Del Panta population of pre-unitary states c.1800"})
L({"paper": P, "id": "T2-panelA-cities", "category": "2",
   "location": "JPE 128(11), p. 4183, Table 2 panel A 'Cities with >5,000 people'; text p. 4182; note cites Malanima (2015)",
   "printed": "L&V 15.50, others 16.00; data: Parma 15, Modena 14, Tuscany 17, sicily 16, papal 17, sardinia 17",
   "calculation": "Malanima, Italian Urban Population 1300-1861 (database PDF, Wayback 2020-09-15), cities >=5k in 1800 (code/malanima_parse.py): Parma duchy = Parma 34k, Piacenza 28k (2); Modena duchy = Modena, Reggio, Novi (3); all of modern Emilia-Romagna = 15; Sicily island alone = 95; modern Tuscany region = 10",
   "result": "Counts attributed to Malanima are not reproducible from Malanima's database at state level; city-level figures quoted in the text (Milan 124k, Brescia 38k, Bergamo 36k, Mantua 25k) do match Malanima exactly",
   "innocent_explanation": "a different unit (e.g., provinces or a different threshold/area definition) was used and mislabeled",
   "resolving_evidence": "authors' city list per state used to build 'cities'"})
L({"paper": P, "id": "T2-theaters-swap", "category": "1",
   "location": "JPE 128(11), p. 4183, Table 2 panel B row 'Theaters'",
   "printed": "L&V 4.67, others 5.50, diff -.833 (2.941)",
   "calculation": "L&V is 2 states: a mean of 2 integer counts must end in .0 or .5. balancing_tests.dta: lombardy 5, venetia 6 -> 5.50; others 6,0,0,10,6,6 -> 4.67",
   "result": "columns swapped; sign of difference reversed (true +.833)",
   "innocent_explanation": "transcription swap of the two columns",
   "resolving_evidence": "none needed (package reproduces)"})
L({"paper": P, "id": "theaters-zero-vs-premieres", "category": "2",
   "location": "balancing_tests.dta (Table 2 panel B, fig. A6) vs operas_raw_data.dta; text p. 4203 'all the other cities had one' theater",
   "printed": "Parma, Piacenza, Modena, Reggio Emilia, Livorno, Lucca, Palermo, Rovigo: 0 theaters and 0 seats in 1800; Duchies of Parma and Modena enter Table 2 with 0 theaters",
   "calculation": "raw data place 21 premieres in Parma, 14 in Modena, 6 in Reggio, 4 in Livorno, 2 in Rovigo, 1 in Palermo in 1781-1800; Parma's Teatro Ducale dates from 1689 (it.wikipedia Teatro Regio (Parma) revid 151774836)",
   "result": "contradiction between the package's own datasets and with the documented existence of theaters; also contradicts text p. 4203 and theaters_1800.dta (which gives these cities 1 theater / 350 seats)",
   "innocent_explanation": "Antolini (2000) coverage incomplete and zeros denote missing; two theater files built at different times",
   "resolving_evidence": "Antolini (2000) p. 23 table; authors' theater file"})
L({"paper": P, "id": "raw-anachronistic-titles", "category": "2",
   "location": "2026 Dataverse deposit doi:10.7910/DVN/NW08FK, Raw Data/operas_raw_data.dta (README: 'raw data from which every analysis dataset ... was constructed')",
   "printed": "e.g. Parma 1783 Baini 'Pan y Toros'; Parma 1786 Capua 'Die Vogel'; Parma 1789 Barbieri 'Marco Spada'; Parma 1785 Borghi 'Circassienne'; Reggio 1787 Anfossi 'La Rotisserie de la Reine Pedauque'; Reggio 1785 Amendola 'Flauto Solo'; Reggio 1801 Anglais 'Et eventyr i Rosenborg Have'; Reggio 1819 Cappelletti 'Calife de Bagdad'; Modena 1800 Anglais 'Une Folie'; Modena 1803 Bellini 'Doktor Faust'; Modena 1808 Bertacchi 'Un telegramma'; Modena 1812 Bigatti 'Les Rendez-vous bourgeois'; Rome 1790 Mariotti 'Die ersten Menschen'",
   "calculation": "independent references (Wikipedia search snippets saved in 05_Opera/refs/titles/lookups1.json): Pan y toros = F. A. Barbieri (b. 1823) zarzuela; Die Vogel = Braunfels 1920; Marco Spada = Auber 1852; La circassienne = Auber 1861; La Rotisserie = novel by A. France publ. 1893; Flauto solo = d'Albert 1905; Et Eventyr i Rosenborg Have = Weyse 1827; Le calife de Bagdad = Boieldieu, Paris 1800; Une folie = Mehul (Paris); Doktor Faust = Busoni; Les rendez-vous bourgeois = Isouard, Paris 1807; Die ersten Menschen = R. Stephan 1909-14",
   "result": "records describe premieres in Italian cities in 1781-1820 of works documented as later and/or foreign works by other composers; 21 non-Italian titles, 20 of them by composers with a single opera (code/opera_raw_integrity.py)",
   "innocent_explanation": "title field misaligned with composer/city/year during the 2026 reconstruction of the raw file (e.g., a merge with an unrelated catalogue list)",
   "resolving_evidence": "Dassori (1903) entries for the named composers; the authors' original 2014-2018 digitization sheets"})
L({"paper": P, "id": "raw-alphabet-year", "category": "4",
   "location": "operas_raw_data.dta, records of composers with tot_operas==1 (n=160)",
   "printed": "Modena 1781 Accorimboni, 1783 Alessandri, 1784 Alessandri, 1786 Amendola, 1788 Anfossi, ... ; Reggio 1782 Accorimboni, 1785 Amendola, 1787 Anfossi, 1790 Aloisi, 1794 Batini ...",
   "calculation": "within-city Spearman rho(year, alphabetical rank of surname): pooled one-off composers 0.567, permutation p<0.0005 (2,000 within-city shuffles); Modena 0.781, Reggio 0.727, Parma 0.489, Florence 0.578; 97.4% of city-years with one-off composers have exactly one such record",
   "result": "premiere years of one-off composers rise with the alphabetical order of their surnames; no historical mechanism links surname order and premiere year",
   "innocent_explanation": "years were imputed or re-keyed after sorting by composer name (e.g., filling a year field sequentially), which would also explain the misaligned titles",
   "resolving_evidence": "original digitization with source page references for each record"})
L({"paper": P, "id": "N-labels-677", "category": "5",
   "location": "JPE 128(11), p. 4181 Table 1 labels (All operas N=677; Loewenberg N=62; Met N=55; Amazon N=42), fig. 2 note p. 4182, text p. 4202",
   "printed": "677 operas 'created ... between 1781 and 1820'",
   "calculation": "2020 analysis data 1781-1820 sum to 657 / 58 / 55 / 39; Table 1 means are computed on 657 (reproduced 3.062, 1.717). The 2026 raw file reaches 677/62/55/42 only by including 20 records dated 1821, one of which duplicates another (Mercadante 'Elisa e Claudio' entered twice, both annals=1, amazon=1)",
   "result": "stated N refer to 1781-1821, not to the estimation sample",
   "innocent_explanation": "counts tallied on a master file that ran to 1821",
   "resolving_evidence": "none needed"})
L({"paper": P, "id": "raw-theater-anachronisms", "category": "2",
   "location": "operas_raw_data.dta, field 'theater'",
   "printed": "143 of 365 records with a theater name venue it before it existed: Rome 'duse' (67, Teatro Duse Rome opened 1930), Modena 'comunale' (26, opened 1841), Parma 'regio' (24, opened 1829, named Regio from 1860), Reggio 'municipale' (14, opened 1857), Venice 'la fenice' (6 before May 1792), Livorno 'goldoni' (3, opened 1847), Ancona 'muse' (1, 1827), Milan 'carcano' (1, 1803), Rovigo 'sociale' (1, 1819)",
   "calculation": "opening dates from it.wikipedia articles (revids saved in 05_Opera/refs/full_*.json) ",
   "result": "theater labels are modern names or later venues; the field is not used in the main regressions",
   "innocent_explanation": "coder used present-day venue names for the city's main theater",
   "resolving_evidence": "none needed for results; affects credibility of 'raw' label"})
L({"paper": P, "id": "rossini-records", "category": "2",
   "location": "operas_raw_data.dta, Rossini records",
   "printed": "La cambiale di matrimonio (1810), L'italiana in Algeri (1813), Tancredi (1813): city 'padova'; Il turco in Italia (1814): 'bergamo'; Otello entered twice (two rows, 1816 Naples, different quality flags); Il barbiere and 'Almaviva o sia l'inutile precauzione' (its original title) entered as two operas. Other Rossini records coded 'padova' (La scala di seta, Sigismondo, Eduardo e Cristina) not checked against a premiere source and not claimed",
   "calculation": "Wikipedia search snippets saved in 05_Opera/refs/titles/rossini.json: Tancredi La Fenice Venice 6 Feb 1813; L'italiana in Algeri Teatro San Benedetto Venice 22 May 1813; La cambiale di matrimonio Teatro San Moise (Venice); Il turco in Italia La Scala Milan 14 Aug 1814",
   "result": "city errors stay within state (no effect on state-level counts); duplicates add 2 operas to control states",
   "innocent_explanation": "data-entry errors",
   "resolving_evidence": "Loewenberg (1978) entries"})
