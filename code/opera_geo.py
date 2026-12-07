"""Canonical city crosswalk for the opera treatment reconstruction (amendment 1).

PAPER and MAP_EXTRA are copied unchanged from opera_corago_reconstruction.py (the mapping used for B). ALIASES merges
Corago spellings of the same city. JUR assigns each canonical city to a legal jurisdiction block (legal_spells.csv),
by political history c. 1800-1814.
"""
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
MAP_EXTRA = {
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
ALIASES = {"Reggio nell'Emilia": "Reggio Emilia", "Sinigaglia": "Senigallia", "Reggio di Calabria": "Reggio Calabria",
           "Borgo San Donnino": "Fidenza"}

_J = {
    "CIS_LOMB": ["Milano", "Bergamo", "Brescia", "Mantova", "Cremona", "Pavia", "Como", "Lodi", "Crema", "Monza", "Varese", "Novara"],
    "CIS_EMILIA": ["Modena", "Reggio Emilia", "Carpi", "Mirandola", "Massa", "Sassuolo", "Correggio"],
    "CIS_LEGATIONS": ["Bologna", "Ferrara", "Faenza", "Forlì", "Ravenna", "Rimini", "Imola", "Cesena", "Lugo"],
    "CIS_POLESINE": ["Rovigo"],
    "VERONA": ["Verona"],
    "VEN_AUSTRIA": ["Venezia", "Padova", "Vicenza", "Treviso", "Udine", "Bassano", "Belluno", "Feltre", "Chioggia", "Conegliano", "Este",
                    "Castelfranco Veneto"],
    "PIEDMONT": ["Torino", "Alessandria", "Asti", "Cuneo", "Vercelli", "Casale Monferrato"],
    "NIZZA": ["Nizza"],
    "LIGURIA": ["Genova", "Savona"],
    "SARDINIA_ISLAND": ["Cagliari", "Sassari"],
    "PARMA": ["Parma", "Piacenza", "Guastalla", "Busseto", "Fidenza"],
    "TUSCANY": ["Firenze", "Livorno", "Pisa", "Siena", "Arezzo", "Pistoia", "Prato", "Cortona", "Volterra", "Montepulciano"],
    "ROME": ["Roma", "Perugia", "Spoleto", "Viterbo", "Foligno", "Terni"],
    "MARCHE": ["Ancona", "Senigallia", "Macerata", "Fano", "Pesaro", "Ascoli Piceno", "Fermo", "Jesi", "Recanati", "Urbino"],
    "NAPLES": ["Napoli", "Bari", "Lecce", "Reggio Calabria", "Foggia", "Salerno", "Caserta", "Capua", "Taranto"],
    "SICILY": ["Palermo", "Messina", "Catania", "Siracusa", "Trapani"],
}
JUR = {c: j for j, cs in _J.items() for c in cs}


def crosswalk():
    """Rows: luogo (Corago spelling), city (canonical Corago name), pcity (paper name or None), state, jur."""
    import pandas as pd
    rows = []
    for lu, (pc, st) in PAPER.items():
        rows.append((lu, pc, st))
    for st, cs in MAP_EXTRA.items():
        for lu in cs:
            rows.append((lu, None, st))
    cw = pd.DataFrame(rows, columns=["luogo", "pcity", "state"])
    cw["city"] = cw.luogo.map(lambda x: ALIASES.get(x, x))
    cw["pcity"] = cw.groupby("city").pcity.transform(lambda s: s.dropna().iloc[0] if s.notna().any() else None)
    cw["jur"] = cw.city.map(JUR)
    assert cw.jur.notna().all(), cw[cw.jur.isna()]
    assert cw.groupby("city").state.nunique().max() == 1
    return cw
