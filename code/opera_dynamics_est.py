"""Round 7: event-study (dynamic) estimates for Giorcelli and Moser (2020) under the published and the reconstructed
treatment (H2 | low, R6b). Plan: 17_opera_reconstruction/PROTOCOL_DYNAMICS.md (written before this script was run).

Outputs in 17_opera_reconstruction/round7_dynamics/:
  figure3_reproduction.csv   paper's Figure 3 specification, do-file literal and full two-way FE, next to the package's regsave file
  adoption_table.csv         adoption year, end of treatment, by city, and treated share by state
  sample_counts.csv          observations, clusters, treated and control units per specification
  coefficients.csv           every coefficient: b, HC1 SE, CR1 SE (state clusters), t(G-1) p, wild cluster bootstrap p
  pretrend_tests.csv         T1 (HC1 Wald, annual leads), T2 (cluster Wald, binned leads, wild bootstrap), T3 (collapsed lead)
  validation.csv             bootstrap implementation check against round6/R6b/inference_battery.csv
Usage: python -I opera_dynamics_est.py
"""
import os, sys, itertools
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")          # one thread: small matrices, shared machine
import numpy as np, pandas as pd
import scipy.linalg as sla
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.environ.get("AUDIT_ROOT", "D:/Giorcelli_Audit") + "/"
O = R + "17_opera_reconstruction/"
OUT = O + "round7_dynamics/"
sys.argv = [sys.argv[0], O + "legal_spells_r6b.csv", O + "city_jurisdiction_r6b.csv", OUT]
sys.path.insert(0, HERE)
import opera_round6_treatment as m  # noqa: E402

SEED = 20261206
WEBB = np.array([-np.sqrt(1.5), -1, -np.sqrt(0.5), np.sqrt(0.5), 1, np.sqrt(1.5)])
NWEBB = 9999
LV = ["lombardy", "venetia"]


# ---------- linear algebra ----------
def basis(F):
    """Orthonormal basis of the column space of F (rank-revealing pivoted QR)."""
    Q, Rm, _ = sla.qr(F, mode="economic", pivoting=True)
    d = np.abs(np.diag(Rm))
    rank = int((d > d[0] * 1e-10).sum())
    return Q[:, :rank], rank


def resid(Q, X):
    return X - Q @ (Q.T @ X)


def fe_dummies(df, cols):
    return np.column_stack([np.ones(len(df))] + [pd.get_dummies(df[c].astype(str)).to_numpy(float) for c in cols])


def ols(y, D, F, g):
    """OLS of y on D (n x q) and F. Returns b, HC1 and CR1 covariance of b, and bookkeeping."""
    Q, rF = basis(F)
    Dt, yt = resid(Q, D), resid(Q, y)
    assert np.linalg.matrix_rank(Dt, tol=1e-8) == D.shape[1], "event indicators collinear with fixed effects"
    A = np.linalg.inv(Dt.T @ Dt)
    b = A @ (Dt.T @ yt)
    u = yt - Dt @ b
    n, k = len(y), rF + D.shape[1]
    codes, gi = np.unique(g, return_inverse=True)
    G = len(codes)
    Vh = A @ ((Dt * (u ** 2)[:, None]).T @ Dt) @ A * n / (n - k)
    S = np.zeros((G, D.shape[1]))
    np.add.at(S, gi, Dt * u[:, None])
    Vc = A @ (S.T @ S) @ A * G / (G - 1) * (n - 1) / (n - k)
    return dict(b=b, Vh=Vh, Vc=Vc, n=n, k=k, G=G)


def weights(G, rng):
    rad = np.array(list(itertools.product([-1.0, 1.0], repeat=G)))
    webb = rng.choice(WEBB, size=(NWEBB, G))
    return rad, webb


