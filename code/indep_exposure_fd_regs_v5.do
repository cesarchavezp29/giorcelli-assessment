* FD headline regressions with rebuilt treatment variants (27_independent_exposure/PLAN.md addendum 3)
clear all
set more off
global D "D:/Giorcelli_Audit/06_FD/work/data"
global O "D:/Giorcelli_Audit/27_independent_exposure"
log using "$O/v5_regs.log", replace text
tempname P
postfile `P' int vid str12 outcome str8 term double(b se p N ncl ntreat nctrl) using "$O/v5_regs.dta", replace
global trends alt_year rural_year pop_year

forvalues v = 21/22 {
    * ---- H3 women in the labour force (Figure 3 specification)
    use "$D/census_8mila.dta", clear
    drop if capoluogo==1
    merge m:1 pro_com using "$O/v5_variants_wide.dta", keepusing(role`v') keep(match) nogen
    keep if role`v'<.
    foreach yr in 1951 1961 1971 1981 2001 2011 {
        gen tr_`yr' = role`v'*(year==`yr')
    }
    capture noisily reghdfe attivi_f tr_1951 tr_1961 tr_1971 tr_1981 tr_2001 tr_2011, absorb(region_year pro_com ${trends}) cluster(pro_com)
    if _rc==0 {
        quietly count if role`v'==1 & year==1991 & e(sample)
        local nt = r(N)
        quietly count if role`v'==0 & year==1991 & e(sample)
        local nc = r(N)
        foreach yr in 1951 1961 1971 1981 2001 2011 {
            post `P' (`v') ("attivi_f") ("`yr'") (_b[tr_`yr']) (_se[tr_`yr']) (2*ttail(e(df_r),abs(_b[tr_`yr']/_se[tr_`yr']))) (e(N)) (e(N_clust)) (`nt') (`nc')
        }
        test tr_1951 tr_1961 tr_1971 tr_1981
        post `P' (`v') ("attivi_f") ("leads_p") (r(F)) (.) (r(p)) (e(N)) (e(N_clust)) (`nt') (`nc')
    }
    * ---- H1 local-tax revenue per capita (Table 5 A1)
    use "$D/balance_sheets.dta", clear
    drop if capoluogo==1
    keep if year<=2010
    bysort year: egen postyr = max(layer1_match_post)
    merge m:1 pro_com using "$O/v5_variants_wide.dta", keepusing(role`v') keep(match) nogen
    keep if role`v'<.
    gen tr_post = role`v'*postyr
    capture noisily reghdfe rev_tributi_tot_cap tr_post, absorb(region_year pro_com year ${trends}) cluster(pro_com)
    if _rc==0 post `P' (`v') ("rev_tax") ("post") (_b[tr_post]) (_se[tr_post]) (2*ttail(e(df_r),abs(_b[tr_post]/_se[tr_post]))) (e(N)) (e(N_clust)) (.) (.)
    * ---- H2 nursery pupils (Table 5 B1)
    use "$D/census_asc.dta", clear
    drop if capoluogo==1
    bysort year: egen postyr = max(layer1_match_post)
    merge m:1 pro_com using "$O/v5_variants_wide.dta", keepusing(role`v') keep(match) nogen
    keep if role`v'<.
    gen tr_post = role`v'*postyr
    capture noisily reghdfe iscritti_nido_2 tr_post, absorb(region_year pro_com year) cluster(pro_com)
    if _rc==0 post `P' (`v') ("nursery") ("post") (_b[tr_post]) (_se[tr_post]) (2*ttail(e(df_r),abs(_b[tr_post]/_se[tr_post]))) (e(N)) (e(N_clust)) (.) (.)
}
postclose `P'
use "$O/v5_regs.dta", clear
export delimited using "$O/v5_regs.csv", replace
log close
