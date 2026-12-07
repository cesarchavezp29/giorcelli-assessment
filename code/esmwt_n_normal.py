"""ESMWT WP Jan 2024: RD sample sizes vs a normal score distribution with the printed mean and SD.
N values from code/esmwt_rd_bandwidth_n.py (typed from page images). Total applicants 205,933 + 469,530 (text p.13).
Pattern first raised by an external reviewer after seeing the data: exploratory, cat 4."""
import sys, os
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scipy.stats import norm
from checks import log_finding
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "esmwt_rd_bandwidth_n.py"), encoding="utf8").read()
rows = eval(src[src.index("rows = [") + 7:src.index("]\nbw =") + 1])
mu, sd, total = 74.70, 9.92, 205933 + 469530
rat = []
for t, o, bw, N, _ in sorted(rows, key=lambda r: r[2]):
    pred = total * (norm.cdf(80 + bw, mu, sd) - norm.cdf(80 - bw, mu, sd))
    rat.append((t, o, bw, N, N / pred))
    print(f"{t:4s} {o:10s} bw {bw:.2f} N {N:7d} predicted {pred:9.0f} ratio {N/pred:.4f}")
core = [r[4] for r in rat if not (r[0] == "T2" and r[1] in ("Promotion", "GenMgr", "TopExec"))]
print(f"20 columns outside the three Table 2 exceptions: ratio {min(core):.4f} to {max(core):.4f}")
print(f"normal mass above 100: {total*(1-norm.cdf(100, mu, sd)):.0f} applicants (text: 65 scored the maximum of 100); above 80: {1-norm.cdf(80, mu, sd):.4f} (text: 30.49%)")
from scipy.stats import truncnorm
from scipy.optimize import fsolve
LO, HI = 37, 100
def _mom(q):
    m_, s_ = q
    dd = truncnorm((LO - m_) / s_, (HI - m_) / s_, m_, s_)
    return [dd.mean() - mu, dd.std() - sd]
tm, ts = fsolve(_mom, [mu, sd])
tn = truncnorm((LO - tm) / ts, (HI - tm) / ts, tm, ts)
top = total * (tn.cdf(100) - tn.cdf(99.95))
adm = 1 - tn.cdf(79.95)
trat = [N / (total * (tn.cdf(80 + bw) - tn.cdf(80 - bw))) for t_, o_, bw, N, _ in rows
        if not (t_ == "T2" and o_ in ("Promotion", "GenMgr", "TopExec"))]
print(f"truncated normal on [37,100]: mu {tm:.2f} sigma {ts:.2f}; top bin {top:.0f} (text 65); share >= 79.95 {adm:.4f} (text 0.3049); N ratio {min(trat):.4f} to {max(trat):.4f}")
log_finding({"paper": "WP2024_ESMWT", "id": "RD-N-normal", "category": "4",
    "location": "ESMWT WP Jan 2024, Observations and Bandwidth rows of Tables 2, 3, A.14, A.20, A.21 (pp.44, A31, A37) vs text p.13 and Table 1 Panel B",
    "printed": "mean score 74.70, SD 9.92; 205,933 admitted and 469,530 excluded; 65 managers at the maximum of 100; N 47,571 / 94,403 / 140,599 at bandwidths 1 / 2 / 3",
    "calculation": "code/esmwt_n_normal.py: predicted N = 675,463 x [Phi((80+bw-74.70)/9.92) - Phi((80-bw-74.70)/9.92)]",
    "result": (f"truncated normal on [37,100] fitted only to the printed mean 74.70 and SD 9.92 (mu {tm:.2f}, sigma {ts:.2f}) predicts {top:.0f} in the top one-decimal bin (text: 65 at the maximum), {adm:.2%} at or above 79.95 (text: 30.49% admitted), and the RD Observations at bandwidths 1-3 within {100*(min(trat)-1):.1f}-{100*(max(trat)-1):.1f}% (20 columns). "
               f"An untruncated normal would put about {total*(1-norm.cdf(100, mu, sd)):.0f} at or above 100, so the earlier argument against normality applied only to the untruncated case"),
    "innocent_explanation": "a smooth score distribution whose density near 80 happens to match the normal with the same moments; Observations computed from a fitted density rather than counted",
    "resolving_evidence": "no data released; author's score data. The paper reports decimal-point score bins, so integer scores are not at issue"})
print("logged")
