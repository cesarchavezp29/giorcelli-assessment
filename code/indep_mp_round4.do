* Round 4 (Addendum Marshall, Round 4 in 27_independent_exposure/PLAN.md): G6, G7, THOR AR inputs, A12 Panel A, A13 Panel C,
* A6 pop_residente; coordinate corrections G1/G2/G2b (marshall/coords_alt.csv, code/indep_mp_coords_build.py).
clear all
set more off
global D "D:/Giorcelli_Audit/downloads/pkg_marshall/x/ICPSR_167821-V1.1"
global M "D:/Giorcelli_Audit/27_independent_exposure/marshall"
global O "D:/Giorcelli_Audit/25_id_results"
log using "$M/indep_mp_round4_main.log", replace text
#delim ;
global trends densitaabPerkm2_trend* employment_rate_trend* potenza_cv_trend*
share_industria_trend* share_agricoltura_trend* tot_mf_dead_cap_trend*;
#delim cr
tempname P
postfile `P' str10 test str24 outcome str60 spec double(b se p N ncl F) using "$M/indep_mp_round4.dta", replace

program define export_ar
    args Y Z absvars tag cond
    ivreghdfe `Y' ${trends} (rec_grants_mil_post = `Z') if `cond', absorb(`absvars') cluster(prov_num)
    capture drop es
    gen es = e(sample)
    local bIV = _b[rec_grants_mil_post]
    local F = e(widstat)
    reghdfe `Y' `Z' ${trends} if es, absorb(`absvars') cluster(prov_num)
    local tRF = _b[`Z']/_se[`Z']
    local G = e(N_clust)
    capture drop rY rG rZ
    reghdfe `Y' ${trends} if es, absorb(`absvars') resid(rY)
    reghdfe rec_grants_mil_post ${trends} if es, absorb(`absvars') resid(rG)
    reghdfe `Z' ${trends} if es, absorb(`absvars') resid(rZ)
    preserve
    keep if es
    keep prov_num rY rG rZ
    gen double bIV = `bIV'
    gen double tRF = `tRF'
    gen double G = `G'
    gen double F = `F'
    export delimited using "$O/ar_inputs/`tag'.csv", replace
    restore
end
program define postiv
    args P test y spec
    post `P' ("`test'") ("`y'") ("`spec'") (_b[rec_grants_mil_post]) (_se[rec_grants_mil_post]) (2*ttail(e(df_r),abs(_b[rec_grants_mil_post]/_se[rec_grants_mil_post]))) (e(N)) (e(N_clust)) (e(widstat))
end
program define postrf
    args P test y spec x
    post `P' ("`test'") ("`y'") ("`spec'") (_b[`x']) (_se[`x']) (2*ttail(e(df_r),abs(_b[`x']/_se[`x']))) (e(N)) (e(N_clust)) (.)
end
program define geotrends
    * rebuild latitude/longitude (and squares) x cubic trend controls from coordinate set `s'
    args s
    capture drop glat* glon*
    * centred at 42 N, 12 E: spans the same space as (lat, lat^2) x trend once year effects are absorbed, avoids a
    * numerically singular VCV with uncentred cubic terms
    gen double glat = lat_`s' - 42
    gen double glon = lon_`s' - 12
    gen double glat_sq = glat^2
    gen double glon_sq = glon^2
    foreach v in glat glon glat_sq glon_sq {
        gen double `v'_t1 = `v'*trend
        gen double `v'_t2 = `v'*trend^2
        gen double `v'_t3 = `v'*trend^3
    }
end

