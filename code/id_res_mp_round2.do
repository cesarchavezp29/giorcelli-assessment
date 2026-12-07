* Round 2 for Bianchi and Giorcelli (JEH 2023). Plan: JEH2023_Marshall_plan.md, Addendum 2.
clear all
set more off
global D "D:/Giorcelli_Audit/downloads/pkg_marshall/x/ICPSR_167821-V1.1"
global O "D:/Giorcelli_Audit/25_id_results"
log using "$O/id_res_mp_round2_main.log", replace text
#delim ;
global trends densitaabPerkm2_trend* employment_rate_trend* potenza_cv_trend*
share_industria_trend* share_agricoltura_trend* tot_mf_dead_cap_trend*;
#delim cr
capture mkdir "$O/ar_inputs"
tempname P
postfile `P' str24 test str40 outcome str90 spec double(b se p N ncl F pboot) str244 note using "$O/id_res_mp_round2.dta", replace

use "$D/pre_prov.dta", clear
keep prov_num real_above_gothic real_above_gustav densitaabPerkm2 employment_rate potenza_cv share_industria share_agricoltura reg_num
rename reg_num reg_aux
tempfile aux
save `aux'

* ===================== AGRICULTURE =====================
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
merge m:1 prov_num using `aux', keep(master match) nogen keepusing(real_above_gothic real_above_gustav)
drop prov_num
rename agri_code_l prov_num
gen gustav_post = real_above_gustav*post
gen gothic_post = real_above_gothic*post
* global top five (provincial 14, 68, 90, 34, 16) = agricultural codes 14, 70, 92, 36, 17
gen top5g = inlist(prov_num,14,70,92,36,17)
forvalues y = 1938/1969 {
    gen bx_`y' = tonnage_prov_best*(year==`y')
}
local s "keep_regione_2==1 & year>=1937 & year<1970"

* ---- R2-1 / R2-2: identical-regression lead tests
foreach dv in produzione_due vino uva trattrici {
    reghdfe `dv' bx_1938-bx_1969 ${trends} if `s' & year!=1963, absorb(prov_num reg_year year) cluster(prov_num)
    capture drop es
    gen es = e(sample)
    local Nh = e(N)
    local Gh = e(N_clust)
    matrix bh = e(b)
    local all ""
    local early ""
    local late ""
    forvalues y = 1938/1950 {
        if _se[bx_`y'] != 0 {
            local all "`all' bx_`y'"
            if `y' <= 1943 local early "`early' bx_`y'"
            if `y' >= 1945 local late "`late' bx_`y'"
        }
    }
    testparm `all'
    post `P' ("R2-1") ("`dv'") ("reghdfe cluster-Wald, leads 1938-1950") (r(F)) (.) (r(p)) (`Nh') (`Gh') (r(df)) (.) ("`all'")
    testparm `early'
    post `P' ("R2-2") ("`dv'") ("reghdfe cluster-Wald, leads 1938-1943") (r(F)) (.) (r(p)) (`Nh') (`Gh') (r(df)) (.) ("`early'")
    areg `dv' bx_1938-bx_1969 ${trends} i.reg_year if es, absorb(prov_num) cluster(prov_num)
    local maxd = 0
    forvalues y = 1938/1969 {
        local j = colnumb(bh,"bx_`y'")
        if `j' < . {
            local d = abs(_b[bx_`y'] - bh[1,`j'])
            if `d' > `maxd' local maxd = `d'
        }
    }
    post `P' ("R2-1") ("`dv'") ("areg on frozen sample: N, clusters, max abs diff of bx coefs vs reghdfe") (`maxd') (.) (.) (e(N)) (e(N_clust)) (.) (.) ("")
    di as result "CHECK `dv' areg N=" e(N) " G=" e(N_clust) " maxdiff=" `maxd'
    testparm `all'
    post `P' ("R2-1") ("`dv'") ("areg cluster-Wald, leads 1938-1950") (r(F)) (.) (r(p)) (e(N)) (e(N_clust)) (r(df)) (.) ("`all'")
    boottest `all', cluster(prov_num) weight(webb) reps(9999) nograph seed(12345)
    post `P' ("R2-1") ("`dv'") ("WCR Webb 9999, leads 1938-1950") (r(F)) (.) (.) (e(N)) (e(N_clust)) (r(df)) (r(p)) ("`all'")
    di as result "BOOT `dv' all p=" r(p)
    testparm `early'
    post `P' ("R2-2") ("`dv'") ("areg cluster-Wald, leads 1938-1943") (r(F)) (.) (r(p)) (e(N)) (e(N_clust)) (r(df)) (.) ("`early'")
    boottest `early', cluster(prov_num) weight(webb) reps(9999) nograph seed(12345)
    post `P' ("R2-2") ("`dv'") ("WCR Webb 9999, leads 1938-1943") (r(F)) (.) (.) (e(N)) (e(N_clust)) (r(df)) (r(p)) ("`early'")
    di as result "BOOT `dv' early p=" r(p)
    testparm `late'
    post `P' ("R2-1b") ("`dv'") ("areg cluster-Wald, leads 1945-1950") (r(F)) (.) (r(p)) (e(N)) (e(N_clust)) (r(df)) (.) ("`late'")
    boottest `late', cluster(prov_num) weight(webb) reps(9999) nograph seed(12345)
    post `P' ("R2-1b") ("`dv'") ("WCR Webb 9999, leads 1945-1950") (r(F)) (.) (.) (e(N)) (e(N_clust)) (r(df)) (r(p)) ("`late'")
}

