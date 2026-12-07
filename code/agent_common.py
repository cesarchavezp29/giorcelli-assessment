"""Extra check used by agent_* scripts: lower bound on the SD implied by mean, min, max, n."""
import math
from checks import num, half_unit

def sd_lower_bound(mean, lo, hi, n):
    """Smallest sample SD (n-1 divisor) compatible with one value at min, one at max,
    the remaining n-2 values equal, and the printed mean (rounding slack in the
    direction that minimises the bound). Integer-printed min/max taken as exact
    (half-unit slack applied otherwise)."""
    m = num(mean); hm = half_unit(mean)
    a = num(lo) + (half_unit(lo) if "." in lo else 0.0)
    b = num(hi) - (half_unit(hi) if "." in hi else 0.0)
    best = None
    for mm in [m - hm + k * (2 * hm) / 200 for k in range(201)]:
        c = (n * mm - a - b) / (n - 2)
        ss = (a - mm) ** 2 + (b - mm) ** 2 + (n - 2) * (c - mm) ** 2
        s = math.sqrt(ss / (n - 1))
        best = s if best is None else min(best, s)
    return best

def sd_lb_check(mean, sd, lo, hi, n):
    lb = sd_lower_bound(mean, lo, hi, n)
    sd_max = num(sd) + half_unit(sd)
    return {"sd_lower_bound": round(lb, 4), "sd_printed_max": sd_max, "possible": sd_max >= lb}
