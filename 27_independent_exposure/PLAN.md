# Independent reconstruction of bombing exposure (FD EJ 2023 and Marshall JEH 2023). Plan written 2026-12-06 before any comparison.

Question: can the packages be trusted? A package that reproduces its own tables says nothing about whether its inputs match
the historical record. Both papers build on Allied bombing of Italy, taken from the USAF THOR database (public). The test is to
rebuild the bombing variables from THOR without using the packages' bombing columns, and only then compare.

Source: THOR WWII mission-level file (mission date, target country, target location, target latitude/longitude, tons of high
explosive / incendiary / fragmentation, aircraft). Italy only. Raw file kept with URL, date and SHA-256.

FD (municipality level, bombing after the armistice of 8 Sept 1943):
F1. Assign each THOR mission in Italy dated after 1943-09-08 to a municipality by point-in-polygon on the package's municipal
    map (comunicoord/data_maps give polygons and pro_com; only geometry and codes are used from the package). Sum tons.
F2. Compare with the package: (a) is every municipality the package flags as bombed after the armistice hit in THOR, and vice
    versa (2x2 table, agreement rate); (b) correlation and rank correlation of tonnage among municipalities bombed in both;
    (c) national total tons after the armistice, THOR vs package.
F3. Rebuild exposure: municipalities adjacent to (sharing a border with) a THOR-bombed municipality and not bombed themselves,
    as the paper describes it (definition to be read from the paper and the do-files before running). Compare with the
    package's treated set.
F4. If the rebuilt exposure differs, rerun the three headline regressions with the rebuilt exposure (same matched pairs where
    possible) and report coefficients side by side.

Marshall (province level, 1951 provinces; instrument = tactical bombing in the Italian Campaign):
M1. Sum THOR tons by province (via municipality polygons aggregated to provinces) for the paper's stated window and definition
    (to be read from the paper first), plus all-bombing as an alternative.
M2. The package has no province names. Match package provinces to real provinces by ranking and by the full vector of
    non-bombing covariates only if a defensible key exists; otherwise compare distributions: number of provinces with zero
    bombing, quantiles, top-five share of tonnage, total tons. State clearly if a one-to-one match is not possible.
M3. See whether the two undocumented alternative bombing measures in the package correspond to THOR definitions
    (all bombs, all tonnage types, different date windows).

Reading rules, fixed now: agreement on the bombed/not-bombed flag above 90% and tonnage rank correlation above 0.8 = exposure
corroborated; between 70% and 90% or correlation 0.5-0.8 = partially corroborated, differences listed; below = not corroborated.
THOR itself is incomplete (some missions lack coordinates or tonnage), so missing THOR records are not evidence against the paper;
package-bombed municipalities with no THOR mission within 10 km are listed individually.

Later, same logic for outcomes (not part of this plan): FD local tax revenue against the Interior Ministry's certificati
consuntivi, Marshall agricultural output against ISTAT annuari.

## Addendum 1 (2026-12-06, after the first comparison, before rerunning it)
First comparison (coordinates only): totals 328,002 (package) vs 329,121 (THOR) tons, 490 of 586 common municipalities with identical
tonnage, but 106 cases where the same tonnage sits in a different municipality. Checking names: in 44 of those the package's
municipality carries the THOR target name and the coordinate-based one never does (1 exception). THOR coordinates are rounded, so
coordinates alone misplace targets into neighbours. Version 2 rule: name match within 10 km of the coordinates first, coordinates
otherwise. Reading rules unchanged.

## Addendum Marshall (2026-12-06T17:54:00-05:00), written before any THOR aggregate is computed and before any comparison with the Marshall package

Paper text read (00_inventory/txt/bianchi_giorcelli_marshall_plan_italy.txt, pp. 509-511, Table 1 and notes). Printed: Panel B col (1) 5,771
attacks "with information on the targeted province", 402,045 tons; col (2) Italian Campaign 1,332 attacks, 82,520 tons; support to
ground operations 57,722 (all) / 44,308 (campaign); transport infrastructures 74,332 / 38,212. Text (p. 510-511) calls these totals
("the Allied forces used 402,045 tons"); 44,308 + 38,212 = 82,520, so col (2) = ground + transport inside the window. Window: text says
"after February 1944"; table and figure notes say "after March 1944". The 91-province claim is checked against the package (91 prov_num).

