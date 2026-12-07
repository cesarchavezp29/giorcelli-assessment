* FD principal variants under province and region clustering (PLAN.md addendum 6)
clear all
set more off
global D "D:/Giorcelli_Audit/06_FD/work/data"
global O "D:/Giorcelli_Audit/27_independent_exposure"
log using "$O/v6_cluster.log", replace text
tempname P
postfile `P' int vid str12 outcome str8 term str10 cl double(b se p N ncl) using "$O/v6_cluster.dta", replace
global trends alt_year rural_year pop_year
use "$O/v3_variants_wide.dta", clear
merge 1:1 pro_com using "$O/v4_variants_wide.dta", nogen
merge 1:1 pro_com using "$O/v6_variants_wide.dta", nogen
capture merge 1:1 pro_com using "$O/v5_variants_wide.dta", nogen
tempfile W
save `W'
local vids 0 1 18 7 23 26
capture confirm variable role21
if _rc==0 local vids `vids' 21
foreach v of local vids {
    foreach cl in pro_com cod_pro cod_reg {
        use "$D/census_8mila.dta", clear
        drop if capoluogo==1
        merge m:1 pro_com using `W', keepusing(role`v') keep(match) nogen
        keep if role`v'<.
        foreach yr in 1951 1961 1971 1981 2001 2011 {
            gen tr_`yr' = role`v'*(year==`yr')
        }
        capture noisily reghdfe attivi_f tr_1951 tr_1961 tr_1971 tr_1981 tr_2001 tr_2011, absorb(region_year pro_com ${trends}) cluster(`cl')
        if _rc==0 {
            foreach yr in 2001 2011 {
                post `P' (`v') ("attivi_f") ("`yr'") ("`cl'") (_b[tr_`yr']) (_se[tr_`yr']) (2*ttail(e(df_r),abs(_b[tr_`yr']/_se[tr_`yr']))) (e(N)) (e(N_clust))
            }
        }
        use "$D/balance_sheets.dta", clear
        drop if capoluogo==1
        keep if year<=2010
        bysort year: egen postyr = max(layer1_match_post)
        merge m:1 pro_com using `W', keepusing(role`v') keep(match) nogen
        keep if role`v'<.
        gen tr_post = role`v'*postyr
        capture noisily reghdfe rev_tributi_tot_cap tr_post, absorb(region_year pro_com year ${trends}) cluster(`cl')
        if _rc==0 post `P' (`v') ("rev_tax") ("post") ("`cl'") (_b[tr_post]) (_se[tr_post]) (2*ttail(e(df_r),abs(_b[tr_post]/_se[tr_post]))) (e(N)) (e(N_clust))
        use "$D/census_asc.dta", clear
        drop if capoluogo==1
        bysort year: egen postyr = max(layer1_match_post)
        merge m:1 pro_com using `W', keepusing(role`v') keep(match) nogen
        keep if role`v'<.
        gen tr_post = role`v'*postyr
        capture noisily reghdfe iscritti_nido_2 tr_post, absorb(region_year pro_com year) cluster(`cl')
        if _rc==0 post `P' (`v') ("nursery") ("post") ("`cl'") (_b[tr_post]) (_se[tr_post]) (2*ttail(e(df_r),abs(_b[tr_post]/_se[tr_post]))) (e(N)) (e(N_clust))
    }
}
postclose `P'
use "$O/v6_cluster.dta", clear
export delimited using "$O/v6_cluster.csv", replace
log close
