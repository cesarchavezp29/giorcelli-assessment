"""Duplicate-panel scan across all in-scope papers (paper + appendix PDFs), the procedure that found FIG-sino-duplicate-panels.
Raster panels: extracted image objects. Exact duplicates: pixel SHA-1. Near duplicates: mean absolute grayscale difference on a common
600x440 canvas; candidate pairs are those below the paper's own within-PDF 1st percentile and below 2.0 (0-255 scale).
Vector-drawn figures are counted but not compared here (see figure_scan_vector).
Output: 23_stat_battery/figscan_<paper>.csv
"""
import sys, io, hashlib, itertools, os
import fitz, numpy as np, pandas as pd
from PIL import Image
sys.stdout.reconfigure(encoding="utf-8")
R = "D:/Giorcelli_Audit/"; P = R + "downloads/site/papers/"; O = R + "23_stat_battery/"
os.makedirs(O, exist_ok=True)
PAPERS = {
    "AER2019": ["giorcelli_productivity_program.pdf", "giorcelli_productivity_program_appendix.pdf"],
    "ESMWT": ["giorcelli_esmwt.pdf"],
    "Opera": ["giorcelli_moser_copyright_creativity.pdf", "giorcelli_moser_opera_appendix.pdf"],
    "TWI": ["bianchi_giorcelli_twi_paper.pdf", "bianchi_giorcelli_twi_appendix.pdf"],
    "STEM": ["bianchi_giorcelli_stem_paper.pdf", "bianchi_giorcelli_stem_appendix.pdf"],
    "FD": ["bianchi_giorcelli_fd_paper.pdf", "bianchi_giorcelli_fd_appendix.pdf"],
    "Marshall": ["bianchi_giorcelli_marshall_plan_italy.pdf", "bianchi_giorcelli_marshall_plan_italy_appendix.pdf"],
    "Culture": ["glm_joeg_published.pdf", "glm_february2022_appendix.pdf"],
    "SinoSoviet": ["Giorcelli_Li_Technology_Transfer_China.pdf", "Giorcelli_Li_OnlineAppendix.pdf"],
}
summary = []
for key, files in PAPERS.items():
    rows = []; vec_pages = 0
    for f in files:
        d = fitz.open(P + f)
        for pi, p in enumerate(d):
            if len(p.get_drawings()) > 300:
                vec_pages += 1
            for k, im in enumerate(p.get_images(full=True)):
                try:
                    pix = fitz.Pixmap(d, im[0])
                    if pix.n - pix.alpha >= 4:
                        pix = fitz.Pixmap(fitz.csRGB, pix)
                    img = Image.open(io.BytesIO(pix.tobytes("png"))).convert("L")
                except Exception:
                    continue
                if img.width < 150 or img.height < 100:
                    continue
                a = np.asarray(img)
                rows.append(dict(file=f, page=pi + 1, idx=k + 1, xref=im[0], sha=hashlib.sha1(a.tobytes()).hexdigest(),
                                 th=np.asarray(img.resize((600, 440), Image.LANCZOS), dtype=float)))
    pairs = []
    for i, j in itertools.combinations(range(len(rows)), 2):
        a, b = rows[i], rows[j]
        same_obj = a["file"] == b["file"] and a["xref"] == b["xref"]
        pairs.append(dict(a=f'{a["file"]} p{a["page"]}#{a["idx"]}', b=f'{b["file"]} p{b["page"]}#{b["idx"]}',
                          exact=a["sha"] == b["sha"], same_object=same_obj, mad=float(np.abs(a["th"] - b["th"]).mean())))
    pp = pd.DataFrame(pairs)
    if len(pp):
        pp = pp.sort_values("mad"); pp.to_csv(O + f"figscan_{key}.csv", index=False)
        thr = min(2.0, float(np.percentile(pp.mad, 1)))
        cand = pp[(pp.mad < thr) | pp.exact]
    else:
        cand = pp
    summary.append(dict(paper=key, raster_panels=len(rows), vector_figure_pages=vec_pages, pairs=len(pp), exact=int(pp.exact.sum()) if len(pp) else 0, candidates=len(cand)))
    print(f"== {key}: {len(rows)} raster panels, {vec_pages} vector-figure pages, {len(pp)} pairs")
    if len(cand):
        print(cand.head(15).round(2).to_string(index=False))
pd.DataFrame(summary).to_csv(O + "figscan_summary.csv", index=False)
print(pd.DataFrame(summary).to_string(index=False))
