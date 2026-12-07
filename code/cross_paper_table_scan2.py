"""Second cross-paper scan, tolerant to edits. Two tests on every pair of pages from DIFFERENT papers.
(A) Rare-number overlap: numbers with at least three significant digits (integers of three or more digits that are not
    years, and decimals such as 618.26 or 0.073) that appear in at most three paper families. Page pairs are ranked by
    how many such numbers they share.
(B) Fuzzy aligned windows: windows of W consecutive numbers (all numbers, and standard errors only) where at least
    K positions are equal, allowing digit edits in the others. Windows with few distinct values are skipped.
Output: 26_cross_paper/table_scan2_rare.csv and table_scan2_fuzzy.csv."""
import fitz, glob, re, os, sys, csv, itertools, collections
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, "D:/Giorcelli_Audit/code")
ROOT = "D:/Giorcelli_Audit/"; OUT = ROOT + "26_cross_paper/"
import importlib.util
spec = importlib.util.spec_from_file_location("s1", ROOT + "code/cross_paper_table_scan.py")
src = open(ROOT + "code/cross_paper_table_scan.py", encoding="utf-8").read().split("NUM = re.compile")[0]
exec(src)                                    # reuses FAMILY, fam() and the file list
TOK = re.compile(r"\(?-?\d[\d,]*\.?\d*\)?")
def norm(t):
    v = t.strip("()").replace(",", "")
    return v.rstrip(".")
def sig(v):
    d = v.lstrip("-").replace(".", "").lstrip("0")
    return len(d)
pages = []   # (file, fam, page, tokens[list of (value, is_se)])
for f in files:
    fm = fam(os.path.basename(f))
    if fm is None: continue
    for pno, p in enumerate(fitz.open(f)):
        toks = [(norm(t), t.startswith("(") and t.endswith(")")) for t in TOK.findall(p.get_text())]
        toks = [(v, s) for v, s in toks if v and v != "-"]
        if len(toks) >= 12: pages.append((os.path.basename(f), fm, pno + 1, toks))
print("pages with tables or numbers:", len(pages))
# ---------- (A) rare numbers
def distinctive(v):
    if sig(v) < 3: return False
    if "." not in v:
        try: x = int(v)
        except ValueError: return False
        if 1700 <= x <= 2030 or x < 100: return False
    return True
famcount = collections.defaultdict(set)
for f, fm, pg, toks in pages:
    for v, _ in toks:
        if distinctive(v): famcount[v].add(fm)
rare = {v for v, s in famcount.items() if 2 <= len(s) <= 3}
idx = collections.defaultdict(set)
for i, (f, fm, pg, toks) in enumerate(pages):
    for v in {v for v, _ in toks if v in rare}: idx[v].add(i)
pair = collections.Counter(); shared = collections.defaultdict(set)
for v, ids in idx.items():
    for a, b in itertools.combinations(sorted(ids), 2):
        if pages[a][1] != pages[b][1]: pair[(a, b)] += 1; shared[(a, b)].add(v)
rowsA = []
for (a, b), n in pair.most_common():
    if n < 4: break
    rowsA.append([n, pages[a][1], pages[a][0], pages[a][2], pages[b][1], pages[b][0], pages[b][2], " ".join(sorted(shared[(a, b)]))])
