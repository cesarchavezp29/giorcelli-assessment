clear all
set more off
global path "D:/Giorcelli_Audit/11_opera_sensitivity/no_oneoff"
cd "D:/Giorcelli_Audit/11_opera_sensitivity/no_oneoff"
global data "${path}/Raw Data"
global intermediate_data "${path}/Intermediate Data"
global output "${path}/Output"
log using "D:/Giorcelli_Audit/11_opera_sensitivity/no_oneoff/state.log", replace text
do "${path}/Dofiles/GM20_state_level_analysis.do"
log close
exit, clear