Filters fixed now (only category names and row counts have been looked at, no tonnage):
- Universe: THOR WWII rows with TGT_COUNTRY = ITALY; tons = TOTAL_TONS (missing = 0). "With province information" = row assigned to an
  Italian municipality in thor_italy_missions_assigned_v2.csv (pro_com_v2 not missing). Attack count = rows (primary); unique
  (date, TGT_LOCATION) pairs (secondary, declared now).
- Window: MSNDATE >= 1944-03-01 (primary, the text); >= 1944-04-01 (secondary, the notes).
- Ground support = TGT_INDUSTRY in {DIRECT COOPERATION WITH GROUND FORCES; TROOP CONCENTRATIONS; RADIO & RADAR INSTALLATIONS;
  GUN EMPLACEMENTS; V - WEAPON LAUNCHING SITES; TACTICAL TARGETS (UNIDENTIFIED OR NOT LISTED); SUPPLY DUMPS AND WAREHOUSES}
  (the paper's list: direct cooperation, troop concentrations, radar, gun emplacements, weapon launching sites, tactical targets,
  supply dumps).
- Transport = TGT_INDUSTRY in {RR INSTALLATIONS, TRACKS, MARSHALLING YARDS, AND STATIONS; MOVING TRAINS & ROLLING STOCK; HIGHWAYS AND
  VEHICLES; TRANSPORTATION FACILITIES (NOT SPECIFICALLY IDENTIFIED)} (paper: train tracks and marshaling yards; moving trains,
  highways and vehicles, transportation facilities). Bridges, tunnels, waterways are not named by the paper and are excluded.
- No air-force filter in the primary definition (the paper selects by date and target type; Tactical Air Forces is the motivation).
  Secondary, declared now: NAF = 12 AF only.
- Anything explored after seeing the gap to the printed numbers is labelled post hoc.

Province geography (1951, 91 provinces; Trieste was not Italian in 1951 and is excluded): current municipality -> 1951 province by
parent of provinces created later (Pordenone->Udine, Isernia->Campobasso, Oristano->Cagliari (Nuoro for its ex-Nuoro municipalities
is not resolved; Sardinia is outside the regression sample), Verbano-Cusio-Ossola->Novara, Biella->Vercelli, Lecco->Como except the
6 ex-Bergamo municipalities, Lodi->Milano, Monza-Brianza->Milano, Rimini->Forli except the Valmarecchia municipalities moved from
Pesaro-Urbino in 2009/2021, Prato->Firenze, Crotone and Vibo Valentia->Catanzaro, Fermo->Ascoli Piceno, BAT->Bari except Margherita
di Savoia, San Ferdinando, Trinitapoli (Foggia), Sappada->Belluno, Sud Sardegna->Cagliari). Residual post-1951 municipal transfers
are ignored and listed as a limitation.

Crosswalk rule (package prov_num -> real province), using only non-bombing variables: region (package region codes), 1951 area
(superficiekm2), census population 1951-1991 (pop_residente), capital coordinates (latitudine/longitudine). Official side: ISTAT
census population by province and areas (download with User-Agent research-client, URL/date/SHA-256 kept) and capital coordinates
from municipal geometry. Within region, optimal assignment on |log area| + |log pop1951| differences; a match is accepted only if area
and 1951 population both agree within 3% and the capital lies within 30 km of the package coordinates, and the match is unique;
otherwise unresolved. Crosswalk frozen to marshall/crosswalk_frozen.csv (with SHA-256 recorded) before any bombing comparison.

Comparison (B8): THOR province tons (primary definition, 1951 geography) vs tonnage_prov_best on resolved provinces: zero/non-zero
2x2 and positive-class overlap (precision/recall of THOR>0 vs package>0), Pearson, Spearman, totals, top-five share, largest
discrepancies. Reading rules as in the original plan (flag agreement >90% and Spearman >0.8 corroborated; 70-90% or 0.5-0.8
partial; below not corroborated).
Exploratory (B9, labelled): which THOR definitions (all bombing; other windows; ground only; transport only; NAF subsets) track
tonnage_prov_lax and tonnage_prov_best_vero.
IV (B10): Table 6 C1 (wheat and corn) and Table 7 C4 (industrial workers) baseline specs with the instrument replaced by THOR tons x
post; resolved provinces only; package instrument rerun on the same sample alongside.
Outcomes (B11): 1937 provincial wheat production from a public scan of the Annuario (ISTAT ebiblio / archive.org). Pre-declared sample:
the first 25 mainland (non-Sicily, non-Sardinia) resolved provinces in 1951 ISTAT province-code order (or all available if fewer).
Compare with the package's 1937 wheat value (units checked: package unit 100 kg).

