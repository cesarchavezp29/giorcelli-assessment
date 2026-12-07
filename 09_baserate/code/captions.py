import sys, re, glob, os, fitz
sys.stdout.reconfigure(encoding="utf-8")
for f in sorted(glob.glob(os.path.join(sys.argv[1], "*.pdf"))):
    d = fitz.open(f)
    print("==", os.path.basename(f))
    for i, p in enumerate(d):
        t = p.get_text()
        for line in t.splitlines():
            if re.match(r"\s*(Table|TABLE)\s*[A-Z]?\.?\d+[\.:\s\-—]", line):
                s = line.strip()
                if re.search(r"(summ|descrip|balance|charact|mean|sample|statistic|data)", s, re.I):
                    print(i + 1, s[:110])
