# Does the Cantoni pattern repeat? Paper x dimension matrix (revised 2026-12-06, after Round 7 review)

Scope: published, forthcoming or R&R empirical papers only (9). Surveys, summaries, the JEL R&R, the LPG case study and
unrevised working papers are out.

Cantoni (2026) on AER 2019 shows four elements:
- C1 the institutional rule that creates the exogenous variation is not documented by the cited sources;
- C2 the paper's counts are irreconcilable with official totals;
- C3 cited sources do not say what the paper attributes to them;
- C4 the cited archives do not hold the records described.

The other columns:
- CODE: does the posted code run and reproduce the tables?
- DATA: do the data look like real historical data (dispersion, arithmetic, provenance)?
- ID: does the identification behave as claimed in the released data?
- RES: do the results survive independent reconstruction or alternative specifications?

Cell vocabulary, from strongest to weakest: "Contradicted" (a primary source says otherwise, cat 2), "Not corroborated"
(the sources examined describe something else or are silent, cat 3-4), "Unresolved" (lead found, not settled), "Corroborated"
(independent source agrees), "Not tested". Ledger ids and categories in brackets. Findings from Cantoni are attributed to him and
are not counted as this audit's discoveries. Related diagnostics that may share one explanation are one evidence family, not
separate findings.

| Paper | Authors | C1 setting rule | C2 official totals | C3 cited sources | C4 archives | CODE | DATA | ID | RES |
|---|---|---|---|---|---|---|---|---|---|
| AER 2019 | sole | Contradicted, per Cantoni (five-province limitation, budget cut) [Cantoni; HIST-aer-budget-cut 3] | Contradicted, per Cantoni (1,275 managers vs 360 participants) | Contradicted, per Cantoni | Contradicted, per Cantoni (ASConfind holds no balance sheets) | firm file not posted; A.23 do-file cannot run [PKG-a23-dofile] | this audit: 5 cat-1 table impossibilities, rounding test p 1e-6 [A1-T1-too-close]; balance SEs 0.04x-5x the feasible range [PDF2-A2 4] | Not tested | Not tested |
| ESMWT, QJE R&R | sole | Not corroborated, in conflict: official sources describe selection by participating institutions under course prerequisites, no program-wide 100-point exam with an 80 cutoff found [HIST-admission-rule 2, SEC-historiography 4] | Not corroborated: applicant pool vs 1940 census college stock, Black and women trainees vs Armsby; populations not identically defined [HIST-census-college 4, HIST-black-trainees 4, HIST-nonwhite-pool, HIST-women-employed] | Contradicted on specific points: Armsby characterization [HIST-quote-comprehensive 2]; WMC dating [HIST-wmc-anachronism 2]; course length vs program end [HIST-course-vs-end 2] | Unresolved: NARA guide lists no applicant registries; holdings not inspected [HIST-nara-series 3] | no package | 5 cat-1 [PDF-E*]; RD bins underdispersed [RD-fig-*]; one figure family: Fig. A.17 (facility traits) uses the same image objects as Fig. A.16 (manager traits) [FIG-esmwt-A16-A17 4]; CIA residual clouds of three outcomes nearly identical (gray-ink overlap 98%) [FIG-esmwt-cia-scatter-overlap 4] | sharp = fuzzy RD [RD-fuzzy-identical] | Not tested (no data) |
| TWI, JPE 2022 | Bianchi | Not corroborated: Dooley (1945) describes allocation by war urgency, no first-come queue [HIST-twi-allocation 4]; in the data 1,006 of 1,467 mixed cells invert the queue [ID-twi-first-come 4] | Unresolved: 48,424 instructors vs 23,367 trainers in Dooley, cat 2 conditional on both counting persons [ID-twi-instructor-count 2]; applicants vs 1939 census [HIST-census1939 2] | Contradicted on specific points: 364 subdistricts not on the cited page [SEC-subdistricts 2]; single-module instructors vs in-plant trainers [SEC-delivery 4] | Unresolved: RG 211 holds TWIS program development reports, content unverified [ARCH-twi-pdr-series 3]; follow-up surveys not described by Dooley [HIST-twi-surveys-undescribed 3]; 38,241 "establishments" look like stacked spells [PKG-twi-survey-units 4] | runs, reproduces [CODE-review-dofiles]; treatment coding consistent [T9] | one evidence family: 0 nominal sales falls among trained firms after training [PKG-no-nominal-falls 4], lockstep real growth [PKG-lockstep-growth 4], cross-firm SD of growth 0.003-0.015 [PKG-growth-dispersion 4]; Moody's growth for the same firm-years differs [MOODYS-exact-firmyear 2] | common-calendar balance: pre-application employment growth predicts training (SMD -0.70, growth block F 184, levels F 2.6) [ID-twi-calendar-balance 4; event-time version ID-twi-pretrend-balance supporting]; Table 1 p-values inside the unadjusted range, not concentrated [T1-twi-pvalues-all NULL] | Long-run effects survive application clock, cell x year FE, growth controls and same cell-day-year comparisons; first-year sales effect (+5.3%) falls to 1.2-1.5%, not significant, in the same-day comparison [RES-twi-robustness NULL] |
| Opera, JPE 2020 | Moser | Contradicted in part: law applicability across states (Cisalpine scope, Venice 1806, 1806 code without copyright) [R6b-legal-corrections] | Contradicted in part: state populations and city lists [T2-panelA-* 2] | Contradicted on specific records: theaters, titles, Rossini [2] | Not tested | runs, reproduces | 2 cat-1 | event study not reproduced with Corago | Positive association survives outcome and treatment reconstruction in nearly all scenarios (598/600 OLS, 600/600 Poisson); main state-level estimate roughly halves and is imprecise under clustered inference [R6b] |
| STEM, JEEA 2020 | Bianchi | Corroborated: Law 685/1961, the 1961-65 quota with exam and Law 910/1969 as described [HIST-stem-law NULL, HIST-stem-reform-implementation NULL] | Corroborated: 12,222 and 38,627 STEM freshmen reproduce exactly from ISTAT; freshmen rise 64% in the year the cap ends | Minor descriptive conflicts: fn. 1 omits other diplomas opened; Fig. A.1 lists agricultural science; academic-track access overstated (agent, low consequence) [HIST-stem-figA3B-industrial 4] | Not tested | package blocked | 1 GRIM item [PDF-S2 4]; figure scan clean | Not tested | Not tested |
| FD, EJ 2023 | Bianchi, Martino | Not tested (independent exposure reconstruction pending) | Corroborated: census anchor exact [census-anchor NULL] | Not tested | Not tested | reproduces [reproduction NULL] | figure scan clean; census anchor exact | Not tested | published results reproduce from the package (not an independent reconstruction) |
| Marshall, JEH 2023 | Bianchi | Unresolved: no allocation rule claimed (instrument = bombing); funding channel (counterpart lire under Italian laws vs ECA project grants) may be stages of one process, agent sources not yet re-read [HIST-mp-allocation-law 3, HIST-mp-channel 3] | Unresolved: 6,778 projects in package vs 14,912 printed, possibly a subset [PKG-mp-project-count 3]; Italy aid size and rank corroborated (agent) | Unresolved leads: MSA bulletins dated before MSA existed (agent) | Unresolved: IMI archive exists, its coverage of public-works grants unclear (agent) | Table 2 first stage reproduces (agent) | transport share confined to six whole-percent values [PKG-mp-share-regularity 4]; grants track damages [PKG-mp-grants-track-damage 4] | Not tested | Not tested |
| Culture, JoEG 2022 | Lacetera, Marinoni | Not tested | Not tested | Not tested | Not tested | no package | constant and dummy impossible [PDF2-G3 1] | Not tested | Not tested |
| Sino-Soviet, RES 2026 | Li | Corroborated in part: 1960 withdrawal documented [HIST-sino-withdrawal NULL]; plant-level delay mechanism unverified (RGAE records not cited to fond or file) | Unresolved: 150 built incl. 44 defence (106 civilian) vs the paper's 139; 20 "steel" = 20 metallurgy projects; definitions may differ [HIST-sino-counts 3, HIST-sino-composition 3] | Unresolved: Clark's visits and Clark (1995) not verified [SRC-sino-clark-visits 3] | Unresolved: CISA 2003 Fifty-Year Compilation (enterprise part 1949-1999) is a plausible lead; plant-level content unknown [SRC-sino-steel-association 3] | synthetic data only | 8 SDs below feasible minimum [PDF2-S1 1]; subgroup sum > total [PDF2-S2 1]; Table 2 output as printed in million tons exceeds world output, thousand tons exceeds China's 1978 total, tons = 0.9% of national output [T2-sino-output-scale 1]; Table 2 p-values all in [0.25, 0.85], exploratory KS p 1.6e-8, several outside the unadjusted range [T2-sino-pvalues 4]; figure family: Fig. 2 = Fig. A.2 under different variables [FIG-sino-duplicate-panels 4], Fig. 4 F repeats C within 0.009 and fails the identity D-E satisfy on output [FIG-sino-fig4-F-repeats-C 4] | Not tested (no data) | Not tested (no data) |

