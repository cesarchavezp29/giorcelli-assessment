"""Ledger entry JPE2020_Opera / CODE-opera-figure3-coefficients. Numbers are read from round7_dynamics/figure3_reproduction.csv
(opera_dynamics_est.py), figure3_published_vs_series.csv and figure3_match_summary.csv (opera_figure3_digitize.py)."""
import os, sys
import numpy as np, pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from checks import log_finding

R = os.environ.get("AUDIT_ROOT", "D:/Giorcelli_Audit") + "/"
D = R + "17_opera_reconstruction/round7_dynamics/"
f3 = pd.read_csv(D + "figure3_reproduction.csv")
sm = pd.read_csv(D + "figure3_match_summary.csv").set_index("series")
fg = pd.read_csv(D + "figure3_published_vs_series.csv")
rs = pd.read_stata(R + "downloads/pkg_opera/x/orig/datasets/regsave_1790_1820.dta")
e = pd.read_stata(R + "downloads/pkg_opera/x/orig/datasets/operas_1781_1820.dta")

assert rs["var"].tolist() == [f"y_{i}" for i in range(11, 41)]
ym = e.groupby("year").operas.mean().loc[1791:1820].to_numpy()
dev = ym - rs.coef.to_numpy()
assert dev.max() - dev.min() < 1e-5
post = f3[f3.year >= 1801]
assert len(post) == 20
ns = {k: post[post[col] >= 0.05].year.tolist() for k, col in [("pkg", "package_regsave_p"), ("lit", "dofile_literal_p"), ("twfe", "twfe_p")]}
assert ns["lit"] == [1806, 1808, 1811] and len(ns["pkg"]) == 1 and len(ns["twfe"]) == 13, ns
r01 = f3[f3.year == 1801].iloc[0]; r20 = f3[f3.year == 1820].iloc[0]
shift = (f3.dofile_literal_b - f3.twfe_b)
assert np.allclose(shift.iloc[:29], shift.iloc[0])
P, L, T = "released regsave_1790_1820.dta", "do-file run literally, interactions", "two-way FE, interactions"
assert bool(sm.loc[L, "matches_within_2px"]) and not bool(sm.loc[P, "matches_within_2px"]) and not bool(sm.loc[T, "matches_within_2px"])
mm = lambda s: (f"points max {sm.loc[s, 'max_abs_point']:.3f}, mean {sm.loc[s, 'mean_abs_point']:.3f}; lower ends max {sm.loc[s, 'max_abs_ci_lower']:.3f}, mean "
                f"{sm.loc[s, 'mean_abs_ci_lower']:.3f}; upper ends max {sm.loc[s, 'max_abs_ci_upper']:.3f}, mean {sm.loc[s, 'mean_abs_ci_upper']:.3f}")
f01 = fg[fg.year == 1801].iloc[0]
flagged = fg[fg.flag.fillna("") != ""].year.tolist()

log_finding({
    "paper": "JPE2020_Opera", "id": "CODE-opera-figure3-coefficients", "category": "4",
    "location": ("JPE 128(11) 2020, Figure 3 and text p. 4186 (published version, PDF page 24); original package orig/dofiles/JPE_ MS_20180234_Figure3.do and "
                 "orig/datasets/regsave_1790_1820.dta; code/opera_dynamics_est.py (figure3), code/opera_figure3_digitize.py; "
                 "17_opera_reconstruction/round7_dynamics/figure3_reproduction.csv, figure3_published_vs_series.csv, figure3_match_summary.csv"),
    "printed": ("Figure 3: 95% confidence intervals for the coefficients b_r on Lombardy & Venetia x year, 1791-1820, with state and year fixed effects, 1781-1790 excluded "
                "(equation 2). Text: the coefficients 'increase to one additional opera in 1801 and remain positive and statistically significant in all years except "
                "1806, 1808, and 1811 until 1820'"),
    "calculation": ("Three series for 1791-1820 on the package's 320 state-years, HC1 SEs. (i) The released coefficient file. (ii) The Figure 3 do-file run literally: "
                    "30 treatment-by-year interactions, s1-s7, y_1-y_39, nocon. (iii) The two-way fixed effects model of equation (2). The published figure is one embedded "
                    f"1300 x 902 grey raster (no vector drawing), digitised: markers and interval caps located by pixel, axes calibrated on the four ticks of each axis "
                    f"({sm.px_per_unit.iloc[0]:.1f} px per coefficient unit, tick residual {sm.y_tick_max_residual.iloc[0]:.3f}, digitisation tolerance 2 px = "
                    f"{sm.tolerance_units_2px.iloc[0]:.3f}). Plan note written at the top of the digitising script before it was run"),
    "result": ("The released coefficient file does not hold the reported treatment-by-year interaction coefficients. Its 30 rows are named y_11 to y_40, which are "
               "calendar-year indicators (1791-1820) in the do-file, not the interactions copyright_1791 to copyright_1820 that the do-file passes to regsave and that the "
               f"figure describes. The 30 values equal the yearly mean of operas across the eight states minus a constant ({dev.mean():.4f}, the same in all 30 years to "
               f"five decimals). 1801 in the three series: released file {r01.package_regsave_coef:.3f}, do-file literally {r01.dofile_literal_b:.2f}, two-way FE "
               f"{r01.twfe_b:.2f}. Post-1800 years with HC1 p >= 0.05: released file {len(ns['pkg'])} of 20 ({ns['pkg'][0]}), do-file literally {len(ns['lit'])} of 20 "
               f"({', '.join(map(str, ns['lit']))}, the three years named in the text), two-way FE {len(ns['twfe'])} of 20 ({', '.join(map(str, ns['twfe']))}). The do-file "
               "as written drops one state indicator and one year indicator and has no constant. That is an extra restriction, not a normalisation: the constant is not "
               f"in the span of the remaining indicators, and relative to the two-way FE model every interaction for 1791-1819 is higher by {shift.iloc[0]:.2f} and the 1820 "
               f"coefficient is {r20.dofile_literal_b:.2f} instead of {r20.twfe_b:.2f}. Published figure against the three series, absolute differences over the 30 years. "
               f"Do-file literally: {mm(L)}. Released file: {mm(P)}. Two-way FE: {mm(T)}. The printed Figure 3 therefore shows the interactions of the do-file run "
               f"literally (all differences within the 2 px tolerance, digitised 1801 point {f01.fig_b:.2f}), not the released coefficient file and not the two-way FE "
               "model of equation (2). The text's 'one additional opera in 1801' agrees with the released file (1.005) and with no plotted point, while its list of "
               "non-significant years agrees with the plotted series"
               + (f". In {', '.join(map(str, flagged))} the lower interval end touches the zero line and is read at the line" if flagged else "")),
    "innocent_explanation": ("The released coefficient file may be a leftover of another run that was not regenerated before deposit, and the 1801 magnitude in the text may have "
                             "been read from it. Dropping one indicator of each set together with nocon is a common slip when fixed effects are entered by hand "
                             "(see CODE-nocon-two-fe for Table 3)"),
    "resolving_evidence": ("Origin of the released file unresolved. The figure-generation script as actually run, with its log, and the regression that produced "
                           "regsave_1790_1820.dta"),
})
print("logged CODE-opera-figure3-coefficients")
