"""Round 6: implementation-corrected pipeline (R6a) for the opera treatment reconstruction. Round 5 stays frozen.

Changes relative to opera_round5_treatment.py, from the round 5 co-author review:
 - city jurisdictions are date-dependent (city_jurisdiction_*.csv), status taken on 1 July for both city membership and law;
 - H1 = Cisalpine law (cis1801) only, including its possible continuation in the 1814-15 transition, never successor law (abgb);
 - Verona exclusion rebuilds the paper's state-year outcome from the restricted city panel, so C and D stay comparable;
 - end-to-end toy test: with identical outcomes C and D must give identical estimates in every design and variant;
 - assertions: PAPER treatment equals copyright_post1801 cell by cell, Poisson benchmark 0.627, outer merges, unmatched Corago places saved;
 - deduplication after alias harmonization reported as a diagnostic (B baseline kept);
 - warnings recorded per fit instead of suppressed, convergence of both Poisson fits recorded;
 - Poisson confidence intervals built on the coefficient scale, then transformed;
 - a hash of each city-year treatment vector flags scenarios with identical regressors.
Usage: python -I opera_round6_treatment.py SPELLS CITYJUR OUTDIR
"""
import os, sys, warnings, hashlib
import numpy as np, pandas as pd, statsmodels.formula.api as smf
from scipy import stats
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from opera_geo import crosswalk

sys.stdout.reconfigure(encoding="utf-8")
R = os.environ.get("AUDIT_ROOT", "D:/Giorcelli_Audit") + "/"
O = R + "17_opera_reconstruction/"
SPELLS = sys.argv[1] if len(sys.argv) > 1 else O + "legal_spells_r6a.csv"
CITYJUR = sys.argv[2] if len(sys.argv) > 2 else O + "city_jurisdiction_r6a.csv"
OUT = sys.argv[3] if len(sys.argv) > 3 else O + "round6/R6a/"
os.makedirs(OUT, exist_ok=True)
YEARS = list(range(1781, 1821))
TREATED_PAPER = {"lombardy", "venetia"}
T7 = stats.t.ppf(0.975, 7)


# ---------- spells ----------
def _check_cover(df, keys):
    for k, g in df.groupby(keys):
        g = g.sort_values("effective_from")
        assert g.effective_from.iloc[0] == pd.Timestamp("1781-01-01"), k
        assert g.effective_to.iloc[-1] == pd.Timestamp("1820-12-31"), k
        gaps = (g.effective_from.values[1:] - g.effective_to.values[:-1]).astype("timedelta64[D]").astype(int)
        assert (gaps == 1).all(), (k, gaps)
        assert (g.effective_to >= g.effective_from).all(), k


def validate_spells(sp):
    _check_cover(sp, ["jur", "right"])
    assert sp.status.isin(["P", "U", "R"]).all()
    assert sp.loc[sp.status == "R", "block"].notna().all() and sp.loc[sp.status != "R", "block"].isna().all()
    assert set(sp.right) == {"pub", "perf"} and (sp.groupby("jur").right.nunique() == 2).all()


def on_july1(df, keys, years=YEARS):
    rows = []
    for y in years:
        d = pd.Timestamp(f"{y}-07-01")
        s = df[(df.effective_from <= d) & (df.effective_to >= d)]
        assert s.groupby(keys).size().max() == 1
        rows.append(s.assign(year=y))
    out = pd.concat(rows, ignore_index=True)
    assert len(out) == df.groupby(keys).ngroups * len(years)
    return out


def annual_status(sp):
    return on_july1(sp, ["jur", "right"])[["jur", "right", "year", "status", "law", "block"]]


def scenario_d(st, rights, laws=None, drop_laws=(), high=()):
    x = st[st.right.isin(rights)].copy()
    ok = ~x.law.isin(drop_laws) & (x.law.isin(laws) if laws is not None else True)
    x["d"] = (ok & ((x.status == "P") | ((x.status == "R") & x.block.isin(high)))).astype(float)
    return x.groupby(["jur", "year"]).d.max().reset_index()


def relevant_blocks(st, rights, laws=None, drop_laws=()):
    x = st[(st.status == "R") & st.right.isin(rights) & ~st.law.isin(drop_laws)]
    if laws is not None:
        x = x[x.law.isin(laws)]
    return sorted(x.block.unique())


