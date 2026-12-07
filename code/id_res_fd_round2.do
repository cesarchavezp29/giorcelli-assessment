* Round 2 for Bianchi, Giorcelli and Martino (EJ 2023). Plan: EJ2023_FD_plan.md, Addendum 2.
clear all
set more off
global D "D:/Giorcelli_Audit/06_FD/work/data"
global O "D:/Giorcelli_Audit/25_id_results"
log using "$O/id_res_fd_round2_main.log", replace text
tempname P
postfile `P' str24 test str40 outcome str90 spec double(b se p N ncl lo90 hi90) using "$O/id_res_fd_round2.dta", replace

* ---- R2-11: exact figure_a17.do panel A
use "$D/census_8mila.dta", clear
drop if capoluogo==1
global trends alt_year rural_year pop_year
foreach cl in pro_com cod_pro {
    reghdfe attivi_f layer1_matched_bomb_1951-layer1_matched_bomb_1981 layer1_matched_bomb_2001-layer1_matched_bomb_2011 if (layer1_matched_bomb==1 | layer1_matched_nobomb==1), absorb(region_year pro_com ${trends}) cluster(`cl')
    local tc = invttail(e(df_r), 0.05)
    foreach yr in 2001 2011 {
        local b = _b[layer1_matched_bomb_`yr']
        local se = _se[layer1_matched_bomb_`yr']
        post `P' ("R2-11") ("attivi_f") ("figure_a17.do panel A spec, cluster `cl', year `yr'") (`b') (`se') (2*ttail(e(df_r),abs(`b'/`se'))) (e(N)) (e(N_clust)) (`b'-`tc'*`se') (`b'+`tc'*`se')
    }
}

* ---- R2-13: decomposition of pooled vs event-study H3
keep if layer1_matched_bomb==1 | layer1_matched_nobomb==1
tab year
reghdfe attivi_f layer1_matched_bomb_1951-layer1_matched_bomb_1981 layer1_matched_bomb_2001-layer1_matched_bomb_2011, absorb(region_year pro_com ${trends}) cluster(pro_com)
lincom (layer1_matched_bomb_2001+layer1_matched_bomb_2011)/2 - (layer1_matched_bomb_1951+layer1_matched_bomb_1961+layer1_matched_bomb_1971+layer1_matched_bomb_1981)/5
post `P' ("R2-13") ("attivi_f") ("lincom mean(2001,2011) - mean(1951,61,71,81,91[=0])") (r(estimate)) (r(se)) (r(p)) (e(N)) (e(N_clust)) (.) (.)
lincom (layer1_matched_bomb_2001+layer1_matched_bomb_2011)/2 - (layer1_matched_bomb_1951+layer1_matched_bomb_1961)/2
post `P' ("R2-13") ("attivi_f") ("lincom mean(2001,2011) - mean(1951,1961)") (r(estimate)) (r(se)) (r(p)) (e(N)) (e(N_clust)) (.) (.)
lincom (layer1_matched_bomb_2001+layer1_matched_bomb_2011)/2 - (layer1_matched_bomb_1971+layer1_matched_bomb_1981)/3
post `P' ("R2-13") ("attivi_f") ("lincom mean(2001,2011) - mean(1971,1981,1991[=0])") (r(estimate)) (r(se)) (r(p)) (e(N)) (e(N_clust)) (.) (.)
lincom (layer1_matched_bomb_2001+layer1_matched_bomb_2011)/2 - layer1_matched_bomb_1981/2
post `P' ("R2-13") ("attivi_f") ("lincom mean(2001,2011) - mean(1981,1991[=0])") (r(estimate)) (r(se)) (r(p)) (e(N)) (e(N_clust)) (.) (.)
lincom (layer1_matched_bomb_2001+layer1_matched_bomb_2011)/2
post `P' ("R2-13") ("attivi_f") ("lincom mean(2001,2011) vs 1991 only") (r(estimate)) (r(se)) (r(p)) (e(N)) (e(N_clust)) (.) (.)
gen near_post = layer1_matched_bomb*(year>=2001)
reghdfe attivi_f near_post, absorb(region_year pro_com ${trends}) cluster(pro_com)
post `P' ("R2-13") ("attivi_f") ("pooled near_post (round 1)") (_b[near_post]) (_se[near_post]) (2*ttail(e(df_r),abs(_b[near_post]/_se[near_post]))) (e(N)) (e(N_clust)) (.) (.)
reghdfe attivi_f near_post if year>=1981, absorb(region_year pro_com ${trends}) cluster(pro_com)
post `P' ("R2-13") ("attivi_f") ("pooled near_post, years 1981-2011 only") (_b[near_post]) (_se[near_post]) (2*ttail(e(df_r),abs(_b[near_post]/_se[near_post]))) (e(N)) (e(N_clust)) (.) (.)

* ---- R2-12: inputs for the direct WCR (revenue, region clusters)
use "$D/balance_sheets.dta", clear
drop if capoluogo==1
keep if (layer1_matched_bomb==1 | layer1_matched_nobomb==1) & year<=2010
reghdfe rev_tributi_tot_cap layer1_match_post, absorb(region_year pro_com year alt_year rural_year pop_year) cluster(cod_reg)
post `P' ("R2-12") ("rev_tributi_tot_cap") ("reghdfe cl region (conventional)") (_b[layer1_match_post]) (_se[layer1_match_post]) (2*ttail(e(df_r),abs(_b[layer1_match_post]/_se[layer1_match_post]))) (e(N)) (e(N_clust)) (.) (.)
gen es = e(sample)
keep if es
reghdfe rev_tributi_tot_cap, absorb(region_year pro_com year alt_year rural_year pop_year) resid(ry)
reghdfe layer1_match_post, absorb(region_year pro_com year alt_year rural_year pop_year) resid(rx)
levelsof cod_reg, local(regs)
foreach g of local regs {
    gen double u_`g' = ry*(cod_reg==`g')
    reghdfe u_`g', absorb(region_year pro_com year alt_year rural_year pop_year) resid(Mu_`g')
    drop u_`g'
}
keep pro_com cod_reg ry rx Mu_*
export delimited using "$O/fd_wcr_inputs.csv", replace

postclose `P'
use "$O/id_res_fd_round2.dta", clear
export delimited using "$O/id_res_fd_round2.csv", replace
log close
