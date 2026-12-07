* Post-hoc diagnostics for id_res_mp_tests.do (labelled as such in the results file)
* Part A, code failure: ivreghdfe returned an all-omitted fit for tot_ad with Gustav/Gothic x post.
*   Re-estimated by Frisch-Waugh partialling (reghdfe residuals) and 2SLS on the residuals;
*   validated on the baseline, which must return 83.551.
* Part B, inference check of MP-ID1: cluster-robust Wald tests with 11-13 restrictions and 74 clusters
*   can over-reject; repeat the joint lead tests with a wild cluster restricted bootstrap.
clear all
set more off
global D "D:/Giorcelli_Audit/downloads/pkg_marshall/x/ICPSR_167821-V1.1"
global O "D:/Giorcelli_Audit/25_id_results"
log using "$O/id_res_mp_posthoc_main.log", replace text
#delim ;
global trends densitaabPerkm2_trend* employment_rate_trend* potenza_cv_trend*
share_industria_trend* share_agricoltura_trend* tot_mf_dead_cap_trend*;
#delim cr
tempname P
postfile `P' str20 test str40 outcome str70 spec double(b se p N ncl F pboot) using "$O/id_res_mp_posthoc.dta", replace

use "$D/pre_prov.dta", clear
keep prov_num real_above_gothic real_above_gustav
tempfile aux
save `aux'

* Part A
use "$D/data_ind_year.dta", clear
merge m:1 prov_num using `aux', keep(master match) nogen
gen post = year>=1952
gen gustav_post = real_above_gustav*post
gen gothic_post = real_above_gothic*post
local a "prov_num reg_year year ind_num"
keep if keep_industry_3==1 & keep_regione_2==1 & tot_ad<. & rec_grants_mil_post<. & tonnage_prov_best_post<.
foreach ctl in base front {
    if "`ctl'"=="base" local xx ""
    else local xx "gustav_post gothic_post"
    if "`ctl'"=="front" keep if gustav_post<. & gothic_post<.
    capture drop r_y r_x r_z
    reghdfe tot_ad `xx' ${trends}, absorb(`a') resid(r_y)
    reghdfe rec_grants_mil_post `xx' ${trends}, absorb(`a') resid(r_x)
    reghdfe tonnage_prov_best_post `xx' ${trends}, absorb(`a') resid(r_z)
    ivreg2 r_y (r_x = r_z), cluster(prov_num) small
    post `P' ("MP-ID4-fix") ("tot_ad") ("FWL 2SLS `ctl' (base check = 83.551)") (_b[r_x]) (_se[r_x]) (2*ttail(e(df_r),abs(_b[r_x]/_se[r_x]))) (e(N)) (e(N_clust)) (e(widstat)) (.)
    di as result "POST fix `ctl' b=" _b[r_x] " se=" _se[r_x] " F=" e(widstat) " N=" e(N)
    reg r_y r_z, cluster(prov_num)
    post `P' ("MP-ID4-fix") ("reduced form FWL") ("`ctl'") (_b[r_z]) (_se[r_z]) (2*ttail(e(df_r),abs(_b[r_z]/_se[r_z]))) (e(N)) (e(N_clust)) (.) (.)
}

* Part B
use "$D/data_plots.dta", clear
local s "keep_regione_2==1 & year>=1937 & year<1970 & year!=1963"
forvalues y = 1938/1969 {
    gen bx_`y' = tonnage_prov_best*(year==`y')
}
foreach dv in produzione_due vino uva trattrici {
    local leads ""
    forvalues y = 1938/1950 {
        quietly count if `s' & year==`y' & `dv'<.
        if r(N)>0 local leads "`leads' bx_`y'"
    }
    local post45 ""
    forvalues y = 1945/1950 {
        quietly count if `s' & year==`y' & `dv'<.
        if r(N)>0 local post45 "`post45' bx_`y'"
    }
    areg `dv' bx_1938-bx_1950 bx_1952-bx_1969 ${trends} i.reg_year if `s', absorb(prov_num) cluster(prov_num)
    testparm `leads'
    post `P' ("MP-ID1-boot") ("`dv'") ("areg joint pre-ERP leads, cluster Wald F") (r(F)) (.) (r(p)) (e(N)) (e(N_clust)) (r(df)) (.)
    boottest `leads', cluster(prov_num) weight(webb) reps(9999) nograph seed(12345)
    post `P' ("MP-ID1-boot") ("`dv'") ("joint pre-ERP leads, WCR Webb p") (r(F)) (.) (.) (.) (.) (r(df)) (r(p))
    di as result "POST boot `dv' leads=`leads' p=" r(p)
    boottest `post45', cluster(prov_num) weight(webb) reps(9999) nograph seed(12345)
    post `P' ("MP-ID1-boot") ("`dv'") ("joint 1945-1950 leads, WCR Webb p") (r(F)) (.) (.) (.) (.) (r(df)) (r(p))
    di as result "POST boot45 `dv' p=" r(p)
}
postclose `P'
use "$O/id_res_mp_posthoc.dta", clear
export delimited using "$O/id_res_mp_posthoc.csv", replace
log close
