* Identification and results tests for Bianchi and Giorcelli (JEH 2023), Marshall Plan in Italy
* Plan: D:/Giorcelli_Audit/25_id_results/JEH2023_Marshall_plan.md (written before this file)
* Reads the openICPSR 167821 package without modifying it.
clear all
set more off
set seed 12345
global D "D:/Giorcelli_Audit/downloads/pkg_marshall/x/ICPSR_167821-V1.1"
global O "D:/Giorcelli_Audit/25_id_results"
log using "$O/id_res_mp_main.log", replace text

#delim ;
global trends densitaabPerkm2_trend* employment_rate_trend* potenza_cv_trend*
share_industria_trend* share_agricoltura_trend* tot_mf_dead_cap_trend*;
#delim cr

tempname P
postfile `P' str20 test str40 outcome str70 spec double(b se p N ncl F pboot) using "$O/id_res_mp_results.dta", replace

capture program drop postit
program define postit
    args P test outcome spec var
    local b = _b[`var']
    local se = _se[`var']
    local df = e(df_r)
    if "`df'"=="" | "`df'"=="." local p = 2*normal(-abs(`b'/`se'))
    else local p = 2*ttail(`df', abs(`b'/`se'))
    local nc = e(N_clust)
    if "`nc'"=="" local nc = .
    local F = e(widstat)
    if "`F'"=="" local F = .
    post `P' ("`test'") ("`outcome'") ("`spec'") (`b') (`se') (`p') (e(N)) (`nc') (`F') (.)
    di as result "POST `test' | `outcome' | `spec' | b=" %12.4f `b' " se=" %12.4f `se' " p=" %6.4f `p' " N=" e(N) " ncl=" `nc' " F=" `F'
end

* province-level auxiliaries
use "$D/pre_prov.dta", clear
keep prov_num reg_num real_above_gothic real_above_gustav keep_regione_2 tonnage_prov_best
gsort -tonnage_prov_best
gen rank_bomb = sum(keep_regione_2==1) if keep_regione_2==1
gen top5 = rank_bomb<=5
list prov_num tonnage_prov_best if top5==1
keep prov_num reg_num real_above_gothic real_above_gustav top5
rename reg_num reg_aux
tempfile aux
save `aux'

*************************************************************************
* AGRICULTURE (data_plots.dta), H1 = wheat and corn
*************************************************************************
use "$D/data_plots.dta", clear
* Round 4 correction: data_plots.dta has its own province codes; provincial variables attached via the agri link (indep_mp_agri_link.py)
preserve
import delimited using "D:/Giorcelli_Audit/27_independent_exposure/marshall/thor_by_agri_code.csv", clear
keep agri_code prov_num
drop if missing(prov_num)
rename (agri_code prov_num) (agri_code_l pnum_l)
tempfile agl
save `agl'
restore
rename prov_num agri_code_l
merge m:1 agri_code_l using `agl', keep(master match) nogen
rename pnum_l prov_num
capture drop reg_aux
merge m:1 prov_num using `aux', keep(master match) nogen
drop prov_num
rename agri_code_l prov_num
replace top5 = 0 if top5==.
gen gustav_post = real_above_gustav*post
gen gothic_post = real_above_gothic*post

* ---- reproduction of Table 6 col 1
local s "keep_regione_2==1 & year>=1937 & year<1970"
reghdfe produzione_due tonnage_prov_best_post ${trends} if `s', absorb(prov_num reg_year year) cluster(prov_num)
postit `P' "H1-repro" "produzione_due" "RF Table 6 B1 (published 71.220/25.453)" tonnage_prov_best_post
ivreghdfe produzione_due ${trends} (rec_grants_mil_post = tonnage_prov_best_post) if `s', absorb(prov_num reg_year year) cluster(prov_num)
postit `P' "H1-repro" "produzione_due" "IV Table 6 C1 (published 9445.833/3673.788 F36.01)" rec_grants_mil_post

