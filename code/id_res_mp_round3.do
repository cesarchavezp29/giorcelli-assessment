* Round 3 for Bianchi and Giorcelli (JEH 2023). Plan: JEH2023_Marshall_plan.md, Addendum 3, item R3-4.
* 1927-37 industrial first difference: no-control regression rerun on the identical sample used when all six controls enter.
clear all
set more off
global D "D:/Giorcelli_Audit/downloads/pkg_marshall/x/ICPSR_167821-V1.1"
global O "D:/Giorcelli_Audit/25_id_results"
log using "$O/id_res_mp_round3_main.log", replace text
tempname P
postfile `P' str24 test str40 outcome str90 spec double(b se p N ncl) using "$O/id_res_mp_round3.dta", replace
use "$D/pre_prov.dta", clear
keep prov_num densitaabPerkm2 employment_rate potenza_cv share_industria share_agricoltura reg_num
rename reg_num reg_aux
tempfile aux
save `aux'
use "$D/data_ind_year.dta", clear
merge m:1 prov_num using `aux', keep(master match) nogen
local si "keep_industry_3==1 & keep_regione_2==1"
gen tt = tot_mf_dead_cap_trend_2/tot_mf_dead_cap_trend
gen deaths = tot_mf_dead_cap_trend/tt
bysort prov_num: egen war_deaths = mean(deaths)
keep if `si' & inlist(year,1927,1937)
keep prov_num ind_num year tot_es tot_ad tonnage_prov_best reg_aux densitaabPerkm2 employment_rate potenza_cv share_industria share_agricoltura war_deaths
reshape wide tot_es tot_ad, i(prov_num ind_num) j(year)
gen d_es = tot_es1937 - tot_es1927
gen d_ad = tot_ad1937 - tot_ad1927
local C "densitaabPerkm2 employment_rate potenza_cv share_industria share_agricoltura war_deaths"
foreach dv in d_ad d_es {
    reghdfe `dv' tonnage_prov_best `C', absorb(reg_aux ind_num) cluster(prov_num)
    capture drop s6
    gen s6 = e(sample)
    post `P' ("R3-4") ("`dv'") ("+ all six controls") (_b[tonnage_prov_best]) (_se[tonnage_prov_best]) (2*ttail(e(df_r),abs(_b[tonnage_prov_best]/_se[tonnage_prov_best]))) (e(N)) (e(N_clust))
    reghdfe `dv' tonnage_prov_best if s6, absorb(reg_aux ind_num) cluster(prov_num)
    post `P' ("R3-4") ("`dv'") ("no controls, all-six sample") (_b[tonnage_prov_best]) (_se[tonnage_prov_best]) (2*ttail(e(df_r),abs(_b[tonnage_prov_best]/_se[tonnage_prov_best]))) (e(N)) (e(N_clust))
    reghdfe `dv' tonnage_prov_best, absorb(reg_aux ind_num) cluster(prov_num)
    post `P' ("R3-4") ("`dv'") ("no controls, full sample (round 1)") (_b[tonnage_prov_best]) (_se[tonnage_prov_best]) (2*ttail(e(df_r),abs(_b[tonnage_prov_best]/_se[tonnage_prov_best]))) (e(N)) (e(N_clust))
    count if !s6
    levelsof prov_num if !s6 & !missing(`dv'), local(lost)
    di "`dv' provinces lost with controls: `lost'"
}
postclose `P'
use "$O/id_res_mp_round3.dta", clear
export delimited using "$O/id_res_mp_round3.csv", replace
list, clean noobs
log close