# ---------- estimation ----------
def _fit_quiet(fn):
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        res = fn()
    return res, len(w)


def fit(df, y, d, fe, cl):
    f = f"{y} ~ {d} + " + " + ".join(f"C({v})" for v in fe)
    r = dict(n=len(df), treated_obs=int((df[d] > 0).sum()), mean_d=df[d].mean())
    resid = smf.ols(f"{d} ~ " + " + ".join(f"C({v})" for v in fe), df).fit().resid
    r["resid_sd_d"] = resid.std()
    if r["resid_sd_d"] < 1e-8:
        return {**r, "note": "no identifying variation"}
    groups = pd.factorize(df[cl])[0]
    (o, w1) = _fit_quiet(lambda: smf.ols(f, df).fit(cov_type="HC1"))
    (oc, w2) = _fit_quiet(lambda: smf.ols(f, df).fit(cov_type="cluster", cov_kwds={"groups": groups}))
    r.update(ols_b=o.params[d], ols_se_hc1=o.bse[d], ols_se_cl=oc.bse[d], ols_warnings=w1 + w2)
    unit = fe[0]
    keep = df.groupby(unit)[y].transform("sum") > 0
    dp = df[keep]
    r["pois_dropped_allzero_units"] = int(df.loc[~keep, unit].nunique())
    try:
        (p, w3) = _fit_quiet(lambda: smf.poisson(f, dp).fit(disp=0, maxiter=300, cov_type="HC1"))
        (pc, w4) = _fit_quiet(lambda: smf.poisson(f, dp).fit(disp=0, maxiter=300, cov_type="cluster",
                                                             cov_kwds={"groups": pd.factorize(dp[cl])[0]}))
        b, s1, s2 = p.params[d], p.bse[d], pc.bse[d]
        r.update(pois_b=b, pois_se_hc1=s1, pois_se_cl=s2, pois_rel=np.exp(b) - 1,
                 pois_rel_lo_hc1=np.exp(b - 1.96 * s1) - 1, pois_rel_hi_hc1=np.exp(b + 1.96 * s1) - 1,
                 pois_rel_lo_cl_t7=np.exp(b - T7 * s2) - 1, pois_rel_hi_cl_t7=np.exp(b + T7 * s2) - 1,
                 pois_converged=bool(p.mle_retvals.get("converged", False)) and bool(pc.mle_retvals.get("converged", False)),
                 pois_warnings=w3 + w4)
    except Exception as ex:
        r["note"] = f"poisson failed: {type(ex).__name__}"
    return r


def designs(panel, est, dcity, label, w0, exclude=None):
    """exclude: (city, first_year, last_year) dropped from treatment shares and from BOTH outcomes."""
    p = dcity.copy()
    assert p.d.notna().all() and p.d.between(0, 1).all(), "treatment missing or outside [0, 1]"
    if exclude:
        c0, y0, y1 = exclude
        p = p[~((p.city == c0) & p.year.between(y0, y1))]
    vec = p.sort_values(["city", "year"]).d.round(6).astype(str).str.cat()
    dhash = hashlib.sha1(vec.encode()).hexdigest()[:12]
    out = []
    p24 = p[p.pcity.notna()]
    s_eq = p24.groupby(["state", "year"]).d.mean().rename("d_eq")
    w = p24.assign(w=p24.city.map(w0).fillna(0))
    zero_w = sorted(w.groupby("state").w.sum().loc[lambda s: s == 0].index)
    w["w"] = np.where(w.state.isin(zero_w), 1.0, w.w)
    s_w = w.groupby(["state", "year"]).apply(lambda z: np.average(z.d, weights=z.w)).rename("d_w")
    s_all = p.groupby(["state", "year"]).d.mean().rename("d_all")
    pa24 = p24.groupby(["state", "year"]).paper.sum().rename("paper24")
    oc24 = p24.groupby(["state", "year"]).corago.sum().rename("corago24")
    ocall = p.groupby(["state", "year"]).corago.sum().rename("coragoall")
    e = est.merge(pd.concat([s_eq, s_w, s_all, pa24, oc24, ocall], axis=1).reset_index(), on=["state", "year"], how="outer",
                  validate="one_to_one", indicator=True)
    assert e._merge.eq("both").all() and e[["d_eq", "d_w", "d_all"]].notna().all().all()
    if not exclude:
        assert (e.paper24 == e.operas).all(), "paper outcome rebuilt from cities differs from the estimation file"
    for dz, y, des, ol in [("d_eq", "paper24", "S24", "paper (C)"), ("d_eq", "corago24", "S24", "Corago (D)"),
                           ("d_w", "paper24", "SW24", "paper (C)"), ("d_w", "corago24", "SW24", "Corago (D)"),
                           ("d_all", "coragoall", "SALL", "Corago (D)")]:
        out.append(dict(scenario=label, design=des, outcome=ol, d_hash=dhash,
                        zero_weight_states=";".join(zero_w) if des == "SW24" else "", **fit(e, y, dz, ["state", "year"], "state")))
    for dset, des in [(p24, "CITY24"), (p, "CITYALL")]:
        for y, ol in ([("paper", "paper (C)"), ("corago", "Corago (D)")] if des == "CITY24" else [("corago", "Corago (D)")]):
            out.append(dict(scenario=label, design=des, outcome=ol, d_hash=dhash,
                            switching_cities=int(dset.groupby("city").d.nunique().gt(1).sum()), **fit(dset, y, "d", ["city", "year"], "state")))
    return out


