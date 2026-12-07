"""Sino-Soviet RES Figure 4 (p. 22, vector): compare output panels (A-C) with TFPQ panels (D-F) after aligning frames on axis ticks.
Per colour: share of items with an exact twin (<= 0.05 pt) and nearest-twin distance. Also maps the red series to data units
using the y-axis (0 and .25 tick marks) to express differences in log points. Output: 22_sino_checks/fig4_vector.csv
"""
import sys, numpy as np, pandas as pd
sys.argv = ["x"]; sys.stdout.reconfigure(encoding="utf-8")
exec(open("D:/Giorcelli_Audit/code/vector_compare.py", encoding="utf-8").read().split("a = items(")[0])
S = "D:/Giorcelli_Audit/downloads/site/papers/Giorcelli_Li_Technology_Transfer_China.pdf"
rows = []
for r1, r2, lab in [("335,63,461,155", "335,155,461,247", "C output single-diff vs F TFPQ single-diff"),
                    ("209,63,335,155", "209,155,335,247", "B output know-how vs E TFPQ know-how"),
                    ("83,63,209,155", "83,155,209,247", "A output physical vs D TFPQ physical")]:
    a = items(S, 22, r1); b = items(S, 22, r2)
    k = ("marker", (0.0, 0.0, 0.0)); A, B = a[k], b[k]
    j = np.abs(A[:, None, :] - B[None, :, :]).max(2).argmin(1); off = np.median(A - B[j], 0)
    print(f"== {lab}: frame offset {np.round(off, 3)}")
    for k in sorted(set(a) & set(b)):
        A, B = a[k], b[k] + off
        near = np.abs(A[:, None, :] - B[None, :, :]).max(2).min(1)
        rows.append(dict(pair=lab, kind=k[0], colour=str(k[1]), nA=len(A), nB=len(B), exact_twins=int((near <= 0.05).sum()), median_pt=float(np.median(near)), max_pt=float(near.max())))
        print(f"   {k}: A {len(A)} B {len(B)} | exact twin {(near <= 0.05).sum()} | median {np.median(near):.3f} max {near.max():.2f} pt")
pd.DataFrame(rows).to_csv("D:/Giorcelli_Audit/22_sino_checks/fig4_vector.csv", index=False)
