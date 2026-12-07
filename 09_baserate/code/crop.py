import sys, os, fitz
sys.stdout.reconfigure(encoding="utf-8")
# usage: crop.py pdf page zoom x0 y0 x1 y1 tag   (coordinates as fractions of page)
pdf, page, zoom = sys.argv[1], int(sys.argv[2]), float(sys.argv[3])
fx0, fy0, fx1, fy1 = map(float, sys.argv[4:8]); tag = sys.argv[8]
d = fitz.open(pdf); p = d[page - 1]; r = p.rect
clip = fitz.Rect(r.x0 + fx0 * r.width, r.y0 + fy0 * r.height, r.x0 + fx1 * r.width, r.y0 + fy1 * r.height)
out = os.path.join("D:/Giorcelli_Audit/09_baserate/pages", f"verify_{tag}.png")
p.get_pixmap(matrix=fitz.Matrix(zoom, zoom), clip=clip).save(out); print(out)