def wcr(y, Dtest, Xother, g, W):
    """Null-restricted wild cluster bootstrap of the cluster-robust Wald statistic for H0: coefficients on Dtest = 0.
    Xother holds the fixed effects and all other regressors. W is (draws x G). For one restriction this is the
    bootstrap-t of opera_r6_inference.wcr (Wald = t squared). Returns (Wald, p)."""
    Q, rX = basis(Xother)
    Dt, yt = resid(Q, Dtest), resid(Q, y)
    q = Dtest.shape[1]
    n, k = len(y), rX + q
    codes, gi = np.unique(g, return_inverse=True)
    G = len(codes)
    c = G / (G - 1) * (n - 1) / (n - k)
    A = np.linalg.inv(Dt.T @ Dt)

    def wald(b, S):  # S: (G, q) cluster scores
        V = c * A @ (S.T @ S) @ A
        return float(b @ np.linalg.pinv(V, rcond=1e-12) @ b)

    b0 = A @ (Dt.T @ yt)
    u0 = yt - Dt @ b0
    S0 = np.zeros((G, q)); np.add.at(S0, gi, Dt * u0[:, None])
    W0 = wald(b0, S0)
    U = np.zeros((n, G)); U[np.arange(n), gi] = yt          # restricted residuals split by cluster
    U = resid(Q, U)                                           # bootstrap outcome re-projected on Xother
    B = A @ (Dt.T @ U)                                        # (q, G): b* = B w
    Rm = U - Dt @ B                                           # residual of each cluster component
    S = np.zeros((G, q, G))
    for h in range(G):
        S[h] = Dt[gi == h].T @ Rm[gi == h]                    # score of cluster h from component g
    bs = W @ B.T                                              # (draws, q)
    sc = np.einsum("hqg,bg->bhq", S, W)
    meat = np.einsum("bhq,bhr->bqr", sc, sc)
    V = c * np.einsum("qr,brs,st->bqt", A, meat, A)
    Ws = np.einsum("bq,bqr,br->b", bs, np.linalg.pinv(V, rcond=1e-12), bs)
    return W0, float(np.mean(Ws >= W0 * (1 - 1e-10)))


# ---------- one specification ----------
COEF, TESTS, COUNTS = [], [], []


def run(tag, df, y, names, fe, rng, lead_names, info):
    """tag: dict of labels. df has the indicator columns `names`. fe: list of FE columns. lead_names: pre-period indicators."""
    D = df[names].to_numpy(float)
    F = fe_dummies(df, fe)
    g = df["state"].to_numpy()
    yv = df[y].to_numpy(float)
    e = ols(yv, D, F, g)
    G = e["G"]
    rad, webb = weights(G, rng)
    for j, nm in enumerate(names):
        oth = np.column_stack([F] + [D[:, [i]] for i in range(len(names)) if i != j])
        _, p_rad = wcr(yv, D[:, [j]], oth, g, rad)
        _, p_webb = wcr(yv, D[:, [j]], oth, g, webb)
        se_h, se_c = np.sqrt(e["Vh"][j, j]), np.sqrt(e["Vc"][j, j])
        t = e["b"][j] / se_c
        COEF.append(dict(**tag, term=nm, period="lead" if nm in lead_names else "post", b=e["b"][j], se_hc1=se_h, se_cr1=se_c,
                         p_hc1=2 * stats.t.sf(abs(e["b"][j] / se_h), e["n"] - e["k"]), t_cr1=t, p_cr1_tG1=2 * stats.t.sf(abs(t), G - 1),
                         p_wcr_rademacher_enum=p_rad, p_wcr_webb=p_webb, n=e["n"], clusters=G,
                         obs_with_indicator=int((D[:, j] != 0).sum()),
                         clusters_with_indicator=int(len(np.unique(g[D[:, j] != 0])))))
    li = [names.index(x) for x in lead_names]
    q = len(li)
    bl = e["b"][li]
    if tag["param"] == "annual":
        Wh = float(bl @ np.linalg.pinv(e["Vh"][np.ix_(li, li)]) @ bl)
        TESTS.append(dict(**tag, test="T1 HC1 Wald, all annual leads = 0", restrictions=q, stat_F=Wh / q,
                          p_analytic=stats.f.sf(Wh / q, q, e["n"] - e["k"]), p_wcr_rademacher_enum=np.nan, p_wcr_webb=np.nan,
                          n=e["n"], clusters=G,
                          note=f"cluster-robust version not computable: {q} restrictions, covariance rank at most {G - 1}"))
    else:
        oth = np.column_stack([F] + [D[:, [i]] for i in range(len(names)) if i not in li])
        W0, p_rad = wcr(yv, D[:, li], oth, g, rad)
        _, p_webb = wcr(yv, D[:, li], oth, g, webb)
        nm = "T2 cluster Wald, binned leads = 0" if tag["param"] == "binned" else "T3 collapsed lead = 0"
        TESTS.append(dict(**tag, test=nm, restrictions=q, stat_F=W0 / q, p_analytic=stats.f.sf(W0 / q, q, G - 1),
                          p_wcr_rademacher_enum=p_rad, p_wcr_webb=p_webb, n=e["n"], clusters=G, note=""))
    COUNTS.append(dict(**tag, n=e["n"], clusters=G, regressors_incl_fe=e["k"], **info))
    print("done:", tag, flush=True)
    return e


