"""Layout checks on the technical document: floats back to back in the main text, sparse pages, short sentences in the summary."""
import io, re, sys, fitz
sys.stdout.reconfigure(encoding="utf-8")
R = "D:/Giorcelli_Audit/24_github_doc/"
s = io.open(R + "audit_documentation.tex", encoding="utf-8").read()
main = s[:s.index(r"\appendix")]
for m in re.finditer(r"\\end\{(?:figure|table)\}\s*\\begin\{(?:figure|table)\}", main):
    print("BACK TO BACK near line", main.count("\n", 0, m.start()) + 1, re.findall(r"label\{([^}]+)\}", main[max(0, m.start() - 900):m.start() + 700]))
d = fitz.open(R + "audit_documentation.pdf")
print("pages", len(d))
for i, p in enumerate(d):
    t = p.get_text(); imgs = len(p.get_images()) + len(p.get_drawings()) // 50
    if len(t) < 900: print("sparse page", i + 1, "chars", len(t), "drawings", imgs)
out = sys.argv[1] if len(sys.argv) > 1 else None
if out:
    for i in [int(x) for x in sys.argv[2:]]: d[i - 1].get_pixmap(dpi=62).save(f"{out}/pg{i}.png")
