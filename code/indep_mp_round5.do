* Round 5 (27_independent_exposure/PLAN.md, Addendum Marshall Round 5): R5-2 (a)-(e), R5-4, R5-5.
clear all
set more off
global D "D:/Giorcelli_Audit/downloads/pkg_marshall/x/ICPSR_167821-V1.1"
global M "D:/Giorcelli_Audit/27_independent_exposure/marshall"
log using "$M/indep_mp_round5_main.log", replace text
#delim ;
global trends densitaabPerkm2_trend* employment_rate_trend* potenza_cv_trend*
share_industria_trend* share_agricoltura_trend* tot_mf_dead_cap_trend*;
#delim cr
tempname P
postfile `P' str8 test str70 spec double(b se p N ncl F) using "$M/indep_mp_round5.dta", replace
program define postiv
    args P test spec
    post `P' ("`test'") ("`spec'") (_b[rec_grants_mil_post]) (_se[rec_grants_mil_post]) (2*ttail(e(df_r),abs(_b[rec_grants_mil_post]/_se[rec_grants_mil_post]))) (e(N)) (e(N_clust)) (e(widstat))
end
import delimited using "$M/thor_by_agri_code.csv", clear
keep agri_code thor_best prov_num
rename (agri_code prov_num) (pnum_agri pnum_prov)
drop if missing(thor_best)
rename pnum_agri prov_num
tempfile tha
save `tha'
import delimited using "$M/official_wm_by_agri.csv", clear
tempfile off
save `off'
use "$D/pre_prov.dta", clear
keep prov_num real_above_gothic real_above_gustav
rename prov_num pnum_prov
tempfile fl
save `fl'

