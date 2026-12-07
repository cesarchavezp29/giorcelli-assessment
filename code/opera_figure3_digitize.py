"""Published Figure 3 of Giorcelli and Moser (JPE 2020) against three candidate coefficient series.

PLAN NOTE (written 2026-12-06 before running; the embedded image had been looked at once, by eye, and no number extracted).
Question: which series does the printed Figure 3 show: (a) the released regsave_1790_1820.dta (coef, ci_lower, ci_upper),
(b) the interaction coefficients of the Figure 3 do-file run literally (no constant, s1-s7, y_1-y_39, HC1), or (c) the
interaction coefficients of the two-way fixed effects model of equation (2) (HC1)?
Source: downloads/site/papers/giorcelli_moser_copyright_creativity.pdf, PDF page 24 (journal p. 4186). The figure is one
embedded 1300 x 902 grey raster (no vector drawing), so it is digitised:
 1. dark mask = grey < 110. y calibration from the four y tick marks (labels 10, 5, 0, -5), x calibration from the four x tick
    marks (1790, 1800, 1810, 1820), least-squares line through each set, residuals reported.
 2. markers = connected components that survive a 9-pixel opening. Centroid row gives the point estimate, centroid column
    the year (rounded to the nearest integer, 30 markers expected, one per year 1791-1820).
 3. interval ends = cap rows: rows where the mask is dark on both sides of the marker column (4 to 10 px away), excluding the
    marker itself and the zero line. The mean row of the cluster above the marker is the upper end, below it the lower end.
    A cap that merges with the zero line is flagged and set to the zero-line row.
 4. 95% intervals of (b) and (c) use Stata's t(n - k) critical value, as regsave's ci option does.
 5. report per series: max and mean absolute difference for points, lower and upper ends, over 1791-1820. The figure "matches"
    a series if all three max differences are within the digitisation error (stated as 2 px, converted to coefficient units).
Output: 17_opera_reconstruction/round7_dynamics/figure3_published_vs_series.csv and figure3_match_summary.csv.

DEVIATIONS after the first runs (implementation only): the bottom axis is searched in the lower quarter of the image (the zero
line is the darkest row of the lower half), and the caps turned out to be 16-17 px wide, so step 3 tests 3 to 6 px on each side of
the marker column instead of 4 to 10. The first run already gave the point comparison (max difference from the literal do-file
0.008) with all interval ends missing. No threshold or matching rule was changed.
"""
import os, sys
import numpy as np, pandas as pd, fitz
from scipy import ndimage, stats
sys.stdout.reconfigure(encoding="utf-8")
R = os.environ.get("AUDIT_ROOT", "D:/Giorcelli_Audit") + "/"
D = R + "17_opera_reconstruction/round7_dynamics/"
PDF = R + "downloads/site/papers/giorcelli_moser_copyright_creativity.pdf"

doc = fitz.open(PDF)
page = doc[23]
assert "Time-varying estimates" in page.get_text()
ims = page.get_images(full=True)
assert len(ims) == 1 and len(page.get_drawings()) == 0
pix = fitz.Pixmap(doc, ims[0][0])
g = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width)
H, W = g.shape
dark = g < 110
os.makedirs(D + "fig3_raster", exist_ok=True)
pix.save(D + "fig3_raster/figure3_embedded.png")