def add_bins(df, k, treated, bins, prefix):
    """Indicators for event-time bins (lo, hi) on treated rows. Returns names."""
    names = []
    for lo, hi in bins:
        nm = f"{prefix}{lo:+d}" if lo == hi else f"{prefix}{lo:+d}to{hi:+d}"
        df[nm] = (treated & (k >= lo) & (k <= hi)).astype(float)
        names.append(nm)
    return names


def three_params(tag, df, k, treated, ys, fe, rng, info, kmin=-10, kmax=12, post_bins=((0, 4), (5, 9), (10, 12)), dose=None,
                 params=("annual", "binned", "collapsed")):
    """k: event time (array), treated: boolean rows that carry event indicators. dose multiplies the indicators (C3)."""
    sets = {"annual": [(j, j) for j in range(kmin, kmax + 1)],
            "binned": [(-10, -6), (-5, -1), *post_bins],
            "collapsed": [(-10, -1), (0, kmax)]}
    for par in params:
        d = df.copy()
        names = add_bins(d, k, treated, sets[par], "k")
        names = [nm for nm in names if d[nm].abs().sum() > 0]
        if dose is not None:
            for nm in names:
                d[nm] = d[nm] * dose
        leads = [nm for nm in names if nm.startswith("k-")]
        for y, ol in ys:
            run(dict(**tag, outcome=ol, param=par), d, y, names, fe, rng, leads, info)


# ---------- A. Figure 3 reproduction ----------
def figure3(est_full):
    e = est_full.sort_values(["state", "year"]).reset_index(drop=True)
    states = sorted(e.state.unique()); years = sorted(e.year.unique())
    I = np.column_stack([((e.year == r) & e.state.isin(LV)).to_numpy(float) for r in range(1791, 1821)])
    S = np.column_stack([(e.state == s).to_numpy(float) for s in states])
    Y = np.column_stack([(e.year == t).to_numpy(float) for t in years])
    y = e.operas.to_numpy(float)

    def hc1(X):
        b = np.linalg.solve(X.T @ X, X.T @ y); u = y - X @ b; n, k = X.shape
        A = np.linalg.inv(X.T @ X)
        V = A @ ((X * (u ** 2)[:, None]).T @ X) @ A * n / (n - k)
        se = np.sqrt(np.diag(V))
        return b, se, 2 * stats.t.sf(np.abs(b / se), n - k), n, k
    # literal do-file: interactions, s1-s7, y_1-y_39, no constant
    X1 = np.column_stack([I, S[:, :7], Y[:, :39]])
    b1, s1, p1, n1, k1 = hc1(X1)
    # full two-way fixed effects (8 state and 40 year indicators, one dropped for the constant)
    X2 = np.column_stack([I, S, Y[:, 1:]])
    b2, s2, p2, n2, k2 = hc1(X2)
    # year coefficients of the no-constant model with interactions, s1-s7 and y_1-y_40
    X3 = np.column_stack([I, S[:, :7], Y])
    b3, s3, p3, n3, k3 = hc1(X3)
    rs = pd.read_stata(R + "downloads/pkg_opera/x/orig/datasets/regsave_1790_1820.dta")
    rows = []
    for i, r in enumerate(range(1791, 1821)):
        yi = 30 + 7 + (r - 1781)       # column of y_{r-1780} in X3
        y1 = 30 + 7 + (r - 1781) if r < 1820 else None
        rows.append(dict(year=r, dofile_literal_b=b1[i], dofile_literal_se=s1[i], dofile_literal_p=p1[i],
                         twfe_b=b2[i], twfe_se_hc1=s2[i], twfe_p=p2[i],
                         package_regsave_var=rs["var"].iloc[i], package_regsave_coef=rs.coef.iloc[i], package_regsave_se=rs.stderr.iloc[i],
                         package_regsave_p=rs.pval.iloc[i],
                         literal_year_dummy_b=b1[y1] if y1 is not None else np.nan, literal_year_dummy_se=s1[y1] if y1 is not None else np.nan,
                         yeardummy_model3_b=b3[yi], yeardummy_model3_se=s3[yi]))
    f = pd.DataFrame(rows)
    f.attrs["n"] = (n1, k1, n2, k2, n3, k3)
    f.to_csv(OUT + "figure3_reproduction.csv", index=False)
    return f


