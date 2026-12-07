"""R6 inference battery for the main opera specifications (OLS, Table 3 col 1 analogue).

For PAPER, H1 low, H2 low, H2_perf low, H2_noNaples low; designs S24 and CITY24; outcomes paper (C) and Corago (D):
 - HC1 and CR1 (8 paper-state clusters) t statistics;
 - null-restricted wild cluster bootstrap-t (WCR): all 2^8 = 256 Rademacher assignments enumerated, and Webb six-point
   weights with 9,999 draws (seed 20261206); p-values for H0: beta = 0;
 - influence decomposition: beta = sum_g sum_{i in g} dtilde_i y_i / sum dtilde^2, by state; share of residualized treatment
   variation by state and an effective cluster count 1 / sum(share^2) (descriptive, not a df correction);
 - leave-one-state-out estimates.
The bootstrap keeps the historical treatment fixed; it does not address uncertainty about the legal coding.
Output: 17_opera_reconstruction/round6/<version>/inference_battery.csv, influence_by_state.csv
Usage: python -I opera_r6_inference.py SPELLS CITYJUR OUTDIR
"""
import os, sys, itertools
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import opera_round6_treatment as m

OUT = m.OUT
WEBB = np.array([-np.sqrt(1.5), -1, -np.sqrt(0.5), np.sqrt(0.5), 1, np.sqrt(1.5)])


def fe_matrix(df, fe):
    X = pd.get_dummies(df[fe].astype(str), columns=fe, drop_first=True).to_numpy(float)
    X = np.column_stack([np.ones(len(df)), X])
    assert np.linalg.matrix_rank(X) == X.shape[1], "fixed-effect matrix not full rank"
    return X


def ols_parts(y, d, F, g):
    """beta, HC1 t, CR1 t, plus residualized d via FWL."""
    Q, _ = np.linalg.qr(F)
    rank = np.linalg.matrix_rank(F)
    dt = d - Q @ (Q.T @ d)
    yt = y - Q @ (Q.T @ y)
    b = (dt @ yt) / (dt @ dt)
    u = yt - b * dt
    n, k = len(y), rank + 1
    hc1 = np.sqrt((dt ** 2 * u ** 2).sum() / (dt @ dt) ** 2 * n / (n - k))
    G = len(np.unique(g))
    sg = pd.Series(dt * u).groupby(g).sum().to_numpy()
    cr1 = np.sqrt((sg ** 2).sum() / (dt @ dt) ** 2 * G / (G - 1) * (n - 1) / (n - k))
    return b, b / hc1, b / cr1, dt, yt, (n, k, G, Q)


def wcr(y, d, F, g, weights_iter):
    """Null-restricted wild cluster bootstrap-t for H0: beta = 0."""
    b, _, t_cr, dt, yt, (n, k, G, Q) = ols_parts(y, d, F, g)
    ur = yt                      # restricted residuals (FE only) after FWL
    codes, gi = np.unique(g, return_inverse=True)
    tstars = []
    for w in weights_iter:
        ys = ur * w[gi]
        ys = ys - Q @ (Q.T @ ys)   # project out the fixed effects (restricted fitted values lie in their span)
        bs = (dt @ ys) / (dt @ dt)
        us = ys - bs * dt
        sg = np.bincount(gi, weights=dt * us)
        se = np.sqrt((sg ** 2).sum() / (dt @ dt) ** 2 * G / (G - 1) * (n - 1) / (n - k))
        tstars.append(bs / se)
    tstars = np.array(tstars)
    return float(np.mean(np.abs(tstars) >= abs(t_cr) - 1e-12))


def main():
    sp, cities, panel, est, diag = m.load()
    st = m.annual_status(sp)
    specs = {"PAPER": None,
             "H1 | low": dict(rights=["pub", "perf"], laws={"cis1801"}),
             "H2 | low": dict(rights=["pub", "perf"]),
             "H2_perf | low": dict(rights=["perf"]),
             "H2_noNaples | low": dict(rights=["pub", "perf"], drop_laws={"nap1811"})}
    rng = np.random.default_rng(20261206)
    rows, infl = [], []
    for name, s_ in specs.items():
        if s_ is None:
            dc = panel.assign(d=(panel.state.isin(m.TREATED_PAPER) & (panel.year >= 1801)).astype(float))
        else:
            jd = m.scenario_d(st, s_["rights"], s_.get("laws"), s_.get("drop_laws", ()))
            dc = panel.merge(jd, on=["jur", "year"], how="left", validate="many_to_one")
        p24 = dc[dc.pcity.notna()]
        sy = p24.groupby(["state", "year"]).agg(d=("d", "mean"), paper=("paper", "sum"), corago=("corago", "sum")).reset_index()
        for des, df, fe in [("S24", sy, ["state", "year"]), ("CITY24", p24.reset_index(drop=True), ["city", "year"])]:
            F = fe_matrix(df, fe)
            g = df.state.to_numpy()
            G = len(np.unique(g))
            rad = [np.array(s, float) for s in itertools.product([-1.0, 1.0], repeat=G)]
            webb = [rng.choice(WEBB, G) for _ in range(9999)]
            for y in ["paper", "corago"]:
                yv, dv = df[y].to_numpy(float), df.d.to_numpy(float)
                b, t_hc1, t_cr1, dt, yt, _ = ols_parts(yv, dv, F, g)
                r = dict(scenario=name, design=des, outcome="paper (C)" if y == "paper" else "Corago (D)", ols_b=b,
                         t_hc1=t_hc1, t_cr1=t_cr1, p_wcr_rademacher_enum=wcr(yv, dv, F, g, rad), p_wcr_webb=wcr(yv, dv, F, g, webb))
                sh = pd.Series(dt ** 2).groupby(g).sum() / (dt @ dt)
                r["effective_clusters"] = 1 / (sh ** 2).sum()
                contrib = pd.Series(dt * yt).groupby(g).sum() / (dt @ dt)
                for s in sh.index:
                    infl.append(dict(scenario=name, design=des, outcome=r["outcome"], state=s, share_treat_var=sh[s], contribution=contrib[s]))
                loo = []
                for s in np.unique(g):
                    k = g != s
                    if np.var(dv[k]) == 0:
                        continue
                    Fk = fe_matrix(df[k], fe)
                    bk, *_ = ols_parts(yv[k], dv[k], Fk, g[k])
                    loo.append(bk); r[f"loo_{s}"] = bk
                r["loo_min"], r["loo_max"] = min(loo), max(loo)
                rows.append(r)
                print(name, des, y, round(b, 3), "t_cr1", round(t_cr1, 2), "p_rad", round(r["p_wcr_rademacher_enum"], 3),
                      "p_webb", round(r["p_wcr_webb"], 3), "eff_cl", round(r["effective_clusters"], 2), "loo", round(min(loo), 2), round(max(loo), 2))
    pd.DataFrame(rows).to_csv(OUT + "inference_battery.csv", index=False)
    pd.DataFrame(infl).to_csv(OUT + "influence_by_state.csv", index=False)


if __name__ == "__main__":
    main()