* ---- MP-ID1: reduced-form event study, 1937 omitted, 1963 dropped as in Fig 2
forvalues y = 1938/1969 {
    gen bx_`y' = tonnage_prov_best*(year==`y')
}
foreach dv in produzione_due vino uva trattrici {
    reghdfe `dv' bx_1938-bx_1969 ${trends} if `s' & year!=1963, absorb(prov_num reg_year year) cluster(prov_num)
    local N = e(N)
    local nc = e(N_clust)
    testparm bx_1938-bx_1950
    post `P' ("MP-ID1") ("`dv'") ("joint 1938-1950 (pre-ERP) F") (r(F)) (.) (r(p)) (`N') (`nc') (r(df)) (.)
    di as result "POST MP-ID1 `dv' joint 1938-50 F=" r(F) " p=" r(p) " df=" r(df)
    testparm bx_1945-bx_1950
    post `P' ("MP-ID1") ("`dv'") ("joint 1945-1950 (post-war pre-ERP) F") (r(F)) (.) (r(p)) (`N') (`nc') (r(df)) (.)
    di as result "POST MP-ID1 `dv' joint 1945-50 F=" r(F) " p=" r(p)
    testparm bx_1952-bx_1969
    post `P' ("MP-ID1") ("`dv'") ("joint 1952-1969 (post) F") (r(F)) (.) (r(p)) (`N') (`nc') (r(df)) (.)
    di as result "POST MP-ID1 `dv' joint 1952-69 F=" r(F) " p=" r(p)
    foreach y in 1938 1939 1940 1942 1944 1945 1946 1947 1948 1949 1950 1952 1955 1960 1965 {
        capture postit `P' "MP-ID1" "`dv'" "event `y' (x1681 = 1 SD)" bx_`y'
    }
}
drop bx_*

* ---- MP-ID2: longer prewar trend (data not used in Table 5)
gen pre_trend = year-1936
gen pre_trend_ton = pre_trend*tonnage_prov_best
foreach dv in produzione_due vino uva {
    if "`dv'"=="produzione_due" local y0 1929
    else local y0 1936
    reg `dv' tonnage_prov_best pre_trend pre_trend_ton if keep_regione_2==1 & year>=1937 & year<=1939, cluster(prov_num)
    postit `P' "MP-ID2" "`dv'" "Table 5 A repro 1937-39" pre_trend_ton
    reg `dv' tonnage_prov_best pre_trend pre_trend_ton if keep_regione_2==1 & year>=`y0' & year<=1939, cluster(prov_num)
    postit `P' "MP-ID2" "`dv'" "Table 5 A spec `y0'-1939" pre_trend_ton
    reghdfe `dv' pre_trend_ton if keep_regione_2==1 & year>=`y0' & year<=1939, absorb(prov_num year) cluster(prov_num)
    postit `P' "MP-ID2" "`dv'" "prov+year FE `y0'-1939" pre_trend_ton
}

* ---- MP-ID4: first stage, region clustering, front-line controls (H1)
reghdfe rec_grants_mil_post tonnage_prov_best_post ${trends} if `s' & produzione_due<., absorb(prov_num reg_year year) cluster(prov_num)
postit `P' "MP-ID4" "first stage (wheat sample)" "cl province" tonnage_prov_best_post
ivreghdfe produzione_due ${trends} (rec_grants_mil_post = tonnage_prov_best_post) if `s', absorb(prov_num reg_year year) cluster(reg_num)
postit `P' "MP-ID4" "produzione_due" "IV cl region (KP F)" rec_grants_mil_post
reghdfe produzione_due tonnage_prov_best_post gustav_post gothic_post ${trends} if `s', absorb(prov_num reg_year year) cluster(prov_num)
postit `P' "MP-ID4" "produzione_due" "RF + Gustav/Gothic x post" tonnage_prov_best_post
ivreghdfe produzione_due gustav_post gothic_post ${trends} (rec_grants_mil_post = tonnage_prov_best_post) if `s', absorb(prov_num reg_year year) cluster(prov_num)
postit `P' "MP-ID4" "produzione_due" "IV + Gustav/Gothic x post" rec_grants_mil_post