# ---------- tests ----------
def run_tests():
    t = pd.DataFrame([
        ("T", "pub", "1781-01-01", "1801-06-30", "U", "none", None),
        ("T", "pub", "1801-07-01", "1805-06-30", "P", "x", None),
        ("T", "pub", "1805-07-01", "1810-07-02", "U", "none", None),
        ("T", "pub", "1810-07-03", "1812-12-31", "R", "x", "B1"),
        ("T", "pub", "1813-01-01", "1820-12-31", "P", "x", None),
        ("T", "perf", "1781-01-01", "1820-12-31", "U", "none", None),
    ], columns=["jur", "right", "effective_from", "effective_to", "status", "law", "block"])
    for c in ["effective_from", "effective_to"]:
        t[c] = pd.to_datetime(t[c])
    validate_spells(t)
    st = annual_status(t)
    lo = scenario_d(st, ["pub", "perf"]).set_index("year").d
    hi = scenario_d(st, ["pub", "perf"], high=("B1",)).set_index("year").d
    assert lo[1800] == 0 and lo[1801] == 1 and lo[1804] == 1 and lo[1805] == 0
    assert lo[1810] == 0 and lo[1811] == 0 and hi[1811] == 1 and hi[1810] == 0
    assert lo[1813] == 1 and lo[1820] == 1
    assert scenario_d(st, ["pub"], laws={"y"}).d.sum() == 0, "law filter"
    bad = t.copy(); bad.loc[2, "effective_from"] = pd.Timestamp("1805-07-05")
    try:
        validate_spells(bad); raise RuntimeError("gap not detected")
    except AssertionError:
        pass
    # date-dependent city jurisdiction: city X moves from jurisdiction T to U on 1 March 1806
    cj = pd.DataFrame([("X", "1781-01-01", "1806-02-28", "T"), ("X", "1806-03-01", "1820-12-31", "U")],
                      columns=["city", "effective_from", "effective_to", "jur"])
    for c in ["effective_from", "effective_to"]:
        cj[c] = pd.to_datetime(cj[c])
    _check_cover(cj, ["city"])
    a = on_july1(cj, ["city"]).set_index("year").jur
    assert a[1805] == "T" and a[1806] == "U"
    # end-to-end toy: 2 states x 3 cities (one with zero premieres), identical outcomes => C == D everywhere
    rng = np.random.default_rng(1)
    toy = pd.DataFrame([(c, y) for c in ["a1", "a2", "b1", "b2", "b3", "z"] for y in YEARS], columns=["city", "year"])
    toy["state"] = toy.city.str[0].map({"a": "SA", "b": "SB", "z": "SB"})
    toy["pcity"] = toy.city
    toy["paper"] = np.where(toy.city == "z", 0, rng.poisson(2, len(toy)))
    toy["corago"] = toy.paper
    toy["d"] = ((toy.city.isin(["a1", "b1"])) & (toy.year >= 1801)).astype(float)
    est = toy.groupby(["state", "year"]).paper.sum().rename("operas").reset_index()
    w0 = toy[toy.year <= 1800].groupby("city").corago.sum()
    for ex in [None, ("b1", 1801, 1806)]:
        res = pd.DataFrame(designs(toy, est, toy, "toy", w0, exclude=ex))
        for des in ["S24", "SW24", "CITY24"]:
            c_ = res[(res.design == des) & (res.outcome == "paper (C)")].ols_b.iloc[0]
            d_ = res[(res.design == des) & (res.outcome == "Corago (D)")].ols_b.iloc[0]
            assert abs(c_ - d_) < 1e-10, (des, ex, c_, d_)
        assert res[res.design == "CITY24"].n.iloc[0] == (6 * 40 if ex is None else 6 * 40 - 6), "zero-premiere city kept in OLS"
        assert res[res.design == "CITY24"].pois_dropped_allzero_units.iloc[0] == 1
    cw = crosswalk()
    assert cw[cw.pcity.notna()].city.nunique() == 24 and cw.city.nunique() == len(cw) - 4
    print("tests passed")