* ============ AGRICULTURE ============
import delimited using "$M/thor_by_agri_code.csv", clear
keep agri_code thor_best
drop if missing(thor_best)
rename agri_code prov_num
tempfile tha
save `tha'
import delimited using "$M/coords_by_agri.csv", clear
rename agri_code prov_num
tempfile ca
save `ca'
use "$D/data_plots.dta", clear
merge m:1 prov_num using `tha', keep(master match) nogen
merge m:1 prov_num using `ca', keep(master match) nogen
gen thor_best_post = thor_best*post
gen double trend = latitudine_trend/latitudine
assert abs(latitudine_trend_2 - latitudine*trend^2) < 1e-6*abs(latitudine_trend_2) + 1e-6 if !missing(latitudine_trend_2)
assert abs(lat_pkg - latitudine) < 1e-4 if !missing(latitudine)
local s "keep_regione_2==1 & year>=1937 & year<1970"
local a "prov_num reg_year year"
* G7 Brindisi (agricultural code 15)
list prov_num year produzione_due tonnage_prov_best rec_grants_mil rec_grants_mil_post keep_regione_2 reg_num if prov_num==15 & inlist(year,1937,1950,1955,1960), clean noobs
ivreghdfe produzione_due ${trends} (rec_grants_mil_post = tonnage_prov_best_post) if `s', absorb(`a') cluster(prov_num)
postiv `P' "base" "produzione_due" "baseline IV, package instrument"
gen es0 = e(sample)
count if es0 & prov_num==15
post `P' ("G7") ("produzione_due") ("Brindisi obs in baseline e(sample)") (.) (.) (.) (r(N)) (.) (.)
count if prov_num==15 & `s' & missing(rec_grants_mil_post)
post `P' ("G7") ("produzione_due") ("Brindisi obs with missing rec_grants_mil_post") (.) (.) (.) (r(N)) (.) (.)
count if prov_num==15 & `s' & missing(tonnage_prov_best_post)
post `P' ("G7") ("produzione_due") ("Brindisi obs with missing tonnage_prov_best_post") (.) (.) (.) (r(N)) (.) (.)
count if prov_num==15 & `s' & missing(produzione_due)
post `P' ("G7") ("produzione_due") ("Brindisi obs with missing produzione_due") (.) (.) (.) (r(N)) (.) (.)
* G6 without Trieste (agricultural code 85)
ivreghdfe produzione_due ${trends} (rec_grants_mil_post = tonnage_prov_best_post) if `s' & prov_num!=85, absorb(`a') cluster(prov_num)
postiv `P' "G6" "produzione_due" "IV without Trieste, package instrument"
ivreghdfe produzione_due ${trends} (rec_grants_mil_post = thor_best_post) if `s' & prov_num!=85, absorb(`a') cluster(prov_num)
postiv `P' "G6" "produzione_due" "IV without Trieste, THOR instrument"
* negative control: coordinates are not among the baseline regressors
ivreghdfe produzione_due ${trends} (rec_grants_mil_post = thor_best_post) if `s', absorb(`a') cluster(prov_num)
postiv `P' "R4-2" "produzione_due" "IV THOR instrument (baseline)"
capture drop est
gen est = e(sample)
* AR inputs, THOR instrument
export_ar produzione_due thor_best_post "`a'" thor_wheat_base "`s'"
preserve
keep if est
bysort prov_num: keep if _n==1
gsort -thor_best
keep in 1/5
levelsof prov_num, local(t5)
restore
gen t5 = 0
foreach c of local t5 {
    replace t5 = 1 if prov_num==`c'
}
post `P' ("R4-2") ("produzione_due") ("own-sample THOR top five (agri codes): `t5'") (.) (.) (.) (.) (.) (.)
ivreghdfe produzione_due ${trends} (rec_grants_mil_post = thor_best_post) if est & !t5, absorb(`a') cluster(prov_num)
postiv `P' "R4-2" "produzione_due" "IV THOR, drop own-sample THOR top five"
export_ar produzione_due thor_best_post "`a'" thor_wheat_drop5own "est & !t5"
* A18 Panel D (lax) N
reghdfe produzione_due tonnage_prov_lax_post ${trends} if `s', absorb(`a') cluster(prov_num)
postrf `P' "R4-3" "produzione_due" "A18 Panel D lax RF (package)" tonnage_prov_lax_post
* A12 Panel A
reghdfe produzione_due tonnage_prov_best_post ${trends} if `s' & brennero_roads>=500, absorb(`a') cluster(prov_num)
postrf `P' "G3" "produzione_due" "A12A as published (brennero_roads>=500)" tonnage_prov_best_post
foreach c in pkg g2 g2b {
    reghdfe produzione_due tonnage_prov_best_post ${trends} if `s' & brenner_gc_`c'>=500 & !missing(brenner_gc_`c'), absorb(`a') cluster(prov_num)
    postrf `P' "G3" "produzione_due" "great-circle to Brenner >=500 km, coords `c'" tonnage_prov_best_post
}
* A13 Panel C
reghdfe produzione_due tonnage_prov_best_post ${trends} latitudine_trend* longitudine_trend* latitudine_sq_trend* longitudine_sq_trend* brennero_roads_trend* if `s', absorb(`a') cluster(prov_num)
postrf `P' "G4" "produzione_due" "A13C as published" tonnage_prov_best_post
foreach c in pkg g1 g2 g2b {
    geotrends `c'
    reghdfe produzione_due tonnage_prov_best_post ${trends} glat_t* glon_t* glat_sq_t* glon_sq_t* brennero_roads_trend* if `s', absorb(`a') cluster(prov_num)
    postrf `P' "G4" "produzione_due" "A13C rebuilt trends, coords `c'" tonnage_prov_best_post
}

