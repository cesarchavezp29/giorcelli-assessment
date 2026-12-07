"""Compare vector-drawn items of two panels with identical axes: every drawing item inside each rect, position relative to the rect's
top-left corner, matched by colour and item type (marker = w,h < 6 pt; segment otherwise). Reports, per colour, the number of items,
how many have an exact counterpart (within tol pt) in the other panel, and max offset of nearest counterparts.
Usage: python -I vector_compare.py PDF PAGE x0,y0,x1,y1 PDF2 PAGE2 x0,y0,x1,y1 [tol]
"""
import sys, fitz, numpy as np
sys.stdout.reconfigure(encoding="utf-8")
def items(pdf, page, r):
    pg = fitz.open(pdf)[int(page) - 1]; r = fitz.Rect(*map(float, r.split(",")))
    out = {}
    for d in pg.get_drawings():
        q = d["rect"]
        if not r.contains(q) or (q.width > r.width * 0.8 and q.height > r.height * 0.5): continue
        col = tuple(round(c, 2) for c in (d.get("fill") or d.get("color") or (0, 0, 0)))
        kind = "marker" if q.width < 6 and q.height < 6 else "segment"
        out.setdefault((kind, col), []).append((q.x0 - r.x0, q.y0 - r.y0, q.x1 - r.x0, q.y1 - r.y0))
    return {k: np.array(v) for k, v in out.items()}
a = items(*sys.argv[1:4]); b = items(*sys.argv[4:7]); tol = float(sys.argv[7]) if len(sys.argv) > 7 else 0.05
for k in sorted(set(a) | set(b)):
    A, B = a.get(k, np.zeros((0, 4))), b.get(k, np.zeros((0, 4)))
    if len(A) == 0 or len(B) == 0:
        print(f"{k}: A {len(A)} B {len(B)} (one side only)"); continue
    D = np.abs(A[:, None, :] - B[None, :, :]).max(2); near = D.min(1)
    print(f"{k}: A {len(A)} B {len(B)} | A items with exact twin in B (<= {tol} pt): {(near <= tol).sum()} | median nearest {np.median(near):.3f} pt, max {near.max():.2f}")
