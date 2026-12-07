"""Tally the 80-record Corago validation (PROTOCOL.md rule 4). Matching ran in the Corago tab (JS port of the rules in
opera_validation_match.js: normalized titles, Dice bigram similarity >= 0.75 or containment >= 6 chars, same composer surname
query, closest year among matches). Results transcribed here from the tab output, 2026-12-06."""
import sys
import pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
R = "D:/Giorcelli_Audit/17_opera_reconstruction/"
F = {17: (1791, "Napoli"), 27: (1803, "Napoli"), 61: (1791, "Napoli"), 90: (1817, "Milano"), 92: (1818, "Venezia"),
     145: (1781, "? Torino o Londra"), 147: (1787, "Napoli"), 149: (1783, "Napoli"), 151: (1785, "Napoli"), 155: (1783, "Roma"),
     163: (1781, "Venezia"), 165: (1784, "Napoli"), 177: (1815, "Milano"), 179: (1816, "Roma"), 186: (1812, "Venezia"),
     193: (1808, "Firenze"), 198: (1812, "Napoli"), 218: (1820, "Mantova"), 228: (1804, "Venezia"), 245: (1817, "Venezia"),
     246: (1809, "Venezia"), 256: (1803, "Venezia"), 263: (1806, "Milano"), 268: (1805, "Torino"), 270: (1804, "Milano"),
     292: (1811, "Milano"), 309: (1821, "Napoli"), 321: (1808, "Napoli"), 331: (1811, "Roma"), 356: (1807, "Napoli"),
     362: (1821, "Roma"), 380: (1809, "Torino"), 394: (1810, "Roma"), 416: (1820, "Roma"), 447: (1812, "Piacenza"),
     449: (1820, "Trieste"), 455: (1808, "Roma"), 466: (1795, "Venezia"), 467: (1801, "Milano"), 469: (1821, "Torino"),
     470: (1821, "Napoli"), 477: (1808, "Torino"), 478: (1802, "Milano"), 480: (1803, "Roma"), 484: (1802, "Roma"),
     492: (1801, "Milano"), 493: (1804, "Milano"), 510: (1820, "Roma"), 513: (1817, "Milano"), 514: (1819, "Milano"),
     556: (1803, "Verona"), 563: (1814, "Milano"), 565: (1805, "Milano"), 581: (1800, "Parma"), 601: (1823, "Milano"),
     623: (1817, "Roma"), 645: (1812, "Venezia"), 660: (1821, "Milano"), 662: (1819, "Milano"), 663: (1820, "Roma")}
CITY = {"Napoli": "naples", "Milano": "milan", "Venezia": "venice", "Roma": "rome", "Firenze": "florence", "Mantova": "mantua",
        "Torino": "turin", "Piacenza": "piacenza", "Verona": "verona", "Parma": "parma", "Trieste": "trieste"}
STATE = {"naples": "two_sicilies", "milan": "lombardy", "venice": "venetia", "rome": "papal_state", "florence": "gd_tuscany",
         "mantua": "lombardy", "turin": "sardinia", "piacenza": "d_parma", "verona": "venetia", "parma": "d_parma", "trieste": "austria_outside"}
s = pd.read_csv(R + "validation_sample_80.csv")
s["found"] = s.row.isin(F).astype(int)
s["c_year"] = s.row.map(lambda r: F.get(r, (None, None))[0])
s["c_city"] = s.row.map(lambda r: CITY.get(F.get(r, (None, ""))[1], F.get(r, (None, None))[1]))
s["year_exact"] = (s.c_year == s.year).astype(int)
s["year_pm1"] = ((s.c_year - s.year).abs() <= 1).astype(int)
s["city_match"] = (s.c_city == s.city).astype(int)
s["state_match"] = (s.c_city.map(STATE) == s.state).astype(int)
s.to_csv(R + "validation_80_results.csv", index=False)
f = s[s.found == 1]
print("found", len(f), "of 80 | exact year", f.year_exact.sum(), "| year +-1", f.year_pm1.sum(), "| same city", f.city_match.sum(),
      "| same state", f.state_match.sum(), "| exact year and city", int((f.year_exact & f.city_match).sum()))
print("\nnot found by state:", s[s.found == 0].state.value_counts().to_dict())
print("found share by city in paper:", s.groupby("city").found.agg(["sum", "size"]).query("size>=3").to_dict("index"))
print("\nFOUND, DIFFERENT CITY\n", f[f.city_match == 0][["row", "title", "composer_name", "city", "year", "c_city", "c_year"]].to_string(index=False))
print("\nNOT FOUND\n", s[s.found == 0][["row", "title", "composer_name", "city", "year"]].to_string(index=False))
