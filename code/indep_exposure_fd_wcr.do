* Inputs for the direct regional wild cluster bootstrap, FD reconstructed variants (PLAN.md addendum 6)
clear all
set more off
global D "D:/Giorcelli_Audit/06_FD/work/data"
global O "D:/Giorcelli_Audit/27_independent_exposure"
log using "$O/wcr/wcr_inputs.log", replace text
global trends alt_year rural_year pop_year
use "$O/v3_variants_wide.dta", clear
merge 1:1 pro_com using "$O/v4_variants_wide.dta", nogen
merge 1:1 pro_com using "$O/v5_variants_wide.dta", nogen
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
foreach v in 0 1 18 7 21 {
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
}
log close
