"""Round 3 Part B item 11: package 1937 produzione_due (wheat + maize, 100 kg = quintals) vs ISTAT Annuario statistico italiano 1938
(public ebiblio scan; URL/date/SHA-256 in marshall/download_log.csv). Transcription: marshall/asi1938_transcription.csv (visual reading,
thousands of quintals). The Annuario prints wheat by province but maize only by compartment, so the province check is a bound
(package wheat+maize >= official wheat; implied maize = package - official wheat) and the exact check is at compartment level
(sum over the compartment's provinces, 1937 boundaries). Writes marshall/wheat1937_compare.csv.
Run: python -I indep_mp_wheat1937.py
"""
import sys
import numpy as np, pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
M = "D:/Giorcelli_Audit/27_independent_exposure/marshall/"
K = "D:/Giorcelli_Audit/downloads/pkg_marshall/x/ICPSR_167821-V1.1/"
t = pd.read_csv(M + "asi1938_transcription.csv")
a = pd.read_stata(K + "data_plots.dta", convert_categoricals=False)
link = pd.read_csv(M + "thor_by_agri_code.csv")[["agri_code", "name_1951"]]
p37 = a[a.year == 1937][["prov_num", "produzione_due"]].merge(link, left_on="prov_num", right_on="agri_code")
pv = t[t.level == "province"].merge(p37, left_on="name", right_on="name_1951", how="left")
pv["pkg_thousand_q"] = pv.produzione_due / 1000
pv["implied_maize_thousand_q"] = pv.pkg_thousand_q - pv.wheat_1937_thousand_q
pv["pkg_ge_wheat"] = pv.pkg_thousand_q >= pv.wheat_1937_thousand_q - 0.5
COMP = {"Piemonte": ["Torino", "Vercelli", "Novara", "Cuneo", "Asti", "Alessandria", "Aosta"],
        "Liguria": ["Imperia", "Savona", "Genova", "La Spezia"],
        "Lombardia": ["Varese", "Como", "Sondrio", "Milano", "Bergamo", "Brescia", "Pavia", "Cremona", "Mantova"],
        "Venezia Tridentina": ["Bolzano", "Trento"],
        "Veneto": ["Verona", "Vicenza", "Belluno", "Treviso", "Venezia", "Padova", "Rovigo", "Udine"]}
rows = []
for c, ps in COMP.items():
    o = t[(t.level == "compartment") & (t.name == c)].iloc[0]
    s = p37[p37.name_1951.isin(ps)]
    assert len(s) == len(ps), (c, s.name_1951.tolist())
    pk = s.produzione_due.sum() / 1000
    off = o.wheat_1937_thousand_q + o.maize_1937_thousand_q
    rows.append(dict(level="compartment", name=c, n_prov=len(ps), pkg_thousand_q=pk, official_wheat_plus_maize=off, ratio=pk / off))
C = pd.DataFrame(rows)
out = pd.concat([pv.assign(level="province"), C], ignore_index=True)
out.to_csv(M + "wheat1937_compare.csv", index=False)
pd.set_option("display.width", 250)
print(pv[["name", "wheat_1937_thousand_q", "pkg_thousand_q", "implied_maize_thousand_q", "pkg_ge_wheat"]].round(2).to_string())
print(C.round(4).to_string())
print("provinces with package >= official wheat:", int(pv.pkg_ge_wheat.sum()), "of", len(pv))