# ---------- data ----------
def load():
    sp = pd.read_csv(SPELLS, parse_dates=["effective_from", "effective_to"])
    sp["block"] = sp.block.where(sp.block.notna() & (sp.block != ""), None)
    validate_spells(sp)
    cj = pd.read_csv(CITYJUR, parse_dates=["effective_from", "effective_to"])
    _check_cover(cj, ["city"])
    assert set(cj.jur) <= set(sp.jur), set(cj.jur) - set(sp.jur)
    cw = crosswalk()
    cities = cw.drop_duplicates("city")[["city", "pcity", "state"]].reset_index(drop=True)
    assert set(cj.city) == set(cities.city), set(cj.city) ^ set(cities.city)

    c = pd.read_csv(O + "raw/corago_melodramma_prima_assoluta_1781_1821.csv")
    c = c[c.titolo.notna() & (c.titolo != "ERROR")].copy()
    c["year"] = pd.to_numeric(c.data_ord.astype(str).str[:4], errors="coerce")
    c = c[(c.year >= 1781) & (c.year <= 1820)]
    c_b = c.drop_duplicates(["titolo", "autore", "data_ord", "luogo"])               # B baseline
    um = c_b[~c_b.luogo.isin(cw.luogo)].luogo.value_counts()
    um.rename("records").to_csv(OUT + "corago_unmatched_places.csv")
    c_b = c_b.merge(cw[["luogo", "city"]], on="luogo", how="inner", validate="many_to_one")
    c_canon = c.merge(cw[["luogo", "city"]], on="luogo", how="inner").drop_duplicates(["titolo", "autore", "data_ord", "city"])
    diag = dict(records_B=len(c_b), records_dedup_after_alias=len(c_canon), extra_duplicates=len(c_b) - len(c_canon),
                unmatched_places=len(um), unmatched_records=int(um.sum()))
    cc = c_b.groupby(["city", "year"]).size().rename("corago")

    raw = pd.read_stata(R + "downloads/pkg_opera/x/Raw Data/operas_raw_data.dta", convert_categoricals=True)
    raw = raw[(raw.year >= 1781) & (raw.year <= 1820)]
    pmap = cities.dropna(subset=["pcity"]).set_index("pcity").city
    assert set(raw.city.astype(str)) <= set(pmap.index)
    raw["city"] = raw.city.astype(str).map(pmap)
    pc = raw.groupby(["city", "year"]).size().rename("paper")

    grid = pd.MultiIndex.from_product([cities.city, YEARS], names=["city", "year"])
    panel = pd.DataFrame(index=grid).join(cc).join(pc).fillna(0).reset_index().merge(cities, on="city", validate="many_to_one")
    panel[["corago", "paper"]] = panel[["corago", "paper"]].astype(int)
    cjy = on_july1(cj, ["city"])[["city", "year", "jur"]]
    panel = panel.merge(cjy, on=["city", "year"], how="left", validate="one_to_one")
    assert panel.jur.notna().all()

    est = pd.read_stata(R + "11_opera_sensitivity/base/Intermediate Data/operas_1781_1820.dta", convert_categoricals=True)
    est = est[est.year <= 1820][["state", "year", "operas", "copyright_post1801"]].copy()
    est["state"] = est.state.astype(str); est["year"] = est.year.astype(int)
    assert len(est) == 320
    assert panel.corago.sum() == 2083 and panel[panel.pcity.notna()].corago.sum() == 1993
    return sp, cities, panel, est, diag


