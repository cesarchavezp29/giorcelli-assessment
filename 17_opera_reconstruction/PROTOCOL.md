# Opera reconstruction protocol (fixed 2026-12-06, before any Corago data were compared with the paper's data)

Goal: rebuild the state-year count of opera premieres in Italy 1781-1820 from an independent source and re-estimate
Giorcelli and Moser (2020), Table 3 column 1 (OLS, copyright_post1801) and column 5 (Poisson), with the authors'
do-file otherwise unchanged.

Source: Corago, University of Bologna (corago.unibo.it, DOI 10.6092/UNIBO/CORAGO, CC BY-NC-ND 3.0, robots.txt allows
all). Query: Eventi, rappresentazione = "prima assoluta" (TAL1A), dates 1781-1821. Corago warns its records vary in
completeness. Retrieved through the site's own search form, one request per year, with pauses.

Rules fixed in advance:
1. Unit: a work's first performance (prima assoluta) with a city in the territory of the paper's eight states.
   Genre filter: the macro-genres closest to the paper's definition of opera (to be listed from Corago's genre codes
   before matching, and reported). Sensitivity: all genres.
2. City-to-state mapping: the paper's own city-state mapping from the package (city_level_operas_1781_1820.dta).
   Cities absent from it are mapped by the same historical borders and listed.
3. Re-estimation: replace the state-year opera counts in the estimation file by Corago counts, keep every other
   variable and the do-file unchanged. Report published, replicated, and Corago-based estimates side by side,
   whatever they show.
4. Record-level validation: draw 80 records from operas_raw (seed 20261206, simple random sample) and look each up
   in Corago by title and composer. Outcomes: match on year, match on city, match on state, not found. Report all.
5. No record is dropped or recoded by judgment after seeing the match results. Ambiguities are listed.