## Addendum 2 (2026-12-06, after versions 1 and 2, written before running version 3)
Version 3 removes every dependence on the package for geography and fixes the points raised in review. Rules fixed now:
- Geography: official ISTAT 1991 municipal boundaries (Limiti1991.zip, Com1991_WGS84, EPSG:32632, 8,100 municipalities, 1991 names
  COMUNE). URL, date and SHA-256 archived. The package map is no longer used.
- Windows: missions dated after 1943-09-03 (signing, the paper's stated date) and after 1943-09-08 (announcement, the date in the
  original plan). Both reported everywhere.
- Assignment A (coordinates only): municipality containing the point, else nearest within 2 km.
- Assignment B (name first): among municipalities within 10 km of the point, the one whose 1991 name matches the THOR target name.
  Match types recorded separately: exact (normalised), token-subset with equal first token, equal after removing spaces.
  Tie-break: match type (exact first), then distance from the point to the polygon, then municipality code. A mission with two or
  more candidates of the best type is flagged ambiguous. No alias list is added by hand. If no name matches, assignment A.
- Missions without coordinates: listed with tonnage; assigned only if the target name equals exactly one 1991 municipality name in
  the country (status "name only"), reported separately and included only in a labelled variant.
- Indicators kept apart: any mission recorded; positive recorded tonnage.
- Coverage ledger by assignment status with counts and tons; uniqueness of WWII_ID checked.
- Comparison statistics: the pre-fixed rule (flag agreement, rank correlation) is kept and reported, and because agreement is
  dominated by never-bombed municipalities the following are added: Jaccard overlap of the bombed sets, share of package-bombed
  found in THOR and the reverse, status of the 314 target and 314 control cities.
- Adjacency: rook (shared border of positive length), queen (any shared point), tolerance (within 50 m). Rook is the main rule.
- Both assignments A and B are carried into every later regression.
Matching protocol (frozen now, before any rebuilt-treatment regression): logit of target status on 1991 population, area, density,
number of buildings, share of homeowners, share of residents under three, region fixed effects; distance = absolute difference in
logit score; common support = overlap of treated and control score ranges; one-to-one without replacement; caliper 0.2 SD of the
logit score; optimal assignment (maximise pairs, then minimise total distance); ties by municipality code; number of pairs is an
output, not a target; no outcome is looked at when matching. Sensitivities: no caliper; calipers 0.1 and 0.3; with replacement;
exact within region is implied by region FE only in the score, so an exact-region variant is added; unmatched first-layer versus
second-layer design. Fixed-match variant (published pairs kept, layers rebuilt) is run alongside.

## Addendum 3 (2026-12-06, before any rebuilt-treatment regression)
Facts found while preparing the matching: the package uses 2011 municipal codes (crosswalk from ISTAT 1991 polygons by interior
point, v3_crosswalk_1991_to_package.csv); the paper's "671 directly targeted" equals package municipalities flagged bombed, with
positive tonnage, that are not provincial capitals (671 exactly); the package's matching file (matching_sample.dta, 2,951 rows)
carries no municipality identifier, so its covariates cannot be used without re-identifying rows; ISTAT's 8milaCensus site
refuses automated requests (HTTP 403, not bypassed), so buildings, homeownership and share under three are not yet available
from an official source. Decisions fixed now:
- Rebuilt matching uses the covariates available from the official 1991 boundary file: population, area, density, region fixed
  effects ("independent covariates"). It is therefore not the published covariate set, and is labelled so. The published set is
  to be added when the census variables are obtained from ISTAT.
- Targets: municipalities with positive THOR tonnage after 1943-09-03 that are not provincial capitals (assignment B main, A
  alternative; window 09-08 as sensitivity). Eligible controls: no THOR mission in the window, not rook-adjacent to a municipality
  with a THOR mission, not a provincial capital.