* ---- R2-3: region WCR on frozen sample (wheat RF)
reghdfe produzione_due tonnage_prov_best_post ${trends} if `s', absorb(prov_num reg_year year) cluster(reg_num)
capture drop es
gen es = e(sample)
local bh = _b[tonnage_prov_best_post]
post `P' ("R2-3") ("produzione_due") ("reghdfe RF cl region") (_b[tonnage_prov_best_post]) (_se[tonnage_prov_best_post]) (2*ttail(e(df_r),abs(_b[tonnage_prov_best_post]/_se[tonnage_prov_best_post]))) (e(N)) (e(N_clust)) (.) (.) ("")
areg produzione_due tonnage_prov_best_post ${trends} i.reg_year if es, absorb(prov_num) cluster(reg_num)
post `P' ("R2-3") ("produzione_due") ("areg on frozen sample cl region (b must equal reghdfe)") (_b[tonnage_prov_best_post]) (_se[tonnage_prov_best_post]) (2*ttail(e(df_r),abs(_b[tonnage_prov_best_post]/_se[tonnage_prov_best_post]))) (e(N)) (e(N_clust)) (.) (.) ("reghdfe b = `bh'")
boottest tonnage_prov_best_post, cluster(reg_num) weight(webb) reps(9999) nograph seed(12345)
post `P' ("R2-3") ("produzione_due") ("WCR Webb 9999 region, frozen sample") (.) (.) (.) (e(N)) (e(N_clust)) (.) (r(p)) ("")
di as result "BOOT wheat region p=" r(p)

* ---- R2-4: baseline on the front-line sample
gen frontok = gustav_post<. & gothic_post<.
reghdfe produzione_due tonnage_prov_best_post ${trends} if `s' & frontok, absorb(prov_num reg_year year) cluster(prov_num)
post `P' ("R2-4") ("produzione_due") ("RF baseline controls, front-line sample") (_b[tonnage_prov_best_post]) (_se[tonnage_prov_best_post]) (2*ttail(e(df_r),abs(_b[tonnage_prov_best_post]/_se[tonnage_prov_best_post]))) (e(N)) (e(N_clust)) (.) (.) ("")
ivreghdfe produzione_due ${trends} (rec_grants_mil_post = tonnage_prov_best_post) if `s' & frontok, absorb(prov_num reg_year year) cluster(prov_num)
post `P' ("R2-4") ("produzione_due") ("IV baseline controls, front-line sample") (_b[rec_grants_mil_post]) (_se[rec_grants_mil_post]) (2*ttail(e(df_r),abs(_b[rec_grants_mil_post]/_se[rec_grants_mil_post]))) (e(N)) (e(N_clust)) (e(widstat)) (.) ("")
levelsof prov_num if `s' & !frontok & produzione_due<., local(miss)
post `P' ("R2-4") ("produzione_due") ("provinces without front-line data") (.) (.) (.) (.) (.) (.) (.) ("`miss'")

