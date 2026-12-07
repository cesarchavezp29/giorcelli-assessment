"""Ink-overlap duplicate scan across the 9 in-scope papers (raster panels).
Each panel -> landscape, 520x380, ink mask (pixel darker than 200 in any channel or saturated colour), axis/label margins kept (same template
in a paper makes them common to all pairs, so they shift the baseline but not the ranking). Overlap = Dice of masks after 1-px dilation.
Flag: Dice >= 0.97 or Dice above the paper's 99.5th percentile and >= 0.93. Outputs 23_stat_battery/ink_<paper>.csv and ink_flags.csv.
"""
import sys, io, itertools, os
import fitz, numpy as np, pandas as pd
from PIL import Image, ImageFilter
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figure_scan_all import PAPERS, P, O

def mask(img):
    if img.height > img.width * 1.15: img = img.rotate(90, expand=True)
    a = np.asarray(img.convert("RGB").resize((520, 380), Image.LANCZOS)).astype(int)
    dark = a.min(2) < 200
    sat = (a.max(2) - a.min(2)) > 60
    m = dark | sat
    return m, np.asarray(Image.fromarray(m.astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(3))) > 0

flags = []
for key, files in PAPERS.items():
    rows = []
    for f in files:
        d = fitz.open(P + f)
        for pi, p in enumerate(d):
            for k, im in enumerate(p.get_images(full=True)):
                try:
                    pix = fitz.Pixmap(d, im[0])
                    if pix.n - pix.alpha >= 4: pix = fitz.Pixmap(fitz.csRGB, pix)
                    img = Image.open(io.BytesIO(pix.tobytes("png")))
                except Exception:
                    continue
                if img.width < 150 or img.height < 100: continue
                m, md = mask(img)
                if m.mean() < 0.01: continue
                rows.append(dict(id=f"{f}|{pi+1}|{k+1}|{im[0]}", m=m, md=md))
    res = []
    for a, b in itertools.combinations(rows, 2):
        if a["id"].split("|")[0] == b["id"].split("|")[0] and a["id"].split("|")[3] == b["id"].split("|")[3]:
            same_obj = True
        else:
            same_obj = False
        inter_ab = (a["m"] & b["md"]).sum(); inter_ba = (b["m"] & a["md"]).sum()
        dice = (inter_ab + inter_ba) / (a["m"].sum() + b["m"].sum())
        res.append(dict(a=a["id"], b=b["id"], same_object=same_obj, dice=float(dice)))
    df = pd.DataFrame(res).sort_values("dice", ascending=False)
    df.to_csv(O + f"ink_{key}.csv", index=False)
    if not len(df): print(key, "no panels"); continue
    thr = max(0.93, float(np.percentile(df.dice, 99.5)))
    fl = df[(df.dice >= 0.97) | (df.dice >= thr)].copy(); fl["paper"] = key; fl["p995"] = float(np.percentile(df.dice, 99.5)); fl["median"] = float(df.dice.median())
    flags.append(fl)
    print(f"== {key}: {len(rows)} panels, {len(df)} pairs, median {df.dice.median():.3f}, p99.5 {np.percentile(df.dice,99.5):.3f}, flagged {len(fl)}")
    print(fl.head(20)[["a", "b", "same_object", "dice"]].round(3).to_string(index=False))
pd.concat(flags).to_csv(O + "ink_flags.csv", index=False)
