* Inputs for the direct regional wild cluster bootstrap, FD reconstructed variants (PLAN.md addendum 6)
clear all
set more off
global D "D:/Giorcelli_Audit/06_FD/work/data"
global O "D:/Giorcelli_Audit/27_independent_exposure"
log using "$O/wcr/wcr_inputs2.log", replace text
global trends alt_year rural_year pop_year
use "$O/v3_variants_wide.dta", clear
merge 1:1 pro_com using "$O/v4_variants_wide.dta", nogen
merge 1:1 pro_com using "$O/v5_variants_wide.dta", nogen
merge 1:1 pro_com using "$O/v6_variants_wide.dta", nogen
tempfile W
save `W'
capture program drop mkinputs
program define mkinputs
    args y x nuis fe tag
    reghdfe `y' `x' `nuis', absorb(`fe') cluster(cod_reg)
    gen byte es = e(sample)
    keep if es
    reghdfe `y' `nuis', absorb(`fe') resid(ry)
    reghdfe `x' `nuis', absorb(`fe') resid(rx)
    levelsof cod_reg, local(regs)
    foreach g of local regs {
        gen double u_`g' = ry*(cod_reg==`g')
        quietly reghdfe u_`g' `nuis', absorb(`fe') resid(Mu_`g')
        drop u_`g'
    }
    keep pro_com cod_reg ry rx Mu_*
    export delimited using "$O/wcr/`tag'.csv", replace
end
use "$O/pop1936_pkg.dta", clear
gen lpop36 = ln(pop1936)
tempfile S36
save `S36'
* C4u (vid 28), four outcomes
local v 28
use "$D/balance_sheets.dta", clear
drop if capoluogo==1
keep if year<=2010
bysort year: egen postyr = max(layer1_match_post)
merge m:1 pro_com using `W', keepusing(role`v') keep(match) nogen
keep if role`v'<.
gen tr_post = role`v'*postyr
mkinputs rev_tributi_tot_cap tr_post "" "region_year pro_com year ${trends}" "v`v'_rev"
use "$D/census_asc.dta", clear
drop if capoluogo==1
bysort year: egen postyr = max(layer1_match_post)
merge m:1 pro_com using `W', keepusing(role`v') keep(match) nogen
keep if role`v'<.
gen tr_post = role`v'*postyr
mkinputs iscritti_nido_2 tr_post "" "region_year pro_com year" "v`v'_nursery"
foreach yr in 2001 2011 {
    use "$D/census_8mila.dta", clear
    drop if capoluogo==1
    merge m:1 pro_com using `W', keepusing(role`v') keep(match) nogen
    keep if role`v'<.
    local nuis
    foreach y2 in 1951 1961 1971 1981 2001 2011 {
        gen tr_`y2' = role`v'*(year==`y2')
        if `y2'!=`yr' local nuis `nuis' tr_`y2'
    }
    mkinputs attivi_f tr_`yr' "`nuis'" "region_year pro_com ${trends}" "v`v'_women`yr'"
}
* package layers: nursery per child, and pupil count with log 1936 population x year
foreach case in rate count36 {
    use "$D/census_asc.dta", clear
    drop if capoluogo==1
    keep if year>=1991
    bysort year: egen postyr = max(layer1_match_post)
    merge m:1 pro_com using `W', keepusing(role0) keep(match) nogen
    merge m:1 pro_com using `S36', keep(master match) nogen
    keep if role0<.
    gen tr_post = role0*postyr
    bysort pro_com: egen u3_91 = max(cond(year==1991, sotto_3, .))
    gen rate_u3fix = 100*iscritti_nido_2/u3_91
    if "`case'"=="rate" mkinputs rate_u3fix tr_post "" "region_year pro_com year" "v0_nurseryrate"
    if "`case'"=="count36" mkinputs iscritti_nido_2 tr_post "" "region_year pro_com year i.year#c.lpop36" "v0_nurserycount36"
}
log close