## Reading so far
Several elements of the Cantoni pattern recur, but the full set of four has not been shown together in any paper other than AER
2019. ESMWT is the closest parallel: the official sources examined describe a different admission structure from the
program-wide exam threshold that the regression discontinuity needs, and several cited passages say something else; the archival
cell is unresolved, which is weaker than Cantoni's archival finding. TWI combines a stated assignment mechanism the official
history does not corroborate, pre-application growth that predicts training, and outcome series that differ from independent
financial statements, while its main long-run estimates survive every alternative specification tried. Opera is a different case:
a real law whose geographical and temporal applicability needed correction; reconstructed treatment and outcomes keep a positive
but smaller and imprecise association. Sino-Soviet shows internal inconsistencies in tables and figures; its sources and project
counts are unresolved. STEM and FD are the favourable comparisons: the identifying reform and the headline counts are corroborated
by statutes and official statistics, and FD reproduces from its package and matches the census. Marshall and Culture remain
largely untested on the historical side.

## Statistical battery across papers (Levy / Baek / Tadepalli procedures), 2026-12-06
Figure duplicates, all 9 papers, raster and vector (table and controls in 23_stat_battery/DUPLICATE_PANELS.md). Each flagged pair was
read against its caption: pairs that show the same variable by design (common baselines in FD and TWI B1, persistent population maps
in AER) are legitimate. Panels that carry different variables but the same content appear only in the two papers without posted
data, ESMWT (sole author) and Sino-Soviet (with Li). AER 2019, Opera, TWI, STEM, FD, Marshall and Culture: no such pair.

Balance-table p-values recomputed from printed moments with unadjusted i.i.d. standard errors (clustering, covariates and fixed
effects can move p either way, so values outside the range are not impossible): AER 2019 Table 2, ESMWT Table 1 and Sino-Soviet
Table 2 show concentrated or out-of-range p-values; TWI Table 1 does not. KS probabilities assume independent p-values and are
exploratory. STEM, FD, Marshall, Culture and Opera print no balance p-values with moments. SD feasibility and GRIM were swept on
all 9 papers (PDF, PDF2 series): cat-1 impossibilities in AER 2019, ESMWT, TWI, Opera, Culture and Sino-Soviet; none in STEM,
FD, Marshall.
