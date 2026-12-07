* FD headline regressions with flexible size-by-year controls (PLAN.md addendum 7, post hoc)
clear all
set more off
global D "D:/Giorcelli_Audit/06_FD/work/data"
global O "D:/Giorcelli_Audit/27_independent_exposure"
log using "$O/v7_size.log", replace text
tempname P
postfile `P' int vid str12 outcome str8 term str24 spec double(b se p N ncl) using "$O/v7_size.dta", replace
global trends alt_year rural_year pop_year
use "$O/v3_variants_wide.dta", clear
merge 1:1 pro_com using "$O/v4_variants_wide.dta", nogen
tempfile W
save `W'
use "$D/census_8mila.dta", clear
keep if year==1991
keep pro_com pop_residente
gen lpop91 = ln(pop_residente)
xtile q91 = pop_residente, nq(5)
xtile d91 = pop_residente, nq(10)
tempfile S
save `S'
foreach v in 0 18 {
  foreach spec in base lpop quint decile {
    if "`spec'"=="base" local ab
    if "`spec'"=="lpop" local ab i.year#c.lpop91
    if "`spec'"=="quint" local ab i.year#i.q91
    if "`spec'"=="decile" local ab i.year#i.d91
    use "$D/census_8mila.dta", clear
    drop if capoluogo==1
    merge m:1 pro_com using `W', keepusing(role`v') keep(match) nogen
    merge m:1 pro_com using `S', keep(match) nogen
    keep if role`v'<.
    foreach yr in 1951 1961 1971 1981 2001 2011 {
        gen tr_`yr' = role`v'*(year==`yr')
    }
    reghdfe attivi_f tr_1951 tr_1961 tr_1971 tr_1981 tr_2001 tr_2011, absorb(region_year pro_com ${trends} `ab') cluster(pro_com)
    foreach yr in 2001 2011 {
        post `P' (`v') ("attivi_f") ("`yr'") ("`spec'") (_b[tr_`yr']) (_se[tr_`yr']) (2*ttail(e(df_r),abs(_b[tr_`yr']/_se[tr_`yr']))) (e(N)) (e(N_clust))
    }
    use "$D/balance_sheets.dta", clear
    drop if capoluogo==1
    keep if year<=2010
    bysort year: egen postyr = max(layer1_match_post)
    merge m:1 pro_com using `W', keepusing(role`v') keep(match) nogen
    merge m:1 pro_com using `S', keep(match) nogen
    keep if role`v'<.
    gen tr_post = role`v'*postyr
    reghdfe rev_tributi_tot_cap tr_post, absorb(region_year pro_com year ${trends} `ab') cluster(pro_com)
    post `P' (`v') ("rev_tax") ("post") ("`spec'") (_b[tr_post]) (_se[tr_post]) (2*ttail(e(df_r),abs(_b[tr_post]/_se[tr_post]))) (e(N)) (e(N_clust))
    use "$D/census_asc.dta", clear
    drop if capoluogo==1
    bysort year: egen postyr = max(layer1_match_post)
    merge m:1 pro_com using `W', keepusing(role`v') keep(match) nogen
    merge m:1 pro_com using `S', keep(match) nogen
    keep if role`v'<.
    gen tr_post = role`v'*postyr
    reghdfe iscritti_nido_2 tr_post, absorb(region_year pro_com year `ab') cluster(pro_com)
    post `P' (`v') ("nursery") ("post") ("`spec'") (_b[tr_post]) (_se[tr_post]) (2*ttail(e(df_r),abs(_b[tr_post]/_se[tr_post]))) (e(N)) (e(N_clust))
  }
}
postclose `P'
use "$O/v7_size.dta", clear
export delimited using "$O/v7_size.csv", replace
log close