- Treated layer: rook neighbours of matched targets with no THOR mission, not capitals, not matched targets or controls.
  Control layer: rook neighbours of matched controls with no THOR mission, not capitals, not matched targets or controls, not in
  the treated layer.
- Variants run, all listed here in advance: P0 package layers (must reproduce the published numbers); C1 published pairs with
  layers rebuilt from official geometry and THOR (rook; queen as sensitivity; assignment A and B); C1v the same keeping only
  pairs whose target has positive THOR tonnage; C2 rebuilt matching (caliper 0.2, B, rook) with sensitivities: assignment A,
  window 09-08, no caliper, calipers 0.1 and 0.3, with replacement, exact region, queen; U unmatched design: first layer (rook
  neighbours of all targets) against second layer (neighbours of the first layer that are neither bombed nor first layer).
- Outcomes and specifications exactly as in the package: women in the labour force 2001 and 2011 (Figure 3), local-tax revenue
  per capita (Table 5 A1), nursery pupils (Table 5 B1), clustered by municipality. No specification is added after seeing results.

### Addendum Marshall, deviation 1 (2026-12-06T18:09:46-05:00), before the crosswalk is run and before any bombing comparison
THOR Table-1 aggregates were computed under the pre-declared filters (results in marshall/thor_table1_panelB.csv). For the crosswalk,
an official 1951-boundary area table was not obtained; the official source used is ISTAT, 10th Population Census 1961, Vol. I,
Tav. 1A (resident population by province at the 1961 and 1951 censuses; public ebiblio scan, URL/date/SHA-256 in
marshall/download_log.csv), parsed from its OCR layer with values accepted only when M + F = MF holds exactly.
Revised acceptance rule (replaces the area-and-population rule above): a package province is matched to the official province
whose capital (current capital municipality polygon centroid, geometry only) lies within 30 km of the package coordinates, if
that candidate is unique, AND at least one readable official population (1951 or 1961) agrees with the package's same-year value
within 3%, AND no readable official population disagrees by more than 3%. Region consistency (all provinces in a package region
code belong to one official region) is checked, not used to match. A province with no readable official population is
unresolved, except a one-province region (Aosta, Campobasso-type singletons) matched by coordinates, labelled
"region singleton + coordinates". Geometric area of 1951 provinces from municipal polygons is reported as a secondary check only.

### Addendum Marshall, deviation 2 (2026-12-06T18:14:01-05:00), after a first crosswalk pass, still before any bombing comparison
The first pass (unique capital within 30 km + population within 3%) resolved 48 of 91. Inspection (non-bombing variables only)
showed: (i) the package contains Trieste (its 1951 population equals the official Trieste value, 297,003), so Trieste is kept as
a candidate; (ii) several package coordinates are far from their province (populations match exactly), so coordinates cannot be
the primary key; (iii) the OCR row structure sometimes shifts a triple to a neighbouring line (e.g. Cosenza's 1951 triple printed
on the Basilicata line). Revised rule, fixed now:
(a) resolved "population exact": the package 1951 population (else 1961) equals exactly the parsed official value of one named
    province, and no other province; one-to-one enforced;
(b) resolved "coordinates + population in table": no exact named match, the nearest capital lies within 30 km, and the package
    1951 or 1961 population equals exactly some valid M+F=MF total printed on the Tav. 1A pages (row not readable), and that
    province is not already taken under (a);
(c) region singleton + coordinates, as before; otherwise unresolved.
Coordinate distances and region consistency are reported for every match; large coordinate errors are listed as findings.

## Addendum 4 (2026-12-06, after the first rebuilt-treatment regressions, before running what follows)
Result so far: P0 reproduces the published numbers; C1 (published pairs, layers rebuilt from official geometry and THOR) keeps all
three results; C2 (rebuilt matching on population, area, density and region only) keeps local-tax revenue but not nursery pupils
or women's labour force, and its leads reject. C2 does not use the published covariate set, so it cannot yet be read as a failed
reconstruction. To close that gap, fixed now:
- Re-identify the rows of the package's matching file by 1991 population, bombing flag, region and area against the census file,
  keeping only unique links. This recovers the published covariates (buildings, homeownership, share under three) and the
  published candidate universe.