* ============ INDUSTRY ============
import delimited using "$M/thor_by_prov_num.csv", clear
keep prov_num thor_best
tempfile th
save `th'
import delimited using "$M/coords_by_prov.csv", clear
tempfile cp
save `cp'
use "$D/data_ind_year.dta", clear
merge m:1 prov_num using `th', keep(master match) nogen
merge m:1 prov_num using `cp', keep(master match) nogen
gen thor_best_post = thor_best*(year>=1961)
assert abs(tonnage_prov_best_post - tonnage_prov_best*(year>=1961)) < 1e-6 if !missing(tonnage_prov_best_post)
gen double trend = latitudine_trend/latitudine
local si "keep_industry_3==1 & keep_regione_2==1"
local ai "prov_num reg_year year ind_num"
ivreghdfe tot_ad ${trends} (rec_grants_mil_post = tonnage_prov_best_post) if `si', absorb(`ai') cluster(prov_num)
postiv `P' "base" "tot_ad" "baseline IV, package instrument"
ivreghdfe tot_ad ${trends} (rec_grants_mil_post = tonnage_prov_best_post) if `si' & prov_num!=83, absorb(`ai') cluster(prov_num)
postiv `P' "G6" "tot_ad" "IV without Trieste, package instrument"
ivreghdfe tot_ad ${trends} (rec_grants_mil_post = thor_best_post) if `si' & prov_num!=83, absorb(`ai') cluster(prov_num)
postiv `P' "G6" "tot_ad" "IV without Trieste, THOR instrument"
ivreghdfe tot_ad ${trends} (rec_grants_mil_post = thor_best_post) if `si', absorb(`ai') cluster(prov_num)
postiv `P' "R4-2" "tot_ad" "IV THOR instrument (baseline)"
capture drop est
gen est = e(sample)
export_ar tot_ad thor_best_post "`ai'" thor_workers_base "`si'"
preserve
keep if est
bysort prov_num: keep if _n==1
gsort -thor_best
keep in 1/5
levelsof prov_num, local(t5)
restore
gen t5 = 0
foreach c of local t5 {
    replace t5 = 1 if prov_num==`c'
}
post `P' ("R4-2") ("tot_ad") ("own-sample THOR top five (prov_num): `t5'") (.) (.) (.) (.) (.) (.)
ivreghdfe tot_ad ${trends} (rec_grants_mil_post = thor_best_post) if est & !t5, absorb(`ai') cluster(prov_num)
postiv `P' "R4-2" "tot_ad" "IV THOR, drop own-sample THOR top five"
export_ar tot_ad thor_best_post "`ai'" thor_workers_drop5own "est & !t5"
reghdfe tot_ad tonnage_prov_lax_post ${trends} if `si', absorb(`ai') cluster(prov_num)
postrf `P' "R4-3" "tot_ad" "A18 Panel D lax RF (package)" tonnage_prov_lax_post
reghdfe tot_ad tonnage_prov_best_post ${trends} if `si' & brennero_roads>=500, absorb(prov_num year ind_num reg_year) cluster(prov_num)
postrf `P' "G3" "tot_ad" "A12A as published (brennero_roads>=500)" tonnage_prov_best_post
foreach c in pkg g2 g2b {
    reghdfe tot_ad tonnage_prov_best_post ${trends} if `si' & brenner_gc_`c'>=500 & !missing(brenner_gc_`c'), absorb(prov_num year ind_num reg_year) cluster(prov_num)
    postrf `P' "G3" "tot_ad" "great-circle to Brenner >=500 km, coords `c'" tonnage_prov_best_post
}
reghdfe tot_ad tonnage_prov_best_post ${trends} latitudine_trend* longitudine_trend* latitudine_sq_trend* longitudine_sq_trend* brennero_roads_trend* if `si', absorb(prov_num year ind_num reg_year) cluster(prov_num)
postrf `P' "G4" "tot_ad" "A13C as published" tonnage_prov_best_post
foreach c in pkg g1 g2 g2b {
    geotrends `c'
    reghdfe tot_ad tonnage_prov_best_post ${trends} glat_t* glon_t* glat_sq_t* glon_sq_t* brennero_roads_trend* if `si', absorb(prov_num year ind_num reg_year) cluster(prov_num)
    postrf `P' "G4" "tot_ad" "A13C rebuilt trends, coords `c'" tonnage_prov_best_post
}

* ============ PROVINCE FILE: A6 pop_residente; A18D lavoratori_agricoltura N ============
use "$D/data_prov_year.dta", clear
reghdfe pop_residente tonnage_prov_best_post ${trends} if keep_regione_2==1, absorb(prov_num year reg_year) cluster(prov_num)
postrf `P' "R4-6" "pop_residente" "A6 col 1 as published" tonnage_prov_best_post
gen pop_fix = pop_residente
replace pop_fix = 379768 if prov_num==87 & year==1951
replace pop_fix = 222595 if prov_num==82 & year==1951
replace pop_fix = 328989 if prov_num==6 & year==1961
replace pop_fix = 365540 if prov_num==41 & year==1961
count if pop_fix != pop_residente
assert r(N)==4
reghdfe pop_fix tonnage_prov_best_post ${trends} if keep_regione_2==1, absorb(prov_num year reg_year) cluster(prov_num)
postrf `P' "R4-6" "pop_residente" "A6 col 1, census values for the 4 cells" tonnage_prov_best_post
reghdfe lavoratori_agricoltura tonnage_prov_lax_post ${trends} if keep_regione_2==1, absorb(prov_num year reg_year) cluster(prov_num)
postrf `P' "R4-3" "lavoratori_agricoltura" "A18 Panel D lax RF (package)" tonnage_prov_lax_post
reghdfe lavoratori_agricoltura tonnage_prov_best_post ${trends} if keep_regione_2==1, absorb(prov_num year reg_year) cluster(prov_num)
postrf `P' "R4-3" "lavoratori_agricoltura" "baseline RF (best) for comparison" tonnage_prov_best_post
postclose `P'
use "$M/indep_mp_round4.dta", clear
export delimited using "$M/indep_mp_round4.csv", replace
list, clean noobs
log close
