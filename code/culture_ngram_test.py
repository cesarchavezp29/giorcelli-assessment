"""Culture (JoEG 2022) results test, plan in 26_culture_ngram/PLAN.md (fixed before estimates).
Rebuilds Table 1 spline slopes from the public Google Books Ngram JSON endpoint and compares with the printed values."""
import hashlib
import json
import os
import sys
import time
import urllib.parse
import urllib.request

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
OUT = "D:/Giorcelli_Audit/26_culture_ngram/"
RAW = OUT + "raw_json/"
os.makedirs(RAW, exist_ok=True)
MANIFEST = []
PRINTED_FICTION = {  # Table 2 fiction columns: slope 1820-59, slope 1860-99, difference
    "Natural selection": (0.005, 0.012, 0.007), "Evolution": (-0.022, 0.173, 0.195), "Selection": (0.031, 0.040, 0.009),
    "Competition": (-0.008, -0.000, 0.007), "Survival": (-0.013, 0.096, 0.109), "Adaptation": (0.025, -0.012, -0.037)}
DARWIN = ["Natural selection", "Evolution", "Selection", "Competition", "Survival", "Adaptation"]
CONTROL = ["Nature", "Number", "Life", "Animals", "Flowers", "Plants"]
PRINTED = {  # Table 1, p. 18: slope 1820-59, slope 1860-99, difference
    "Natural selection": (0.027, 0.165, 0.138), "Evolution": (-0.003, 0.950, 0.953), "Selection": (0.177, 0.372, 0.194),
    "Competition": (-0.071, 0.269, 0.340), "Survival": (-0.020, 0.171, 0.191), "Adaptation": (0.177, 0.002, -0.115)}
PRINTED_AVG = {"Natural selection": (0.2, 4.3), "Evolution": (3.0, 21.2), "Selection": (12.1, 23.3), "Competition": (12.3, 15.8),
               "Survival": (0.07, 2.9), "Adaptation": (5.9, 7.8)}


def fetch(term, corpus, ci):
    q = {"content": term, "year_start": 1820, "year_end": 1899, "corpus": corpus, "smoothing": 0}
    if ci:
        q["case_insensitive"] = "true"
    url = "https://books.google.com/ngrams/json?" + urllib.parse.urlencode(q)
    req = urllib.request.Request(url, headers={"User-Agent": "research-client"})
    for k in range(4):
        try:
            raw = urllib.request.urlopen(req, timeout=60).read()
            data = json.loads(raw)
            fn = f"{corpus}_{'ci' if ci else 'cs'}_{term.replace(' ', '_')}.json"
            open(RAW + fn, "wb").write(raw)
            MANIFEST.append(dict(file=fn, url=url, corpus=corpus, case_insensitive=ci, term=term,
                                 retrieved=time.strftime("%Y-%m-%dT%H:%M:%S"), sha256=hashlib.sha256(raw).hexdigest(),
                                 series_returned="|".join(d["ngram"] for d in data)))
            break
        except Exception:
            time.sleep(5 * (k + 1))
    else:
        return None
    if not data:
        return None
    if ci:
        agg = [d for d in data if d["ngram"].endswith("(All)")]
        if not agg:
            return None  # no case-insensitive aggregate returned: recorded as unresolved, never replaced by another series
        d = agg[0]
    else:
        d = data[0]
    return np.array(d["timeseries"]) * 1e6  # per million words


def spline(y):
    t = np.arange(20, 100, dtype=float)
    X = np.column_stack([np.ones_like(t), np.minimum(t, 59), np.maximum(t, 59) - 59])
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    u = y - X @ b
    n, k = X.shape
    A = np.linalg.inv(X.T @ X)
    V = A @ (X.T * u ** 2) @ X @ A * n / (n - k)
    d = np.array([0, -1, 1.0])
    return b[1], np.sqrt(V[1, 1]), b[2], np.sqrt(V[2, 2]), d @ b, np.sqrt(d @ V @ d)


rows, series = [], []
VARIANTS = [("en-2012", False), ("en-2012", True), ("en-2019", False), ("en-2019", True),
            ("en-fiction-2012", True), ("en-fiction-2019", True)]
for corpus, ci in VARIANTS:
    for term in DARWIN + CONTROL:
        y = fetch(term, corpus, ci)
        time.sleep(1.5)
        if y is None or len(y) != 80:
            rows.append(dict(corpus=corpus, case_insensitive=ci, term=term, status="no data"))
            continue
        s1, se1, s2, se2, dd, sed = spline(y)
        rows.append(dict(corpus=corpus, case_insensitive=ci, term=term, group="darwinian" if term in DARWIN else "control",
                         slope_pre=s1, se_pre=se1, slope_post=s2, se_post=se2, diff=dd, se_diff=sed,
                         avg_pre=y[:40].mean(), avg_post=y[40:].mean(),
                         printed_pre=PRINTED.get(term, (np.nan,) * 3)[0], printed_post=PRINTED.get(term, (np.nan,) * 3)[1],
                         printed_diff=PRINTED.get(term, (np.nan,) * 3)[2],
                         printed_avg_pre=PRINTED_AVG.get(term, (np.nan, np.nan))[0],
                         printed_avg_post=PRINTED_AVG.get(term, (np.nan, np.nan))[1],
                         printed_fiction_pre=PRINTED_FICTION.get(term, (np.nan,) * 3)[0],
                         printed_fiction_post=PRINTED_FICTION.get(term, (np.nan,) * 3)[1],
                         printed_fiction_diff=PRINTED_FICTION.get(term, (np.nan,) * 3)[2], status="ok"))
        series.append(pd.DataFrame(dict(corpus=corpus, case_insensitive=ci, term=term, year=np.arange(1820, 1900), per_million=y)))
        print(f"{corpus:16s} ci={ci!s:5s} {term:18s} pre {s1: .3f} ({se1:.3f}) post {s2: .3f} ({se2:.3f}) diff {dd: .3f} ({sed:.3f}) "
              f"avg {y[:40].mean():.2f}/{y[40:].mean():.2f}")
pd.DataFrame(rows).to_csv(OUT + "spline_results.csv", index=False)
pd.concat(series).to_csv(OUT + "ngram_series.csv", index=False)
pd.DataFrame(MANIFEST).to_csv(OUT + "retrieval_manifest.csv", index=False)
