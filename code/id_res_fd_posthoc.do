* Post-hoc diagnostics for id_res_fd_tests.do (labelled as such in the results file)
* A. Code failure: in the balance-sheet panel popolazione_residente is missing in 1991, so the
*    top-1% flag was all zero; rebuild it from the census 1991 population.
* B. The areg used for the H1 wild bootstrap has a singular VCV (about 900 dummies, 20 clusters).
*    Cross-check with an FWL bootstrap (residualise y and x on all FE, then regress + boottest),
*    validated first on the census pooled case where areg worked (areg-based WCR p = 0.348).
* C. Printed Table 5 SEs for nursery pupils (0.746, 0.775) differ from the package code (0.637, 0.766);
*    check which clustering reproduces them.
clear all
set more off
global D "D:/Giorcelli_Audit/06_FD/work/data"
global O "D:/Giorcelli_Audit/25_id_results"
log using "$O/id_res_fd_posthoc_main.log", replace text
tempname P
postfile `P' str20 test str40 outcome str70 spec double(b se p N ncl pboot) using "$O/id_res_fd_posthoc.dta", replace

use "$D/census_8mila.dta", clear
keep if year==1991
keep pro_com popolazione_residente
rename popolazione_residente pop91c
tempfile p91
save `p91'

* B-validation on census pooled attivi_f
use "$D/census_8mila.dta", clear
drop if capoluogo==1
keep if layer1_matched_bomb==1 | layer1_matched_nobomb==1
gen near_post = layer1_matched_bomb*(year>=2001)
reghdfe attivi_f, absorb(region_year pro_com alt_year rural_year pop_year) resid(ry)
reghdfe near_post, absorb(region_year pro_com alt_year rural_year pop_year) resid(rx)
regress ry rx, cluster(cod_reg) nocons
post `P' ("FWL-check") ("attivi_f pooled") ("FWL regress cl region") (_b[rx]) (_se[rx]) (2*ttail(e(df_r),abs(_b[rx]/_se[rx]))) (e(N)) (e(N_clust)) (.)
boottest rx, cluster(cod_reg) weight(webb) reps(9999) nograph seed(12345)
post `P' ("FWL-check") ("attivi_f pooled") ("FWL WCR Webb p (areg-based = 0.348)") (.) (.) (.) (.) (.) (r(p))
di as result "POST FWL attivi_f p=" r(p)

* A and B on H1
use "$D/balance_sheets.dta", clear
drop if capoluogo==1
keep if (layer1_matched_bomb==1 | layer1_matched_nobomb==1) & year<=2010
merge m:1 pro_com using `p91', keep(master match) nogen
quietly summarize pop91c if year==1991, detail
local cut = r(p99)
gen big1 = pop91c >= `cut' & pop91c<.
tab big1 if year==1991
reghdfe rev_tributi_tot_cap layer1_match_post if big1==0, absorb(region_year pro_com year alt_year rural_year pop_year) cluster(pro_com)
post `P' ("FD-RES3-fix") ("rev_tributi_tot_cap") ("drop top 1% pop91 (census pop)") (_b[layer1_match_post]) (_se[layer1_match_post]) (2*ttail(e(df_r),abs(_b[layer1_match_post]/_se[layer1_match_post]))) (e(N)) (e(N_clust)) (.)
reghdfe rev_tributi_tot_cap, absorb(region_year pro_com year alt_year rural_year pop_year) resid(ry)
reghdfe layer1_match_post, absorb(region_year pro_com year alt_year rural_year pop_year) resid(rx)
regress ry rx, cluster(cod_reg) nocons
post `P' ("FWL-check") ("rev_tributi_tot_cap") ("FWL regress cl region") (_b[rx]) (_se[rx]) (2*ttail(e(df_r),abs(_b[rx]/_se[rx]))) (e(N)) (e(N_clust)) (.)
boottest rx, cluster(cod_reg) weight(webb) reps(9999) nograph seed(12345)
post `P' ("FWL-check") ("rev_tributi_tot_cap") ("FWL WCR Webb p (areg-based = 0.0245)") (.) (.) (.) (.) (.) (r(p))
di as result "POST FWL rev p=" r(p)

* C
use "$D/census_asc.dta", clear
drop if capoluogo==1
keep if layer1_matched_bomb==1 | layer1_matched_nobomb==1
egen pair = group(pro_com_bombed_layer_match)
foreach cl in pro_com pair cod_pro {
    reghdfe iscritti_nido_2 layer1_match_post, absorb(region_year pro_com year) cluster(`cl')
    post `P' ("T5-SE") ("iscritti_nido_2") ("col 1 region-year, cl `cl' (printed 0.746)") (_b[layer1_match_post]) (_se[layer1_match_post]) (.) (e(N)) (e(N_clust)) (.)
    reghdfe iscritti_nido_2 layer1_match_post, absorb(province_year pro_com year) cluster(`cl')
    post `P' ("T5-SE") ("iscritti_nido_2") ("col 4 province-year, cl `cl' (printed 0.775)") (_b[layer1_match_post]) (_se[layer1_match_post]) (.) (e(N)) (e(N_clust)) (.)
}
reghdfe iscritti_nido_2 layer1_match_post, absorb(region_year pro_com year) vce(robust)
post `P' ("T5-SE") ("iscritti_nido_2") ("col 1 region-year, robust (printed 0.746)") (_b[layer1_match_post]) (_se[layer1_match_post]) (.) (e(N)) (.) (.)
postclose `P'
use "$O/id_res_fd_posthoc.dta", clear
export delimited using "$O/id_res_fd_posthoc.csv", replace
log close
