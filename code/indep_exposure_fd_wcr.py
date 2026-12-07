"""Direct wild cluster restricted bootstrap by region (Webb weights, null imposed, bootstrap outcome re-projected on all nuisance
terms in every draw) for the FD reconstructed variants. Inputs from indep_exposure_fd_wcr.do. Same algebra as id_res_fd_wcr_direct.py."""
import glob, os, sys
import numpy as np, pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
D = "D:/Giorcelli_Audit/27_independent_exposure/wcr/"
webb = np.array([-np.sqrt(1.5), -1, -np.sqrt(0.5), np.sqrt(0.5), 1, np.sqrt(1.5)])
rows = []
for f in sorted(glob.glob(D + "v*_*.csv")):
    d = pd.read_csv(f)
    regs = sorted(d.cod_reg.unique()); Gn = len(regs)
    gid = d.cod_reg.map({g: i for i, g in enumerate(regs)}).values
    rx, ry = d.rx.values, d.ry.values
    S = (rx * rx).sum()
    c_g = np.bincount(gid, weights=rx * rx, minlength=Gn)
    a_g = np.bincount(gid, weights=rx * ry, minlength=Gn)
    A = np.column_stack([np.bincount(gid, weights=rx * d[f"mu_{g}" if f"mu_{g}" in d.columns else f"Mu_{g}"].values, minlength=Gn) for g in regs])
    assert np.allclose(A.sum(axis=0), a_g, rtol=1e-5, atol=1e-5 * np.abs(a_g).max()), f
    b = a_g.sum() / S
    sc = a_g - b * c_g
    t0 = b * S / np.sqrt((sc ** 2).sum())
    ps = []
    for seed in (12345, 2026, 777):
        V = webb[np.random.default_rng(seed).integers(0, 6, size=(99999, Gn))]
        bs = (V @ a_g) / S
        scd = V @ A.T - bs[:, None] * c_g[None, :]
        ps.append(float((np.abs(bs * S / np.sqrt((scd ** 2).sum(axis=1))) >= abs(t0)).mean()))
    tag = os.path.basename(f)[:-4]
    rows.append(dict(case=tag, b=b, t_unscaled=t0, N=len(d), regions=Gn, p_wcr=float(np.mean(ps)), p_min=min(ps), p_max=max(ps)))
    print(rows[-1], flush=True)
pd.DataFrame(rows).to_csv(D + "wcr_results.csv", index=False)
