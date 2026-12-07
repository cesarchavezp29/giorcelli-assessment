"""Anderson-Rubin 95% confidence sets (cluster-robust by province) for the Marshall IV estimates.
Inputs: 25_id_results/ar_inputs/<spec>.csv written by id_res_mp_round2.do (FWL residuals of Y, G, Z on all FE and controls,
on the IV estimation sample; tRF = Stata reduced-form t on that sample; G = clusters; bIV; F = KP F).
For each b0 the test regresses (Y - b0*G) on Z with the same controls. By FWL its coefficient and residuals equal those of the
residualised regression, so t(b0)^2 is a ratio of quadratics in b0 and the accepted set solves a quadratic inequality
    A b0^2 + B b0 + C <= 0.
The small-sample factor k is calibrated so that t(0) equals Stata's reduced-form t on the same sample, and cross-checked
against the first stage: (beta*S)^2 / (k * sum sG^2) is compared with the KP F reported by ivreghdfe (one instrument).
AR sets are valid only conditional on instrument validity (exclusion and independence); they address weak identification,
not violations of the exclusion restriction.
Round 3 safeguards: explicit discriminant; linear case when A is negligible; complex roots raise; endpoints must have
|t| equal to the critical value within tolerance; unbounded sets verified by acceptance at sample points and, for unions of
rays, rejection inside the gap. Per-spec quantities archived to id_res_mp_ar_archive.csv.
Run: python -I id_res_ar_sets.py
"""
import sys, os, glob
import numpy as np, pandas as pd
from scipy import stats
sys.stdout.reconfigure(encoding="utf-8")
D = r"D:\Giorcelli_Audit\25_id_results"
TOL_T = 1e-6
rows, arch = [], []
for f in sorted(glob.glob(os.path.join(D, "ar_inputs", "*.csv"))):
    tag = os.path.basename(f)[:-4]
    d = pd.read_csv(f)
    S = (d.rZ * d.rZ).sum()
    al = (d.rZ * d.rY).sum() / S
    be = (d.rZ * d.rG).sum() / S
    eY = d.rY - al * d.rZ
    eG = d.rG - be * d.rZ
    sY = (d.rZ * eY).groupby(d.prov_num).sum().values
    sG = (d.rZ * eG).groupby(d.prov_num).sum().values
    G = int(d.G.iloc[0])
    assert G == len(sY), (tag, G, len(sY))
    SYY, SYG, SGG = (sY ** 2).sum(), (sY * sG).sum(), (sG ** 2).sum()
    t0_unscaled = al * S / np.sqrt(SYY)
    k = (t0_unscaled / d.tRF.iloc[0]) ** 2
    F_implied = (be * S) ** 2 / (k * SGG)
    F_ratio = F_implied / d.F.iloc[0]
    crit = stats.t.ppf(0.975, G - 1)
    q = crit ** 2 * k
    A = be ** 2 * S ** 2 - q * SGG
    B = -2 * al * be * S ** 2 + 2 * q * SYG
    C = al ** 2 * S ** 2 - q * SYY
    disc = B ** 2 - 4 * A * C
    scale = max(abs(B), abs(C), 1.0)

    def tstat(b0):
        c = al - b0 * be
        V = k * ((sY - b0 * sG) ** 2).sum() / S ** 2
        return c / np.sqrt(V)

    def acc(b0):
        return abs(tstat(b0)) <= crit + TOL_T

    roots = []
    if abs(A) < 1e-12 * scale:
        # linear case B b0 + C <= 0
        if abs(B) < 1e-12 * scale:
            kind = "whole real line" if C <= 0 else "empty"
        else:
            r0 = -C / B
            roots = [r0]
            kind = "ray (-inf, r]" if B > 0 else "ray [r, inf)"
    elif disc < 0:
        if A > 0:
            kind = "empty"
        else:
            kind = "whole real line"
    else:
        r = np.roots([A, B, C])
        if np.max(np.abs(np.imag(r))) > 1e-9 * max(1.0, np.max(np.abs(r))):
            raise ValueError(f"{tag}: complex roots with non-negative discriminant {r}")
        roots = sorted(np.real(r).tolist())
        kind = "bounded" if A > 0 else "union of two rays (unbounded)"
    # endpoint checks: |t| equals crit at every root (two-sided)
    for r0 in roots:
        assert abs(abs(tstat(r0)) - crit) < 1e-6 * max(1.0, crit), (tag, r0, tstat(r0), crit)
    span = max(1.0, abs(d.bIV.iloc[0])) * 1e3
    pts = np.concatenate([-np.logspace(-2, 4, 25)[::-1], [0.0], np.logspace(-2, 4, 25)]) * span / 1e2
    if kind == "bounded":
        lo, hi = roots
        assert acc((lo + hi) / 2) and not acc(hi + abs(hi) + 1) and not acc(lo - abs(lo) - 1), tag
        for p in pts:
            assert acc(p) == (lo - 1e-9 * abs(lo) <= p <= hi + 1e-9 * abs(hi)), (tag, p)
    elif kind == "whole real line":
        lo, hi = -np.inf, np.inf
        assert all(acc(p) for p in pts), tag
    elif kind.startswith("union"):
        lo, hi = roots   # accepted set = (-inf, lo] U [hi, inf); gap (lo, hi) rejected
        gap = np.linspace(lo, hi, 52)[1:-1]
        assert not any(acc(p) for p in gap), (tag, "gap accepts")
        for p in pts:
            if p <= lo or p >= hi:
                assert acc(p), (tag, p)
    elif kind == "empty":
        lo = hi = np.nan
        assert not any(acc(p) for p in pts), tag
    else:
        lo, hi = (-np.inf, roots[0]) if kind.startswith("ray (-inf") else (roots[0], np.inf)
        for p in pts:
            assert acc(p) == (lo <= p <= hi), (tag, p)
    biv = d.bIV.iloc[0]
    assert abs(al / be - biv) < 1e-6 * max(1, abs(biv)), (tag, al / be, biv)
    assert abs(tstat(0.0) - d.tRF.iloc[0]) < 1e-8 * max(1, abs(d.tRF.iloc[0])), tag
    rows.append(dict(spec=tag, N=len(d), G=G, bIV=biv, KP_F=d.F.iloc[0], F_implied_by_k=F_implied, F_ratio=F_ratio,
                     t_RF=d.tRF.iloc[0], k=k, AR_kind=kind, AR_lo=lo, AR_hi=hi, t_at_0=tstat(0.0)))
    arch.append(dict(spec=tag, N=len(d), clusters=G, S=S, alpha=al, beta=be, sum_sY2=SYY, sum_sYsG=SYG, sum_sG2=SGG,
                     k=k, crit=crit, A=A, B=B, C=C, discriminant=disc,
                     root1=roots[0] if roots else np.nan, root2=roots[1] if len(roots) > 1 else np.nan, set_type=kind))
out = pd.DataFrame(rows)
pd.set_option("display.width", 250)
print(out.to_string())
out.to_csv(os.path.join(D, "id_res_mp_ar_sets.csv"), index=False)
pd.DataFrame(arch).to_csv(os.path.join(D, "id_res_mp_ar_archive.csv"), index=False)
print(pd.DataFrame(arch).to_string())