- R1 (exploratory reverse-engineering, labelled as such): the package's own probit (table_a4.do covariates) on the package's
  bombing flag, nearest neighbour on the propensity score, common support, caliper 0.15 as set in table_a4.do, without and with
  replacement. Question: does the stated procedure return the 314 published pairs?
- C3: frozen protocol of addendum 2 (logit, caliper 0.2 SD, optimal one-to-one without replacement) with the published covariate
  set (including squares, as in table_a4.do) on the re-identified universe, targets defined by THOR (B and A). Layers as before.
- C4: the same but with the package's own flag as target status (isolates the effect of the matching algorithm from THOR).
Same three outcomes, same specifications.

### Addendum Marshall, deviation 3 (2026-12-06T18:18:21-05:00), still before any bombing comparison
The OCR layer misplaces some triples. The 1951 MF column of Tav. 1A was read visually from the page images for every province
whose OCR value was missing or inconsistent (manual transcription file marshall/istat_tav1a_1951_manual.csv, each value checked
as M + F = MF on the image). Rule (a) is applied with the manual value where present. Nothing else changes.

### Crosswalk frozen (2026-12-06T18:22:25-05:00), before any bombing comparison
marshall/crosswalk_frozen.csv, SHA-256 1ce0d0c37d661dbca6c389d3dc535822bd759e485159233a7c51efd20bc35af8 (code/indep_mp_crosswalk.py).
91 of 91 package provinces resolved (89 by exact 1951 population, 2 by exact 1961 population); the package contains Trieste and
does not contain Brindisi. Independent check: package prov_num order equals the alphabetical order of Italian licence-plate codes.

