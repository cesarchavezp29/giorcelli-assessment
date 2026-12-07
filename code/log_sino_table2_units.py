"""Sino-Soviet (RES 2026) Table 2 production levels vs NBS national output, 2026-12-06."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from checks import log_finding
log_finding({
    "paper": "RES2026_SinoSoviet", "id": "T2-sino-output-scale", "category": "1",
    "location": "RES 2026 Table 2 p. 19, Panel B 'production and productivity at t = -1' (expected arrival of capital 1957.1-1957.4); notes: quantities 'in million tons'",
    "printed": ("per-plant means (know-how / capital / none): Output 602.06 (19.43) / 604.24 (18.67) / 602.85 (23.67); Crude steel 153.49 (13.98) / 152.82 (14.18) / "
                "154.62 (14.23); Pig iron 96.08 / 101.04 / 99.31; N = 98 / 91 / 115"),
    "calculation": ("weighted means x 304 plants: crude steel 46,730, pig iron 30,031, output 183,315 (printed unit). NBS China Statistical Yearbook 2001, table 13-22 "
                    "(stats.gov.cn/sj/ndsj/2001c/m1322c.htm, read via fetch, layout scrambled, 1998-2000 values cross-checked with YB1999 and YB2000): national crude steel "
                    "535 (1957), 667 (1962), 1,223 (1965), 3,178 (1978) in 10,000 t; pig iron 594 (1957). unit-by-year comparison saved in 22_sino_checks/T2_output_units.csv"),
    "result": ("As printed (million tons) the 304 plants' crude steel at t = -1 is 46,730 Mt a year, 8,735 times China's 1957 output and far above world output. Read as "
               "thousand tons it is 46.7 Mt, 8.7 times China's 1957 output and above China's 1978 total (31.8 Mt), so no calendar year in which t = -1 can fall (1950s) rescues it. Read as tons it is 0.047 Mt, 0.9% of national output, for the "
               "plants the paper describes as the core of Chinese steel: arithmetically possible, so cat 1 applies to the table as printed in its stated unit, and a mislabelled unit, if confirmed, would be cat 5. Independently of units, 'Output' is 3.9 times crude steel (national finished steel / crude "
               "steel 0.72 in 1965) and its coefficient of variation is 3% across 304 plants in 20 clusters"),
    "innocent_explanation": "a unit or scaling error in the table (e.g. values in a different unit or rescaled), with Output defined differently from steel products",
    "resolving_evidence": "plant-level data (package holds synthetic data only); enterprise part of the CISA Fifty-Year Compilation for Anshan, Benxi, Wuhan, Baotou",
})