* ---- MP-RES1: region clustering + wild cluster bootstrap (RF = AR test)
reghdfe produzione_due tonnage_prov_best_post ${trends} if `s', absorb(prov_num reg_year year) cluster(reg_num)
postit `P' "MP-RES1" "produzione_due" "RF cl region" tonnage_prov_best_post
areg produzione_due tonnage_prov_best_post ${trends} i.reg_year if `s', absorb(prov_num) cluster(reg_num)
postit `P' "MP-RES1" "produzione_due" "RF areg check cl region" tonnage_prov_best_post
boottest tonnage_prov_best_post, cluster(reg_num) weight(webb) reps(9999) nograph seed(12345)
post `P' ("MP-RES1") ("produzione_due") ("RF region WCR Webb p") (.) (.) (.) (.) (.) (.) (r(p))
di as result "POST MP-RES1 produzione_due WCR p=" r(p)

* ---- MP-RES2: leave-one-region-out and top-5 bombed
levelsof reg_num if `s', local(regs)
foreach r of local regs {
    quietly reghdfe produzione_due tonnage_prov_best_post ${trends} if `s' & reg_num!=`r', absorb(prov_num reg_year year) cluster(prov_num)
    postit `P' "MP-RES2-LORO" "produzione_due RF" "drop region `r'" tonnage_prov_best_post
    quietly ivreghdfe produzione_due ${trends} (rec_grants_mil_post = tonnage_prov_best_post) if `s' & reg_num!=`r', absorb(prov_num reg_year year) cluster(prov_num)
    postit `P' "MP-RES2-LORO" "produzione_due IV" "drop region `r'" rec_grants_mil_post
}
reghdfe produzione_due tonnage_prov_best_post ${trends} if `s' & top5==0, absorb(prov_num reg_year year) cluster(prov_num)
postit `P' "MP-RES2" "produzione_due" "RF drop 5 most-bombed" tonnage_prov_best_post
ivreghdfe produzione_due ${trends} (rec_grants_mil_post = tonnage_prov_best_post) if `s' & top5==0, absorb(prov_num reg_year year) cluster(prov_num)
postit `P' "MP-RES2" "produzione_due" "IV drop 5 most-bombed" rec_grants_mil_post

