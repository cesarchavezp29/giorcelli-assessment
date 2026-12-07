"""Triptych A | B | |A-B| for panels given as PNG paths (pairs separated by '::' label). Usage: OUT.png label::a.png::b.png ..."""
import sys, numpy as np
from PIL import Image, ImageChops, ImageDraw
rows = []
for arg in sys.argv[2:]:
    lab, a, b = arg.split("::")
    A = Image.open(a).convert("RGB").resize((560, 410), Image.LANCZOS); B = Image.open(b).convert("RGB").resize((560, 410), Image.LANCZOS)
    D = ImageChops.difference(A, B); m = np.asarray(D.convert("L"), float).mean()
    r = Image.new("RGB", (1680, 435), "white"); r.paste(A, (0, 22)); r.paste(B, (560, 22)); r.paste(D, (1120, 22))
    ImageDraw.Draw(r).text((5, 4), f"{lab} | mean |A-B| = {m:.2f} (0-255)", fill="black"); rows.append(r)
c = Image.new("RGB", (1680, 435 * len(rows)), "white")
for i, r in enumerate(rows): c.paste(r, (0, 435 * i))
c.save(sys.argv[1]); print(sys.argv[1], c.size)
