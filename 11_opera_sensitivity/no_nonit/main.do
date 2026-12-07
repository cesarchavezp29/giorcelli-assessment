* =============================================================================
* Data and Code for: "Copyrights and Creativity: Evidence from Italian Opera
* in the Napoleonic Age"  (Giorcelli and Moser, JPE 2020)
*
* MASTER DO-FILE - runs every program in the package in order.
*
* To use: open Stata with this package's root folder as the working directory
*         (or edit the single line below), then type:  do main.do
* =============================================================================

clear all
set more off

if "$path"=="" global path "`c(pwd)'"

global data              "${path}/Raw Data"
global intermediate_data "${path}/Intermediate Data"
global output            "${path}/Output"

cap mkdir "${path}/Intermediate Data"
cap mkdir "${path}/Output"
cap mkdir "$output"

* --- required user-written commands -----------------------------------------
foreach pkg in outreg2 reghdfe ftools {
    capture which `pkg'
    if _rc {
        di as error "Required package `pkg' is not installed. Run: ssc install `pkg'"
        exit 199
    }
}

timer clear 1
timer on 1

* --- GM20: tables and figures in the published paper -------------------------
do "${path}/Dofiles/GM20_state_level_analysis.do"
do "${path}/Dofiles/GM20_composer_level_analysis.do"
do "${path}/Dofiles/GM20_city_level_analysis.do"


timer off 1
timer list 1
di as result "All programs completed."
