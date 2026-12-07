* PLAN.md addendum 9, N1: nursery pupils per child
clear all
set more off
global D "D:/Giorcelli_Audit/06_FD/work/data"
global O "D:/Giorcelli_Audit/27_independent_exposure"
log using "$O/v9_nursery.log", replace text
tempname P
postfile `P' int vid str14 outcome str8 spec double(b se p N ncl ymean) using "$O/v9_nursery.dta", replace
use "$O/v3_variants_wide.dta", clear
merge 1:1 pro_com using "$O/v4_variants_wide.dta", nogen
tempfile W
save `W'
import delimited using "$O/v9_under5_pkg.csv", clear
tempfile U5
save `U5'
use "$O/pop1936_pkg.dta", clear
gen lpop36 = ln(pop1936)
tempfile S
save `S'
foreach v in 0 18 {
    use "$D/census_asc.dta", clear
    drop if capoluogo==1
    keep if year>=1991
    bysort year: egen postyr = max(layer1_match_post)
    merge m:1 pro_com using `W', keepusing(role`v') keep(match) nogen
    merge m:1 pro_com using `U5', keep(master match) nogen
    merge m:1 pro_com using `S', keep(master match) nogen
    keep if role`v'<.
    gen tr_post = role`v'*postyr
    bysort pro_com: egen u3_91 = max(cond(year==1991, sotto_3, .))
    gen count = iscritti_nido_2
    gen rate_u3fix = 100*iscritti_nido_2/u3_91
    gen rate_u5off = 100*iscritti_nido_2/under5_1991
    gen rate_u3cont = 100*iscritti_nido_2/sotto_3
    gen any = iscritti_nido_2>0 if iscritti_nido_2<.
    foreach y in count rate_u3fix rate_u5off rate_u3cont any {
        capture noisily reghdfe `y' tr_post, absorb(region_year pro_com year) cluster(pro_com)
        if _rc==0 {
            quietly summarize `y' if e(sample) & year==1991
            post `P' (`v') ("`y'") ("base") (_b[tr_post]) (_se[tr_post]) (2*ttail(e(df_r),abs(_b[tr_post]/_se[tr_post]))) (e(N)) (e(N_clust)) (r(mean))
        }
        capture noisily reghdfe `y' tr_post if lpop36<., absorb(region_year pro_com year) cluster(pro_com)
        if _rc==0 {
            quietly summarize `y' if e(sample) & year==1991
            post `P' (`v') ("`y'") ("s36base") (_b[tr_post]) (_se[tr_post]) (2*ttail(e(df_r),abs(_b[tr_post]/_se[tr_post]))) (e(N)) (e(N_clust)) (r(mean))
        }
        capture noisily reghdfe `y' tr_post, absorb(region_year pro_com year i.year#c.lpop36) cluster(pro_com)
        if _rc==0 {
            quietly summarize `y' if e(sample) & year==1991
            post `P' (`v') ("`y'") ("s36lpop") (_b[tr_post]) (_se[tr_post]) (2*ttail(e(df_r),abs(_b[tr_post]/_se[tr_post]))) (e(N)) (e(N_clust)) (r(mean))
        }
    }
}
postclose `P'
use "$O/v9_nursery.dta", clear
export delimited using "$O/v9_nursery.csv", replace
log close
