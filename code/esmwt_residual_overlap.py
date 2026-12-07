"""ESMWT Figures A.6-A.11 (CIA tests, residual scatters): gray-ink overlap between panels (pixels, not matched observations).
Gray circle ink = pixels with R~G~B in [90,200] (lines are coloured). Panels resized to 520x380 after rotating to landscape.
Overlap = min( |A & dilate(B)| / |A| , |B & dilate(A)| / |B| ), 1-px dilation: the smaller of the two directional gray-ink overlaps. Output: 23_stat_battery/esmwt_residual_overlap.csv
"""
import sys, io, itertools, fitz, numpy as np, pandas as pd
from PIL import Image, ImageFilter
sys.stdout.reconfigure(encoding="utf-8")
d = fitz.open("D:/Giorcelli_Audit/downloads/site/papers/giorcelli_esmwt.pdf")
P = {}
for p in range(50, 60):
    pg = d[p - 1]; t = pg.get_text()
    if "Test of CIA" not in t:
        continue
    fig = t.split("Figure ")[1].split(":")[0] if "Figure " in t else "?"
    for k, im in enumerate(pg.get_images(full=True)):
        pix = fitz.Pixmap(d, im[0])
        if pix.n - pix.alpha >= 4: pix = fitz.Pixmap(fitz.csRGB, pix)
        img = Image.open(io.BytesIO(pix.tobytes("png"))).convert("RGB")
        if img.height > img.width: img = img.rotate(90, expand=True)
        a = np.asarray(img.resize((520, 380), Image.LANCZOS)).astype(int)
        gray = (np.abs(a[..., 0] - a[..., 1]) < 12) & (np.abs(a[..., 1] - a[..., 2]) < 12) & (a[..., 0] > 90) & (a[..., 0] < 200)
        gray[340:, :] = False; gray[:, :40] = False  # drop axis labels and CIA text band
        P[f"{fig} p{p}#{k+1}"] = gray
rows = []
for x, y in itertools.combinations(P, 2):
    a, b = P[x], P[y]
    bd = np.asarray(Image.fromarray(b.astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(3))) > 0
    ad = np.asarray(Image.fromarray(a.astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(3))) > 0
    ov = min((a & bd).sum() / max(a.sum(), 1), (b & ad).sum() / max(b.sum(), 1))
    rows.append(dict(a=x, b=y, same_figure=x.split()[0] == y.split()[0], overlap=float(ov)))
df = pd.DataFrame(rows).sort_values("overlap", ascending=False)
df.to_csv("D:/Giorcelli_Audit/23_stat_battery/esmwt_residual_overlap.csv", index=False)
print(len(P), "panels"); print(df.head(20).round(3).to_string(index=False)); print(df.overlap.describe().round(3).to_string())
