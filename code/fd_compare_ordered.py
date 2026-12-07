"""FD (EJ 2023) Tables 3-5: ordered, cell-by-cell comparison of printed numbers against the Stata rerun.
Replaces the set-membership match in fd_compare_tables.py: a printed number counts only if it matches
the rerun value in the same position of the ordered sequence (longest common subsequence alignment)."""
import re, sys, glob, subprocess, os, difflib
sys.stdout.reconfigure(encoding="utf-8")
txt = open("00_inventory/txt/bianchi_giorcelli_fd_paper.txt", encoding="utf8").read()
lines = txt.splitlines()
def block(start, stop):
    i = next(k for k, l in enumerate(lines) if l.startswith(start))
    j = next(k for k, l in enumerate(lines) if k > i and (l.startswith(stop) or l.startswith("Notes")))
    return " ".join(lines[i:j])
def nums(s):
    s = s.replace("−", "-")
    return [x.replace(",", "").lstrip("-") for x in re.findall(r"-?\d[\d,]*\.\d+", s)]
outs = {}
for f in sorted(glob.glob("06_FD/work/rerun/*.xls")):
    r = subprocess.run([sys.executable, "-I", "code/xmlxls.py", f], capture_output=True, text=True, encoding="utf8")
    outs[os.path.basename(f)] = nums(r.stdout)
for title, stop in [("Table 3. Trends", "Table 4."), ("Table 4. Consequences", "Table 5."), ("Table 5. Effects", "Table 6")]:
    try:
        ps = nums(block(title, stop))
    except StopIteration:
        ps = nums(block(title, "Notes"))
    res = []
    for k, seq in outs.items():
        sm = difflib.SequenceMatcher(None, ps, seq, autojunk=False)
        res.append((sum(b.size for b in sm.get_matching_blocks()), k, sm))
    m, k, sm = max(res)
    unmatched = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag != "equal":
            unmatched.append((ps[i1:i2], outs[k][j1:j2][:len(ps[i1:i2]) + 2]))
    print(f"{title}: {len(ps)} printed numbers, {m} matched in order in {k}")
    for a, b in unmatched[:12]:
        print("   printed", a, " rerun", b)

print("\nMultiset match (each rerun number usable once), and distinctive numbers (>= 4 significant digits):")
from collections import Counter
for title, stop in [("Table 3. Trends", "Table 4."), ("Table 4. Consequences", "Table 5."), ("Table 5. Effects", "Table 6")]:
    try:
        ps = nums(block(title, stop))
    except StopIteration:
        ps = nums(block(title, "Notes"))
    best = None
    for k, seq in outs.items():
        c = Counter(seq); m = 0; md = 0; nd = 0
        for p in ps:
            dist = len(p.replace(".", "").lstrip("0")) >= 4
            nd += dist
            if c[p] > 0:
                c[p] -= 1; m += 1; md += dist
        if best is None or m > best[0]:
            best = (m, md, nd, k)
    m, md, nd, k = best
    print(f"{title}: {m}/{len(ps)} matched as multiset in {k}; distinctive {md}/{nd}")
