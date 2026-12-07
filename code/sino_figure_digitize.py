"""Sino-Soviet: digitize red (Know-How) and blue (Physical Capital) series in every event-study panel on a common canvas and
correlate all panel pairs. Same Stata template, so panels are resized to 800x600 and split into 26 event-time columns
(t = -5..20) over the plot area located from the coloured pixels' horizontal extent.
Output: 22_sino_checks/digitized_pairs.csv
"""
import sys, glob, os, itertools
import numpy as np, pandas as pd
from PIL import Image
sys.stdout.reconfigure(encoding="utf-8")
D = "D:/Giorcelli_Audit/22_sino_checks/figs/"


def series(path):
    a = np.asarray(Image.open(path).convert("RGB").resize((800, 600), Image.LANCZOS)).astype(int)
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    red = (R > 150) & (G < 90) & (B < 120)
    blue = (B > 140) & (R < 90) & (G > 100)
    red[:130, :] = False; blue[:130, :] = False  # drop legend band
    cols = np.where((red | blue).any(0))[0]
    if len(cols) < 50:
        return None
    x0, x1 = cols.min(), cols.max()
    edges = np.linspace(x0, x1 + 1, 27)
    out = []
    for m in (red, blue):
        for k in range(26):
            sl = m[:, int(edges[k]):int(edges[k + 1])]
            ys = np.where(sl.any(1))[0]
            out.append((ys.min() + ys.max()) / 2 if len(ys) else np.nan)
    return np.array(out)


files = sorted(glob.glob(D + "*_p*_*.png"))
S = {os.path.basename(f): series(f) for f in files}
S = {k: v for k, v in S.items() if v is not None and np.isfinite(v).sum() > 40}
rows = []
for a, b in itertools.combinations(S, 2):
    x, y = S[a], S[b]; ok = np.isfinite(x) & np.isfinite(y)
    rows.append(dict(a=a, b=b, n=int(ok.sum()), corr=float(np.corrcoef(x[ok], y[ok])[0, 1]), mad_px=float(np.abs(x[ok] - y[ok]).mean())))
df = pd.DataFrame(rows).sort_values("corr", ascending=False)
df.to_csv("D:/Giorcelli_Audit/22_sino_checks/digitized_pairs.csv", index=False)
print(len(S), "panels digitized,", len(df), "pairs")
print(df.head(25).round(3).to_string(index=False))
print("\ncorrelation distribution (excluding exact duplicates A.7=A.9, A.8=A.10):")
nd = df[df.mad_px > 0.5]
print(nd["corr"].describe().round(3).to_string())
