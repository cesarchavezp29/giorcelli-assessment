"""TWI (JPE 2022) identification audit, round 7, on the authors' replication data.

T1  treatment coding: treatment_full vs module combinations and first-module indicators.
T3  balance on a common pre-application calendar window: for every applicant, levels at calendar year a-1 and growth from a-3 to a-1,
    where a is the application year implied by the window (1: 1940, 2: 1941, 3-5: 1942, 6-7: 1943, 8-9: 1944, 10: 1945).
    Firms in the same cell share the window, hence the same calendar years. Nested models M1 (levels), M2 (growth), M3 (both) with
    partial Wald tests; standardized mean differences; FE = cell + application day (stated rule) and the paper's Table 2 FE.
T4  instructor dummies (first_stage.dta): reproduce Table C1 col 1; agreement between the cell's instructor-plurality module and the
    modal realised first module; Monte Carlo of the plurality module under Dooley (1945, printed p. 133) trainer composition.
Safeguards: alternating projections with a convergence assertion, QR solve on standardized regressors, Wald tests on the rank of
the tested covariance block, log-survival p-values, firm-level invariance and unique firm-year assertions.
Module mapping (verified by reproducing Table C1 col 1 = 0.215): op = J-I, hr = J-R, io = J-M.
Outputs: 18_twi_checks/T9_coding.csv, T10_balance_calendar.csv, T10_smd_calendar.csv, T11_instructors.csv
"""
import os, sys
import numpy as np, pandas as pd
from scipy import stats
sys.stdout.reconfigure(encoding="utf-8")
R = os.environ.get("AUDIT_ROOT", "D:/Giorcelli_Audit") + "/"
P = R + "downloads/pkg_twi_jpe/x/x/20200781 Giorcelli and Bianchi/datasets/"
OUT = R + "18_twi_checks/"
V = ["ln_annual_sales", "ln_tfpr", "ln_roa", "ln_employees", "ln_capital"]
WY = {1: 1940, 2: 1941, 3: 1942, 4: 1942, 5: 1942, 6: 1943, 7: 1943, 8: 1944, 9: 1944, 10: 1945}


def demean(M, groups, tol=1e-11, maxit=5000):
    M = np.asarray(M, float).copy()
    codes = [pd.factorize(g)[0] for g in groups]
    for it in range(maxit):
        old = M.copy()
        for c in codes:
            cnt = np.bincount(c)
            for j in range(M.shape[1]):
                M[:, j] -= (np.bincount(c, weights=M[:, j]) / cnt)[c]
        if np.abs(M - old).max() < tol:
            break
    else:
        raise RuntimeError("alternating projections did not converge")
    for c in codes:
        cnt = np.bincount(c)
        assert np.abs(np.vstack([np.bincount(c, weights=M[:, j]) / cnt for j in range(M.shape[1])])).max() < 1e-8
    return M


def fe_fit(y, X, groups, cl):
    Z = demean(np.column_stack([y, X]), groups)
    yt, Xt = Z[:, 0], Z[:, 1:]
    sd = Xt.std(0); assert (sd > 0).all(), "regressor without within variation"
    Xs = Xt / sd
    Q, Rr = np.linalg.qr(Xs)
    sv = np.linalg.svd(Xs, compute_uv=False)
    bs = np.linalg.solve(Rr, Q.T @ yt)
    u = yt - Xs @ bs
    Ri = np.linalg.inv(Rr); XtX_inv = Ri @ Ri.T
    cl_codes = pd.factorize(cl)[0]; G = cl_codes.max() + 1; n, k = Xs.shape
    S = np.vstack([np.bincount(cl_codes, weights=Xs[:, j] * u) for j in range(k)]).T
    Vs = XtX_inv @ (S.T @ S) @ XtX_inv * G / (G - 1)
    D = np.diag(1 / sd)
    return dict(b=D @ bs, V=D @ Vs @ D, n=n, G=G, cond=sv.max() / sv.min(), r2w=1 - (u @ u) / (yt @ yt))


def wald(fit, idx):
    b = fit["b"][idx]; Vb = fit["V"][np.ix_(idx, idx)]
    q = np.linalg.matrix_rank(Vb)
    W = float(b @ np.linalg.pinv(Vb) @ b)
    F = W / q
    return dict(F=F, df1=q, df2=fit["G"] - 1, log10_p=stats.f.logsf(F, q, fit["G"] - 1) / np.log(10))


def t1_coding():
    co = pd.read_stata(P + "correlations.dta"); fs = pd.read_stata(P + "first_stage.dta")
    C = ["hr", "op", "io", "hr_op", "hr_io", "op_io", "hr_io_op"]
    s = co[C].sum(1)
    tr = co[co.treatment_full == 1]
    res = dict(firms=len(co), trained=int(co.treatment_full.sum()),
               combos_mutually_exclusive=bool(s.max() == 1), combo_sum_equals_treatment=bool((s == co.treatment_full).all()),
               share_one_module=float(tr[["hr", "op", "io"]].sum(1).mean()), share_two_modules=float(tr[["hr_op", "hr_io", "op_io"]].sum(1).mean()),
               share_three_modules=float(tr.hr_io_op.mean()),
               first_stage_first_any_equals_trained=int((fs[["first_hr", "first_io", "first_op"]].sum(1) == 1).sum()))
    pd.Series(res).to_csv(OUT + "T9_coding.csv")
    print("T1:", res)


