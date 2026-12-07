* Table 3 cols 1 and 5 (Giorcelli and Moser 2020) with the paper's counts and Corago variants, in Stata 17.
* Same commands as GM20_state_level_analysis.do lines 174 and 198-199, plus the conventional two-way FE with a constant.
clear all
set more off
cd "D:/Giorcelli_Audit/17_opera_reconstruction/stata"
log using "table3_corago_results.log", replace text
foreach v in paper a_all_melodramma b_24_cities c_paper_composers d_24_cities_paper_composers {
    use "D:/Giorcelli_Audit/11_opera_sensitivity/base/Intermediate Data/operas_1781_1820.dta", clear
    keep if year<=1820
    if "`v'"!="paper" {
        preserve
        import delimited "sy_`v'.csv", clear varnames(1)
        tempfile c
        save `c'
        restore
        merge 1:1 state year using `c', assert(match) nogen
        replace operas = oc
    }
    di as result "===== `v' ====="
    reg operas copyright_post1801 i.state1 i.year if year<=1820, nocon robust
    reg operas copyright_post1801 i.state1 i.year if year<=1820, robust
    poisson operas copyright_post1801 i.state1 i.year if year<=1820, vce(robust)
    margins, dydx(copyright_post1801)
}
log close
