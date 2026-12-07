"""Render given PDF pages (1-based) to PNG at 150 dpi. Usage: python -I agent_render.py <pdf> <outdir> <tag> <pages...>"""
import sys, fitz
pdf, outdir, tag = sys.argv[1], sys.argv[2], sys.argv[3]
doc = fitz.open(pdf)
for pg in sys.argv[4:]:
    pix = doc[int(pg)-1].get_pixmap(dpi=150)
    fn = f"{outdir}/{tag}_p{pg}.png"; pix.save(fn); print(fn)