def main():
    os.makedirs(OUT, exist_ok=True)
    rng = np.random.default_rng(SEED)
    sp, cities, panel, est, diag = m.load()
    st = m.annual_status(sp)
    jd = m.scenario_d(st, ["pub", "perf"])                     # H2 | low
    dc = panel.merge(jd, on=["jur", "year"], how="left", validate="many_to_one")
    p24 = dc[dc.pcity.notna()].sort_values(["city", "year"]).reset_index(drop=True)
    assert p24.city.nunique() == 24 and len(p24) == 960 and p24.d.isin([0, 1]).all()
    chk = pd.read_csv(O + "round6/R6b/treatment_H2_low_paper_cities.csv", index_col=0)
    piv = p24.pivot(index="city", columns="year", values="d")
    assert (piv.to_numpy() == chk.loc[piv.index].to_numpy()).all(), "treatment differs from the R6b H2 | low file"
    sy = p24.groupby(["state", "year"]).agg(d=("d", "mean"), paper=("paper", "sum"), corago=("corago", "sum")).reset_index()
    sy = sy.merge(est, on=["state", "year"], validate="one_to_one")
    assert len(sy) == 320 and (sy.paper == sy.operas).all()
    YS = [("paper", "paper (C)"), ("corago", "Corago (D)")]

    # ---- validation of the bootstrap against R6b ----
    val = []
    ib = pd.read_csv(O + "round6/R6b/inference_battery.csv")
    for sc, des, dfv, fe, dcol in [("PAPER", "S24", sy, ["state", "year"], "copyright_post1801"), ("H2 | low", "S24", sy, ["state", "year"], "d"),
                                   ("H2 | low", "CITY24", p24, ["city", "year"], "d")]:
        F = fe_dummies(dfv, fe); g = dfv.state.to_numpy(); rad, webb = weights(8, np.random.default_rng(SEED))
        for y, ol in YS:
            D = dfv[[dcol]].to_numpy(float); yv = dfv[y].to_numpy(float)
            e = ols(yv, D, F, g)
            _, pr = wcr(yv, D, F, g, rad); _, pw = wcr(yv, D, F, g, webb)
            ref = ib[(ib.scenario == sc) & (ib.design == des) & (ib.outcome == ol)].iloc[0]
            val.append(dict(scenario=sc, design=des, outcome=ol, b=e["b"][0], b_r6b=ref.ols_b, t_cr1=e["b"][0] / np.sqrt(e["Vc"][0, 0]),
                            t_cr1_r6b=ref.t_cr1, p_rad=pr, p_rad_r6b=ref.p_wcr_rademacher_enum, p_webb=pw, p_webb_r6b=ref.p_wcr_webb))
    val = pd.DataFrame(val)
    val.to_csv(OUT + "validation.csv", index=False)
    assert np.allclose(val.b, val.b_r6b) and np.allclose(val.t_cr1, val.t_cr1_r6b) and np.allclose(val.p_rad, val.p_rad_r6b), val
    print("bootstrap validated against R6b (b, CR1 t, enumerated Rademacher p identical)")
    print(val.round(4).to_string(index=False))

    # ---- A ----
    est_full = pd.read_stata(R + "downloads/pkg_opera/x/orig/datasets/operas_1781_1820.dta", convert_categoricals=True)
    est_full["state"] = est_full.state.astype(str)
    assert len(est_full) == 320
    chk2 = est_full.merge(sy[["state", "year", "operas"]], on=["state", "year"], suffixes=("", "_new"))
    print("original-package operas equal to 2026 package operas:", bool((chk2.operas == chk2.operas_new).all()))
    f3 = figure3(est_full)
    print(f3.round(3).to_string(index=False))

    # ---- adoption table ----
    ad = []
    for c, gdf in p24.groupby("city"):
        on = gdf[gdf.d == 1].year
        E = int(on.min()) if len(on) else None
        off = None
        if E is not None:
            later0 = gdf[(gdf.year > E) & (gdf.d == 0)].year
            off = int(later0.min()) if len(later0) else None
            assert off is None or gdf[gdf.year >= off].d.sum() == 0, f"{c}: treatment switches on again"
        ad.append(dict(city=c, state=gdf.state.iloc[0], adoption_year=E, first_year_after_end=off, treated_years=int(gdf.d.sum()),
                       paper_premieres_1781_1820=int(gdf.paper.sum()), corago_premieres_1781_1820=int(gdf.corago.sum())))
    ad = pd.DataFrame(ad)
    stt = sy.assign(pos=sy.d > 0).groupby("state").apply(lambda z: pd.Series(dict(
        first_year_positive_share=int(z[z.pos].year.min()) if z.pos.any() else None, share_1802=float(z[z.year == 1802].d.iloc[0]),
        share_1810=float(z[z.year == 1810].d.iloc[0]), share_1812=float(z[z.year == 1812].d.iloc[0]),
        max_share=float(z.d.max())))).reset_index()
    ad.to_csv(OUT + "adoption_table.csv", index=False)
    stt.to_csv(OUT + "adoption_states.csv", index=False)
    print(ad.to_string(index=False)); print(stt.to_string(index=False))
    never_states = int((stt.max_share == 0).sum())
    never = ad[ad.adoption_year.isna()].city.tolist()
    print("never-treated states:", never_states, "| never-treated cities:", never)
    E = p24.city.map(ad.set_index("city").adoption_year)
    OFF = p24.city.map(ad.set_index("city").first_year_after_end)
    p24["E"], p24["OFF"] = E, OFF
    p24["k"] = p24.year - p24.E
    p24["on_or_pre"] = p24.OFF.isna() | (p24.year < p24.OFF)          # not yet in the post-repeal years

    # ---- B. published treatment ----
    s = sy.copy()
    k = (s.year - 1801).to_numpy(); tr = s.state.isin(LV).to_numpy()
    info = dict(treated_units=2, control_units=6, never_treated_units=6, unit="state")
    three_params(dict(treatment="PAPER", design="B state S24"), s, k, tr, YS, ["state", "year"], rng, info, kmax=19,
                 post_bins=((0, 4), (5, 9), (10, 14), (15, 19)))
    c = p24.copy()
    k = (c.year - 1801).to_numpy(); tr = c.state.isin(LV).to_numpy()
    info = dict(treated_units=int(c[tr].city.nunique()), control_units=int(c[~tr].city.nunique()), never_treated_units=int(c[~tr].city.nunique()), unit="city")
    three_params(dict(treatment="PAPER", design="B city CITY24"), c, k, tr, YS, ["city", "year"], rng, info, kmax=19,
                 post_bins=((0, 4), (5, 9), (10, 14), (15, 19)))

    # ---- C1. reconstructed, city event time ----
    c1 = p24[p24.on_or_pre].copy()
    tr = c1.E.notna().to_numpy(); k = c1.k.fillna(-999).to_numpy()
    info = dict(treated_units=int(ad.adoption_year.notna().sum()), control_units=len(never), never_treated_units=len(never), unit="city")
    three_params(dict(treatment="RECON H2 | low", design="C1 city event time"), c1, k, tr, YS, ["city", "year"], rng, info)
    c1b = p24.copy()
    c1b["after_repeal"] = (~c1b.on_or_pre).astype(float)
    tr = (c1b.E.notna() & c1b.on_or_pre).to_numpy(); k = c1b.k.fillna(-999).to_numpy()
    for par, bins in [("binned", [(-10, -6), (-5, -1), (0, 4), (5, 9), (10, 12)]), ("collapsed", [(-10, -1), (0, 12)])]:
        d = c1b.copy(); names = add_bins(d, k, tr, bins, "k"); leads = [x for x in names if x.startswith("k-")]
        for y, ol in YS:
            run(dict(treatment="RECON H2 | low", design="C1b city, post-repeal years kept with indicator", outcome=ol, param=par), d, y,
                names + ["after_repeal"], ["city", "year"], rng, leads, info)

    # ---- C2. stacked ----
    cohorts = sorted(ad.adoption_year.dropna().astype(int).unique())

    def stack(gc, never_only):
        tc = p24[(p24.E == gc) & p24.on_or_pre].assign(stk_treated=True)
        ctl = p24[p24.E.isna()] if never_only else p24[p24.E.isna() | ((p24.E > gc) & (p24.year < p24.E))]
        z = pd.concat([tc, ctl.assign(stk_treated=False)], ignore_index=True)
        z["stk"] = gc; z["kk"] = np.where(z.stk_treated, z.year - gc, -999)
        z["sc"] = z.stk.astype(str) + "_" + z.city; z["syr"] = z.stk.astype(str) + "_" + z.year.astype(str)
        return z

    for never_only, des in [(False, "C2 stacked, clean controls (never + not yet treated)"), (True, "C2b stacked, never-treated controls only")]:
        z = pd.concat([stack(gc, never_only) for gc in cohorts], ignore_index=True)
        info = dict(treated_units=int(z[z.stk_treated].city.nunique()), control_units=int(z[~z.stk_treated].city.nunique()),
                    never_treated_units=len(never), unit="city x stack")
        three_params(dict(treatment="RECON H2 | low", design=des), z, z.kk.to_numpy(), z.stk_treated.to_numpy(), YS, ["sc", "syr"], rng, info)
    for gc in cohorts:
        z = stack(gc, False)
        info = dict(treated_units=int(z[z.stk_treated].city.nunique()), control_units=int(z[~z.stk_treated].city.nunique()),
                    never_treated_units=len(never), unit="city", treated_cities=";".join(sorted(z[z.stk_treated].city.unique())),
                    treated_clusters=int(z[z.stk_treated].state.nunique()))
        kmax = int(z[z.stk_treated].kk.max())
        pb = tuple((lo, min(hi, kmax)) for lo, hi in ((0, 4), (5, 9), (10, 12)) if lo <= kmax)
        three_params(dict(treatment="RECON H2 | low", design=f"C2 cohort {gc}"), z, z.kk.to_numpy(), z.stk_treated.to_numpy(), YS,
                     ["sc", "syr"], rng, info, kmax=kmax, post_bins=pb, params=("binned", "collapsed"))

    # ---- C3. state level, window 1781-1810 ----
    dose = sy[sy.year == 1802].set_index("state").d
    s3 = sy[(sy.year <= 1810) & ~((sy.state == "venetia") & (sy.year >= 1807))].copy()
    dz = s3.state.map(dose).to_numpy()
    info = dict(treated_units=int((dose > 0).sum()), control_units=int((dose == 0).sum()), never_treated_units=0, unit="state",
                dose=";".join(f"{a}={b:.2f}" for a, b in dose.items()))
    three_params(dict(treatment="RECON H2 | low", design="C3 state, 1781-1810, dose = share treated in 1802"), s3, (s3.year - 1801).to_numpy(),
                 (dz > 0), YS, ["state", "year"], rng, info, kmax=9, post_bins=((0, 4), (5, 9)), dose=dz)

    co = pd.DataFrame(COEF); te = pd.DataFrame(TESTS); cn = pd.DataFrame(COUNTS)
    co.to_csv(OUT + "coefficients.csv", index=False); te.to_csv(OUT + "pretrend_tests.csv", index=False); cn.to_csv(OUT + "sample_counts.csv", index=False)
    pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500); pd.set_option("display.max_colwidth", 60)
    print(te.drop(columns=["note"]).round(4).to_string(index=False))
    show = co[co.param.isin(["binned", "collapsed"])]
    print(show[["treatment", "design", "outcome", "param", "term", "b", "se_hc1", "se_cr1", "p_cr1_tG1", "p_wcr_rademacher_enum", "p_wcr_webb", "n", "clusters"]]
          .round(3).to_string(index=False))


if __name__ == "__main__":
    main()