def t3_balance():
    d = pd.read_stata(P + "app_main_outcomes_yearly.dta")
    a = d[d.applied == 1].copy()
    for v in ["subdistrict", "app_window", "app_day", "treatment_full", "cluster"]:
        assert (a.groupby("id")[v].nunique() == 1).all(), v
    assert not a.duplicated(["id", "year"]).any()
    a["cs0"] = a.county_sector_time - a.time
    assert (a.groupby("id").cs0.nunique() == 1).all()
    f = a.drop_duplicates("id").set_index("id")[["app_window", "app_day", "treatment_full", "cluster", "cs0"]]
    f["app_year"] = f.app_window.astype(int).map(WY)
    panel = a.set_index(["id", "year"])[V]
    def at(k):
        idx = pd.MultiIndex.from_arrays([f.index, f.app_year - k])
        return pd.DataFrame(panel.reindex(idx).to_numpy(), index=f.index, columns=V)
    lev = at(1).add_suffix("_lev")
    gr = (at(1) - at(3)).add_suffix("_g")
    f = f.join(lev).join(gr).dropna()
    print("T3 sample:", len(f), "firms with complete a-3..a-1 data (trained", int(f.treatment_full.sum()), ")")
    L, Gc = list(lev.columns), list(gr.columns)
    y = f.treatment_full.to_numpy(float)
    rows = []
    for lab, groups in [("cell FE + app-day FE", [f.cluster.to_numpy(), f.app_day.to_numpy()]),
                        ("Table 2 FE: window + app-day + county x sector", [f.app_window.to_numpy(), f.app_day.to_numpy(), f.cs0.to_numpy()])]:
        for mname, cols in [("M1 levels", L), ("M2 growth", Gc), ("M3 both", L + Gc)]:
            fit = fe_fit(y, f[cols].to_numpy(), groups, f.cluster.to_numpy())
            tests = {"all": list(range(len(cols)))}
            if mname == "M3 both":
                tests["levels | growth"] = list(range(len(L))); tests["growth | levels"] = list(range(len(L), len(cols)))
            for tn, idx in tests.items():
                w = wald(fit, idx)
                rows.append(dict(fe=lab, model=mname, test=tn, n=fit["n"], clusters=fit["G"], cond=fit["cond"], r2_within=fit["r2w"], **w))
                print(f"  {lab:48s} {mname:10s} {tn:16s} F {w['F']:8.2f} (df {w['df1']},{w['df2']}) log10 p {w['log10_p']:8.1f}  cond {fit['cond']:.1f}")
            if mname == "M3 both":
                se = np.sqrt(np.diag(fit["V"]))
                sdx = f[cols].std().to_numpy()
                for c, b, s, sx in zip(cols, fit["b"], se, sdx):
                    rows.append(dict(fe=lab, model=mname, test="coef:" + c, n=fit["n"], b=b, se=s, t=b / s, effect_of_1sd=b * sx))
                    print(f"      {c:22s} b {b: .4f} t {b/s: 6.2f}  effect of 1 SD on P(trained) {b*sx: .4f}")
    pd.DataFrame(rows).to_csv(OUT + "T10_balance_calendar.csv", index=False)
    sm = []
    for c in L + Gc:
        x1, x0 = f.loc[f.treatment_full == 1, c], f.loc[f.treatment_full == 0, c]
        sm.append(dict(var=c, mean_trained=x1.mean(), mean_untrained=x0.mean(), diff=x1.mean() - x0.mean(),
                       smd=(x1.mean() - x0.mean()) / np.sqrt((x1.var() + x0.var()) / 2), sd_pooled=f[c].std()))
    sm = pd.DataFrame(sm); sm.to_csv(OUT + "T10_smd_calendar.csv", index=False)
    print(sm.round(4).to_string(index=False))


def t4_instructors():
    fs = pd.read_stata(P + "first_stage.dta")
    F = ["first_op", "first_hr", "first_io"]; M = ["max_op", "max_hr", "max_io"]
    out = {}
    fit = fe_fit(fs.first_op.to_numpy(float), fs[["max_op"]].to_numpy(float),
                 [fs.county_sector.to_numpy(), fs.app_window.to_numpy(), fs.app_day.to_numpy()], fs.cluster.to_numpy())
    out["C1_col1_b"] = float(fit["b"][0]); out["C1_col1_mean_dep"] = float(fs.first_op.mean())
    for m in M:
        assert (fs.groupby("cluster")[m].nunique() == 1).all()
    g = fs.groupby("cluster")[F + M].agg({**{x: "sum" for x in F}, **{x: "first" for x in M}})
    tr = g[g[F].sum(1) > 0]
    real = tr[F].to_numpy(); modal = real == real.max(1, keepdims=True); inst = tr[M].to_numpy() == 1
    out["cells_with_trained"] = len(tr); out["cells_plurality_matches_modal"] = float((modal & inst).any(1).mean())
    w = g[M].to_numpy(); w = w / w.sum(1, keepdims=True)
    out.update({f"plurality_share_{m}": float(v) for m, v in zip(M, w.mean(0))})
    p = np.array([12137, 6504, 4726]) / 23367
    rng = np.random.default_rng(20261206)
    for n in [5, 13, 20]:
        dr = rng.multinomial(n, p, size=200000); top = dr == dr.max(1, keepdims=True); sh = (top / top.sum(1, keepdims=True)).mean(0)
        out.update({f"mc_n{n}_JI": float(sh[0]), f"mc_n{n}_JR": float(sh[1]), f"mc_n{n}_JM": float(sh[2])})
    pd.Series(out).to_csv(OUT + "T11_instructors.csv")
    print("T4:", {k: round(v, 4) if isinstance(v, float) else v for k, v in out.items()})


if __name__ == "__main__":
    t1_coding(); t4_instructors(); t3_balance()
