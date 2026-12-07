"""Cross-paper scan for repeated tables. For every document on file (papers, appendices, working-paper versions) it
extracts, page by page, (a) the sequence of all decimal numbers and (b) the sequence of numbers in parentheses
(standard errors). It then looks for runs of consecutive numbers shared by two documents that belong to DIFFERENT
papers: a run of at least RUN_ALL numbers of any kind, or at least RUN_SE consecutive standard errors.
Different versions of the same paper are mapped to one family and never compared with each other.
Output: 26_cross_paper/table_scan_hits.csv (every shared run, with page and the numbers)."""
import fitz, glob, re, os, sys, csv, itertools, collections
sys.stdout.reconfigure(encoding="utf-8")
ROOT = "D:/Giorcelli_Audit/"
OUT = ROOT + "26_cross_paper/"; os.makedirs(OUT, exist_ok=True)
FAMILY = [("sino", ["giorcelli_li", "w29455", "tsinghua"]), ("twi", ["twi", "w28833", "20200781", "719277"]), ("aer", ["productivity_program", "transfers_technology", "origin_firm", "dissertation"]),
          ("fd", ["_fd_", "fd_full", "w29538"]), ("marshall", ["marshall", "w29537"]), ("stem", ["stem", "w25928"]), ("opera", ["copyright", "opera", "w26885"]),
          ("defund", ["defund"]), ("culture", ["glm_", "w25429"]), ("esmwt", ["esmwt"]), ("closinggap", ["closingproductivity", "w31959"]), ("americanway", ["american_way", "w31980"]),
          ("lpg", ["lpg"]), ("pows", ["pows"]), ("civvict", ["civilian"]), ("professionals", ["professionals"])]
def fam(name):
    n = name.lower()
    for f, keys in FAMILY:
        if any(k in n for k in keys): return f
    return None
files = sorted(set(glob.glob(ROOT + "downloads/site/papers/*.pdf") + glob.glob(ROOT + "00_inventory/wp/*.pdf") + glob.glob(ROOT + "downloads/sino_wp_versions/*.pdf")
                   + glob.glob(ROOT + "downloads/pkg_twi_jpe/*.pdf")))
files = [f for f in files if "slides" not in f.lower() and "cv" not in os.path.basename(f).lower()]
NUM = re.compile(r"\(?-?\d*\.\d+\)?")
docs = []
for f in files:
    fm = fam(os.path.basename(f))
    if fm is None: print("no family:", os.path.basename(f)); continue
    allseq, seseq = [], []
    try: d = fitz.open(f)
    except Exception as e: print("ERR", f, e); continue
    for pno, p in enumerate(d):
        for tok in NUM.findall(p.get_text()):
            v = tok.strip("()")
            if v.startswith("."): v = "0" + v
            if v.startswith("-."): v = "-0" + v[1:]
            allseq.append((v, pno + 1))
            if tok.startswith("(") and tok.endswith(")"): seseq.append((v, pno + 1))
    docs.append({"file": os.path.basename(f), "fam": fm, "all": allseq, "se": seseq})
    print(f"{os.path.basename(f):60s} {fm:12s} numbers {len(allseq):6d} se {len(seseq):5d}")

def grams(seq, n):
    g = collections.defaultdict(list)
    vals = [v for v, _ in seq]
    for i in range(len(vals) - n + 1):
        w = tuple(vals[i:i + n])
        if len(set(w)) < max(3, n // 3): continue          # skip runs of one repeated value (0.00 0.00 ...)
        g[w].append(i)
    return g
def scan(kind, n):
    hits = []
    G = [grams(d[kind], n) for d in docs]
    for a, b in itertools.combinations(range(len(docs)), 2):
        if docs[a]["fam"] == docs[b]["fam"]: continue
        common = set(G[a]) & set(G[b])
        if not common: continue
        # merge overlapping grams into maximal runs in doc a
        starts = sorted(i for w in common for i in G[a][w])
        runs, s0, prev = [], starts[0], starts[0]
        for i in starts[1:]:
            if i > prev + 1: runs.append((s0, prev + n)); s0 = i
            prev = i
        runs.append((s0, prev + n))
        for (i0, i1) in runs:
            vals = [v for v, _ in docs[a][kind][i0:i1]]
            jb = G[b][tuple(vals[:n])][0]
            hits.append([kind, i1 - i0, docs[a]["fam"], docs[a]["file"], docs[a][kind][i0][1], docs[b]["fam"], docs[b]["file"], docs[b][kind][jb][1], " ".join(vals[:60])])
    return hits
RUN_ALL, RUN_SE = 8, 10
H = scan("all", RUN_ALL) + scan("se", RUN_SE)
H.sort(key=lambda r: -r[1])
with open(OUT + "table_scan_hits.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["kind", "run_length", "family_a", "file_a", "page_a", "family_b", "file_b", "page_b", "numbers"]); w.writerows(H)
print("\nhits:", len(H))
seen = set()
for r in H:
    key = (r[0], tuple(sorted([r[2], r[5]])), r[8][:40])
    if key in seen: continue
    seen.add(key)
    print(f"{r[0]:3s} run {r[1]:3d} | {r[2]} {r[3]} p{r[4]}  <->  {r[5]} {r[6]} p{r[7]} | {r[8][:110]}")
    if len(seen) > 60: break
