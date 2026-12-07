* Identification and results tests for Bianchi, Giorcelli and Martino (EJ 2023)
* Plan: D:/Giorcelli_Audit/25_id_results/EJ2023_FD_plan.md (written before this file)
* Reads the package copy in D:/Giorcelli_Audit/06_FD/work/data without modifying it.
clear all
set more off
set seed 12345
global D "D:/Giorcelli_Audit/06_FD/work/data"
global O "D:/Giorcelli_Audit/25_id_results"
log using "$O/id_res_fd_main.log", replace text

tempname P
postfile `P' str20 test str40 outcome str60 spec double(b se p N ncl pboot) using "$O/id_res_fd_results.dta", replace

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
    post `P' ("`test'") ("`outcome'") ("`spec'") (`b') (`se') (`p') (e(N)) (`nc') (.)
    di as result "POST `test' | `outcome' | `spec' | b=" %12.4f `b' " se=" %12.4f `se' " p=" %6.4f `p' " N=" e(N) " ncl=" `nc'
end

*************************************************************************
* Census panel (Figure 3 spec)
*************************************************************************
use "$D/census_8mila.dta", clear
drop if capoluogo==1
keep if layer1_matched_bomb==1 | layer1_matched_nobomb==1
global trends alt_year rural_year pop_year
egen pair = group(pro_com_bombed_layer_match)
egen pair_year = group(pro_com_bombed_layer_match year)
gen near = layer1_matched_bomb
gen near_post = near*(year>=2001)
gen sh_attivi_f = 100*attivi_f/popolazione_f
bysort pro_com: egen pop91 = max(cond(year==1991, popolazione_residente, .))
quietly summarize pop91 if year==1991, detail
gen big1 = pop91 >= r(p99) & pop91<.
tab big1 if year==1991

* ---- FD-ID1: event-study leads, municipality vs pair cluster
foreach y in attivi_f occupati_f attivi_m diff_m_f_attivi {
    foreach cl in pro_com pair {
        reghdfe `y' layer1_matched_bomb_1951-layer1_matched_bomb_1981 layer1_matched_bomb_2001-layer1_matched_bomb_2011, absorb(region_year pro_com ${trends}) cluster(`cl')
        test layer1_matched_bomb_1951 layer1_matched_bomb_1961 layer1_matched_bomb_1971 layer1_matched_bomb_1981
        local pj = r(p)
        local Fj = r(F)
        post `P' ("FD-ID1") ("`y'") ("joint leads 1951-81, cl `cl'") (`Fj') (.) (`pj') (e(N)) (e(N_clust)) (.)
        di as result "POST FD-ID1 `y' cl `cl' joint F=" %8.3f `Fj' " p=" %6.4f `pj'
        foreach yr in 1951 1961 1971 1981 2001 2011 {
            postit `P' "FD-ID1" "`y'" "event `yr', cl `cl'" layer1_matched_bomb_`yr'
        }
    }
}

