"""Vector-drawn figures (TWI appendix, Opera appendix, AER 2019, Sino-Soviet Fig. 4): crop each outermost large frame (>=120x80 pt) as a panel,
render at 150 dpi, then ink-overlap (Dice after 1-px dilation) between all panels of the same paper.
Output: 23_stat_battery/vector_panels/*.png, 23_stat_battery/ink_vector.csv
"""
import sys, itertools, io, fitz, numpy as np, pandas as pd
from PIL import Image, ImageFilter
sys.stdout.reconfigure(encoding="utf-8")
R = "D:/Giorcelli_Audit/"; P = R + "downloads/site/papers/"; O = R + "23_stat_battery/"
FILES = {"TWI": ["bianchi_giorcelli_twi_appendix.pdf", "bianchi_giorcelli_twi_paper.pdf"], "Opera": ["giorcelli_moser_opera_appendix.pdf", "giorcelli_moser_copyright_creativity.pdf"],
         "AER2019": ["giorcelli_productivity_program.pdf"], "SinoSoviet": ["Giorcelli_Li_Technology_Transfer_China.pdf"]}
def mask(img):
    a = np.asarray(img.convert("RGB").resize((520, 380), Image.LANCZOS)).astype(int)
    m = (a.min(2) < 200) | ((a.max(2) - a.min(2)) > 60)
    return m, np.asarray(Image.fromarray(m.astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(3))) > 0
out = []
for key, files in FILES.items():
    panels = []
    for f in files:
        d = fitz.open(P + f)
        for pi, p in enumerate(d):
            dr = p.get_drawings()
            if len(dr) < 300: continue
            rs = [x["rect"] for x in dr if x["rect"].width >= 120 and x["rect"].height >= 80]
            rs = sorted({(round(r.x0), round(r.y0), round(r.x1), round(r.y1)) for r in rs}, key=lambda r: -(r[2]-r[0])*(r[3]-r[1]))
            keep = []
            for r in rs:
                if not any(k[0] <= r[0]+2 and k[1] <= r[1]+2 and k[2] >= r[2]-2 and k[3] >= r[3]-2 for k in keep): keep.append(r)
            if not keep:
                continue
            for j, r in enumerate(sorted(keep, key=lambda r: (r[1], r[0]))):
                pix = p.get_pixmap(dpi=150, clip=fitz.Rect(*r))
                img = Image.open(io.BytesIO(pix.tobytes("png")))
                name = f"{key}_{f[:12]}_p{pi+1}_{j+1}.png"; img.save(O + "vector_panels/" + name)
                m, md = mask(img)
                if m.mean() > 0.01: panels.append(dict(id=f"{f}|p{pi+1}|{j+1}|{r}", m=m, md=md))
    for a, b in itertools.combinations(panels, 2):
        dice = ((a["m"] & b["md"]).sum() + (b["m"] & a["md"]).sum()) / (a["m"].sum() + b["m"].sum())
        out.append(dict(paper=key, a=a["id"], b=b["id"], dice=float(dice)))
    print(key, len(panels), "vector panels")
df = pd.DataFrame(out).sort_values("dice", ascending=False); df.to_csv(O + "ink_vector.csv", index=False)
for key, g in df.groupby("paper"):
    print(f"== {key}: pairs {len(g)} median {g.dice.median():.3f} p99.5 {g.dice.quantile(.995):.3f}")
    print(g.head(8)[["a", "b", "dice"]].round(3).to_string(index=False))