* ---- MP-RES3: alternative instruments, Sicily/Sardinia, FE only
foreach z in tonnage_prov_best_vero_post tonnage_prov_lax_post {
    reghdfe produzione_due `z' ${trends} if `s', absorb(prov_num reg_year year) cluster(prov_num)
    postit `P' "MP-RES3" "produzione_due" "RF instrument `z'" `z'
    ivreghdfe produzione_due ${trends} (rec_grants_mil_post = `z') if `s', absorb(prov_num reg_year year) cluster(prov_num)
    postit `P' "MP-RES3" "produzione_due" "IV instrument `z'" rec_grants_mil_post
}
reghdfe produzione_due tonnage_prov_best_post ${trends} if year>=1937 & year<1970, absorb(prov_num reg_year year) cluster(prov_num)
postit `P' "MP-RES3" "produzione_due" "RF incl Sicily+Sardinia" tonnage_prov_best_post
ivreghdfe produzione_due ${trends} (rec_grants_mil_post = tonnage_prov_best_post) if year>=1937 & year<1970, absorb(prov_num reg_year year) cluster(prov_num)
postit `P' "MP-RES3" "produzione_due" "IV incl Sicily+Sardinia" rec_grants_mil_post
reghdfe produzione_due tonnage_prov_best_post if `s', absorb(prov_num reg_year year) cluster(prov_num)
postit `P' "MP-RES3" "produzione_due" "RF FE only, no trend controls" tonnage_prov_best_post
ivreghdfe produzione_due (rec_grants_mil_post = tonnage_prov_best_post) if `s', absorb(prov_num reg_year year) cluster(prov_num)
postit `P' "MP-RES3" "produzione_due" "IV FE only, no trend controls" rec_grants_mil_post

*************************************************************************
* INDUSTRY (data_ind_year.dta), H2 = industrial workers (tot_ad)
*************************************************************************
use "$D/data_ind_year.dta", clear
merge m:1 prov_num using `aux', keep(master match) nogen
replace top5 = 0 if top5==.
gen reg_num = reg_aux
gen post = year>=1952
gen gustav_post = real_above_gustav*post
gen gothic_post = real_above_gothic*post
local s "keep_industry_3==1 & keep_regione_2==1"
local a "prov_num reg_year year ind_num"

reghdfe tot_ad tonnage_prov_best_post ${trends} if `s', absorb(`a') cluster(prov_num)
postit `P' "H2-repro" "tot_ad" "RF Table 7 B4 (published 0.640/0.202)" tonnage_prov_best_post
ivreghdfe tot_ad ${trends} (rec_grants_mil_post = tonnage_prov_best_post) if `s', absorb(`a') cluster(prov_num)
postit `P' "H2-repro" "tot_ad" "IV Table 7 C4 (published 83.551/28.260 F47.05)" rec_grants_mil_post
reghdfe tot_es tonnage_prov_best_post ${trends} if `s', absorb(`a') cluster(prov_num)
postit `P' "H2-repro" "tot_es" "RF Table 7 B1 (published 0.054/0.025)" tonnage_prov_best_post

* ---- MP-ID3: industrial pre-trend and 1951 lead (1937 omitted)
gen b1927 = tonnage_prov_best*(year==1927)
gen b1951 = tonnage_prov_best*(year==1951)
gen bpost61 = tonnage_prov_best*(year>=1961)
foreach dv in tot_es tot_ad {
    reghdfe `dv' b1927 b1951 bpost61 ${trends} if `s', absorb(`a') cluster(prov_num)
    postit `P' "MP-ID3" "`dv'" "bombs x 1927 (1937 omitted)" b1927
    postit `P' "MP-ID3" "`dv'" "bombs x 1951 (1937 omitted)" b1951
    postit `P' "MP-ID3" "`dv'" "bombs x 1961+ (1937 omitted)" bpost61
}
preserve
keep if `s' & inlist(year,1927,1937)
keep prov_num ind_num year tot_es tot_ad tonnage_prov_best reg_num
reshape wide tot_es tot_ad, i(prov_num ind_num) j(year)
gen d_es = tot_es1937 - tot_es1927
gen d_ad = tot_ad1937 - tot_ad1927
foreach dv in d_es d_ad {
    reghdfe `dv' tonnage_prov_best, absorb(reg_num ind_num) cluster(prov_num)
    postit `P' "MP-ID3" "`dv'" "change 1927-37 on bombs, region+industry FE" tonnage_prov_best
}
restore

