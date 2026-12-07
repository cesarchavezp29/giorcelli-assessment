"""TWI (JPE 2022) identification audit on the authors' replication data.

I1 assignment rule: the paper (p. 1636) says that within each subdistrict and application window firms were trained in the order
   in which they applied. Test: within each subdistrict x window cell, do all trained firms have earlier application days than all
   untrained firms?
I2 balance within the cell that the stated rule makes comparable: regress treatment on pre-period levels and pre-period growth
   (event years -5 to -2) with subdistrict x window FE and application-day FE, clustered by cell (the paper's cluster).
   Compared with the paper's Table 2 fixed effects (application window, application day, county x sector).
Fixed effects are removed by alternating projections (exact up to tolerance).
Output: 18_twi_checks/T7_first_come_cutoff_by_cell.csv, T7_first_come_summary.csv, T8_balance_within_cell.csv
"""
import os, sys
import numpy as np, pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
R = os.environ.get("AUDIT_ROOT", "D:/Giorcelli_Audit") + "/"
P = R + "downloads/pkg_twi_jpe/x/x/20200781 Giorcelli and Bianchi/datasets/"
V = ["ln_annual_sales", "ln_tfpr", "ln_roa", "ln_employees", "ln_capital"]


def demean(M, groups, tol=1e-10, maxit=1000):
    M = M.astype(float).copy()
    for _ in range(maxit):
        old = M.copy()
        for g in groups:
            M = M - pd.DataFrame(M).groupby(g).transform("mean").to_numpy()
        if np.abs(M - old).max() < tol:
            break
    return M


def fe_ols(y, X, groups, cl):
    Z = demean(np.column_stack([y, X]), groups)
    yt, Xt = Z[:, 0], Z[:, 1:]
    XtX_inv = np.linalg.pinv(Xt.T @ Xt)
    b = XtX_inv @ Xt.T @ yt
    u = yt - Xt @ b
    G = len(np.unique(cl)); n, k = Xt.shape
    S = pd.DataFrame(Xt * u[:, None]).groupby(cl).sum().to_numpy()
    V_ = XtX_inv @ (S.T @ S) @ XtX_inv * G / (G - 1)
    se = np.sqrt(np.diag(V_))
    W = b @ np.linalg.pinv(V_) @ b                      # joint Wald test
    from scipy import stats
    Fstat = W / k
    p = 1 - stats.f.cdf(Fstat, k, G - 1)
    r2_within = 1 - (u @ u) / (yt @ yt)
    return b, se, Fstat, p, r2_within, n


