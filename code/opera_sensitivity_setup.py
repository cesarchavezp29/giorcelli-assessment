"""Opera (JPE 2020) sensitivity: rebuild package copies with suspect raw records removed.

Variants: base (unchanged), no_duse (67 Rome records at theater 'duse'), no_nonit (titles flagged
as non-Italian by the same rule as opera_raw_integrity.py), no_both (union), no_oneoff (records of composers with tot_operas == 1). Each copy
fills emptied state-years with zero operas (fillin) and then runs
GM20_state_level_analysis.do unchanged.
"""
import sys, re, shutil, os
import pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
ROOT = "D:/Giorcelli_Audit"
src = f"{ROOT}/downloads/pkg_opera/x"
base = f"{ROOT}/11_opera_sensitivity"
r = pd.read_stata(f"{src}/Raw Data/operas_raw_data.dta", convert_categoricals=False)
de = re.compile(r"\b(der|die|das|des|und|aus|im|von)\b", re.I)


def lang(t):
    t = str(t)
    if de.search(t) and not re.search(r"\b(di|del|della)\b", t, re.I):
        return True
    if re.search(r"\b(les|une|et|du|au)\b|[éèêç]", t, re.I):
        return True
    if re.search(r"\b(y)\b", t):
        return True
    if re.search(r"\b(eventyr|i Rosenborg)\b", t):
        return True
    return False


duse = r.theater.astype(str).str.lower().eq("duse")
nonit = r.title.map(lang)
print("records", len(r), "duse", int(duse.sum()), "non-Italian titles", int(nonit.sum()), "union", int((duse | nonit).sum()))
oneoff = r.tot_operas.eq(1)
print("one-opera composer records", int(oneoff.sum()))
variants = {"base": pd.Series(False, index=r.index), "no_duse": duse, "no_nonit": nonit, "no_both": duse | nonit, "no_oneoff": oneoff}
for v, mask in variants.items():
    d = f"{base}/{v}"
    if os.path.exists(d):
        shutil.rmtree(d)
    shutil.copytree(src, d, ignore=shutil.ignore_patterns("orig", "original-package.zip", "Output", "Intermediate Data"))
    os.makedirs(f"{d}/Output", exist_ok=True)
    os.makedirs(f"{d}/Intermediate Data", exist_ok=True)
    if v != "base":
        r.loc[~mask].to_stata(f"{d}/Raw Data/operas_raw_data.dta", write_index=False, version=118)
    # balanced panel: state-years emptied by the drop enter with zero operas instead of disappearing
    dof = f"{d}/Dofiles/GM20_state_level_analysis.do"
    s = open(dof, encoding="latin-1").read()
    anchor = "keep operas operas_annals operas_amazon operas_met state year operas_no_milan operas_novenice opera_nomi_nove repeated_count season_count"
    assert s.count(anchor) == 1
    fill = ("\nfillin state year\n"
            "foreach v of varlist operas operas_annals operas_amazon operas_met operas_no_milan operas_novenice opera_nomi_nove {\n"
            "    replace `v' = 0 if _fillin\n}\ndrop _fillin\ncount\n")
    open(dof, "w", encoding="latin-1").write(s.replace(anchor, anchor + fill))
    lines = ["clear all", "set more off", f'global path "{d}"', f'cd "{d}"',
             'global data "${path}/Raw Data"', 'global intermediate_data "${path}/Intermediate Data"',
             'global output "${path}/Output"', f'log using "{d}/state.log", replace text',
             'do "${path}/Dofiles/GM20_state_level_analysis.do"', "log close", "exit, clear"]
    open(f"{base}/run_{v}.do", "w").write("\n".join(lines) + "\n")
print("ready")
