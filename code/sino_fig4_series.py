"""Sino-Soviet RES Figure 4 (p. 22): recover each plotted series (filled markers) and CI caps per panel, in data units.
y calibration: the panel's three horizontal y-axis ticks = 0, .25, .5 (labels drawn as glyphs; values read from the rendered figure).
x: markers sorted left to right = event years -5..40. Output: 22_sino_checks/fig4_series.csv and comparison printout.
"""
import fitz, sys, numpy as np, pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
pg = fitz.open("D:/Giorcelli_Audit/downloads/site/papers/Giorcelli_Li_Technology_Transfer_China.pdf")[21]
R = {"A": (83, 63, 209, 155), "B": (209, 63, 335, 155), "C": (335, 63, 461, 155), "D": (83, 155, 209, 247), "E": (209, 155, 335, 247), "F": (335, 155, 461, 247)}
COL = {(0.76, 0.02, 0.2): "know-how", (0.0, 0.55, 0.74): "physical", (0.38, 0.38, 0.38): "no transfers"}
rows = []
for lab, rr in R.items():
    r = fitz.Rect(*rr); yt = []; xt = []; mk = {}; caps = {}
    for d in pg.get_drawings():
        q = d["rect"]
        if not r.contains(q): continue
        col = tuple(round(x, 2) for x in (d.get("fill") or d.get("color") or (0, 0, 0)))
        if col == (0.0, 0.0, 0.0) and d["type"] == "s" and abs(q.width - 1.3) < 0.15 and q.height < 0.05: yt.append((q.y0 + q.y1) / 2)
        if col == (0.0, 0.0, 0.0) and d["type"] == "s" and abs(q.height - 1.3) < 0.15 and q.width < 0.05: xt.append(((q.x0 + q.x1) / 2, q.y0))
        if col in COL and d["type"] == "f" and q.width < 2.5 and q.height < 2.5: mk.setdefault(COL[col], []).append(((q.x0 + q.x1) / 2, (q.y0 + q.y1) / 2))
        if col in COL and d["type"] == "s" and abs(q.width - 1.4) < 0.15 and q.height < 0.05: caps.setdefault(COL[col], []).append(((q.x0 + q.x1) / 2, q.y0))
    yt = sorted(yt)
    assert len(yt) == 3, (lab, yt)
    f = np.polyfit(yt, [0.5, 0.25, 0.0], 1)
    xt = sorted(xt); assert len(xt) == 10, (lab, len(xt))
    fx = np.polyfit([x for x, _ in xt], [-5, 0, 5, 10, 15, 20, 25, 30, 35, 40], 1); axis_y = min(y for _, y in xt)
    for s, pts in mk.items():
        pts = sorted(p for p in pts if p[1] < axis_y - 0.5)
        yrs = [float(np.polyval(fx, x)) for x, _ in pts]
        assert max(abs(v - round(v)) for v in yrs) < 0.2, (lab, s, yrs)
        for (x, y), yr in zip(pts, yrs):
            i = round(yr) + 5
            cc = sorted([c[1] for c in caps.get(s, []) if abs(c[0] - x) < 0.3])
            rows.append(dict(panel=lab, series=s, year=i - 5, b=float(np.polyval(f, y)), hi=float(np.polyval(f, cc[0])) if len(cc) == 2 else np.nan, lo=float(np.polyval(f, cc[1])) if len(cc) == 2 else np.nan, n_points=len(pts)))
df = pd.DataFrame(rows); df.to_csv("D:/Giorcelli_Audit/22_sino_checks/fig4_series.csv", index=False)
df = df.drop_duplicates(["panel", "series", "year"])
for (pn, se), g in df.groupby(["panel", "series"]):
    miss = sorted(set(range(-5, 41)) - set(g.year))
    if miss: print("missing markers:", pn, se, miss)
print(df.groupby(["panel", "series"]).agg(n=("b", "size"), mean_b=("b", "mean"), b_y40=("b", "last")).round(3).to_string())
W = df.pivot_table(index=["series", "year"], columns="panel", values="b")
for s in ["know-how", "physical", "no transfers"]:
    w = W.loc[s]
    def d(a, b):
        if a in w and b in w and w[a].notna().any() and w[b].notna().any():
            x = (w[a] - w[b]).abs(); return f"{x.max():.4f} (mean {x.mean():.4f})"
        return "-"
    print(f"{s:13s} | max|C-F| {d('C','F')} | max|A-D| {d('A','D')} | max|B-E| {d('B','E')} | max|A-C| {d('A','C')} | max|B-C| {d('B','C')} | max|D-F| {d('D','F')} | max|E-F| {d('E','F')}")

W2 = df.pivot_table(index="year", columns=["panel", "series"], values="b")
idB = W2[("B", "know-how")] - (W2[("C", "know-how")] - W2[("C", "physical")])
idE = W2[("E", "know-how")] - (W2[("F", "know-how")] - W2[("F", "physical")])
idA = W2[("A", "physical")] - (W2[("C", "physical")] - W2[("C", "no transfers")])
idD = W2[("D", "physical")] - (W2[("F", "physical")] - W2[("F", "no transfers")])
print("identity residual B - (C_kh - C_ph): max", round(idB.abs().max(), 4), "mean", round(idB.abs().mean(), 4))
print("identity residual E - (F_kh - F_ph): max", round(idE.abs().max(), 4), "mean", round(idE.abs().mean(), 4))
print("identity residual A - (C_ph - C_nt): max", round(idA.abs().max(), 4), "mean", round(idA.abs().mean(), 4))
print("identity residual D - (F_ph - F_nt): max", round(idD.abs().max(), 4), "mean", round(idD.abs().mean(), 4))
print(pd.DataFrame({"B": W2[("B","know-how")], "E": W2[("E","know-how")], "C_kh": W2[("C","know-how")], "F_kh": W2[("F","know-how")], "C_ph": W2[("C","physical")], "F_ph": W2[("F","physical")], "A": W2[("A","physical")], "D": W2[("D","physical")]}).iloc[::3].round(3).to_string())