def first_come(a):
    """I1: within-cell application order versus training receipt. Counts use explicit integer sums
    (an earlier ad hoc run summed numpy booleans in an object column, which gives a logical OR, and reported 1 clean cell instead of 410)."""
    from scipy import stats
    f = a.drop_duplicates("id")
    for v in ["subdistrict", "app_window", "app_day", "treatment_full", "cluster"]:
        assert (a.groupby("id")[v].nunique() == 1).all(), v
    f = f.assign(first_year=(a.year - a.time).groupby(a.id).first().reindex(f.id).to_numpy())
    rows, pairs_later, pairs_tie, pairs_tot, untr_before, untr_mixed, rho = [], 0, 0, 0, 0, 0, []
    for c, g in f.groupby("cluster"):
        t = g.loc[g.treatment_full == 1, "app_day"].to_numpy(); u = g.loc[g.treatment_full == 0, "app_day"].to_numpy()
        r = dict(cluster=int(c), subdistrict=int(g.subdistrict.iloc[0]), window=int(g.app_window.iloc[0]), n=len(g), treated=len(t))
        if len(t) and len(u):
            r.update(max_day_treated=int(t.max()), min_day_untreated=int(u.min()),
                     status="strict" if t.max() < u.min() else ("tie" if t.max() == u.min() else "inversion"),
                     pairs=len(t) * len(u), pairs_treated_later=int((t[:, None] > u[None, :]).sum()))
            pairs_later += r["pairs_treated_later"]; pairs_tie += int((t[:, None] == u[None, :]).sum()); pairs_tot += r["pairs"]
            untr_before += int((u < t.max()).sum()); untr_mixed += len(u)
        tr = g[g.treatment_full == 1]
        if tr.app_day.nunique() > 1 and tr.first_year.nunique() > 1:
            rho.append(stats.spearmanr(tr.app_day, tr.first_year).correlation)
        rows.append(r)
    c = pd.DataFrame(rows)
    m = c[c.status.notna()]
    out = dict(firms=len(f), treated=int(f.treatment_full.sum()), cells=len(c), mixed_cells=len(m),
               strict=int((m.status == "strict").sum()), tie=int((m.status == "tie").sum()), inversion=int((m.status == "inversion").sum()),
               all_treated=int((c.treated == c.n).sum()), none_treated=int((c.treated == 0).sum()),
               pairs_treated_later=pairs_later / pairs_tot, pairs_same_day=pairs_tie / pairs_tot,
               untrained_before_last_trained=untr_before, untrained_in_mixed=untr_mixed,
               spearman_cells=len(rho), spearman_mean=float(np.nanmean(rho)))
    f = f.assign(rank=f.groupby("cluster").app_day.rank(pct=True))
    q = f.groupby(pd.qcut(f["rank"], 5, labels=False, duplicates="drop")).treatment_full.mean()
    out.update({f"treated_share_rank_bin{int(k)}": float(v) for k, v in q.items()})
    c.to_csv(R + "18_twi_checks/T7_first_come_cutoff_by_cell.csv", index=False)
    pd.Series(out).to_csv(R + "18_twi_checks/T7_first_come_summary.csv")
    print("I1:", out)


def main():
    d = pd.read_stata(P + "app_main_outcomes_yearly.dta")
    a = d[d.applied == 1]
    first_come(a)
    lev = a[a.time.between(-5, -2)].groupby("id")[V].mean().add_suffix("_pre")
    gr = (a[a.time == -2].set_index("id")[V] - a[a.time == -5].set_index("id")[V]).add_suffix("_g")
    f = a.drop_duplicates("id").set_index("id")[["subdistrict", "app_window", "app_day", "treatment_full", "cluster", "sector"]].join(lev).join(gr)
    # county x sector: county_sector_time = base + event time within firm (correlations.dta has no firm id, so not merged)
    a = a.assign(cs0=a.county_sector_time - a.time)
    assert (a.groupby("id").cs0.nunique() == 1).all(), "county_sector_time - time not constant within firm"
    cs = a.drop_duplicates("id").set_index("id")[["cs0"]].rename(columns={"cs0": "county_sector"})
    f = f.join(cs)
    f = f.dropna(subset=list(lev.columns) + list(gr.columns)).reset_index()
    X = f[list(lev.columns) + list(gr.columns)].to_numpy()
    y = f.treatment_full.to_numpy(float)
    specs = {"cell FE + app-day FE (stated rule)": [f.cluster.to_numpy(), f.app_day.to_numpy()]}
    if cs is not None:
        specs["paper Table 2 FE: window + app-day + county x sector"] = [f.app_window.to_numpy(), f.app_day.to_numpy(), f.county_sector.to_numpy()]
    rows = []
    for lab, groups in specs.items():
        b, se, F, p, r2, n = fe_ols(y, X, groups, f.cluster.to_numpy())
        print(f"== {lab} | N {n} | joint F {F:.2f}, p = {p:.2e} | within R2 {r2:.4f}")
        for name, bi, si in zip(lev.columns.tolist() + gr.columns.tolist(), b, se):
            print(f"   {name:24s} {bi: .4f}  t {bi/si: .2f}")
            rows.append(dict(spec=lab, var=name, b=bi, se=si, t=bi / si, joint_F=F, joint_p=p, within_r2=r2, n=n))
    pd.DataFrame(rows).to_csv(R + "18_twi_checks/T8_balance_within_cell.csv", index=False)


if __name__ == "__main__":
    main()
