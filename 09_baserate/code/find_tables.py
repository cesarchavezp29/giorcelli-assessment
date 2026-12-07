import sys, re, glob, os, fitz
sys.stdout.reconfigure(encoding="utf-8")
pat = re.compile(r"(summary statistics|descriptive statistics|balance|summary stat|descriptive stat|pre-?treatment characteristics|sample characteristics)", re.I)
for f in sorted(glob.glob(os.path.join(sys.argv[1], "*.pdf"))):
    d = fitz.open(f)
    hits = []
    for i, p in enumerate(d):
        t = p.get_text()
        for line in t.splitlines()[:60]:
            if re.match(r"\s*(Table|TABLE)\s*[A-Z]?\d", line) and pat.search(t[:1500]):
                hits.append((i + 1, line.strip()[:90]))
                break
    print(os.path.basename(f), hits)
