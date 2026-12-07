"""Parse ISTAT, 10th Population Census 1961, Vol. I, Tav. 1A (Popolazione residente e presente per provincia; censuses 1961 and
1951) from the OCR layer of the public ebiblio scan (URL/date/SHA-256 in marshall/download_log.csv).
Rule: inside each province's token run, a value is accepted only as part of a triple M, F, MF with M + F = MF exactly; the
census year is taken from the horizontal position of the MF token (1961 block left of the page midline of the numeric area,
1951 block right). Values failing the identity are left missing, never guessed. Province rows are named by OCR text; names
are mapped to ISTAT 1951 province codes by fuzzy match in marshall/istat_census_1951_1961_prov.csv.
Run: python -I indep_mp_census1961_parse.py <pdf> <out.csv>
"""
import sys, re, difflib
import fitz, pandas as pd, numpy as np
sys.stdout.reconfigure(encoding="utf-8")
pdf, outf = sys.argv[1], sys.argv[2]
d = fitz.open(pdf)
PROV = ["Torino", "Vercelli", "Novara", "Cuneo", "Asti", "Alessandria", "Aosta", "Imperia", "Savona", "Genova", "La Spezia",
        "Varese", "Como", "Sondrio", "Milano", "Bergamo", "Brescia", "Pavia", "Cremona", "Mantova", "Bolzano", "Trento",
        "Verona", "Vicenza", "Belluno", "Treviso", "Venezia", "Padova", "Rovigo", "Udine", "Gorizia", "Trieste", "Piacenza",
        "Parma", "Reggio nell'Emilia", "Modena", "Bologna", "Ferrara", "Ravenna", "Forli", "Pesaro e Urbino", "Ancona",
        "Macerata", "Ascoli Piceno", "Massa-Carrara", "Lucca", "Pistoia", "Firenze", "Livorno", "Pisa", "Arezzo", "Siena",
        "Grosseto", "Perugia", "Terni", "Viterbo", "Rieti", "Roma", "Latina", "Frosinone", "Caserta", "Benevento", "Napoli",
        "Avellino", "Salerno", "L'Aquila", "Teramo", "Pescara", "Chieti", "Campobasso", "Foggia", "Bari", "Taranto",
        "Brindisi", "Lecce", "Potenza", "Matera", "Cosenza", "Catanzaro", "Reggio di Calabria", "Trapani", "Palermo",
        "Messina", "Agrigento", "Caltanissetta", "Enna", "Catania", "Ragusa", "Siracusa", "Sassari", "Nuoro", "Cagliari"]
assert len(PROV) == 92
def val(s):
    s = s.replace("J", "1").replace(",", ".").rstrip(".")
    return int(s.replace(".", "")) if re.fullmatch(r"\d{1,3}(\.\d{3})+", s) else None
recs, alltrip = [], []
for p in (10, 11):
    w = d[p].get_text("words")
    toks = sorted([(round(y0 / 4), x0, t) for x0, y0, x1, y1, t, b, l, n in w])
    nums_x = [x for y, x, t in toks if val(t)]
    mid = (min(nums_x) + max(nums_x)) / 2
    groups, cur = [], None
    for y, x, t in toks:
        if re.search(r"[A-Za-z]{3,}", t):
            if cur is None or cur["nums"] or abs(y - cur["y"]) > 1:
                cur = {"name": t, "nums": [], "y": y}; groups.append(cur)
            else:
                cur["name"] += " " + t
        elif cur is not None:
            v = val(t)
            if v is not None:
                cur["nums"].append((v, x))
    for g in groups:
        ns0 = g["nums"]
        for i in range(len(ns0) - 2):
            if ns0[i][0] + ns0[i + 1][0] == ns0[i + 2][0] and ns0[i + 2][0] > 20000:
                alltrip.append(dict(page=p, row_label=g["name"], total=ns0[i + 2][0]))
        nm = g["name"]
        letters = [c for c in nm if c.isalpha()]
        if not letters:
            continue
        if sum(c.isupper() for c in letters) > 0.7 * len(letters):
            # region rows skipped, except Valle d'Aosta, a one-province region whose row is the province of Aosta
            if not re.search(r"AOSTA", nm.upper()):
                continue
            nm = "Aosta"
        out = {"raw_name": nm, "page": p}
        ns = g["nums"]
        for i in range(len(ns) - 2):
            a, b, c = ns[i][0], ns[i + 1][0], ns[i + 2][0]
            if a + b == c and c > 20000:
                yr = "61" if ns[i + 2][1] < mid else "51"
                out.setdefault("pop" + yr, c)
        if len(ns) >= 3:
            recs.append(out)
r = pd.DataFrame(recs)
def best(nm):
    s = re.sub(r"[^A-Za-z' -]", "", nm).strip().lower()
    sc = [(difflib.SequenceMatcher(None, s, q.lower()).ratio() if len(s) > 2 else 0, q) for q in PROV]
    # OCR often drops the first letter: also try matching the name without its first letter
    sc2 = [(difflib.SequenceMatcher(None, s, q.lower()[1:]).ratio(), q) for q in PROV]
    return max(sc + sc2)
bm = r.raw_name.map(best)
r["name_1951"] = [b[1] for b in bm]
r["name_score"] = [round(b[0], 3) for b in bm]
r["code_1951"] = r.name_1951.map(lambda q: PROV.index(q) + 1)
r.loc[r.name_score < 0.6, "code_1951"] = np.nan
# order rule: rows are printed in ISTAT code order; a row left unnamed between two named rows whose codes differ by 2
# takes the code in between (e.g. OCR 'orll' = Forli)
c = r.code_1951.values
for i in range(1, len(c) - 1):
    if np.isnan(c[i]) and not np.isnan(c[i - 1]) and not np.isnan(c[i + 1]) and c[i + 1] - c[i - 1] == 2:
        c[i] = c[i - 1] + 1
r["code_1951"] = c
r["name_1951"] = [PROV[int(k) - 1] if not np.isnan(k) else None for k in c]
dup = r.code_1951.duplicated(keep=False) & r.code_1951.notna()
assert not dup.any(), r[dup]
assert (np.diff(r.code_1951.dropna().values) > 0).all()
r.to_csv(outf, index=False)
pd.DataFrame(alltrip).to_csv(outf.replace(".csv", "_all_triples.csv"), index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 200)
print(r.to_string())
print("codes resolved", r.code_1951.notna().sum(), "pop51", r.pop51.notna().sum(), "pop61", r.pop61.notna().sum())
print("missing provinces", [q for i, q in enumerate(PROV) if i + 1 not in set(r.code_1951.dropna())])