### Addendum Marshall, deviation 4 (2026-12-06T18:28:56-05:00), IV rerun (item 10)
A first IV run merged THOR tonnage into data_plots.dta by prov_num. That is wrong: the agricultural file uses its own 94-code
province numbering (it contains Brindisi, absent from the provincial files, so codes from 15 onward are shifted, plus two
coordinate-less codes present only 1921-1937). The first agricultural THOR IV numbers are void. Fix: link agricultural codes to the
provincial prov_num by exact package coordinates + region code (non-bombing; Trento/Udine share coordinates and are separated by
region); Brindisi (agricultural code with Brindisi's coordinates) takes THOR code 74 directly; the two coordinate-less codes stay
unlinked. Industry file codes equal the provincial codes (coordinates identical for all 91).

### Item 11 sample, listed (2026-12-06T18:31:44-05:00) before opening any agricultural table
Pre-declared rule applied to the frozen crosswalk: the first 25 mainland 1951 ISTAT codes: Torino, Vercelli, Novara, Cuneo, Asti,
Alessandria, Aosta, Imperia, Savona, Genova, La Spezia, Varese, Como, Sondrio, Milano, Bergamo, Brescia, Pavia, Cremona, Mantova,
Bolzano, Trento, Verona, Vicenza, Belluno. Package outcome = produzione_due (wheat + maize, 100 kg) in 1937; the official comparison
is wheat + maize for 1937 from the Annuario statistico italiano 1938 (wheat alone also reported if maize is not printed by province).

## Addendum 5 (2026-12-06, written while the official 1991 census file is being aggregated, before any estimate with it)
Source: ISTAT, 13th census 1991, variables by census section (dati-cpa_1991.zip, SHA-256 archived), summed to municipalities.
It gives population, population under 5, dwellings, occupied dwellings, owner-occupied dwellings and occupied dwellings by
period of construction. Differences from the paper's covariates, stated in advance: share under 5 instead of share under 3;
"number of buildings" taken as total dwellings (the package variable is tot_abitazioni); homeownership = owner-occupied over
occupied dwellings. Fixed now:
- V1 validation: correlate these official covariates with the package's matching-file covariates on the re-identified rows.
- C5: frozen protocol of addendum 2 (logit, caliper 0.2 SD, optimal one-to-one, no replacement) with official covariates only
  (population and its square, area and its square, density, dwellings, share owners, share under 5, region FE), full universe of
  ISTAT 1991 municipalities, THOR targets (B main, A alternative), eligibility and layers as in addendum 3. Same three outcomes
  and specifications. This is the fully independent version of the published design.
- M1 mechanism, official data only: share of occupied dwellings built before 1946 on asinh(THOR tons after 3 Sept 1943) with
  region fixed effects, all non-capital municipalities, with and without controls for population, area and density; clustered by
  province. Then the difference in that share between treated and control layers (package layers; C1 layers; C5 layers) with
  region fixed effects. The paper reports that a three-fold increase in tons goes with about 4 points fewer pre-war buildings
  and a within-design difference of about -2.7 points.

## Addendum 6 (2026-12-06, before running)
Corrections and targeted additions, fixed now:
- C1v as run kept all published controls and only restricted targets. It is renamed "THOR-confirmed targets, original controls
  retained". The pair restriction announced in addendum 3 is now run properly with the package's pair identifier
  (pro_com_bombed_match): C1p keeps a published pair only if its target has positive THOR tonnage and drops both members
  otherwise (B main, A as measurement sensitivity).
- Clean control layer: C1c and C3c drop control-layer municipalities that border any municipality with a THOR mission.
- Common universe: C2u repeats C2's reduced covariate set (population, area, density, region) inside the re-identified package
  matching universe with C3's eligibility, so that C3 against C2u changes covariates only; C4u runs the package flag as target
  with C3's eligibility rule (controls that have or border a THOR mission removed), so that C3 against C4u changes target
  status only.
- The "with replacement" variant is renamed "seed selection with replacement" (a control chosen several times enters once).
- Inference: P0, C1(B), C3(B), C2(B) and the new C5 re-estimated with province and region clustering. Regional wild bootstrap
  for these is still to be implemented with the direct re-projection code and is listed as pending, not as done.

## Addendum Marshall, Round 4 (2026-12-06T19:04:06-05:00), written before any round-4 computation
Facts used to write this (do-file reading only, nothing run): coordinates enter data via spatial_HAC/coordinate.dta (appendix notes
call them province centroids; the values look like capital coordinates rounded to arc-minutes); they are used only in Table A13
Panel C (lat, lon, squares x cubic trends) and Table A15 (reg2hdfespatial, Bartlett spatial kernel, cutoff 5,000 km, timevar
reg_year, panelvar prov_num, lag 20). brennero_roads (A12 Panel A restriction, A13 Panel C trends) comes from distance_brennero.dta,
a road distance, not computed from the coordinates. Front-line dummies real_above_gothic/gustav arrive pre-built (pre_prov.dta); the
package does not show how they were made. The package numbering of appendix tables is one less than the appendix PDF's (package
A15 = PDF Table A16, package A18 = PDF A19).
R4-1 indep_mp_iv.do: e(sample) equality asserted for agriculture and industry; agricultural link built by code/indep_mp_agri_link.py.
R4-2 AR sets with the THOR instrument: wheat and workers, (i) baseline, (ii) dropping the five provinces with the largest THOR tonnage
     within the THOR estimation sample; same AR code (id_res_ar_sets.py logic), next to the package-instrument sets.
R4-3 alt measures: best_vero vs THOR ground+transport from 1943-09-03 (appendix note) and from 1943-09-08 (paper text). lax vs the
     appendix Panel D list, fixed now: ground + transport + BRIDGES + TUNNELS + WATERWAYS AND BOATS + AIR FIELDS AND AIRDROMES from
     1944-03-01 (primary); same list from 1943-09-03 (secondary). Report exact matches, correlation, totals. Report N and clusters of
     the package lax regressions (A18 Panel D) and whether the 16 provinces with missing lax in data_prov_year drop out.
R4-4 Province set: sources for Trieste's status 1947-1954 and Brindisi's creation (1927). G6: headline IVs without Trieste. G7: is
     Brindisi in the wheat estimation sample; report its grant and bombing values as they are (missing stays missing).
