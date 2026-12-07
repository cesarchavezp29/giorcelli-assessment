"""Digitize the binned RD scatter plots of ESMWT (WP Jan 2024) Figures 4 and 5 and compare the printed
gamma coefficient and its standard error with what the plotted bins imply.

Method. The figures are raster images embedded in the PDF (1794x1304). Gray hollow circles are found with
cv2.HoughCircles on a mask of gray pixels. x is calibrated with the red cutoff line (x = 0) and the leftmost
bin (x = -10, the notes say bins are decimal points within 10 points of the threshold). y is calibrated with
the horizontal gridlines, which Stata draws at the labelled ticks (tick values read from the page by eye and
listed in TICKS). For each side a line is fitted to the bin means (weighted by a normal density for the bin
size, the RD-N-normal fit); the jump is the difference of intercepts at 0.

Standard error implied by the plot: errors clustered at the bin level make the bin the unit, so the SE of
the jump is approximately the SE of the intercept difference in a bin-level weighted regression. The bin
residual SD is measured from the plot itself, so this is the precision the plotted data support.
Output: 12_identification/esmwt_rd_digitized.csv and a printed comparison.
"""
import sys, os
import numpy as np
import cv2
from scipy.stats import truncnorm
sys.stdout.reconfigure(encoding="utf-8")
ROOT = "D:/Giorcelli_Audit/12_identification/esmwt_fig/"

# image file, label, tick values bottom-to-top (as printed), printed gamma, printed SE
PANELS = [
    ("img_p41_0.png", "Fig4A Promotion", [.6, .7, .8, .9], .256, .078),
    ("img_p41_1.png", "Fig4B Plant manager", [.4, .5, .6, .7], .201, .038),
    ("img_p41_2.png", "Fig4C General manager", [.3, .4, .5, .6], .168, .024),
    ("img_p41_3.png", "Fig4D Top executive", [.02, .03, .04, .05, .06, .07], .037, .009),
    ("img_p41_4.png", "Fig4E CEO", [0, .01, .02, .03, .04, .05], .024, .004),
    ("img_p42_0.png", "Fig5A Owner", [.15, .2, .25, .3], .109, .029),
    ("img_p42_1.png", "Fig5B (Co)-Founder", [.1, .15, .2, .25], .098, .026),
    ("img_p42_2.png", "Fig5C Innovative business", [.02, .04, .06, .08, .1], .038, .006),
    ("img_p42_3.png", "Fig5D Consulting", [.02, .04, .06, .08, .1], .055, .015),
    ("img_p42_4.png", "Fig5E SBIC", [.02, .04, .06], .029, .005),
]
mu, s = 74.89, 10.17
T = truncnorm((37 - mu) / s, (100 - mu) / s, mu, s)


def gridlines(img):
    """Rows of the light horizontal gridlines (Stata s2color gridline ~ (234,242,243))."""
    b, g, r = [img[:, :, k].astype(int) for k in range(3)]
    light = (abs(b - 243) < 8) & (abs(g - 242) < 8) & (abs(r - 234) < 10)
    frac = light.mean(1)
    rows = np.where(frac > 0.35)[0]
    groups = np.split(rows, np.where(np.diff(rows) > 3)[0] + 1) if len(rows) else []
    out = [int(gr.mean()) for gr in groups if len(gr)]
    return [o for o in out if 5 < o < img.shape[0] - 5]  # drop the image frame


def red_line(img):
    b, g, r = [img[:, :, k].astype(int) for k in range(3)]
    red = (r > 200) & (g < 60) & (b < 60)
    cols = red.sum(0)
    return int(np.argmax(cols))


