"""Rebuild state-year opera premiere counts (1781-1820) from Corago and compare with Giorcelli and Moser (2020).

Protocol: 17_opera_reconstruction/PROTOCOL.md (fixed before comparing). City-to-state: the paper's mapping for its 24 cities,
historical borders c. 1800 for other cities (listed in MAP_EXTRA and reported). Lucca, Trieste, Malta and cities outside
the eight states are excluded, as in the paper's state list.
Outputs: 17_opera_reconstruction/corago_state_year.csv, comparison by city and by state.
"""
import sys, re, unicodedata
import numpy as np, pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
R = "D:/Giorcelli_Audit/"
OUT = R + "17_opera_reconstruction/"
SRC = sys.argv[1] if len(sys.argv) > 1 else OUT + "raw/corago_melodramma_prima_assoluta_1781_1821.csv"

PAPER = {  # Corago spelling -> (paper city, paper state)
    "Modena": ("modena", "d_modena"), "Reggio nell'Emilia": ("reggio_emilia", "d_modena"), "Reggio Emilia": ("reggio_emilia", "d_modena"),
    "Parma": ("parma", "d_parma"), "Piacenza": ("piacenza", "d_parma"),
    "Firenze": ("florence", "gd_tuscany"), "Livorno": ("livorno", "gd_tuscany"),
    "Bergamo": ("bergamo", "lombardy"), "Brescia": ("brescia", "lombardy"), "Mantova": ("mantua", "lombardy"), "Milano": ("milan", "lombardy"),
    "Ancona": ("ancona", "papal_state"), "Bologna": ("bologna", "papal_state"), "Ferrara": ("ferrara", "papal_state"), "Roma": ("rome", "papal_state"),
    "Genova": ("genoa", "sardinia"), "Torino": ("turin", "sardinia"),
    "Messina": ("messina", "two_sicilies"), "Napoli": ("naples", "two_sicilies"), "Palermo": ("palermo", "two_sicilies"),
    "Padova": ("padova", "venetia"), "Rovigo": ("rovigo", "venetia"), "Venezia": ("venice", "venetia"), "Verona": ("verona", "venetia"),
    "Vicenza": ("vicenza", "venetia"),
}
MAP_EXTRA = {  # other cities, historical borders c. 1800 (reported, not used in the city comparison)
    "lombardy": ["Cremona", "Pavia", "Como", "Lodi", "Crema", "Monza", "Varese"],
    "venetia": ["Treviso", "Udine", "Bassano", "Belluno", "Feltre", "Chioggia", "Conegliano", "Este", "Castelfranco Veneto"],
    "sardinia": ["Alessandria", "Novara", "Cagliari", "Asti", "Cuneo", "Vercelli", "Casale Monferrato", "Savona", "Nizza", "Sassari"],
    "d_parma": ["Guastalla", "Busseto", "Fidenza", "Borgo San Donnino"],
    "d_modena": ["Carpi", "Mirandola", "Massa", "Sassuolo", "Correggio"],
    "gd_tuscany": ["Pisa", "Siena", "Arezzo", "Pistoia", "Prato", "Cortona", "Volterra", "Montepulciano"],
    "papal_state": ["Perugia", "Faenza", "Forlì", "Ravenna", "Rimini", "Senigallia", "Sinigaglia", "Macerata", "Fano", "Pesaro",
                    "Imola", "Cesena", "Spoleto", "Ascoli Piceno", "Fermo", "Lugo", "Jesi", "Viterbo", "Recanati", "Foligno", "Terni", "Urbino"],
    "two_sicilies": ["Catania", "Bari", "Lecce", "Reggio Calabria", "Reggio di Calabria", "Foggia", "Salerno", "Caserta", "Siracusa", "Trapani",
                     "Capua", "Taranto"],
}
st_of = {c: s for s, cs in MAP_EXTRA.items() for c in cs}

c = pd.read_csv(SRC)
c = c[c.titolo.notna() & (c.titolo != "ERROR")].copy()
c["year"] = pd.to_numeric(c.data_ord.astype(str).str[:4], errors="coerce")
c = c[(c.year >= 1781) & (c.year <= 1820)].drop_duplicates(["titolo", "autore", "data_ord", "luogo"])
c["pcity"] = c.luogo.map(lambda x: PAPER.get(x, (None, None))[0])
c["state"] = c.luogo.map(lambda x: PAPER.get(x, (None, st_of.get(x)))[1])
inn = c[c.state.notna()]
print("Corago premieres 1781-1820 (deduplicated):", len(c), "| in the eight states:", len(inn))
print("cities mapped by borders (not in the paper's list):", inn[inn.pcity.isna()].luogo.value_counts().to_dict())

# paper raw records
r = pd.read_stata(R + "downloads/pkg_opera/x/Raw Data/operas_raw_data.dta", convert_categoricals=True)
r = r[(r.year >= 1781) & (r.year <= 1820)]
pc = r.groupby("city").size().rename("paper")
cc = inn[inn.pcity.notna()].groupby("pcity").size().rename("corago")
city = pd.concat([pc, cc], axis=1).fillna(0).astype(int)
city.index.name = "city"
city["ratio_paper_to_corago"] = (city.paper / city.corago.replace(0, np.nan)).round(2)
print("\nBy city, 1781-1820\n", city.sort_values("corago", ascending=False).to_string())
city.to_csv(OUT + "compare_by_city.csv")

ps = r.groupby("state").size().rename("paper_raw")
est = pd.read_stata(R + "downloads/pkg_opera/x/orig/datasets/operas_1781_1820.dta", convert_categoricals=True)
pe = est.groupby("state").operas.sum().rename("paper_estimation")
cs = inn.groupby("state").size().rename("corago")
stt = pd.concat([ps, pe, cs], axis=1).fillna(0)
stt["copyright"] = est.groupby("state").copyright.max()
print("\nBy state, 1781-1820\n", stt.to_string())
stt.to_csv(OUT + "compare_by_state.csv")

sy = inn.groupby(["state", "year"]).size().rename("operas_corago").reset_index()
sy.to_csv(OUT + "corago_state_year.csv", index=False)
print("\nstate-year cells with Corago data:", len(sy))