R4-5 Coordinates. G1: fix Trento, Brescia, Napoli, Massa-Carrara to the capital's coordinates. G2: all provinces replaced by capital
     coordinates from Wikidata (ISTAT code P635, coordinate P625; query and SHA-256 logged); G2b (because the appendix says
     centroid): province polygon centroids, 1951 provinces. Negative control: baseline IVs unchanged under G1/G2 (coordinates do not
     enter). G3: A12 Panel A reproduced as is; then the >=500 km rule recomputed as great-circle distance from the capital to the
     Brenner Pass (47.0042 N, 11.5072 E) with G2 coordinates (brennero_roads itself is a road distance not derived from the
     coordinates). G4: A13 Panel C reproduced, then with G1 and G2 coordinates. G5: A15 spatial HAC SEs reproduced with an own
     implementation of the Hsiang/Fetzer estimator (reg2hdfespatial is not installed and no code download is planned), validated
     against the published log (tot_es coefficient 0.0535841, SE 0.024922), then with G1 and G2 coordinates. Outcomes for G3-G5:
     tot_ad (workers) and produzione_due (wheat+corn), the two headline outcomes, reduced form as in those tables.
R4-6 Population: trace every use of pop_residente; rerun any regression that uses the four affected values with census values
     (Vercelli 1951 379,768; Terni 1951 222,595; L'Aquila 1961 328,989; Lucca 1961 365,540).
R4-7 Outcomes: Annuario statistico italiano 1939 and 1940 (ebiblio) for provincial maize 1937-39 and the 25 pre-declared provinces;
     postwar years fixed now: 1955 and 1960, from the Annuario di statistica agraria (ebiblio) if reachable, same 25 provinces;
     tractors by province for 1938 (or nearest prewar year printed) and 1955 if a table exists.
R4-8 Grants: the paper's stated source for the 14,912 projects; public documents with provincial/regional ERP totals; compare
     regional sums of rec_grants_mil with any official total found; list every source tried.

## Addendum 7 (2026-12-06, post hoc, labelled as such)
M1 with official census data: the treated-control layer gap in the share of pre-1946 dwellings is -2.95 (1.34) with region FE
and -2.16 (1.03) with the paper's controls (linear population, altitude, rural), close to the published -2.67. With log
population instead of linear it is -0.19 (0.83); with population quintiles -0.42 (0.85); with pair FE -3.78 (1.43) and with
pair FE plus log population -0.20 (0.95). Treated-layer municipalities are larger (median 2,269 against 1,597 residents).
The log-population and quintile controls were not in addendum 5 for the layer comparison (addendum 5 had them only for the
tonnage regression), so they are post hoc. Follow-up fixed now, before running: the three headline regressions on the package
layers (P0) and on C3(B), adding log 1991 population interacted with year fixed effects, and alternatively 1991 population
quintile by year fixed effects, to the published specification (which already has a linear population trend, pop_year).

## Addendum 8 (2026-12-06, before any estimate with 1936 population)
Source: ISTAT, Popolazione residente dei comuni, censimenti dal 1861 al 1991, circoscrizioni al 20 ottobre 1991, Tavola 3
(scanned volume, OCR layer; SHA-256 archived). A row is used only if its OCR'd 1991 value aligns, in order, with the official
1991 population of the municipality; 6,444 of 8,100 municipalities obtain a 1936 value this way. OCR quality on the 1951 column
against the package's 1951 census population: identical in 5,727 of 6,176. Rows with a 1936/1951 ratio outside 0.5-2 are dropped.
Tests fixed now (package layers P0; C3(B) as second design):
- S1: were treated-layer municipalities already larger before the bombing? log 1936 population on layer status, region FE and
  pair FE, clustered by province. Also growth 1936-1951 and 1951-1991 on layer status.
- S2: pre-war dwelling share gap with log 1936 population as the size control (region FE; pair FE), next to the log-1991 version
  on the same sample.
- S3: the three headline regressions adding log 1936 population x year FE (same sample with and without, for comparison).
Reading: if the size gap already exists in 1936 and the mechanism gap vanishes with 1936 size, size is not a consequence of the
bombing and the first link of the chain is not separable from it.
Round 4 deviations (post hoc, recorded after running): own-code error found (provincial variables merged into the agricultural file by
prov_num in id_res_mp_tests.do and id_res_mp_round2.do), corrected in code/indep_mp_round4_fix.do; Annuario statistico italiano
1939/1940 do not print provincial maize (blocked); after the 1960 mismatch the 1958 (vol. 7) and 1959 (1961 vol.) data were read and a
wheat IV without 1958 (and 1960) was run; A13C coordinate trends centred at 42 N / 12 E in the rebuild to avoid a singular VCV.

## Addendum Marshall, Round 5 (2026-12-06T20:42:02-05:00), written before any round-5 computation
R5-1 Archive official transcriptions for 25 pre-declared provinces, wheat and maize (quintals), reference years 1955 (AnnAgr 1957),
     1958 (vol. 7 ed. 1960), 1959 (AnnAgr 1961; complete to 25), 1960 (vol. 9 ed. 1962); tractors (UMA, number) for the same reference
     years where a provincial table exists. Each row: edition, table heading as printed, reference year read on the heading/part title,
     unit, PDF page, printed page. Heading crops saved as PNG. Script: official year x package year (all package years 1946-1969)
     = number of provinces identical (|diff| <= 50 q for crops; exact for tractors), written to CSV.
R5-2 Wheat IV consequences (baseline spec, package instrument unless stated):
     (a) drop package years 1958, 1959, 1960 jointly; (e) same with the THOR instrument.
     (b) relabel: produzione_due of the package's 1958 row is moved to the 1960 row (all other variables of the 1960 row kept: post,
         trends, grants are year-specific and already correct for 1960); the original 1960 produzione_due is discarded; the 1958 row is
         dropped (its true value is unknown). 1959 unchanged.
     (c) sample restricted to the 25 validated provinces (clusters = 25): package values vs package with the official wheat+maize
         substituted for every transcribed (province, reference year) cell in 1955, 1958, 1959, 1960; same specification; side by side.
         Secondary: the same substitution in the full sample.
     (d) year-by-year reduced form as in package Figure 2 (tons x year dummies 1938-1969, 1937 omitted, 1963 dropped, baseline
         controls and FE): baseline, without 1958-1960, and with the relabel (b); coefficients 1950-1965 reported.
