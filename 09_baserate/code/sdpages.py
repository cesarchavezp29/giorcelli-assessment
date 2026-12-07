import sys, re, glob, os, fitz
sys.stdout.reconfigure(encoding="utf-8")
for f in sorted(glob.glob(os.path.join(sys.argv[1], "*.pdf"))):
    d = fitz.open(f)
    out = []
    for i, p in enumerate(d):
        t = p.get_text()
        if re.search(r"\bMean\b", t, re.I) and re.search(r"(S\.\s?D\.|\bSD\b|Std|Standard dev|St\. ?dev|\bsd\b)", t):
            head = " / ".join(l.strip() for l in t.splitlines()[:4])[:150]
            out.append(f"  p{i+1}: {head}")
    print("==", os.path.basename(f), d.page_count, "pages, text chars p1:", len(d[0].get_text()))
    print("\n".join(out))
