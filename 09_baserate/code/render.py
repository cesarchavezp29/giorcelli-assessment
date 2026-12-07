import sys, os, fitz
sys.stdout.reconfigure(encoding="utf-8")
# usage: render.py pdf page[,page...] [zoom]
pdf, pages = sys.argv[1], [int(x) for x in sys.argv[2].split(",")]
zoom = float(sys.argv[3]) if len(sys.argv) > 3 else 2.0
d = fitz.open(pdf)
base = os.path.splitext(os.path.basename(pdf))[0]
for p in pages:
    out = os.path.join(os.path.dirname(os.path.dirname(pdf)), "pages", f"{base}_p{p}.png")
    d[p - 1].get_pixmap(matrix=fitz.Matrix(zoom, zoom)).save(out)
    print(out)
