"""Extract plotted marker values from vector figures: small drawn items (w,h < 6 pt) inside a panel rect, grouped by stroke/fill colour,
mapped to data units with the panel's own y tick labels (linear fit of label value on label y-centre) and x tick labels.
Usage: python -I vector_extract.py PDF PAGE x0,y0,x1,y1 [x0,y0,x1,y1 ...]  -> prints per-colour marker (x_data, y_data) and pairwise comparison.
"""
import sys, re, fitz, numpy as np
sys.stdout.reconfigure(encoding="utf-8")
pdf, page = sys.argv[1], int(sys.argv[2]); rects = [fitz.Rect(*map(float, r.split(","))) for r in sys.argv[3:]]
pg = fitz.open(pdf)[page - 1]
words = pg.get_text("words"); dr = pg.get_drawings()
def num(s):
    s = s.replace("−", "-").replace("–", "-")
    return float(s) if re.fullmatch(r"-?\d*\.?\d+", s) else None
def axis(r):
    left = [(num(w[4]), (w[1] + w[3]) / 2, (w[0]+w[2])/2) for w in words if num(w[4]) is not None and w[2] <= r.x0 + 30 and w[0] >= r.x0 - 40 and r.y0 - 5 <= (w[1]+w[3])/2 <= r.y1 + 5]
    bot = [(num(w[4]), (w[0] + w[2]) / 2) for w in words if num(w[4]) is not None and w[1] >= r.y1 - 30 and w[1] <= r.y1 + 15 and r.x0 <= (w[0]+w[2])/2 <= r.x1]
    out = {}
    if len(left) >= 2:
        v, y = np.array([a[0] for a in left]), np.array([a[1] for a in left]); out["y"] = np.polyfit(y, v, 1)
    if len(bot) >= 2:
        v, x = np.array([a[0] for a in bot]), np.array([a[1] for a in bot]); out["x"] = np.polyfit(x, v, 1)
    return out, left, bot
res = []
for r in rects:
    ax, left, bot = axis(r)
    pts = {}
    for d in dr:
        q = d["rect"]
        if q.width < 6 and q.height < 6 and r.contains(q):
            col = tuple(round(c, 2) for c in (d.get("fill") or d.get("color") or (0, 0, 0)))
            cx, cy = (q.x0 + q.x1) / 2, (q.y0 + q.y1) / 2
            pts.setdefault(col, set()).add((round(cx, 2), round(cy, 2)))
    print(f"== rect {tuple(round(v) for v in r)} y-ticks {[(a[0]) for a in left]} x-ticks {[a[0] for a in bot]}")
    conv = {}
    for col, s in sorted(pts.items(), key=lambda t: -len(t[1])):
        s = sorted(s)
        xs = [np.polyval(ax["x"], p[0]) if "x" in ax else p[0] for p in s]; ys = [np.polyval(ax["y"], p[1]) if "y" in ax else p[1] for p in s]
        conv[col] = list(zip(xs, ys))
        print(f"   colour {col}: {len(s)} markers; first 12 (x,y): " + " ".join(f"({x:.2f},{y:.4f})" for x, y in conv[col][:12]))
    res.append(conv)
if len(res) == 2:
    for col in set(res[0]) & set(res[1]):
        a, b = res[0][col], res[1][col]
        if len(a) == len(b) and len(a) > 3:
            dy = np.array([p[1] for p in a]) - np.array([p[1] for p in b])
            print(f"compare colour {col}: n {len(a)} max|dy| {np.abs(dy).max():.5f} mean|dy| {np.abs(dy).mean():.5f} corr {np.corrcoef([p[1] for p in a],[p[1] for p in b])[0,1]:.5f}")
