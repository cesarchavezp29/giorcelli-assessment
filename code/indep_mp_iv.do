* Round 3 Part B item 10: headline IVs with the package instrument replaced by the THOR-rebuilt instrument (Addendum Marshall).
* Instrument: THOR tons (paper's Table-1 definition, from 1944-03-01, ground + transport, 1951 provinces) x post.
* Side by side with the package instrument on the same sample. Crosswalk: 27_independent_exposure/marshall/crosswalk_frozen.csv.
clear all
set more off
global D "D:/Giorcelli_Audit/downloads/pkg_marshall/x/ICPSR_167821-V1.1"
global M "D:/Giorcelli_Audit/27_independent_exposure/marshall"
log using "$M/indep_mp_iv_main.log", replace text
#delim ;
global trends densitaabPerkm2_trend* employment_rate_trend* potenza_cv_trend*
share_industria_trend* share_agricoltura_trend* tot_mf_dead_cap_trend*;
#delim cr
import delimited using "$M/thor_by_prov_num.csv", clear
keep prov_num thor_best thor_apr
tempfile th
save `th'
* agricultural file has its own province codes (deviation 4): link table built by code/indep_mp_agri_link.py (package coordinates + region)
import delimited using "$M/thor_by_agri_code.csv", clear
keep agri_code thor_best thor_apr
drop if missing(thor_best)
rename agri_code prov_num
tempfile tha
save `tha'
tempname P
postfile `P' str20 outcome str40 instrument double(b se p N ncl F fs_b fs_se) using "$M/indep_mp_iv.dta", replace

program define runiv
    args P dv z lab s ab
    ivreghdfe `dv' ${trends} (rec_grants_mil_post = `z') if `s', absorb(`ab') cluster(prov_num) first savefirst savefprefix(f_)
    local b = _b[rec_grants_mil_post]
    local se = _se[rec_grants_mil_post]
    local p = 2*ttail(e(df_r), abs(`b'/`se'))
    local N = e(N)
    local G = e(N_clust)
    local F = e(widstat)
    estimates restore f_rec_grants_mil_post
    local fb = _b[`z']
    local fse = _se[`z']
    post `P' ("`dv'") ("`lab'") (`b') (`se') (`p') (`N') (`G') (`F') (`fb') (`fse')
end

* ---- agriculture: Table 6 C1
use "$D/data_plots.dta", clear
merge m:1 prov_num using `tha', keep(master match)
tab _merge
drop _merge
gen thor_best_post = thor_best*post
gen thor_apr_post = thor_apr*post
assert abs(tonnage_prov_best_post - tonnage_prov_best*post) < 1e-6 if !missing(tonnage_prov_best_post)
local s "keep_regione_2==1 & year>=1937 & year<1970"
runiv `P' produzione_due tonnage_prov_best_post "package tonnage_prov_best" "`s'" "prov_num reg_year year"
runiv `P' produzione_due thor_best_post "THOR (from 1944-03-01)" "`s'" "prov_num reg_year year"
runiv `P' produzione_due thor_apr_post "THOR (from 1944-04-01)" "`s'" "prov_num reg_year year"
corr tonnage_prov_best thor_best if `s'
* same estimation sample for both instruments
quietly ivreghdfe produzione_due ${trends} (rec_grants_mil_post = thor_best_post) if `s', absorb(prov_num reg_year year) cluster(prov_num)
gen es_thor = e(sample)
quietly ivreghdfe produzione_due ${trends} (rec_grants_mil_post = tonnage_prov_best_post) if `s', absorb(prov_num reg_year year) cluster(prov_num)
gen es_pkg = e(sample)
count if es_thor != es_pkg
assert r(N)==0

* ---- industry: Table 7 C4
use "$D/data_ind_year.dta", clear
merge m:1 prov_num using `th', keep(master match)
tab _merge
drop _merge
gen post = .
foreach c in 1951 1961 {
    capture drop tpost
    gen tpost = tonnage_prov_best*(year>=`c')
    count if abs(tpost - tonnage_prov_best_post) > 1e-6 & !missing(tonnage_prov_best_post)
    if r(N)==0 & missing(post[1]) {
        replace post = year>=`c'
        di "post = year>=`c'"
    }
}
assert !missing(post)
gen thor_best_post = thor_best*post
gen thor_apr_post = thor_apr*post
local si "keep_industry_3==1 & keep_regione_2==1"
local ai "prov_num reg_year year ind_num"
runiv `P' tot_ad tonnage_prov_best_post "package tonnage_prov_best" "`si'" "`ai'"
runiv `P' tot_ad thor_best_post "THOR (from 1944-03-01)" "`si'" "`ai'"
runiv `P' tot_ad thor_apr_post "THOR (from 1944-04-01)" "`si'" "`ai'"
quietly ivreghdfe tot_ad ${trends} (rec_grants_mil_post = thor_best_post) if `si', absorb(`ai') cluster(prov_num)
gen es_thor = e(sample)
quietly ivreghdfe tot_ad ${trends} (rec_grants_mil_post = tonnage_prov_best_post) if `si', absorb(`ai') cluster(prov_num)
gen es_pkg = e(sample)
count if es_thor != es_pkg
assert r(N)==0
postclose `P'
use "$M/indep_mp_iv.dta", clear
export delimited using "$M/indep_mp_iv.csv", replace
list, clean noobs
log close
