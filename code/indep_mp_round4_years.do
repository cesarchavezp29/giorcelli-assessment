* Round 4 R4-7 consequence check (post hoc, labelled): the package's 1958 produzione_due equals the official 1960 values for the 25
* checked provinces. Wheat IV dropping 1958, dropping 1958 and 1960.
clear all
set more off
global D "D:/Giorcelli_Audit/downloads/pkg_marshall/x/ICPSR_167821-V1.1"
global M "D:/Giorcelli_Audit/27_independent_exposure/marshall"
log using "$M/indep_mp_round4_years_main.log", replace text
#delim ;
global trends densitaabPerkm2_trend* employment_rate_trend* potenza_cv_trend*
share_industria_trend* share_agricoltura_trend* tot_mf_dead_cap_trend*;
#delim cr
tempname P
postfile `P' str60 spec double(b se p N ncl F) using "$M/indep_mp_round4_years.dta", replace
use "$D/data_plots.dta", clear
local s "keep_regione_2==1 & year>=1937 & year<1970"
foreach ex in "1" "year!=1958" "!inlist(year,1958,1960)" {
    ivreghdfe produzione_due ${trends} (rec_grants_mil_post = tonnage_prov_best_post) if `s' & `ex', absorb(prov_num reg_year year) cluster(prov_num)
    post `P' ("IV wheat, `ex'") (_b[rec_grants_mil_post]) (_se[rec_grants_mil_post]) (2*ttail(e(df_r),abs(_b[rec_grants_mil_post]/_se[rec_grants_mil_post]))) (e(N)) (e(N_clust)) (e(widstat))
}
postclose `P'
use "$M/indep_mp_round4_years.dta", clear
export delimited using "$M/indep_mp_round4_years.csv", replace
log close
