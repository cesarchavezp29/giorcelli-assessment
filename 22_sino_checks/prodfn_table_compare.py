"""Compare the production-function table of the Sino-Soviet working paper (NBER w29455, Table C.1)
with Table B2 of the TWI supplement (JPE 2022). Follows up a public observation by Dan Elton (X, 6 Dec 2026).
Reads the text layer of both PDFs, parses each sector block (4 methods x 3 coefficients, 3 SEs each, 3 shares),
and reports cell-by-cell agreement by sector position."""
import fitz, re, sys, csv, itertools
sys.stdout.reconfigure(encoding="utf-8")
ROOT = "D:/Giorcelli_Audit/"
SRC = {"sino": (ROOT + "downloads/sino_wp_versions/w29455_rev0.pdf", 72), "twi": (ROOT + "downloads/pkg_twi_jpe/20200781appendix.pdf", 32)}
NUM = re.compile(r"^\(?-?\d+\.\d+\)?\*{0,3}$")

def parse(path, page):
    lines = [l.strip() for l in fitz.open(path)[page - 1].get_text().split("\n") if l.strip()]
    print(path.split("/")[-1], "page", page, "|", [l for l in lines if l.startswith("Table")][:1])
    # split into bands: each band starts with sector names and has rows GNR, LP, OP, OLS, shares
    bands, cur, names = [], None, []
    out = []
    i = 0
    rows = ["GNR", "LP", "OP", "OLS"]
    # collect sector names (roman numeral headers)
    secs = [l for l in lines if re.match(r"^[IVX]+\.\s?\S", l)]
    # walk rows
    blocks = []   # list of (rowlabel, coefs, ses)
    k = 0
    while k < len(lines):
        if lines[k] in rows or lines[k].startswith(("Factor Share", "Expenditure Share")):
            lab = lines[k]; vals = []; k += 1
            while k < len(lines) and NUM.match(lines[k]):
                vals.append(lines[k]); k += 1
            blocks.append((lab, vals))
        else:
            k += 1
    # each band = 5 consecutive blocks (GNR, LP, OP, OLS, shares)
    table = {}  # (sector_index, row, coef) -> (coef, se)
    s0 = 0
    for b in range(0, len(blocks), 5):
        band = blocks[b:b + 5]
        nsec = len(band[4][1]) // 3
        for (lab, vals) in band[:4]:
            co = [v for v in vals if not v.startswith("(")]; se = [v for v in vals if v.startswith("(")]
            assert len(co) == nsec * 3 and len(se) == nsec * 3, (lab, len(co), len(se), nsec)
            for j in range(nsec * 3):
                table[(s0 + j // 3, lab, "lkm"[j % 3])] = (co[j].rstrip("*"), se[j].strip("()"))
        for j in range(nsec * 3):
            table[(s0 + j // 3, "Shares", "lkm"[j % 3])] = (band[4][1][j], "")
        s0 += nsec
    return secs, table

S, T = {}, {}
for key in SRC:
    S[key], T[key] = parse(*SRC[key])
    print(" sectors:", S[key])
ns, nt = len(S["sino"]), len(S["twi"])
print()
# position-by-position comparison and best match of each Sino sector against every TWI sector
def cmp(a, b):
    keys = [(r, c) for r in ["GNR", "LP", "OP", "OLS", "Shares"] for c in "lkm"]
    co = sum(T["sino"][(a, r, c)][0] == T["twi"][(b, r, c)][0] for r, c in keys if r != "Shares")
    se = sum(T["sino"][(a, r, c)][1] == T["twi"][(b, r, c)][1] for r, c in keys if r != "Shares")
    sh = sum(T["sino"][(a, "Shares", c)][0] == T["twi"][(b, "Shares", c)][0] for c in "lkm")
    return co, se, sh
rowsout = []
tot = [0, 0, 0]
for a in range(ns):
    best = max(range(nt), key=lambda b: sum(cmp(a, b)))
    c_same = cmp(a, a) if a < nt else (0, 0, 0)
    cb = cmp(a, best)
    print(f"Sino {S['sino'][a]:28s} vs TWI same position {S['twi'][a] if a<nt else '-':18s}: coef {c_same[0]}/12, se {c_same[1]}/12, shares {c_same[2]}/3 | best match {S['twi'][best]} {cb}")
    for i in range(3): tot[i] += c_same[i]
    for r in ["GNR", "LP", "OP", "OLS", "Shares"]:
        for c in "lkm":
            x, y = T["sino"][(a, r, c)], T["twi"][(a, r, c)]
            rowsout.append([S["sino"][a], S["twi"][a], r, "beta_" + c, x[0], y[0], int(x[0] == y[0]), x[1], y[1], int(x[1] == y[1]) if r != "Shares" else ""])
print(f"\nTOTAL same position, {ns} sectors: coefficients {tot[0]}/{ns*12}, standard errors {tot[1]}/{ns*12}, shares {tot[2]}/{ns*3}")
# differing cells
print("\nCells that differ (same position):")
for r in rowsout:
    if r[6] == 0 or r[9] == 0:
        print("  ", r[0], "|", r[2], r[3], "| sino", r[4], f"({r[7]})", "twi", r[5], f"({r[8]})")
# benchmark: agreement of TWI sectors with other TWI sectors (how often do two different sectors share cells)
import statistics
def cmp_tt(a, b):
    keys = [(r, c) for r in ["GNR", "LP", "OP", "OLS"] for c in "lkm"]
    return (sum(T["twi"][(a, r, c)][0] == T["twi"][(b, r, c)][0] for r, c in keys), sum(T["twi"][(a, r, c)][1] == T["twi"][(b, r, c)][1] for r, c in keys))
pairs = [cmp_tt(a, b) for a, b in itertools.combinations(range(nt), 2)]
print(f"\nBenchmark, pairs of different sectors inside TWI B2 ({len(pairs)} pairs): mean coefficients equal {statistics.mean(p[0] for p in pairs):.2f}/12 (max {max(p[0] for p in pairs)}), mean SEs equal {statistics.mean(p[1] for p in pairs):.2f}/12 (max {max(p[1] for p in pairs)})")
with open(ROOT + "22_sino_checks/prodfn_table_compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["sino_sector", "twi_sector", "method", "coef", "sino_value", "twi_value", "value_equal", "sino_se", "twi_se", "se_equal"]); w.writerows(rowsout)