* ---- R2-5 and R2-6 inputs (agriculture)
capture program drop export_ar
program define export_ar
    args Y Z absvars tag cond
    * cond is the sample condition; IV first to fix the sample
    ivreghdfe `Y' ${trends} (rec_grants_mil_post = `Z') if `cond', absorb(`absvars') cluster(prov_num)
    capture drop es
    gen es = e(sample)
    local bIV = _b[rec_grants_mil_post]
    local F = e(widstat)
    reghdfe `Y' `Z' ${trends} if es, absorb(`absvars') cluster(prov_num)
    local tRF = _b[`Z']/_se[`Z']
    local G = e(N_clust)
    local N = e(N)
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
    di as result "AR `tag' N=`N' G=`G' bIV=`bIV' tRF=`tRF' F=`F'"
end

local s2 "keep_regione_2==1 & year>=1937 & year<1970"
ivreghdfe produzione_due ${trends} (rec_grants_mil_post = tonnage_prov_best_post) if `s2', absorb(prov_num reg_year year) cluster(prov_num)
capture drop es
gen es = e(sample)
levelsof prov_num if es & top5g, local(inS)
post `P' ("R2-5") ("produzione_due") ("global top-5 codes present in baseline e(sample)") (.) (.) (.) (e(N)) (e(N_clust)) (.) (.) ("`inS'")
* within-sample top five
preserve
keep if es
bysort prov_num: keep if _n==1
gsort -tonnage_prov_best
keep in 1/5
levelsof prov_num, local(top5w_agri)
list prov_num tonnage_prov_best
restore
gen top5w = 0
foreach c of local top5w_agri {
    replace top5w = 1 if prov_num==`c'
}
post `P' ("R2-5") ("produzione_due") ("within-sample top-5 codes") (.) (.) (.) (.) (.) (.) (.) ("`top5w_agri'")
reghdfe produzione_due tonnage_prov_best_post ${trends} if es & !top5w, absorb(prov_num reg_year year) cluster(prov_num)
post `P' ("R2-5") ("produzione_due") ("RF drop within-sample top 5") (_b[tonnage_prov_best_post]) (_se[tonnage_prov_best_post]) (2*ttail(e(df_r),abs(_b[tonnage_prov_best_post]/_se[tonnage_prov_best_post]))) (e(N)) (e(N_clust)) (.) (.) ("")
ivreghdfe produzione_due ${trends} (rec_grants_mil_post = tonnage_prov_best_post) if es & !top5w, absorb(prov_num reg_year year) cluster(prov_num)
post `P' ("R2-5") ("produzione_due") ("IV drop within-sample top 5") (_b[rec_grants_mil_post]) (_se[rec_grants_mil_post]) (2*ttail(e(df_r),abs(_b[rec_grants_mil_post]/_se[rec_grants_mil_post]))) (e(N)) (e(N_clust)) (e(widstat)) (.) ("")

export_ar produzione_due tonnage_prov_best_post "prov_num reg_year year" wheat_base "`s2'"
export_ar produzione_due tonnage_prov_best_post "prov_num reg_year year" wheat_drop5g "`s2' & !top5g"
export_ar produzione_due tonnage_prov_best_post "prov_num reg_year year" wheat_drop5w "`s2' & !top5w"
export_ar produzione_due tonnage_prov_lax_post "prov_num reg_year year" wheat_lax "`s2'"
export_ar produzione_due tonnage_prov_best_vero_post "prov_num reg_year year" wheat_vero "`s2'"

* ===================== INDUSTRY =====================
use "$D/data_ind_year.dta", clear
merge m:1 prov_num using `aux', keep(master match) nogen
gen top5g = inlist(prov_num,14,68,90,34,16)
local si "keep_industry_3==1 & keep_regione_2==1"
local ai "prov_num reg_year year ind_num"
ivreghdfe tot_ad ${trends} (rec_grants_mil_post = tonnage_prov_best_post) if `si', absorb(`ai') cluster(prov_num)
capture drop es
gen es = e(sample)
levelsof prov_num if es & top5g, local(inS)
post `P' ("R2-5") ("tot_ad") ("global top-5 codes present in baseline e(sample)") (.) (.) (.) (e(N)) (e(N_clust)) (.) (.) ("`inS'")
preserve
keep if es
bysort prov_num: keep if _n==1
gsort -tonnage_prov_best
keep in 1/5
levelsof prov_num, local(top5w_ind)
restore
gen top5w = 0
foreach c of local top5w_ind {
    replace top5w = 1 if prov_num==`c'
}
post `P' ("R2-5") ("tot_ad") ("within-sample top-5 codes") (.) (.) (.) (.) (.) (.) (.) ("`top5w_ind'")
reghdfe tot_ad tonnage_prov_best_post ${trends} if es & !top5w, absorb(`ai') cluster(prov_num)
post `P' ("R2-5") ("tot_ad") ("RF drop within-sample top 5") (_b[tonnage_prov_best_post]) (_se[tonnage_prov_best_post]) (2*ttail(e(df_r),abs(_b[tonnage_prov_best_post]/_se[tonnage_prov_best_post]))) (e(N)) (e(N_clust)) (.) (.) ("")
ivreghdfe tot_ad ${trends} (rec_grants_mil_post = tonnage_prov_best_post) if es & !top5w, absorb(`ai') cluster(prov_num)
post `P' ("R2-5") ("tot_ad") ("IV drop within-sample top 5") (_b[rec_grants_mil_post]) (_se[rec_grants_mil_post]) (2*ttail(e(df_r),abs(_b[rec_grants_mil_post]/_se[rec_grants_mil_post]))) (e(N)) (e(N_clust)) (e(widstat)) (.) ("")

export_ar tot_ad tonnage_prov_best_post "`ai'" workers_base "`si'"
export_ar tot_ad tonnage_prov_best_post "`ai'" workers_drop5g "`si' & !top5g"
export_ar tot_ad tonnage_prov_best_post "`ai'" workers_drop5w "`si' & !top5w"
export_ar tot_ad tonnage_prov_lax_post "`ai'" workers_lax "`si'"
export_ar tot_ad tonnage_prov_best_vero_post "`ai'" workers_vero "`si'"

* ---- R2-7: provinces per region in each sample
ivreghdfe tot_ad ${trends} (rec_grants_mil_post = tonnage_prov_best_post) if `si', absorb(`ai') cluster(prov_num)
preserve
keep if e(sample)
bysort reg_aux prov_num: keep if _n==1
contract reg_aux, freq(nprov_ind)
list
restore

* ---- R2-9: 1927-37 industrial change with predetermined controls
gen tt = tot_mf_dead_cap_trend_2/tot_mf_dead_cap_trend
gen deaths = tot_mf_dead_cap_trend/tt
bysort prov_num: egen war_deaths = mean(deaths)
bysort prov_num: egen sd_deaths = sd(deaths)
summarize sd_deaths war_deaths tt
preserve
keep if `si' & inlist(year,1927,1937)
keep prov_num ind_num year tot_es tot_ad tonnage_prov_best reg_aux densitaabPerkm2 employment_rate potenza_cv share_industria share_agricoltura war_deaths
reshape wide tot_es tot_ad, i(prov_num ind_num) j(year)
gen d_es = tot_es1937 - tot_es1927
gen d_ad = tot_ad1937 - tot_ad1927
foreach dv in d_ad d_es {
    reghdfe `dv' tonnage_prov_best, absorb(reg_aux ind_num) cluster(prov_num)
    post `P' ("R2-9") ("`dv'") ("no controls (round 1)") (_b[tonnage_prov_best]) (_se[tonnage_prov_best]) (2*ttail(e(df_r),abs(_b[tonnage_prov_best]/_se[tonnage_prov_best]))) (e(N)) (e(N_clust)) (.) (.) ("")
    foreach c in densitaabPerkm2 employment_rate potenza_cv share_industria share_agricoltura war_deaths {
        reghdfe `dv' tonnage_prov_best `c', absorb(reg_aux ind_num) cluster(prov_num)
        post `P' ("R2-9") ("`dv'") ("+ `c'") (_b[tonnage_prov_best]) (_se[tonnage_prov_best]) (2*ttail(e(df_r),abs(_b[tonnage_prov_best]/_se[tonnage_prov_best]))) (e(N)) (e(N_clust)) (.) (.) ("")
    }
    reghdfe `dv' tonnage_prov_best densitaabPerkm2 employment_rate potenza_cv share_industria share_agricoltura war_deaths, absorb(reg_aux ind_num) cluster(prov_num)
    post `P' ("R2-9") ("`dv'") ("+ all six") (_b[tonnage_prov_best]) (_se[tonnage_prov_best]) (2*ttail(e(df_r),abs(_b[tonnage_prov_best]/_se[tonnage_prov_best]))) (e(N)) (e(N_clust)) (.) (.) ("")
}
restore

postclose `P'
use "$O/id_res_mp_round2.dta", clear
export delimited using "$O/id_res_mp_round2.csv", replace
log close