def circles(img):
    b, g, r = [img[:, :, k].astype(int) for k in range(3)]
    gray = (abs(r - g) < 15) & (abs(g - b) < 15) & (r > 90) & (r < 175)
    m = (gray * 255).astype(np.uint8)
    # plot area: right of the y axis and above the x axis (both black lines)
    blk = (r < 60) & (g < 60) & (b < 60)
    ycol = int(np.argmax(blk[:, :400].sum(0)))
    xrow = int(np.argmax(blk[img.shape[0] // 2:, :].sum(1))) + img.shape[0] // 2
    m[:, :ycol + 6] = 0
    m[xrow - 4:, :] = 0
    c = cv2.HoughCircles(cv2.GaussianBlur(m, (3, 3), 0), cv2.HOUGH_GRADIENT, dp=1, minDist=12,
                         param1=50, param2=12, minRadius=9, maxRadius=13)
    c = np.empty((0, 3)) if c is None else c[0]
    # drop detections inside the gamma text box (bottom right, black text)
    keep = []
    for x0, y0, rad in c:
        x0, y0 = int(x0), int(y0)
        patch = blk[max(0, y0 - 14):y0 + 15, max(0, x0 - 14):x0 + 15]
        if patch.mean() < 0.02:
            keep.append((x0, y0, rad))
    return np.array(keep)


def side_fit(x, y, w):
    X = np.column_stack([np.ones_like(x), x])
    W = np.diag(w)
    beta = np.linalg.solve(X.T @ W @ X, X.T @ W @ y)
    res = y - X @ beta
    sig2 = (w * res ** 2).sum() / (w.sum() * (len(x) - 2) / len(x))
    V = sig2 * np.linalg.inv(X.T @ W @ X) * w.sum() / len(x)  # weights normalised to mean 1
    return beta, np.sqrt(V[0, 0]), np.sqrt(np.average(res ** 2, weights=w))


rows = []
for fn, lab, ticks, g_pr, se_pr in PANELS:
    img = cv2.imread(ROOT + fn)
    gl = gridlines(img)
    xr = red_line(img)
    c = circles(img)
    # keep circles inside the plot region (right of the y axis, above the x axis)
    if len(gl) != len(ticks):
        print("   CHECK", lab, "gridlines", gl, "ticks", ticks)
    if False:
        print(lab, "gridlines found", gl, "expected", len(ticks), "-> using first/last")
    ypix = np.array(sorted(gl, reverse=True))  # bottom (largest row) first
    k = min(len(ypix), len(ticks))
    a, b0 = np.polyfit(ypix[:k], np.array(ticks[:k]), 1)
    xl = c[:, 0].min()
    ppu = (xr - xl) / 10
    X = np.round((c[:, 0] - xr) / ppu, 1)
    Y = a * c[:, 1] + b0
    left, right = X < -0.02, X > -0.02
    wfun = lambda xx: T.pdf(80 + xx)
    bl, sel, rl = side_fit(X[left], Y[left], wfun(X[left]))
    br, ser, rr = side_fit(X[right], Y[right], wfun(X[right]))
    jump, se = br[0] - bl[0], np.hypot(sel, ser)
    rows.append((lab, int(left.sum()), int(right.sum()), round(rl, 4), round(rr, 4), round(jump, 4), round(se, 4), g_pr, se_pr,
                 round(se_pr / se, 1)))
    print(f"{lab:24s} bins L/R {left.sum():3d}/{right.sum():3d}  resid SD L {rl:.4f} R {rr:.4f}  "
          f"plot jump {jump:.3f} (SE {se:.4f})  printed {g_pr:.3f} ({se_pr:.3f})  printed SE / plot SE = {se_pr/se:.1f}")
import csv
with open("D:/Giorcelli_Audit/12_identification/esmwt_rd_digitized.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["panel", "bins_left", "bins_right", "resid_sd_left", "resid_sd_right", "plot_jump", "plot_se", "printed_gamma",
                "printed_se", "ratio_se"])
    w.writerows(rows)


# ---- Dispersion test: bin means of a 0/1 outcome must scatter at least as much as binomial noise ----
# Conservative N per bin: all 675,463 applicants times the fitted density of the 0.1-point bin (outcomes
# observed only for the ~77% matched would make expected noise larger, so this favours the paper).
from scipy.stats import chi2
NTOT = 675463
print("\nDispersion of bin means vs binomial noise (conservative N = all applicants in the bin)")
for fn, lab, ticks, g_pr, se_pr in PANELS:
    img = cv2.imread(ROOT + fn)
    gl = gridlines(img); xr = red_line(img); c = circles(img)
    ypix = np.array(sorted(gl, reverse=True)); k = min(len(ypix), len(ticks))
    a, b0 = np.polyfit(ypix[:k], np.array(ticks[:k]), 1)
    ppu = (xr - c[:, 0].min()) / 10
    X = np.round((c[:, 0] - xr) / ppu, 1); Y = a * c[:, 1] + b0
    for side, m in [("left", X < -0.02), ("right", X > -0.02)]:
        x, y = X[m], Y[m]
        nb = NTOT * (T.cdf(80 + x + 0.05) - T.cdf(80 + x - 0.05))
        fit = np.polyval(np.polyfit(x, y, 1), x)
        var_exp = np.clip(fit * (1 - fit), 1e-9, None) / nb
        stat = ((y - fit) ** 2 / var_exp).sum()
        dfree = len(x) - 2
        print(f"  {lab:22s} {side:5s} bins {len(x):3d}  observed resid SD {np.std(y - fit, ddof=2):.4f}  "
              f"binomial SD (mean over bins) {np.sqrt(var_exp.mean()):.4f}  ratio var {stat/dfree:.2f}  "
              f"P(chi2 <= stat) = {chi2.cdf(stat, dfree):.2e}")


# ---- Heteroskedasticity test: sampling noise must grow where bins hold fewer applicants ----
# Density falls from the cutoff to +10 (about 2.7x fewer applicants per bin) and rises from -10 to the cutoff,
# so the binomial variance of bin means differs between the half near the cutoff and the far half.
print("\nVariance of residuals, far half vs near half of each side (observed ratio vs binomial ratio)")
from scipy.stats import f as fdist
for fn, lab, ticks, g_pr, se_pr in PANELS:
    img = cv2.imread(ROOT + fn)
    gl = gridlines(img); xr = red_line(img); c = circles(img)
    ypix = np.array(sorted(gl, reverse=True)); k = min(len(ypix), len(ticks))
    a, b0 = np.polyfit(ypix[:k], np.array(ticks[:k]), 1)
    ppu = (xr - c[:, 0].min()) / 10
    X = np.round((c[:, 0] - xr) / ppu, 1); Y = a * c[:, 1] + b0
    out = []
    for side, m in [("L", X < -0.02), ("R", X > -0.02)]:
        x, y = X[m], Y[m]
        fit = np.polyval(np.polyfit(x, y, 1), x); r = y - fit
        nb = NTOT * (T.cdf(80 + x + 0.05) - T.cdf(80 + x - 0.05))
        ve = fit * (1 - fit) / nb
        far = np.abs(x) >= 5
        obs = r[far].var() / r[~far].var(); exp = ve[far].mean() / ve[~far].mean()
        # one-sided F test of obs ratio against exp ratio
        Fst = obs / exp; d1, d2 = far.sum() - 1, (~far).sum() - 1
        p = fdist.cdf(Fst, d1, d2) if exp > 1 else 1 - fdist.cdf(Fst, d1, d2)
        out.append(f"{side}: obs {obs:.2f} exp {exp:.2f} p {p:.3f}")
    print(f"  {lab:26s} " + "   ".join(out))