# ---- axes ----
colsum, rowsum = dark.sum(0), dark.sum(1)
xax = int(np.argmax(colsum[: W // 4]))                 # left axis line column
yax = int(3 * H // 4 + np.argmax(rowsum[3 * H // 4:]))  # bottom axis line row (the zero line lies above the lower quarter)
zero_rows = np.where(dark[:, xax + 20: W - 40].mean(1) > 0.8)[0]
zero_rows = zero_rows[zero_rows < yax - 10]
print("left axis col", xax, "bottom axis row", yax, "zero-line rows", zero_rows.min(), zero_rows.max())


def clusters(idx):
    idx = np.asarray(idx)
    if len(idx) == 0:
        return []
    cut = np.where(np.diff(idx) > 1)[0]
    return [(a.min(), a.max()) for a in np.split(idx, cut + 1)]


# y ticks: short horizontal marks just left of the axis line
strip = dark[:, xax - 12: xax - 3].mean(1) > 0.9
yt = [0.5 * (a + b) for a, b in clusters(np.where(strip)[0])]
strip = dark[yax + 4: yax + 13, :].mean(0) > 0.9
xt = [0.5 * (a + b) for a, b in clusters(np.where(strip)[0])]
print("y tick rows", yt, "| x tick cols", xt)
assert len(yt) == 4 and len(xt) == 4
yv, xv = np.array([10.0, 5.0, 0.0, -5.0]), np.array([1790.0, 1800.0, 1810.0, 1820.0])
by = np.polyfit(yt, yv, 1); bx = np.polyfit(xt, xv, 1)
ry = np.abs(np.polyval(by, yt) - yv).max(); rx = np.abs(np.polyval(bx, xt) - xv).max()
unit_per_px = abs(by[0]); year_per_px = abs(bx[0])
print(f"y: {1 / unit_per_px:.2f} px per unit, max tick residual {ry:.4f} units | x: {1 / year_per_px:.2f} px per year, max residual {rx:.4f} years")
print("zero line centre in units:", np.polyval(by, zero_rows.mean()))
Y = lambda r: np.polyval(by, r)
X = lambda c: np.polyval(bx, c)

# ---- markers ----
op = ndimage.binary_opening(dark, structure=np.ones((9, 9), bool))
lab, n = ndimage.label(op)
rows = []
for i in range(1, n + 1):
    rr, cc = np.where(lab == i)
    if cc.min() <= xax + 3 or rr.max() >= yax - 3 or (cc.max() - cc.min()) > 40 or (rr.max() - rr.min()) > 40:
        continue                                       # axis lines, text
    if rr.max() - rr.min() < 8:
        continue
    # centroid of the full marker (grow back inside the dark mask within the bounding box plus 4 px)
    r0, r1, c0, c1 = rr.min() - 4, rr.max() + 5, cc.min() - 4, cc.max() + 5
    sub = dark[r0:r1, c0:c1]
    sr, sc = np.where(ndimage.binary_opening(sub, structure=np.ones((5, 5), bool)))
    rows.append(dict(row=r0 + sr.mean(), col=c0 + sc.mean(), radius=0.25 * ((sr.max() - sr.min()) + (sc.max() - sc.min()) + 2)))
mk = pd.DataFrame(rows)
mk["year_raw"] = X(mk.col); mk["year"] = mk.year_raw.round().astype(int)
mk = mk[(mk.year >= 1791) & (mk.year <= 1820)].sort_values("year").reset_index(drop=True)
print("markers:", len(mk), "| max |year - integer|:", round((mk.year_raw - mk.year).abs().max(), 3), "| mean radius px", round(mk.radius.mean(), 1))
assert len(mk) == 30 and mk.year.is_unique

# ---- interval ends ----
out = []
for _, m_ in mk.iterrows():
    c = int(round(m_.col)); r = m_.row; rad = m_.radius
    left = dark[:, c - 6: c - 2].all(1); right = dark[:, c + 3: c + 7].all(1)   # caps are 16-17 px wide (see deviation note)
    cap = left & right
    cap[zero_rows.min() - 1: zero_rows.max() + 2] = False
    cap[int(r - rad - 2): int(r + rad + 3)] = False
    cap[yax - 3:] = False
    cl = clusters(np.where(cap)[0])
    up = [0.5 * (a + b) for a, b in cl if b < r]; lo = [0.5 * (a + b) for a, b in cl if a > r]
    flag = ""
    # the whisker must reach the cap: take the cap nearest to the marker on each side
    up_r = max(up) if up else np.nan; lo_r = min(lo) if lo else np.nan
    # whisker continuity check in the centre column
    col_dark = dark[:, c - 1: c + 2].any(1)
    if np.isnan(lo_r) or not col_dark[int(r): int(lo_r)].all():
        # lower cap hidden in the zero line?
        if col_dark[int(r): int(zero_rows.min())].all() and r < zero_rows.min():
            lo_r, flag = zero_rows.mean(), flag + "lower end merged with zero line;"
        else:
            flag += "lower whisker not continuous;"
    if np.isnan(up_r) or not col_dark[int(up_r) + 1: int(r)].all():
        if r > zero_rows.max() and col_dark[int(zero_rows.max()): int(r)].all():
            up_r, flag = zero_rows.mean(), flag + "upper end merged with zero line;"
        else:
            flag += "upper whisker not continuous;"
    out.append(dict(year=int(m_.year), fig_b=Y(r), fig_lo=Y(lo_r), fig_hi=Y(up_r), marker_row=r, marker_col=m_.col, flag=flag))
fig = pd.DataFrame(out)

# ---- candidate series ----
f3 = pd.read_csv(D + "figure3_reproduction.csv")
rs = pd.read_stata(R + "downloads/pkg_opera/x/orig/datasets/regsave_1790_1820.dta")
n_obs = 320
tl, tt = stats.t.ppf(0.975, n_obs - 76), stats.t.ppf(0.975, n_obs - 77)   # literal: 30 + 7 + 39 regressors; two-way FE: 30 + 8 + 39
fig["pkg_b"], fig["pkg_lo"], fig["pkg_hi"] = rs.coef.to_numpy(), rs.ci_lower.to_numpy(), rs.ci_upper.to_numpy()
fig["lit_b"] = f3.dofile_literal_b.to_numpy()
fig["lit_lo"] = fig.lit_b - tl * f3.dofile_literal_se.to_numpy(); fig["lit_hi"] = fig.lit_b + tl * f3.dofile_literal_se.to_numpy()
fig["twfe_b"] = f3.twfe_b.to_numpy()
fig["twfe_lo"] = fig.twfe_b - tt * f3.twfe_se_hc1.to_numpy(); fig["twfe_hi"] = fig.twfe_b + tt * f3.twfe_se_hc1.to_numpy()
assert (f3.year.to_numpy() == fig.year.to_numpy()).all()
for s in ["pkg", "lit", "twfe"]:
    for q in ["b", "lo", "hi"]:
        fig[f"d_{s}_{q}"] = fig[f"fig_{q}"] - fig[f"{s}_{q}"]
fig.to_csv(D + "figure3_published_vs_series.csv", index=False)
tol = 2 * unit_per_px
summ = []
for s, nm in [("pkg", "released regsave_1790_1820.dta"), ("lit", "do-file run literally, interactions"), ("twfe", "two-way FE, interactions")]:
    r_ = dict(series=nm)
    for q, qn in [("b", "point"), ("lo", "ci_lower"), ("hi", "ci_upper")]:
        a = fig[f"d_{s}_{q}"].abs()
        r_[f"max_abs_{qn}"], r_[f"mean_abs_{qn}"] = a.max(), a.mean()
    r_["matches_within_2px"] = bool(max(r_["max_abs_point"], r_["max_abs_ci_lower"], r_["max_abs_ci_upper"]) <= tol)
    summ.append(r_)
summ = pd.DataFrame(summ)
summ["px_per_unit"], summ["tolerance_units_2px"], summ["y_tick_max_residual"] = 1 / unit_per_px, tol, ry
summ.to_csv(D + "figure3_match_summary.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
print(fig[["year", "fig_b", "fig_lo", "fig_hi", "lit_b", "lit_lo", "lit_hi", "pkg_b", "twfe_b", "flag"]].round(3).to_string(index=False))
print(summ.round(4).to_string(index=False))
