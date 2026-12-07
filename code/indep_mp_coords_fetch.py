"""Round 4 R4-5 (G2): coordinates of the 92 1951 provincial capitals from Wikidata (public), by ISTAT municipality code (P635),
coordinate location P625. User-Agent research-client. Raw response, URL, date and SHA-256 are logged.
Writes marshall/downloads/wikidata/capitals.json and appends to marshall/download_log.csv.
Run: python -I indep_mp_coords_fetch.py
"""
import sys, json, hashlib, datetime, urllib.parse, urllib.request
import pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
B = "D:/Giorcelli_Audit/27_independent_exposure/"
c = pd.read_csv(B + "istat/comuni.csv", sep=";", encoding="latin-1", dtype=str)
c.columns = range(c.shape[1])
cap = c[(c[13].astype(int) == 1) & (c[2].astype(int) <= 92)].drop_duplicates(2)
codes = sorted(cap[4].tolist())
assert len(codes) == 92
vals = " ".join(f'"{x}"' for x in codes)
q = f"SELECT ?item ?code ?coord WHERE {{ VALUES ?code {{ {vals} }} ?item wdt:P635 ?code; wdt:P625 ?coord. }}"
url = "https://query.wikidata.org/sparql?" + urllib.parse.urlencode({"query": q, "format": "json"})
req = urllib.request.Request(url, headers={"User-Agent": "research-client", "Accept": "application/sparql-results+json"})
raw = urllib.request.urlopen(req, timeout=60).read()
f = B + "marshall/downloads/wikidata/capitals.json"
open(f, "wb").write(raw)
sha = hashlib.sha256(raw).hexdigest()
with open(B + "marshall/download_log.csv", "a") as fh:
    fh.write(f"https://query.wikidata.org/sparql (P635 in 92 capital ISTAT codes; P625),{datetime.datetime.now().astimezone().isoformat(timespec='seconds')},{sha}\n")
r = json.loads(raw)["results"]["bindings"]
print("rows", len(r), "codes", len({x['code']['value'] for x in r}), "sha", sha)
