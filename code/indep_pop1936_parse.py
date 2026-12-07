"""1936 census population by municipality at 1991 boundaries, from ISTAT, 'Popolazione residente dei comuni. Censimenti dal 1861 al
1991. Circoscrizioni territoriali al 20 ottobre 1991', Tavola 3 (scanned volume with OCR layer, pages 265-392 of the PDF).
A row is accepted only if its OCR'd 1991 value equals the official 1991 population of the municipality it is aligned to."""
import re
import sys
import fitz
import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
O = "D:/Giorcelli_Audit/27_independent_exposure/"
d = fitz.open(O + "istat_pop1936/Pop_res_cens_1861_1991.pdf")
YEARS = ["1861", "1871", "1881", "1901", "1911", "1921", "1931", "1936", "1951", "1961", "1971", "1981", "1991"]


def num(s):
    s = s.replace(".", "").replace(",", "").replace("O", "0").replace("o", "0").replace("l", "1").replace("I", "1")
    return int(s) if re.fullmatch(r"\d+", s) else None


rows = []
for pg in range(264, 392):
    w = d[pg].get_text("words")
    hdr = {}
    for x in w:
        if x[4] in YEARS and x[1] < 80:
            hdr.setdefault(x[4], (x[0] + x[2]) / 2)
    if not {"1936", "1951", "1991", "1981"} <= set(hdr):
        rows.append(dict(page=pg + 1, y=np.nan, v1936=None, v1951=None, v1991=None, problem="header not read"))
        continue
    step = (hdr["1991"] - hdr["1936"]) / 5
    cols = {}
    for x in w:
        if x[1] < 70 or x[1] > 745:
            continue
        cx = (x[0] + x[2]) / 2
        for yv in ["1936", "1951", "1991"]:
            if abs(cx - hdr[yv]) < step * 0.48:
                cols.setdefault(yv, []).append((round((x[1] + x[3]) / 2, 1), x[4]))
    ys = sorted(set(y for v in cols.values() for y, _ in v))
    lines = []
    for y in ys:  # merge y within 3 points
        if lines and y - lines[-1] < 3.5:
            continue
        lines.append(y)
    for y in lines:
        r = dict(page=pg + 1, y=y)
        for yv in ["1936", "1951", "1991"]:
            c = [s for (yy, s) in cols.get(yv, []) if abs(yy - y) < 3.5]
            r["v" + yv] = num("".join(c)) if c else None
            r["raw" + yv] = " ".join(c)
        rows.append(r)
T = pd.DataFrame(rows)
T.to_csv(O + "istat_pop1936/tavola3_ocr_rows.csv", index=False)
print("OCR rows:", len(T), "| pages:", T.page.nunique(), "| rows with a 1991 value:", int(T.v1991.notna().sum()), "| with a 1936 value:", int(T.v1936.notna().sum()))

# ---- alignment to the official list: within each page the municipalities appear in code order; match on exact 1991 population
I = pd.read_csv(O + "istat1991_municipalities.csv").sort_values("pro_com").reset_index(drop=True)
pop = I.POP_1991.to_numpy()
import difflib
out = []
pos = 0
G1 = T[T.v1991.notna()]
vals = G1.v1991.to_numpy().astype(int)
recs = list(G1.itertuples())
sm_ = difflib.SequenceMatcher(None, vals.tolist(), pop.tolist(), autojunk=False)
for blk in sm_.get_matching_blocks():  # order-preserving alignment of the OCR'd 1991 column with the official 1991 list
    for k in range(blk.size):
        r = recs[blk.a + k]; j = blk.b + k
        out.append(dict(pro_com=int(I.pro_com[j]), page=r.page, pop1936=r.v1936, pop1951=r.v1951, pop1991=int(vals[blk.a + k])))
M = pd.DataFrame(out).drop_duplicates("pro_com")
M.to_csv(O + "istat_pop1936/pop1936_municipal.csv", index=False)
print("municipalities aligned by exact 1991 population:", len(M), "of", len(I), "| with a 1936 value:", int(M.pop1936.notna().sum()))
# validation against an independent column: package 1951 population
c = pd.read_stata("D:/Giorcelli_Audit/06_FD/work/data/census_8mila.dta", convert_categoricals=False)
c51 = c[c.year == 1951].set_index("pro_com").popolazione_residente
XW = pd.read_csv(O + "v3_crosswalk_1991_to_package.csv").set_index("pro_com").pkg_code
v = M.assign(pkg=M.pro_com.map(XW)); v = v[~v.pkg.duplicated(keep=False)]; v["p51"] = v.pkg.map(c51)
v = v.dropna(subset=["p51", "pop1951"])
print("check of the OCR on 1951 against the package's 1951 census population: identical", int((v.p51 == v.pop1951).sum()), "of", len(v),
      "| within 1%:", int((np.abs(v.pop1951 / v.p51 - 1) < 0.01).sum()))
x = M.dropna(subset=["pop1936"]); r = x.pop1936 / x.pop1951
print("1936/1951 ratio: median", round(float(r.median()), 3), "| outside 0.5-2:", int(((r < 0.5) | (r > 2)).sum()))
print("total 1936 population in aligned municipalities:", int(x.pop1936.sum()))