def main():
    run_tests()
    sp, cities, panel, est, diag = load()
    print("data diagnostics:", diag)
    pd.Series(diag).to_csv(OUT + "data_diagnostics.csv")
    st = annual_status(sp)
    st.to_csv(OUT + "annual_legal_status.csv", index=False)
    w0 = panel[panel.year <= 1800].groupby("city").corago.sum()

    paper_d = panel.assign(d=(panel.state.isin(TREATED_PAPER) & (panel.year >= 1801)).astype(float))
    chk = paper_d[paper_d.pcity.notna()].groupby(["state", "year"]).d.mean().reset_index().merge(est, on=["state", "year"], how="outer",
                                                                                                    validate="one_to_one", indicator=True)
    assert chk._merge.eq("both").all() and (chk.d == chk.copyright_post1801).all(), "PAPER treatment differs from copyright_post1801"
    res = designs(panel, est, paper_d, "PAPER", w0)
    bm = {(r["design"], r["outcome"]): r for r in res}
    assert abs(bm[("S24", "paper (C)")]["ols_b"] - 2.2417) < 6e-4
    assert abs(bm[("S24", "paper (C)")]["pois_b"] - 0.627007) < 6e-4
    assert abs(bm[("S24", "Corago (D)")]["ols_b"] - 2.708) < 6e-4
    assert abs(bm[("SALL", "Corago (D)")]["ols_b"] - 2.825) < 6e-4
    print("benchmarks A and B reproduced (OLS 2.242, Poisson 0.627, Corago 2.708 / 2.825)")

    specs = {
        "H1": dict(rights=["pub", "perf"], laws={"cis1801"}),
        "H2": dict(rights=["pub", "perf"]),
        "H2_perf": dict(rights=["perf"]),
        "H2_pub": dict(rights=["pub"]),
        "H2_noNaples": dict(rights=["pub", "perf"], drop_laws={"nap1811"}),
    }
    cover = []
    for name, s_ in specs.items():
        blocks = relevant_blocks(st, s_["rights"], s_.get("laws"), s_.get("drop_laws", ()))
        for vlab, high in [("low", ()), *[(f"high:{b}", (b,)) for b in blocks], ("allhigh", tuple(blocks))]:
            jd = scenario_d(st, s_["rights"], s_.get("laws"), s_.get("drop_laws", ()), high)
            dc = panel.merge(jd, on=["jur", "year"], how="left", validate="many_to_one")
            res += designs(panel, est, dc, f"{name} | {vlab}", w0)
            cover.append(dict(scenario=name, variant=vlab, treated_city_years=int(dc.d.sum()),
                              treated_paper_city_years=int(dc[dc.pcity.notna()].d.sum())))
            if vlab == "low":
                res += designs(panel, est, dc, f"{name} | low, Verona 1801-06 excluded", w0, exclude=("Verona", 1801, 1806))
                dc[dc.pcity.notna()].pivot_table(index="city", columns="year", values="d").to_csv(OUT + f"treatment_{name}_low_paper_cities.csv")
    out = pd.DataFrame(res)
    out["duplicate_treatment_of"] = out.groupby(["design", "outcome", "d_hash"]).scenario.transform("first")
    out.loc[out.duplicate_treatment_of == out.scenario, "duplicate_treatment_of"] = ""
    out.to_csv(OUT + "estimates_full_precision.csv", index=False)
    pd.DataFrame(cover).to_csv(OUT + "treatment_coverage.csv", index=False)
    print("rows", len(out), "| distinct treatment vectors", out.d_hash.nunique(), "| Poisson not converged", int((out.pois_converged == False).sum()),
          "| fits with warnings", int((out.pois_warnings.fillna(0) + out.ols_warnings.fillna(0) > 0).sum()))
    show = out[out.design.isin(["S24", "CITY24"]) & ~out.scenario.str.contains("high:")]
    print(show[["scenario", "design", "outcome", "ols_b", "ols_se_cl", "pois_rel", "pois_rel_lo_cl_t7", "pois_rel_hi_cl_t7"]].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