* ---- FD-ID2: placebo reform dates on 1951-1991
foreach y in attivi_f occupati_f attivi_m diff_m_f_attivi {
    foreach fy in 1971 1981 {
        gen fake = near*(year>=`fy')
        reghdfe `y' fake if year<=1991, absorb(region_year pro_com ${trends}) cluster(pro_com)
        postit `P' "FD-ID2" "`y'" "placebo post>=`fy', cl muni" fake
        reghdfe `y' fake if year<=1991, absorb(region_year pro_com ${trends}) cluster(pair)
        postit `P' "FD-ID2" "`y'" "placebo post>=`fy', cl pair" fake
        drop fake
    }
}

* ---- FD-ID3a: balance in 1951 levels and 1951-1991 change
foreach y in attivi_f attivi_m occupati_f popolazione_residente popolazione_f {
    bysort pro_com: egen v51 = max(cond(year==1951, `y', .))
    bysort pro_com: egen v91 = max(cond(year==1991, `y', .))
    gen d5191 = v91 - v51
    reghdfe v51 near altitudine_minima rural if year==1991, absorb(cod_reg pair) cluster(pair)
    postit `P' "FD-ID3a" "`y'" "1951 level, region+pair FE" near
    reghdfe d5191 near altitudine_minima rural if year==1991, absorb(cod_reg pair) cluster(pair)
    postit `P' "FD-ID3a" "`y'" "change 1951-91, region+pair FE" near
    summarize v51 if year==1991 & near==0
    drop v51 v91 d5191
}

* ---- H3 pooled and its robustness (FD-RES1-3)
reghdfe attivi_f layer1_matched_bomb_1951-layer1_matched_bomb_1981 layer1_matched_bomb_2001-layer1_matched_bomb_2011, absorb(region_year pro_com ${trends}) cluster(pro_com)
postit `P' "H3-repro" "attivi_f" "Fig3a event 2001 (published ~15)" layer1_matched_bomb_2001
postit `P' "H3-repro" "attivi_f" "Fig3a event 2011 (published ~23)" layer1_matched_bomb_2011

foreach y in attivi_f sh_attivi_f {
    reghdfe `y' near_post, absorb(region_year pro_com ${trends}) cluster(pro_com)
    postit `P' "FD-RES1" "`y'" "pooled post, cl muni (baseline)" near_post
    reghdfe `y' near_post, absorb(region_year pro_com ${trends}) cluster(pair)
    postit `P' "FD-RES1" "`y'" "pooled post, cl pair" near_post
    reghdfe `y' near_post, absorb(region_year pro_com ${trends}) cluster(cod_pro)
    postit `P' "FD-RES1" "`y'" "pooled post, cl province" near_post
    reghdfe `y' near_post, absorb(region_year pro_com ${trends}) cluster(cod_reg)
    postit `P' "FD-RES1" "`y'" "pooled post, cl region" near_post
    areg `y' near_post i.region_year i.alt_year i.rural_year i.pop_year, absorb(pro_com) cluster(cod_reg)
    postit `P' "FD-RES1" "`y'" "pooled post, areg check cl region" near_post
    boottest near_post, cluster(cod_reg) weight(webb) reps(9999) nograph seed(12345)
    post `P' ("FD-RES1") ("`y'") ("pooled post, region WCR Webb p") (.) (.) (.) (.) (.) (r(p))
    di as result "POST FD-RES1 `y' WCR region p=" r(p)
    reghdfe `y' near_post, absorb(pair_year pro_com ${trends}) cluster(pair)
    postit `P' "FD-RES2" "`y'" "pooled post, pair-year FE, cl pair" near_post
    reghdfe `y' near_post if big1==0, absorb(region_year pro_com ${trends}) cluster(pro_com)
    postit `P' "FD-RES3" "`y'" "drop top 1% pop91" near_post
    levelsof cod_reg, local(regs)
    foreach r of local regs {
        capture reghdfe `y' near_post if cod_reg!=`r', absorb(region_year pro_com ${trends}) cluster(pro_com)
        if _rc==0 postit `P' "FD-RES3-LORO" "`y'" "drop region `r'" near_post
    }
}

* ---- H3 in the published event-study form (2001 and 2011 coefficients, 1991 omitted)
* Added after the first run: the pre-specified pooled form is imprecise at baseline,
* so the same alternatives are also applied to the coefficients the paper reports.
global ev layer1_matched_bomb_1951-layer1_matched_bomb_1981 layer1_matched_bomb_2001-layer1_matched_bomb_2011
foreach y in attivi_f sh_attivi_f {
    foreach cl in cod_pro cod_reg {
        reghdfe `y' ${ev}, absorb(region_year pro_com ${trends}) cluster(`cl')
        postit `P' "FD-RES1-EV" "`y'" "event 2001, cl `cl'" layer1_matched_bomb_2001
        postit `P' "FD-RES1-EV" "`y'" "event 2011, cl `cl'" layer1_matched_bomb_2011
    }
    areg `y' ${ev} i.region_year i.alt_year i.rural_year i.pop_year, absorb(pro_com) cluster(cod_reg)
    foreach yr in 2001 2011 {
        boottest layer1_matched_bomb_`yr', cluster(cod_reg) weight(webb) reps(9999) nograph seed(12345)
        post `P' ("FD-RES1-EV") ("`y'") ("event `yr', region WCR Webb p") (.) (.) (.) (.) (.) (r(p))
        di as result "POST FD-RES1-EV `y' `yr' WCR region p=" r(p)
    }
    reghdfe `y' ${ev}, absorb(pair_year pro_com ${trends}) cluster(pair)
    postit `P' "FD-RES2-EV" "`y'" "event 2001, pair-year FE, cl pair" layer1_matched_bomb_2001
    postit `P' "FD-RES2-EV" "`y'" "event 2011, pair-year FE, cl pair" layer1_matched_bomb_2011
    reghdfe `y' ${ev} if big1==0, absorb(region_year pro_com ${trends}) cluster(pro_com)
    postit `P' "FD-RES3-EV" "`y'" "event 2001, drop top 1% pop91" layer1_matched_bomb_2001
    postit `P' "FD-RES3-EV" "`y'" "event 2011, drop top 1% pop91" layer1_matched_bomb_2011
    if "`y'"=="sh_attivi_f" {
        reghdfe `y' ${ev}, absorb(region_year pro_com ${trends}) cluster(pro_com)
        postit `P' "FD-RES3-EV" "`y'" "event 2001, share, cl muni" layer1_matched_bomb_2001
        postit `P' "FD-RES3-EV" "`y'" "event 2011, share, cl muni" layer1_matched_bomb_2011
    }
    levelsof cod_reg, local(regs)
    foreach r of local regs {
        capture reghdfe `y' ${ev} if cod_reg!=`r', absorb(region_year pro_com ${trends}) cluster(pro_com)
        if _rc==0 {
            postit `P' "FD-RES3-LORO-EV" "`y'" "event 2001, drop region `r'" layer1_matched_bomb_2001
            postit `P' "FD-RES3-LORO-EV" "`y'" "event 2011, drop region `r'" layer1_matched_bomb_2011
        }
    }
}

*************************************************************************
* FD-ID3b: does the variation exist within pairs (1991 cross-section)
*************************************************************************
use "$D/census_8mila.dta", clear
merge 1:1 pro_com year using "$D/census_asc.dta", nogen keepusing(share_abitazioni_prewar)
keep if (layer1_matched_bomb==1 | layer1_matched_nobomb==1) & capoluogo==0 & year==1991
egen pair = group(pro_com_bombed_layer_match)
foreach y in share_abitazioni_prewar diff_rev_tributi_tot_cap {
    reghdfe `y' layer1_matched_bomb pop_residente altitudine_minima rural, absorb(cod_reg pro_com_bombed_layer_match) cluster(cod_pro)
    postit `P' "FD-ID3b" "`y'" "published Table 2 col 2 spec (cl province)" layer1_matched_bomb
    reghdfe `y' layer1_matched_bomb pop_residente altitudine_minima rural, absorb(cod_reg pro_com_bombed_layer_match) cluster(pair)
    postit `P' "FD-ID3b" "`y'" "same, cl pair" layer1_matched_bomb
}

*************************************************************************
* H1: revenue from local taxes per capita (balance sheets)
*************************************************************************
use "$D/balance_sheets.dta", clear
drop if capoluogo==1
keep if (layer1_matched_bomb==1 | layer1_matched_nobomb==1) & year<=2010
global trends alt_year rural_year pop_year
egen pair = group(pro_com_bombed_layer_match)
egen pair_year = group(pro_com_bombed_layer_match year)
bysort pro_com: egen pop91 = max(cond(year==1991, popolazione_residente, .))
quietly summarize pop91 if year==1991, detail
gen big1 = pop91 >= r(p99) & pop91<.
local y rev_tributi_tot_cap
reghdfe `y' layer1_match_post, absorb(region_year pro_com year ${trends}) cluster(pro_com)
postit `P' "H1-repro" "`y'" "Table 5 A1 (published 12.321/4.481)" layer1_match_post
reghdfe `y' layer1_match_post, absorb(region_year pro_com year ${trends}) cluster(pair)
postit `P' "FD-RES1" "`y'" "cl pair" layer1_match_post
reghdfe `y' layer1_match_post, absorb(region_year pro_com year ${trends}) cluster(cod_pro)
postit `P' "FD-RES1" "`y'" "cl province" layer1_match_post
reghdfe `y' layer1_match_post, absorb(region_year pro_com year ${trends}) cluster(cod_reg)
postit `P' "FD-RES1" "`y'" "cl region" layer1_match_post
areg `y' layer1_match_post i.region_year i.alt_year i.rural_year i.pop_year, absorb(pro_com) cluster(cod_reg)
postit `P' "FD-RES1" "`y'" "areg check cl region" layer1_match_post
boottest layer1_match_post, cluster(cod_reg) weight(webb) reps(9999) nograph seed(12345)
post `P' ("FD-RES1") ("`y'") ("region WCR Webb p ") (.) (.) (.) (.) (.) (r(p))
di as result "POST FD-RES1 `y' WCR region p=" r(p)
reghdfe `y' layer1_match_post, absorb(pair_year pro_com ${trends}) cluster(pair)
postit `P' "FD-RES2" "`y'" "pair-year FE, cl pair" layer1_match_post
reghdfe `y' layer1_match_post if big1==0, absorb(region_year pro_com year ${trends}) cluster(pro_com)
postit `P' "FD-RES3" "`y'" "drop top 1% pop91" layer1_match_post
levelsof cod_reg, local(regs)
foreach r of local regs {
    capture reghdfe `y' layer1_match_post if cod_reg!=`r', absorb(region_year pro_com year ${trends}) cluster(pro_com)
    if _rc==0 postit `P' "FD-RES3-LORO" "`y'" "drop region `r'" layer1_match_post
}

*************************************************************************
* H2: pupils in nursery schools (census_asc)
*************************************************************************
use "$D/census_asc.dta", clear
drop if capoluogo==1
keep if layer1_matched_bomb==1 | layer1_matched_nobomb==1
egen pair = group(pro_com_bombed_layer_match)
egen pair_year = group(pro_com_bombed_layer_match year)
bysort pro_com: egen pop91 = max(cond(year==1991, pop_residente, .))
quietly summarize pop91 if year==1991, detail
gen big1 = pop91 >= r(p99) & pop91<.
local y iscritti_nido_2
reghdfe `y' layer1_match_post, absorb(region_year pro_com year) cluster(pro_com)
postit `P' "H2-repro" "`y'" "Table 5 B1 (published 2.475/0.746)" layer1_match_post
reghdfe `y' layer1_match_post, absorb(region_year pro_com year) cluster(pair)
postit `P' "FD-RES1" "`y'" "cl pair" layer1_match_post
reghdfe `y' layer1_match_post, absorb(region_year pro_com year) cluster(cod_pro)
postit `P' "FD-RES1" "`y'" "cl province" layer1_match_post
reghdfe `y' layer1_match_post, absorb(region_year pro_com year) cluster(cod_reg)
postit `P' "FD-RES1" "`y'" "cl region" layer1_match_post
areg `y' layer1_match_post i.region_year, absorb(pro_com) cluster(cod_reg)
postit `P' "FD-RES1" "`y'" "areg check cl region" layer1_match_post
boottest layer1_match_post, cluster(cod_reg) weight(webb) reps(9999) nograph seed(12345)
post `P' ("FD-RES1") ("`y'") ("region WCR Webb p ") (.) (.) (.) (.) (.) (r(p))
di as result "POST FD-RES1 `y' WCR region p=" r(p)
reghdfe `y' layer1_match_post, absorb(pair_year pro_com) cluster(pair)
postit `P' "FD-RES2" "`y'" "pair-year FE, cl pair" layer1_match_post
reghdfe `y' layer1_match_post if big1==0, absorb(region_year pro_com year) cluster(pro_com)
postit `P' "FD-RES3" "`y'" "drop top 1% pop91" layer1_match_post
levelsof cod_reg, local(regs)
foreach r of local regs {
    capture reghdfe `y' layer1_match_post if cod_reg!=`r', absorb(region_year pro_com year) cluster(pro_com)
    if _rc==0 postit `P' "FD-RES3-LORO" "`y'" "drop region `r'" layer1_match_post
}

postclose `P'
use "$O/id_res_fd_results.dta", clear
export delimited using "$O/id_res_fd_results.csv", replace
log close