* ---- MP-ID4 (H2)
ivreghdfe tot_ad ${trends} (rec_grants_mil_post = tonnage_prov_best_post) if `s', absorb(`a') cluster(reg_num)
postit `P' "MP-ID4" "tot_ad" "IV cl region (KP F)" rec_grants_mil_post
reghdfe tot_ad tonnage_prov_best_post gustav_post gothic_post ${trends} if `s', absorb(`a') cluster(prov_num)
postit `P' "MP-ID4" "tot_ad" "RF + Gustav/Gothic x post" tonnage_prov_best_post
ivreghdfe tot_ad gustav_post gothic_post ${trends} (rec_grants_mil_post = tonnage_prov_best_post) if `s', absorb(`a') cluster(prov_num)
postit `P' "MP-ID4" "tot_ad" "IV + Gustav/Gothic x post" rec_grants_mil_post

* ---- MP-RES1 (H2)
reghdfe tot_ad tonnage_prov_best_post ${trends} if `s', absorb(`a') cluster(reg_num)
postit `P' "MP-RES1" "tot_ad" "RF cl region" tonnage_prov_best_post
areg tot_ad tonnage_prov_best_post ${trends} i.reg_year i.ind_num if `s', absorb(prov_num) cluster(reg_num)
postit `P' "MP-RES1" "tot_ad" "RF areg check cl region" tonnage_prov_best_post
boottest tonnage_prov_best_post, cluster(reg_num) weight(webb) reps(9999) nograph seed(12345)
post `P' ("MP-RES1") ("tot_ad") ("RF region WCR Webb p") (.) (.) (.) (.) (.) (.) (r(p))
di as result "POST MP-RES1 tot_ad WCR p=" r(p)

* ---- MP-RES2 (H2)
levelsof reg_num if `s', local(regs)
foreach r of local regs {
    quietly reghdfe tot_ad tonnage_prov_best_post ${trends} if `s' & reg_num!=`r', absorb(`a') cluster(prov_num)
    postit `P' "MP-RES2-LORO" "tot_ad RF" "drop region `r'" tonnage_prov_best_post
    quietly ivreghdfe tot_ad ${trends} (rec_grants_mil_post = tonnage_prov_best_post) if `s' & reg_num!=`r', absorb(`a') cluster(prov_num)
    postit `P' "MP-RES2-LORO" "tot_ad IV" "drop region `r'" rec_grants_mil_post
}
reghdfe tot_ad tonnage_prov_best_post ${trends} if `s' & top5==0, absorb(`a') cluster(prov_num)
postit `P' "MP-RES2" "tot_ad" "RF drop 5 most-bombed" tonnage_prov_best_post
ivreghdfe tot_ad ${trends} (rec_grants_mil_post = tonnage_prov_best_post) if `s' & top5==0, absorb(`a') cluster(prov_num)
postit `P' "MP-RES2" "tot_ad" "IV drop 5 most-bombed" rec_grants_mil_post

* ---- MP-RES3 (H2)
foreach z in tonnage_prov_best_vero_post tonnage_prov_lax_post {
    reghdfe tot_ad `z' ${trends} if `s', absorb(`a') cluster(prov_num)
    postit `P' "MP-RES3" "tot_ad" "RF instrument `z'" `z'
    ivreghdfe tot_ad ${trends} (rec_grants_mil_post = `z') if `s', absorb(`a') cluster(prov_num)
    postit `P' "MP-RES3" "tot_ad" "IV instrument `z'" rec_grants_mil_post
}
reghdfe tot_ad tonnage_prov_best_post ${trends} if keep_industry_3==1, absorb(`a') cluster(prov_num)
postit `P' "MP-RES3" "tot_ad" "RF incl Sicily+Sardinia" tonnage_prov_best_post
ivreghdfe tot_ad ${trends} (rec_grants_mil_post = tonnage_prov_best_post) if keep_industry_3==1, absorb(`a') cluster(prov_num)
postit `P' "MP-RES3" "tot_ad" "IV incl Sicily+Sardinia" rec_grants_mil_post
reghdfe tot_ad tonnage_prov_best_post if `s', absorb(`a') cluster(prov_num)
postit `P' "MP-RES3" "tot_ad" "RF FE only, no trend controls" tonnage_prov_best_post
ivreghdfe tot_ad (rec_grants_mil_post = tonnage_prov_best_post) if `s', absorb(`a') cluster(prov_num)
postit `P' "MP-RES3" "tot_ad" "IV FE only, no trend controls" rec_grants_mil_post

postclose `P'
use "$O/id_res_mp_results.dta", clear
export delimited using "$O/id_res_mp_results.csv", replace
log close