with open(OUT + "table_scan2_rare.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow(["shared_rare_numbers", "family_a", "file_a", "page_a", "family_b", "file_b", "page_b", "numbers"]); w.writerows(rowsA)
print("\n(A) page pairs sharing at least 4 rare numbers:", len(rowsA))
seen = set()
for r in rowsA:
    k = (tuple(sorted([r[1], r[4]])), r[7][:30])
    if k in seen: continue
    seen.add(k); print(f"  {r[0]:3d} | {r[1]} {r[2]} p{r[3]} <-> {r[4]} {r[5]} p{r[6]} | {r[7][:120]}")
    if len(seen) >= 40: break
# ---------- (B) fuzzy windows
def fuzzy(kind, W, K):
    out = []
    seqs = []
    for f, fm, pg, toks in pages:
        s = [v for v, se in toks if (se if kind == "se" else True) and "." in v]
        seqs.append(s)
    # index windows by every (position, value) pair pattern: use anchors of 3 equal consecutive values to propose alignments
    anchor = collections.defaultdict(list)
    for i, s in enumerate(seqs):
        for j in range(len(s) - 2):
            t = tuple(s[j:j + 3])
            if len(set(t)) >= 2: anchor[t].append((i, j))
    cand = set()
    for t, locs in anchor.items():
        if len(locs) > 60: continue
        for (i, j), (i2, j2) in itertools.combinations(locs, 2):
            if pages[i][1] != pages[i2][1]: cand.add((i, i2, j - j2))
    best = {}
    for i, i2, off in cand:
        a, b = seqs[i], seqs[i2]
        lo = max(0, off); hi = min(len(a), len(b) + off)
        if hi - lo < W: continue
        eq = [a[k] == b[k - off] for k in range(lo, hi)]
        run = sum(eq[:W]); top, pos = run, 0
        for k in range(W, len(eq)):
            run += eq[k] - eq[k - W]
            if run > top: top, pos = run, k - W + 1
        if top >= K:
            wa = a[lo + pos: lo + pos + W]
            if len(set(wa)) < W // 2: continue
            key = (i, i2)
            if key not in best or top > best[key][0]: best[key] = (top, " ".join(wa), " ".join(b[lo + pos - off: lo + pos - off + W]), sum(eq), len(eq))
    for (i, i2), (top, wa, wb, tot, ln) in best.items():
        out.append([kind, top, W, tot, ln, pages[i][1], pages[i][0], pages[i][2], pages[i2][1], pages[i2][0], pages[i2][2], wa, wb])
    return out
rowsB = fuzzy("all", 16, 12) + fuzzy("se", 14, 12)
rowsB.sort(key=lambda r: (-r[3], -r[1]))
with open(OUT + "table_scan2_fuzzy.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow(["kind", "equal_in_best_window", "window", "equal_on_overlap", "overlap_length", "family_a", "file_a", "page_a", "family_b", "file_b", "page_b", "numbers_a", "numbers_b"]); w.writerows(rowsB)
print("\n(B) fuzzy aligned windows:", len(rowsB))
seen = set()
for r in rowsB:
    k = (r[0], tuple(sorted([r[5], r[8]])), r[11][:25])
    if k in seen: continue
    seen.add(k); print(f"  {r[0]:3s} {r[1]}/{r[2]} (overlap {r[3]}/{r[4]}) | {r[5]} {r[6]} p{r[7]} <-> {r[8]} {r[9]} p{r[10]}\n       A: {r[11][:110]}\n       B: {r[12][:110]}")
    if len(seen) >= 30: break

# ---------- (C) fuzzy windows over ALL numeric tokens, integers included (summary-statistics tables)
def fuzzy_all(W, K):
    seqs = [[v for v, se in toks] for f, fm, pg, toks in pages]
    anchor = collections.defaultdict(list)
    for i, s in enumerate(seqs):
        for j in range(len(s) - 2):
            t = tuple(s[j:j + 3])
            if sum(sig(x) >= 3 for x in t) >= 1 and len(set(t)) == 3: anchor[t].append((i, j))
    cand = set()
    for t, locs in anchor.items():
        if len(locs) > 40: continue
        for (i, j), (i2, j2) in itertools.combinations(locs, 2):
            if pages[i][1] != pages[i2][1]: cand.add((i, i2, j - j2))
    best = {}
    for i, i2, off in cand:
        a, b = seqs[i], seqs[i2]
        lo = max(0, off); hi = min(len(a), len(b) + off)
        if hi - lo < W: continue
        eq = [a[k] == b[k - off] for k in range(lo, hi)]
        run = sum(eq[:W]); top, pos = run, 0
        for k in range(W, len(eq)):
            run += eq[k] - eq[k - W]
            if run > top: top, pos = run, k - W + 1
        wa = a[lo + pos: lo + pos + W]
        if top >= K and len(set(wa)) >= W * 0.6 and sum(sig(x) >= 3 for x in wa) >= W // 3:
            if (i, i2) not in best or top > best[(i, i2)][0]: best[(i, i2)] = (top, " ".join(wa), " ".join(b[lo + pos - off: lo + pos - off + W]))
    return [[top, W, pages[i][1], pages[i][0], pages[i][2], pages[i2][1], pages[i2][0], pages[i2][2], wa, wb] for (i, i2), (top, wa, wb) in best.items()]
rowsC = sorted(fuzzy_all(16, 10), key=lambda r: -r[0])
with open(OUT + "table_scan2_fuzzy_all.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow(["equal_in_window", "window", "family_a", "file_a", "page_a", "family_b", "file_b", "page_b", "numbers_a", "numbers_b"]); w.writerows(rowsC)
print("\n(C) fuzzy windows over all numbers:", len(rowsC))
seen = set()
for r in rowsC:
    k = (tuple(sorted([r[2], r[5]])), r[8][:25])
    if k in seen: continue
    seen.add(k); print(f"  {r[0]}/{r[1]} | {r[2]} {r[3]} p{r[4]} <-> {r[5]} {r[6]} p{r[7]}\n       A: {r[8][:120]}\n       B: {r[9][:120]}")
    if len(seen) >= 30: break

# ---------- (D) shared row fragments: runs of four consecutive numbers with at least two decimals, tolerant to inserted columns
def frag(toks):
    s = [v for v, se in toks]; out = set()
    for j in range(len(s) - 3):
        t = tuple(s[j:j + 4])
        if sum("." in x for x in t) >= 2 and len(set(t)) >= 3 and sum(sig(x) >= 3 for x in t) >= 1: out.add(t)
    return out
F = [frag(p[3]) for p in pages]
inv = collections.defaultdict(set)
for i, fs in enumerate(F):
    for t in fs: inv[t].add(i)
pc = collections.defaultdict(set)
for t, ids in inv.items():
    if len({pages[i][1] for i in ids}) < 2 or len(ids) > 30: continue
    for a, b in itertools.combinations(sorted(ids), 2):
        if pages[a][1] != pages[b][1]: pc[(a, b)].add(t)
rowsD = sorted([[len(v), pages[a][1], pages[a][0], pages[a][2], pages[b][1], pages[b][0], pages[b][2], " | ".join(" ".join(t) for t in sorted(v))] for (a, b), v in pc.items() if len(v) >= 1], key=lambda r: -r[0])
with open(OUT + "table_scan2_fragments.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow(["shared_fragments", "family_a", "file_a", "page_a", "family_b", "file_b", "page_b", "fragments"]); w.writerows(rowsD)
print("\n(D) page pairs sharing at least one four-number fragment:", len(rowsD))
seen = set()
for r in rowsD:
    k = (tuple(sorted([r[1], r[4]])), r[7][:30])
    if k in seen: continue
    seen.add(k); print(f"  {r[0]:3d} | {r[1]} {r[2]} p{r[3]} <-> {r[4]} {r[5]} p{r[6]}\n       {r[7][:230]}")
    if len(seen) >= 40: break
