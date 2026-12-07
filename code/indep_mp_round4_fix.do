* Round 4 correction of own earlier code: id_res_mp_tests.do (H1 front-line, top5) and id_res_mp_round2.do (R2-4 front-line sample,
* wheat_drop5g) merged pre_prov.dta (provincial prov_num) into data_plots.dta by prov_num, but data_plots uses its own province codes
* (deviation 4). Here the provincial variables are attached through marshall/thor_by_agri_code.csv (code/indep_mp_agri_link.py).
clear all
set more off
global D "D:/Giorcelli_Audit/downloads/pkg_marshall/x/ICPSR_167821-V1.1"
global M "D:/Giorcelli_Audit/27_independent_exposure/marshall"
global O "D:/Giorcelli_Audit/25_id_results"
log using "$M/indep_mp_round4_fix_main.log", replace text
#delim ;
global trends densitaabPerkm2_trend* employment_rate_trend* potenza_cv_trend*
share_industria_trend* share_agricoltura_trend* tot_mf_dead_cap_trend*;
#delim cr
tempname P
postfile `P' str10 test str24 outcome str70 spec double(b se p N ncl F) using "$M/indep_mp_round4_fix.dta", replace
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
use "$D/pre_prov.dta", clear
keep prov_num real_above_gothic real_above_gustav
rename prov_num pnum
tempfile aux
save `aux'
import delimited using "$M/thor_by_agri_code.csv", clear
keep agri_code prov_num
rename (agri_code prov_num) (prov_num pnum)
merge m:1 pnum using `aux', keep(master match) nogen
tempfile link
save `link'
use "$D/data_plots.dta", clear
merge m:1 prov_num using `link', keep(master match) nogen
gen gustav_post = real_above_gustav*post
gen gothic_post = real_above_gothic*post
gen top5g = inlist(pnum,14,68,90,34,16)
local s "keep_regione_2==1 & year>=1937 & year<1970"
local a "prov_num reg_year year"
reghdfe produzione_due tonnage_prov_best_post gustav_post gothic_post ${trends} if `s', absorb(`a') cluster(prov_num)
post `P' ("front") ("produzione_due") ("RF + Gustav/Gothic x post (corrected link)") (_b[tonnage_prov_best_post]) (_se[tonnage_prov_best_post]) (2*ttail(e(df_r),abs(_b[tonnage_prov_best_post]/_se[tonnage_prov_best_post]))) (e(N)) (e(N_clust)) (.)
ivreghdfe produzione_due gustav_post gothic_post ${trends} (rec_grants_mil_post = tonnage_prov_best_post) if `s', absorb(`a') cluster(prov_num)
post `P' ("front") ("produzione_due") ("IV + Gustav/Gothic x post (corrected link)") (_b[rec_grants_mil_post]) (_se[rec_grants_mil_post]) (2*ttail(e(df_r),abs(_b[rec_grants_mil_post]/_se[rec_grants_mil_post]))) (e(N)) (e(N_clust)) (e(widstat))
* ivreghdfe returns an all-omitted fit here (as for tot_ad in id_res_mp_posthoc.do): FWL partialling + ivreg2, validated on the baseline
gen frontok = gustav_post<. & gothic_post<.
preserve
keep if `s' & frontok & produzione_due<. & rec_grants_mil_post<. & tonnage_prov_best_post<.
foreach ctl in base front {
    if "`ctl'"=="base" local xx ""
    else local xx "gustav_post gothic_post"
    capture drop r_y r_x r_z
    reghdfe produzione_due `xx' ${trends}, absorb(`a') resid(r_y)
    reghdfe rec_grants_mil_post `xx' ${trends}, absorb(`a') resid(r_x)
    reghdfe tonnage_prov_best_post `xx' ${trends}, absorb(`a') resid(r_z)
    ivreg2 r_y (r_x = r_z), cluster(prov_num) small
    post `P' ("front") ("produzione_due") ("FWL+ivreg2 IV, controls `ctl' (corrected link)") (_b[r_x]) (_se[r_x]) (2*ttail(e(df_r),abs(_b[r_x]/_se[r_x]))) (e(N)) (e(N_clust)) (e(widstat))
}
restore
ivreghdfe produzione_due ${trends} (rec_grants_mil_post = tonnage_prov_best_post) if `s' & frontok, absorb(`a') cluster(prov_num)
post `P' ("front") ("produzione_due") ("IV baseline controls, front-line sample (corrected link)") (_b[rec_grants_mil_post]) (_se[rec_grants_mil_post]) (2*ttail(e(df_r),abs(_b[rec_grants_mil_post]/_se[rec_grants_mil_post]))) (e(N)) (e(N_clust)) (e(widstat))
levelsof prov_num if `s' & !frontok & produzione_due<., local(miss)
post `P' ("front") ("produzione_due") ("agri codes without front-line data: `miss'") (.) (.) (.) (.) (.) (.)
levelsof prov_num if `s' & top5g & produzione_due<., local(inS)
post `P' ("top5g") ("produzione_due") ("global top five present in wheat sample (agri codes): `inS'") (.) (.) (.) (.) (.) (.)
reghdfe produzione_due tonnage_prov_best_post ${trends} if `s' & !top5g, absorb(`a') cluster(prov_num)
post `P' ("top5g") ("produzione_due") ("RF drop global top five (corrected link)") (_b[tonnage_prov_best_post]) (_se[tonnage_prov_best_post]) (2*ttail(e(df_r),abs(_b[tonnage_prov_best_post]/_se[tonnage_prov_best_post]))) (e(N)) (e(N_clust)) (.)
ivreghdfe produzione_due ${trends} (rec_grants_mil_post = tonnage_prov_best_post) if `s' & !top5g, absorb(`a') cluster(prov_num)
post `P' ("top5g") ("produzione_due") ("IV drop global top five (corrected link)") (_b[rec_grants_mil_post]) (_se[rec_grants_mil_post]) (2*ttail(e(df_r),abs(_b[rec_grants_mil_post]/_se[rec_grants_mil_post]))) (e(N)) (e(N_clust)) (e(widstat))
export_ar produzione_due tonnage_prov_best_post "`a'" wheat_drop5g "`s' & !top5g"
postclose `P'
use "$M/indep_mp_round4_fix.dta", clear
export delimited using "$M/indep_mp_round4_fix.csv", replace
list, clean noobs
log close
