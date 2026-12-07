"""Direct wild cluster restricted bootstrap (WCR, Webb weights) for the FD revenue regression, clusters = 20 regions.
Inputs: 25_id_results/fd_wcr_inputs.csv from id_res_fd_round2.do on the frozen reghdfe e(sample):
  ry = M y (restricted residual, null b = 0 imposed), rx = M x, Mu_g = M(ry * 1[region = g]), M = annihilator of all
  nuisance FE (region-year, municipality, year, altitude-decile-year, rural-year, population-decile-year).
Direct: y* = sum_g v_g (ry * 1_g) is re-projected on the nuisance FE in every draw: M y* = sum_g v_g Mu_g; then the
  full-model coefficient and cluster scores are computed from M y* and rx.
FWL-residual version (what boottest did on the residualised regression in round 1): y* = ry * v_g, regressed on rx
  without re-projection. Both use the same draws. Small-sample constants cancel in the symmetric bootstrap p.
Run: python -I id_res_fd_wcr_direct.py
"""
import sys, os
import numpy as np, pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
D = r"D:\Giorcelli_Audit\25_id_results"
d = pd.read_csv(os.path.join(D, "fd_wcr_inputs.csv"))
regs = sorted(d.cod_reg.unique())
Gn = len(regs)
mu_cols = [f"Mu_{g}" for g in regs]
assert all(c in d.columns for c in mu_cols)
gid = d.cod_reg.map({g: i for i, g in enumerate(regs)}).values
rx = d.rx.values
ry = d.ry.values
S = (rx * rx).sum()
c_g = np.bincount(gid, weights=rx * rx, minlength=Gn)
a_g = np.bincount(gid, weights=rx * ry, minlength=Gn)
A = np.zeros((Gn, Gn))
for h, col in enumerate(mu_cols):
    A[:, h] = np.bincount(gid, weights=rx * d[col].values, minlength=Gn)
# checks: rx' M(ry 1_h) = rx' (ry 1_h) because rx is already in the M-space
assert np.allclose(A.sum(axis=0), a_g, rtol=1e-6, atol=1e-6 * np.abs(a_g).max())
b = a_g.sum() / S
sc = a_g - b * c_g
t0 = b / np.sqrt((sc ** 2).sum()) * S
webb = np.array([-np.sqrt(1.5), -1, -np.sqrt(0.5), np.sqrt(0.5), 1, np.sqrt(1.5)])
res = {}
for seed in (12345, 2026, 777):
    rng = np.random.default_rng(seed)
    B = 99999
    V = webb[rng.integers(0, 6, size=(B, Gn))]
    num = V @ a_g
    bs = num / S
    sc_direct = V @ A.T - bs[:, None] * c_g[None, :]
    sc_fwl = V * a_g[None, :] - bs[:, None] * c_g[None, :]
    t_direct = bs * S / np.sqrt((sc_direct ** 2).sum(axis=1))
    t_fwl = bs * S / np.sqrt((sc_fwl ** 2).sum(axis=1))
    res[seed] = ((np.abs(t_direct) >= abs(t0)).mean(), (np.abs(t_fwl) >= abs(t0)).mean())
print(f"N={len(d)} clusters={Gn} b={b:.6f} t(unscaled)={t0:.4f}")
for s, (pd_, pf) in res.items():
    print(f"seed {s}: direct re-projected WCR p = {pd_:.4f}; FWL-residual WCR p = {pf:.4f} (99,999 draws)")
pd.DataFrame([dict(seed=s, B=99999, b=b, p_direct=v[0], p_fwl_resid=v[1]) for s, v in res.items()]).to_csv(
    os.path.join(D, "id_res_fd_wcr_direct.csv"), index=False)
