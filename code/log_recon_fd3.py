"""Ledger rows for pre-war (1936) municipality size, PLAN.md addendum 8. Numbers from v8_size1936.csv and v8_size36.csv."""
import sys
import pandas as pd
sys.path.insert(0, "D:/Giorcelli_Audit/code")
from checks import log_finding
O = "D:/Giorcelli_Audit/27_independent_exposure/"
A = pd.read_csv(O + "v8_size1936.csv"); S = pd.read_csv(O + "v8_size36.csv")
def a(design, test, spec):
    x = A[A.design.str.startswith(design) & (A.test == test) & (A.spec == spec)].iloc[0]
    return f"{x.b:.3f} ({x.se:.3f}) p={x.p:.3f}"
def s(v, spec, o, t):
    x = S[(S.vid == v) & (S.spec == spec) & (S.outcome == o) & (S.term.astype(str) == t)].iloc[0]
    return f"{x.b:.2f} ({x.se:.2f}) p={x.p:.3f}"
SRC = ("ISTAT, Popolazione residente dei comuni, censimenti dal 1861 al 1991, circoscrizioni al 20 ottobre 1991, Tavola 3 (scanned volume with OCR layer, SHA-256 archived). "
       "A row is used only if its OCR'd 1991 value aligns in order with the official 1991 population; 6,444 of 8,100 municipalities obtain a 1936 value; OCR check on the 1951 column: "
       "identical to the package's 1951 census population in 5,727 of 6,176 (code/indep_pop1936_parse.py). Tests fixed in addendum 8 before estimation")
log_finding({"paper": "EJ2023_FD", "id": "RECON-fd-prewar-size-1936", "category": "4",
    "location": "EJ 2023 design: target-adjacent against target-distant municipalities; Table 2 balance conditions on 1991 population",
    "printed": "balance on observables conditional on 1991 population, altitude and rural status",
    "calculation": SRC + ". Package layers, non-capital municipalities with a 1936 value (1,887 of 2,398), SE clustered by province",
    "result": ("Target-adjacent municipalities were already larger before the bombing: log 1936 population gap " + a("P0", "S1 log 1936 population on layer", "region FE") + " with region FE and "
               + a("P0", "S1 log 1936 population on layer", "pair FE") + " within pairs (median 2,460 against 1,811 residents). Growth 1936-1951 does not differ (" + a("P0", "S1 growth 1936-1951 on layer", "region FE")
               + "); growth 1951-1991 is slightly higher (" + a("P0", "S1 growth 1951-1991 on layer", "region FE") + "). So the size gap is not produced by the bombing. "
               "Pre-war dwelling share gap on this sample: " + a("P0", "S2 pre-war dwelling share on layer", "region FE") + "; holding log 1936 population fixed " + a("P0", "S2 pre-war dwelling share on layer", "region FE + log 1936 population")
               + "; within pairs " + a("P0", "S2 pre-war dwelling share on layer", "pair FE") + " and " + a("P0", "S2 pre-war dwelling share on layer", "pair FE + log 1936 population")
               + " with log 1936 population. Between two fifths and two thirds of the building-age gap is accounted for by pre-war size, and what remains is not significant at 5%. "
               "Headline regressions with log 1936 population x year FE, same sample without / with: local-tax revenue " + s(0, "base", "rev_tax", "post") + " / " + s(0, "lpop", "rev_tax", "post")
               + "; nursery pupils " + s(0, "base", "nursery", "post") + " / " + s(0, "lpop", "nursery", "post") + "; women in the labour force 2011 " + s(0, "base", "attivi_f", "2011") + " / " + s(0, "lpop", "attivi_f", "2011")
               + ". Revenue and the labour-force estimate do not depend on pre-war size; the nursery estimate does. The same pattern holds under the rebuilt design C3 (B): the 1936 size gap is "
               + a("C3", "S1 log 1936 population on layer", "region FE")),
    "innocent_explanation": "municipalities next to wartime targets were near larger centres and transport nodes, hence larger; the difference-in-differences absorbs level differences, and the paper adds a linear population trend",
    "resolving_evidence": "nursery pupils per child; pre-war building counts from the 1931 or 1936 census"})
print("logged 1")
