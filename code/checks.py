"""Reusable arithmetic checks for published summary tables.

All functions take numbers exactly as printed and account for rounding
to the printed number of decimals.
"""
import csv
import math
import os
from decimal import Decimal

LEDGER = os.path.join(os.path.dirname(__file__), "..", "findings_ledger.csv")
FIELDS = ["paper", "id", "category", "location", "printed", "calculation", "result", "innocent_explanation", "resolving_evidence"]


def half_unit(printed: str) -> float:
    """Half of the last printed decimal unit, e.g. '1.58' -> 0.005."""
    d = Decimal(printed.replace(",", ""))
    return 0.5 * float(Decimal(1).scaleb(d.as_tuple().exponent))


def num(printed: str) -> float:
    return float(printed.replace(",", ""))


def sd_upper_bound(mean: str, lo: str, hi: str, n=None, integer_bounds_exact=True):
    """Largest SD compatible with mean, min, max (allowing rounding).

    Population variance of a variable in [lo, hi] with mean m is at most
    (m - lo)(hi - m). With sample SD (n-1 divisor) multiply by n/(n-1).
    Rounding slack: widen the interval by the half-units of the printed
    values and take the most favourable mean in its rounding interval.
    """
    m, a, b = num(mean), num(lo), num(hi)
    hm, ha, hb = half_unit(mean), half_unit(lo), half_unit(hi)
    if integer_bounds_exact:
        ha = 0.0 if "." not in lo else ha
        hb = 0.0 if "." not in hi else hb
    a2, b2 = a - ha, b + hb
    mid = (a2 + b2) / 2
    mm = min(max(mid, m - hm), m + hm)  # admissible mean closest to the midpoint
    best = max(0.0, (mm - a2) * (b2 - mm))
    if n:
        best *= n / (n - 1)
    return math.sqrt(best)


def sd_bound_check(mean, sd, lo, hi, n=None):
    ub = sd_upper_bound(mean, lo, hi, n)
    sd_min_possible = num(sd) - half_unit(sd)
    return {"sd_upper_bound": round(ub, 4), "sd_printed_min": sd_min_possible, "possible": sd_min_possible <= ub}


def binary_sd(p: str, n=None):
    """Range of SDs compatible with a printed share p (rounded)."""
    lo, hi = num(p) - half_unit(p), num(p) + half_unit(p)
    vals = [math.sqrt(max(0, x * (1 - x))) for x in (lo, num(p), hi)]
    if lo <= 0.5 <= hi:
        vals.append(0.5)
    f = math.sqrt(n / (n - 1)) if n else 1
    return min(vals) * f, max(vals) * f


def grim(mean: str, n: int, items: int = 1):
    """GRIM: can a mean of n integer responses round to the printed mean?

    Exact rational arithmetic (floating point gave false failures, e.g. 0.663 with n=240).
    """
    from fractions import Fraction
    d = Decimal(mean.replace(",", ""))
    m = Fraction(d)
    h = Fraction(1, 2) * Fraction(Decimal(1).scaleb(d.as_tuple().exponent))
    total_lo, total_hi = math.ceil((m - h) * n * items), math.floor((m + h) * n * items)
    return total_lo <= total_hi


def welch_t(m1, s1, n1, m2, s2, n2):
    se = math.sqrt(s1 ** 2 / n1 + s2 ** 2 / n2)
    return (m1 - m2) / se


def log_finding(row: dict):
    exists = os.path.exists(LEDGER)
    rows = []
    if exists:
        with open(LEDGER, newline="", encoding="utf-8") as f:
            rows = [r for r in csv.DictReader(f) if not (r["paper"] == row["paper"] and r["id"] == row["id"])]
    rows.append({k: row.get(k, "") for k in FIELDS})
    with open(LEDGER, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
