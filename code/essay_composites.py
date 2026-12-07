"""Side-by-side composite figures for the essay, built from the existing panel images. No number is computed here."""
from PIL import Image, ImageDraw, ImageFont
F = "D:/Giorcelli_Audit/16_essay/fig/"
BG = (255, 255, 255)
def font(sz, bold=False):
    for name in (["georgiab.ttf"] if bold else []) + ["georgia.ttf", "times.ttf"]:
        try: return ImageFont.truetype(name, sz)
        except OSError: pass
    return ImageFont.load_default()
def compose(out, panels, cols, height=900, pad=40, title_sz=34):
    """panels: list of (file, title). All panels are scaled to the same height, laid out in rows of `cols`."""
    ims = []
    for f, t in panels:
        im = Image.open(F + f).convert("RGB")
        w = int(im.width * height / im.height)
        ims.append((im.resize((w, height), Image.LANCZOS), t))
    rows = [ims[i:i + cols] for i in range(0, len(ims), cols)]
    th = title_sz + 26
    W = max(sum(im.width for im, _ in r) + pad * (len(r) + 1) for r in rows)
    H = len(rows) * (height + th + pad) + pad
    canvas = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(canvas); ft = font(title_sz, True)
    y = pad
    for r in rows:
        x = (W - (sum(im.width for im, _ in r) + pad * (len(r) - 1))) // 2
        for im, t in r:
            d.text((x + im.width // 2, y + th // 2 - 6), t, fill=(40, 40, 40), font=ft, anchor="mm")
            canvas.paste(im, (x, y + th)); x += im.width + pad
        y += height + th + pad
    canvas.save(F + out, optimize=True); print(out, canvas.size)

compose("c_esmwt_pair.png", [("esmwt_A16_B.png", "Figure A.16, Panel B (managers)"), ("esmwt_A17_B.png", "Figure A.17, Panel B (war facilities)")], 2)
compose("c_twi_moodys.png", [("twi_moodys_smelting.png", "American Smelting and Refining"), ("twi_moodys_woolen.png", "American Woolen"),
                             ("twi_moodys_endicott.png", "Endicott Johnson"), ("twi_moodys_monsanto.png", "Monsanto Chemical")], 2)
compose("c_twi_event.png", [("twi_sales.png", "Sales"), ("twi_tfp.png", "Productivity")], 2)
compose("c_thor.png", [("mp_thor_scatter.png", "Marshall Plan, 91 provinces"), ("fd_thor_scatter.png", "Fiscal Decentralization, municipalities")], 2)
compose("c_fd_designs.png", [("fd_designs_revenue.png", "Local-tax revenue"), ("fd_designs_nursery.png", "Nursery pupils"), ("fd_designs_women.png", "Women in the labour force")], 2)
compose("c_sino_pair.png", [("sino_fig2_A.png", "Profits (Figure 2, Panel A)"), ("sino_figA2_B.png", "Output quotas (Appendix Figure A.2, Panel B)")], 2)
