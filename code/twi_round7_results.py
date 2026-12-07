"""TWI (JPE 2022) round 7, steps T5-T8: does the main event-study result survive? Run list fixed before any estimate was seen.

S0  published Figure 3 spec: y on treat_post_k (k = -5..10, -1 omitted), post_k, treatment_full; FE app_window, app_day,
    county_sector_time; balanced == 1 and second_treatment == ""; clustered by subdistrict x window. Targets (text pp. 1636, 1650):
    sales +5.3% within a year, 21.7% in period 8, 16% in period 10; TFP 6% (period 0) to 27% (period 10); ROA up to 11% (period 10).
S1  application clock: event time k = year - application year for both groups, D x 1{k}, firm FE and cell x calendar-year FE.
S2  S0 + subdistrict x window (cell) FE.
S3  S0 with cell x calendar-year FE instead of the county_sector_time FE (plus app_day FE).
S5  S0 + pre-application growth (calendar a-3 to a-1: employment and sales) interacted with calendar-year dummies.
S6  S0 with cell x application-day FE: compares trained and untrained firms that applied on the same day in the same cell.
S8  S0 without the balanced-panel restriction.
S2 and S6 add firm-invariant FE (cell, cell x application day). In a balanced event-time panel that already includes treatment_full these are
    orthogonal to the within-firm variation in treat_post_k, so S2 = S6 = S0 exactly (verified: max difference 4e-15). They are kept as a
    record and are not robustness evidence. Added after Round 7 review (2026-12-06), before their estimates were seen:
S6b firm FE + cell x application-day x calendar-year FE: trained vs untrained firms that applied on the same day in the same cell, same year.
S6c S6b restricted to cell-days containing both trained and untrained firms (descriptive).
Added after Round 8 review (2026-12-06), before their estimates were seen:
S6d S6b plus the standalone event-time indicators (POST), to separate the FE change from dropping common event-time effects; indicators
    absorbed by the fixed effects are dropped and listed. The treatment interactions are placed first so they are never the ones dropped.
S6e same cell x application-day x year FE with the common application clock (event time = year - application year for both groups).
Added on 2026-12-06, before their estimates were seen: S6c defines mixed cell-days in the applicant universe, so
some of its cell-days hold a single firm in the balanced sample. S6f = S6e and S6g = S6b restricted to cell-days that contain both
trained and untrained firms within the final balanced estimation sample.
T5  event-clock audit: implied first year constant within firm; trained firms' first year >= application year; untrained firms'
    imputed year = first training year of the earliest trained firm in the cell; post dummies switch on at k = 0.
Outputs: 18_twi_checks/T12_event_clock.csv, T13_results.csv
"""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from twi_round7 import demean, P, OUT, WY
from scipy import stats
sys.stdout.reconfigure(encoding="utf-8")
Y = ["ln_annual_sales", "ln_tfpr", "ln_roa"]
K = [-5, -4, -3, -2, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
SHOW = [-5, -2, 0, 1, 8, 10]


def fit(df, y, X, fe, cl):
    d = df.dropna(subset=[y] + X)
    Z = demean(d[[y] + X].to_numpy(float), [d[g].to_numpy() for g in fe])
    yt, Xt = Z[:, 0], Z[:, 1:]
    keep = Xt.std(0) > 1e-9
    names = [x for x, k in zip(X, keep) if k]
    Xt = Xt[:, keep]; sd = Xt.std(0); Xs = Xt / sd
    Q, Rr = np.linalg.qr(Xs)
    rank = np.linalg.matrix_rank(Xs)
    if rank < Xs.shape[1]:  # drop regressors absorbed by the fixed effects (pivoted QR), keeping the listed order
        from scipy.linalg import qr as _qr
        order = list(range(Xs.shape[1]))
        keep_idx = []
        for j in order:
            trial = keep_idx + [j]
            if np.linalg.matrix_rank(Xs[:, trial]) == len(trial):
                keep_idx.append(j)
        dropped = [names[j] for j in order if j not in keep_idx]
        print("   dropped as collinear:", dropped)
        names = [names[j] for j in keep_idx]; Xs = Xs[:, keep_idx]; sd = sd[keep_idx]
        Q, Rr = np.linalg.qr(Xs)
    bs = np.linalg.solve(Rr, Q.T @ yt); u = yt - Xs @ bs
    Ri = np.linalg.inv(Rr); A = Ri @ Ri.T
    c = pd.factorize(d[cl])[0]; G = c.max() + 1
    S = np.vstack([np.bincount(c, weights=Xs[:, j] * u) for j in range(Xs.shape[1])]).T
    Vs = A @ (S.T @ S) @ A * G / (G - 1)
    D = np.diag(1 / sd)
    return pd.Series(D @ bs, names), pd.DataFrame(D @ Vs @ D, names, names), len(d), G


def pretest(b, V, names, G=2001):
    idx = [n for n in names if n in b.index]
    if not idx:
        return np.nan, np.nan
    bb = b[idx].to_numpy(); VV = V.loc[idx, idx].to_numpy()
    q = np.linalg.matrix_rank(VV); F = float(bb @ np.linalg.pinv(VV) @ bb) / q
    return F, float(stats.f.sf(F, q, G - 1))


def main():
    d = pd.read_stata(P + "app_main_outcomes_yearly.dta")
    a = d[d.applied == 1].copy()
    a["app_year"] = a.app_window.astype(int).map(WY)
    a["first_year"] = a.year - a.time
    a["sec"] = a.second_treatment.astype(str)
    # ---- T5 event clock ----
    f = a.drop_duplicates("id")
    first_tr = f[f.treatment_full == 1].groupby("cluster").first_year.min()
    imp = f[f.treatment_full == 0].cluster.map(first_tr)
    ec = dict(first_year_constant=bool((a.groupby("id").first_year.nunique() == 1).all()),
              trained_before_application=int((f[f.treatment_full == 1].first_year < f[f.treatment_full == 1].app_year).sum()),
              untrained=int((f.treatment_full == 0).sum()),
              untrained_imputed_equals_first_trained_in_cell=int((f[f.treatment_full == 0].first_year == imp).sum()),
              untrained_in_cells_without_trained=int(imp.isna().sum()),
              untrained_imputed_minus_first_trained_dist=str((f[f.treatment_full == 0].first_year - imp).value_counts(dropna=False).to_dict()),
              treat_post_matches=bool(all(((a.time == k) & (a.treatment_full == 1)).astype(int).eq(a[f"treat_post_{k + 6}"].astype(int)).all() for k in K)))
    ut = f[(f.treatment_full == 0) & imp.isna()]
    ec["untrained_only_cells_first_year_minus_app_year"] = str((ut.first_year - ut.app_year).value_counts().to_dict())
    if not sys.argv[1:]:
        pd.Series(ec).to_csv(OUT + "T12_event_clock.csv"); print("T5:", ec)

    # ---- covariates ----
    panel = a.set_index(["id", "year"])
    fid = f.set_index("id")
    def at(v, k):
        return pd.Series(panel[v].reindex(pd.MultiIndex.from_arrays([fid.index, fid.app_year - k])).to_numpy(), fid.index)
    g_emp = at("ln_employees", 1) - at("ln_employees", 3)
    g_sal = at("ln_annual_sales", 1) - at("ln_annual_sales", 3)
    a["g_emp"] = a.id.map(g_emp); a["g_sal"] = a.id.map(g_sal)
    a["cell_year"] = a.cluster.astype(int).astype(str) + "_" + a.year.astype(str)
    a["cell_day"] = a.cluster.astype(int).astype(str) + "_" + a.app_day.astype(str)
    a["cell_day_year"] = a.cell_day + "_" + a.year.astype(str)
    mix = a.drop_duplicates("id").groupby("cell_day").treatment_full.mean()
    a["mixed_cd"] = a.cell_day.map((mix > 0) & (mix < 1))
    a["k_app"] = a.year - a.app_year
    for k in range(-5, 11):
        if k != -1:
            a[f"app_k{k}"] = ((a.k_app == k) & (a.treatment_full == 1)).astype(float)
    yrs = sorted(a.year.unique())[1:]
    for yv in yrs:
        a[f"gE_{yv}"] = a.g_emp * (a.year == yv); a[f"gS_{yv}"] = a.g_sal * (a.year == yv)

    TP = [f"treat_post_{k + 6}" for k in K]
    POST = [f"post_{j}" for j in range(2, 17)]
    base = TP + POST + ["treatment_full"]
    main = a[(a.balanced == 1) & (a.sec.isin(["", "nan"]))]
    APP = [f"app_k{k}" for k in range(-5, 11) if k != -1]
    mixm = main.drop_duplicates("id").groupby("cell_day").treatment_full.mean()
    main = main.assign(mixed_final=main.cell_day.map((mixm > 0) & (mixm < 1)))
    specs = [
        ("S0 published", main, base, ["app_window", "app_day", "county_sector_time"], TP),
        ("S1 application clock, firm + cell x year FE", main[main.k_app.between(-5, 10)], APP, ["id", "cell_year"], APP),
        ("S2 + cell FE", main, base, ["app_window", "app_day", "county_sector_time", "cluster"], TP),
        ("S3 cell x year FE", main, base, ["cell_year", "app_day"], TP),
        ("S5 + pre-application growth x year", main.dropna(subset=["g_emp", "g_sal"]), base + [f"gE_{y}" for y in yrs] + [f"gS_{y}" for y in yrs],
         ["app_window", "app_day", "county_sector_time"], TP),
        ("S6 cell x application-day FE", main, base, ["cell_day", "county_sector_time"], TP),
        ("S8 unbalanced sample", a[a.sec.isin(["", "nan"])], base, ["app_window", "app_day", "county_sector_time"], TP),
        ("S6b firm + cell x app-day x year FE", main, TP, ["id", "cell_day_year"], TP),
        ("S6c S6b, mixed cell-days only", main[main.mixed_cd], TP, ["id", "cell_day_year"], TP),
        ("S6d S6b + event-time indicators", main, TP + POST, ["id", "cell_day_year"], TP),
        ("S6e same-day-year FE, application clock", main[main.k_app.between(-5, 10)], APP, ["id", "cell_day_year"], APP),
        ("S6f S6e, cell-days mixed in the final sample", main[main.k_app.between(-5, 10) & main.mixed_final], APP, ["id", "cell_day_year"], APP),
        ("S6g S6b, cell-days mixed in the final sample", main[main.mixed_final], TP, ["id", "cell_day_year"], TP),
    ]
    sel = [int(x) for x in sys.argv[1:]] or list(range(len(specs)))
    rows = []
    for si, (lab, df, X, fe, coefs) in enumerate(specs):
        if si not in sel:
            continue
        for y in Y:
            b, V, n, G = fit(df, y, X, fe, "cluster")
            pre = [c for c in coefs if any(c.endswith(s) for s in (["_1", "_2", "_3", "_4"] if c.startswith("treat") else ["k-5", "k-4", "k-3", "k-2"]))]
            Fp, pp = pretest(b, V, pre, G)
            dd = df.dropna(subset=[y] + X)
            r = dict(spec=lab, outcome=y, n=n, clusters=G, firms=dd.id.nunique(), cell_days=dd.cell_day.nunique(), pre_F=Fp, pre_p=pp)
            for k, c in zip([k for k in range(-5, 11) if k != -1], coefs):
                if c in b.index:
                    r[f"b{k}"] = b[c]; r[f"se{k}"] = np.sqrt(V.loc[c, c])
            rows.append(r)
            print(f"{lab:45s} {y:16s} N {n:6d} | " + " ".join(f"k{k}: {r.get(f'b{k}', np.nan): .3f} ({r.get(f'se{k}', np.nan):.3f})" for k in SHOW) + f" | pre F {Fp:.2f} p {pp:.3f}")
            pd.DataFrame(rows).to_csv(OUT + "T13_results_" + "_".join(map(str, sel)) + ".csv", index=False)


if __name__ == "__main__":
    main()
