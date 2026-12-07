"""Side-by-side + difference images for near-duplicate candidate panels (usage: OUT.png file page idx file page idx ...)."""
import sys, io, fitz, numpy as np
from PIL import Image, ImageChops, ImageDraw
P = "D:/Giorcelli_Audit/downloads/site/papers/"
def panel(f, p, k):
    d = fitz.open(P + f); im = d[p - 1].get_images(full=True)[k - 1]
    pix = fitz.Pixmap(d, im[0])
    if pix.n - pix.alpha >= 4: pix = fitz.Pixmap(fitz.csRGB, pix)
    return Image.open(io.BytesIO(pix.tobytes("png"))).convert("RGB").resize((520, 380), Image.LANCZOS)
out = sys.argv[1]; a = sys.argv[2:]; rows = []
for i in range(0, len(a), 6):
    A = panel(a[i], int(a[i+1]), int(a[i+2])); B = panel(a[i+3], int(a[i+4]), int(a[i+5]))
    D = ImageChops.difference(A, B); m = np.asarray(D.convert("L"), float).mean()
    r = Image.new("RGB", (1560, 400), "white"); r.paste(A, (0, 20)); r.paste(B, (520, 20)); r.paste(D, (1040, 20))
    ImageDraw.Draw(r).text((5, 3), f"{a[i]} p{a[i+1]}#{a[i+2]}  vs  {a[i+3]} p{a[i+4]}#{a[i+5]}  | mean diff {m:.2f}", fill="black"); rows.append(r)
c = Image.new("RGB", (1560, 400 * len(rows)), "white")
for j, r in enumerate(rows): c.paste(r, (0, 400 * j))
c.save(out); print(out, c.size)