R5-3 Archive the AR sufficient statistics for the THOR and corrected top-five specs (rerun id_res_ar_sets.py; archive file).
R5-4 Top-five exclusion 68 vs 69 clusters: identify the sixth province lost and the reason.
R5-5 Front-line wheat IV SE: find why ivreghdfe fails; obtain the IV SE directly (ivreghdfe with the identifiable front-line
     terms, or the exact small-sample/df correction using the rank of the absorbed + partialled design); report raw residualised,
     direct, and the round-4 approximation, labelled.
R5-6 indep_mp_agri_link.py: assert coordinates constant within code and the link one-to-one.
R5-7 marshall/CORRECTIONS.md entry for the prov_num merge error.

## Addendum 9 (2026-12-06, before running)
Targeted closing checks, fixed now. No further specification grid after these.
- N1 nursery per child. Outcomes: (a) pupils per 100 children under three in 1991 (package count, fixed pre-reform denominator);
  (b) pupils per 100 children under five in 1991 from the official ISTAT census (fixed, independent denominator); (c) pupils per
  100 children under three in the same year (contemporaneous); (d) indicator for any pupil. Published specification (municipality,
  region-year and year FE, clustered by municipality), package layers and C3(B), each also with log 1936 population x year FE on
  the 1936 sample. Regional wild bootstrap for (a) and for the pupil count with log 1936 population x year, package layers.
- T1 target classification with a common exclusion rule: C3x and C4x repeat C3 and C4u with the set of municipalities excluded
  from the layers fixed at the union of THOR-hit and package-flagged municipalities in both. Regional wild bootstrap for C4u.
- P1 1936 population: repeat S1-S3 of addendum 8 on municipalities whose OCR'd 1951 value equals the package's 1951 census
  population exactly; repeat without the 0.5-2 ratio restriction; report 1936 coverage by layer; read 20 pre-drawn rows (seed
  20261206) of the 1936 column against the page image.
- B1 balance in the layers that enter the regressions (not only in the matched cities): standardised differences of 1936 and
  1991 population, area, density, dwellings, share owners, share under five, pre-war dwelling share, for package layers, C3(B)
  and C5(B).
- Wording to be corrected whatever the results: covariate agreement is "within 0.1%" unless exact equality is computed; C5 is
  the official-input design, not a reproduction of the published matching.
Round 5 deviations (post hoc, recorded after running): exploratory read of 1961 tractors for the six Piemonte provinces (vol. 10 ed.
1963) to test whether the package's 1960 tractor values are 1961 figures (they are not); ivreghdfe run with gothic_post only after
finding gustav_post absorbed by region x year effects.