use "$D/data_plots.dta", clear
merge m:1 prov_num using `tha', keep(master match) nogen
merge 1:1 prov_num year using `off', keep(master match)
gen val25 = 0
bysort prov_num: egen v25 = max(_merge==3)
replace val25 = v25
drop _merge v25
merge m:1 pnum_prov using `fl', keep(master match) nogen
gen thor_best_post = thor_best*post
local s "keep_regione_2==1 & year>=1937 & year<1970"
local a "prov_num reg_year year"

* ---- baseline
ivreghdfe produzione_due ${trends} (rec_grants_mil_post = tonnage_prov_best_post) if `s', absorb(`a') cluster(prov_num)
postiv `P' "base" "baseline IV, package instrument"
gen es0 = e(sample)
* ---- (a) drop 1958-1960; (e) THOR
ivreghdfe produzione_due ${trends} (rec_grants_mil_post = tonnage_prov_best_post) if `s' & !inrange(year,1958,1960), absorb(`a') cluster(prov_num)
postiv `P' "R5-2a" "IV drop 1958-1960, package instrument"
ivreghdfe produzione_due ${trends} (rec_grants_mil_post = thor_best_post) if `s', absorb(`a') cluster(prov_num)
postiv `P' "R5-2e" "IV THOR instrument, all years"
ivreghdfe produzione_due ${trends} (rec_grants_mil_post = thor_best_post) if `s' & !inrange(year,1958,1960), absorb(`a') cluster(prov_num)
postiv `P' "R5-2e" "IV drop 1958-1960, THOR instrument"
* ---- (b) relabel 1958 -> 1960
preserve
bysort prov_num: egen double pd58 = max(cond(year==1958, produzione_due, .))
gen y_relab = produzione_due
replace y_relab = pd58 if year==1960
drop if year==1958
ivreghdfe y_relab ${trends} (rec_grants_mil_post = tonnage_prov_best_post) if `s', absorb(`a') cluster(prov_num)
postiv `P' "R5-2b" "IV relabel pkg 1958 as 1960, drop 1958 and original 1960"
restore
* ---- (c) 25 validated provinces, package vs official substituted
gen y_off = produzione_due
replace y_off = official_wm if !missing(official_wm)
count if !missing(official_wm) & `s' & es0
post `P' ("R5-2c") ("cells substituted within baseline sample") (.) (.) (.) (r(N)) (.) (.)
ivreghdfe produzione_due ${trends} (rec_grants_mil_post = tonnage_prov_best_post) if `s' & val25, absorb(`a') cluster(prov_num)
postiv `P' "R5-2c" "25 provinces, package values"
ivreghdfe y_off ${trends} (rec_grants_mil_post = tonnage_prov_best_post) if `s' & val25, absorb(`a') cluster(prov_num)
postiv `P' "R5-2c" "25 provinces, official 1955/58/59/60 substituted"
reghdfe produzione_due tonnage_prov_best_post ${trends} if `s' & val25, absorb(`a') cluster(prov_num)
post `P' ("R5-2c") ("25 provinces RF, package values") (_b[tonnage_prov_best_post]) (_se[tonnage_prov_best_post]) (2*ttail(e(df_r),abs(_b[tonnage_prov_best_post]/_se[tonnage_prov_best_post]))) (e(N)) (e(N_clust)) (.)
reghdfe y_off tonnage_prov_best_post ${trends} if `s' & val25, absorb(`a') cluster(prov_num)
post `P' ("R5-2c") ("25 provinces RF, official substituted") (_b[tonnage_prov_best_post]) (_se[tonnage_prov_best_post]) (2*ttail(e(df_r),abs(_b[tonnage_prov_best_post]/_se[tonnage_prov_best_post]))) (e(N)) (e(N_clust)) (.)
ivreghdfe y_off ${trends} (rec_grants_mil_post = tonnage_prov_best_post) if `s', absorb(`a') cluster(prov_num)
postiv `P' "R5-2c" "full sample, official substituted for the 25 provinces"
* ---- (d) dynamic RF (package Figure 2: 1937 omitted, 1963 dropped)
forvalues y = 1938/1969 {
    gen bx_`y' = tonnage_prov_best*(year==`y')
}
tempname E
postfile `E' str30 variant int yr double(b se) N ncl using "$M/indep_mp_round5_eventstudy.dta", replace
foreach v in base drop5860 relabel {
    preserve
    local yv produzione_due
    if "`v'"=="drop5860" drop if inrange(year,1958,1960)
    if "`v'"=="relabel" {
        bysort prov_num: egen double pd58 = max(cond(year==1958, produzione_due, .))
        replace produzione_due = pd58 if year==1960
        drop if year==1958
    }
    local xs ""
    forvalues y = 1938/1969 {
        quietly count if `s' & year==`y' & year!=1963 & produzione_due<.
        if r(N)>0 local xs "`xs' bx_`y'"
    }
    reghdfe produzione_due `xs' ${trends} if `s' & year!=1963, absorb(`a') cluster(prov_num)
    foreach x of local xs {
        local y = substr("`x'",4,4)
        post `E' ("`v'") (`y') (_b[`x']) (_se[`x']) (e(N)) (e(N_clust))
    }
    restore
}
postclose `E'

* ---- R5-4: the sixth province lost when dropping the top five (agricultural codes 14 17 36 70 92)
gen top5g = inlist(prov_num,14,17,36,70,92)
quietly ivreghdfe produzione_due ${trends} (rec_grants_mil_post = tonnage_prov_best_post) if `s' & !top5g, absorb(`a') cluster(prov_num)
gen es5 = e(sample)
bysort prov_num: egen in0 = max(es0)
bysort prov_num: egen in5 = max(es5)
levelsof prov_num if in0 & !in5 & !top5g, local(lost)
post `P' ("R5-4") ("lost beyond the five (agri code): `lost'") (.) (.) (.) (.) (.) (.)
foreach c of local lost {
    count if prov_num==`c' & `s' & !top5g & produzione_due<. & rec_grants_mil_post<. & tonnage_prov_best_post<.
    local nobs = r(N)
    levelsof reg_num if prov_num==`c', local(rg)
    quietly levelsof prov_num if reg_num==`rg' & `s' & !top5g & produzione_due<., local(peers)
    local np : word count `peers'
    post `P' ("R5-4") ("code `c': complete obs `nobs'; region `rg' provinces left `np' (`peers')") (.) (.) (.) (`nobs') (`np') (.)
    tab reg_num top5g if reg_num==`rg' & year==1950
}

* ---- R5-5: front-line IV
gen gustav_post = real_above_gustav*post
gen gothic_post = real_above_gothic*post
gen frontok = gustav_post<. & gothic_post<.
* which front-line terms are identifiable given the FE?
foreach v in gustav_post gothic_post {
    quietly reghdfe `v' if `s' & frontok, absorb(`a') resid(r_`v')
    quietly summarize r_`v' if `s' & frontok
    post `P' ("R5-5") ("residual SD of `v' after FE") (r(sd)) (.) (.) (r(N)) (.) (.)
}
capture noisily ivreghdfe produzione_due gustav_post gothic_post ${trends} (rec_grants_mil_post = tonnage_prov_best_post) if `s' & frontok, absorb(`a') cluster(prov_num)
post `P' ("R5-5") ("ivreghdfe direct, both front terms (rc `=_rc')") (_b[rec_grants_mil_post]) (_se[rec_grants_mil_post]) (.) (e(N)) (e(N_clust)) (e(widstat))
* gustav_post is absorbed by reg_year (residual SD 0): ivreghdfe with the identifiable term only
ivreghdfe produzione_due gothic_post ${trends} (rec_grants_mil_post = tonnage_prov_best_post) if `s' & frontok, absorb(`a') cluster(prov_num)
postiv `P' "R5-5" "ivreghdfe direct, gothic_post only (gustav_post absorbed)"
* FWL raw and exact small-sample correction: K_true = e(df_m) + e(df_a) of the structural OLS design (reghdfe), validated on baseline
preserve
keep if `s' & frontok & produzione_due<. & rec_grants_mil_post<. & tonnage_prov_best_post<.
foreach ctl in base front {
    if "`ctl'"=="base" local xx ""
    else local xx "gustav_post gothic_post"
    capture drop r_y r_x r_z
    quietly reghdfe produzione_due `xx' ${trends}, absorb(`a') resid(r_y)
    quietly reghdfe rec_grants_mil_post `xx' ${trends}, absorb(`a') resid(r_x)
    quietly reghdfe tonnage_prov_best_post `xx' ${trends}, absorb(`a') resid(r_z)
    quietly reghdfe produzione_due rec_grants_mil_post `xx' ${trends}, absorb(`a') vce(cluster prov_num)
    local Ktrue = e(df_m) + e(df_a)
    local dfm = e(df_m)
    local dfa = e(df_a)
    ivreg2 r_y (r_x = r_z), cluster(prov_num) small
    local N = e(N)
    local b = _b[r_x]
    local se_raw = _se[r_x]
    local G = e(N_clust)
    local F = e(widstat)
    * ivreg2 small with constant: K = 2
    local se_dir = `se_raw'*sqrt((`N'-2)/(`N'-`Ktrue'))
    post `P' ("R5-5") ("`ctl': FWL raw (ivreg2 small on residuals)") (`b') (`se_raw') (2*ttail(`G'-1,abs(`b'/`se_raw'))) (`N') (`G') (`F')
    post `P' ("R5-5") ("`ctl': direct df correction, K=df_m `dfm' + df_a `dfa'") (`b') (`se_dir') (2*ttail(`G'-1,abs(`b'/`se_dir'))) (`N') (`G') (`F')
}
restore
postclose `P'
use "$M/indep_mp_round5.dta", clear
export delimited using "$M/indep_mp_round5.csv", replace
use "$M/indep_mp_round5_eventstudy.dta", clear
export delimited using "$M/indep_mp_round5_eventstudy.csv", replace
log close
