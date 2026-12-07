"""Sino-Soviet (RES 2026): extract raster panels from paper and online appendix, find exact and near duplicates.
Exact: SHA-1 of decoded pixels. Near: mean absolute difference of 64x64 grayscale thumbnails (0-255 scale).
Output: 22_sino_checks/figs/*.png, 22_sino_checks/figure_panels.csv, figure_pairs.csv
"""
import sys, hashlib, itertools
import fitz, numpy as np, pandas as pd
from PIL import Image
import io
sys.stdout.reconfigure(encoding="utf-8")
R = "D:/Giorcelli_Audit/"
OUT = R + "22_sino_checks/figs/"
rows = []
for tag, f in [("paper", "downloads/site/papers/Giorcelli_Li_Technology_Transfer_China.pdf"), ("app", "downloads/site/papers/Giorcelli_Li_OnlineAppendix.pdf")]:
    d = fitz.open(R + f)
    for pi, p in enumerate(d):
        for k, im in enumerate(p.get_images(full=True)):
            xref = im[0]
            pix = fitz.Pixmap(d, xref)
            if pix.n - pix.alpha >= 4:
                pix = fitz.Pixmap(fitz.csRGB, pix)
            png = pix.tobytes("png")
            img = Image.open(io.BytesIO(png)).convert("L")
            a = np.asarray(img)
            bbox = p.get_image_rects(xref)
            name = f"{tag}_p{pi+1}_{k+1}.png"
            open(OUT + name, "wb").write(png)
            th = np.asarray(img.resize((64, 64), Image.BILINEAR), dtype=float)
            rows.append(dict(file=name, doc=tag, page=pi + 1, idx=k + 1, xref=xref, w=a.shape[1], h=a.shape[0],
                             sha=hashlib.sha1(a.tobytes()).hexdigest()[:12], pos=str([round(v) for v in bbox[0]]) if bbox else "", th=th))
df = pd.DataFrame(rows)
df.drop(columns="th").to_csv(R + "22_sino_checks/figure_panels.csv", index=False)
print(len(df), "panels")
pairs = []
for i, j in itertools.combinations(range(len(df)), 2):
    a, b = df.iloc[i], df.iloc[j]
    mad = float(np.abs(a.th - b.th).mean())
    pairs.append(dict(a=a.file, b=b.file, same_sha=a.sha == b.sha, same_xref=(a.doc == b.doc and a.xref == b.xref), mad=mad))
pp = pd.DataFrame(pairs).sort_values("mad")
pp.to_csv(R + "22_sino_checks/figure_pairs.csv", index=False)
print("exact pixel duplicates:", int(pp.same_sha.sum()))
print(pp.head(30).round(3).to_string(index=False))
