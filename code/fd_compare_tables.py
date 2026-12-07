"""Match every number printed in FD published Tables 3-5 against the Stata rerun outputs."""
import re, sys, glob, subprocess, os
sys.stdout.reconfigure(encoding="utf-8")
txt = open("00_inventory/txt/bianchi_giorcelli_fd_paper.txt", encoding="utf8").read()
lines = txt.splitlines()
def block(start, stop):
    i = next(k for k, l in enumerate(lines) if l.startswith(start))
    j = next(k for k, l in enumerate(lines) if k > i and (l.startswith(stop) or l.startswith("Notes")))
    return " ".join(lines[i:j])
def nums(s):
    s = s.replace("−", "-")
    return [x.replace(",", "") for x in re.findall(r"-?\d[\d,]*\.\d+", s)]
sys.path.insert(0, "code")
outs = {}
for f in sorted(glob.glob("06_FD/work/rerun/*.xls")):
    r = subprocess.run([sys.executable, "-I", "code/xmlxls.py", f], capture_output=True, text=True, encoding="utf8")
    outs[os.path.basename(f)] = set(nums(r.stdout)) | {x.lstrip("-") for x in nums(r.stdout)}
for title, stop in [("Table 3. Trends", "Table 4."), ("Table 4. Consequences", "Table 5."), ("Table 5. Effects", "Table 6")]:
    try:
        b = block(title, stop)
    except StopIteration:
        b = block(title, "Notes")
    ps = nums(b)
    best = max(outs, key=lambda k: sum(p in outs[k] or p.lstrip("-") in outs[k] for p in ps))
    hit = [p for p in ps if p in outs[best] or p.lstrip("-") in outs[best]]
    miss = [p for p in ps if p not in hit]
    print(f"{title}: {len(ps)} numbers, best file {best}: matched {len(hit)}; unmatched: {miss[:60]}")
