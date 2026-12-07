"""OCR selected pages of an image-only PDF with Tesseract; writes <pdf>_p<n>.txt."""
import sys, subprocess, fitz, os
pdf, pages = sys.argv[1], sys.argv[2]
TES = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
d = fitz.open(pdf)
a, b = map(int, pages.split("-"))
for i in range(a - 1, min(b, d.page_count)):
    png = f"{pdf[:-4]}_p{i+1}.png"
    d[i].get_pixmap(dpi=200).save(png)
    subprocess.run([TES, png, f"{pdf[:-4]}_p{i+1}", "--psm", "6"], capture_output=True)
    os.remove(png)
print("done")
