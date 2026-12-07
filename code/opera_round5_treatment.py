"""Round 5: re-estimate Giorcelli and Moser (2020) Table 3 cols 1 and 5 with a treatment rebuilt from legal spells.

Protocol: 17_opera_reconstruction/PROTOCOL_TREATMENT.md and PROTOCOL_TREATMENT_AMENDMENT_1.md (fixed before estimation).
Inputs: legal_spells.csv, opera_geo.crosswalk(), the package estimation file and raw records, the Corago melodramma pull.
Order: (1) validate spells and crosswalk, (2) synthetic tests, (3) benchmarks A and B must reproduce,
(4) estimate every prespecified scenario x design. Outputs in 17_opera_reconstruction/round5/.
"""
import os, sys, warnings
import numpy as np, pandas as pd, statsmodels.formula.api as smf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from opera_geo import crosswalk

sys.stdout.reconfigure(encoding="utf-8")
warnings.simplefilter("ignore")
R = os.environ.get("AUDIT_ROOT", "D:/Giorcelli_Audit") + "/"
O = R + "17_opera_reconstruction/"
OUT = O + "round5/"
os.makedirs(OUT, exist_ok=True)
YEARS = list(range(1781, 1821))
TREATED_PAPER = {"lombardy", "venetia"}


# ---------- legal spells -> annual status ----------
def validate_spells(sp):
    for (j, r), g in sp.groupby(["jur", "right"]):
        g = g.sort_values("effective_from")
        assert g.effective_from.iloc[0] == pd.Timestamp("1781-01-01"), (j, r)
        assert g.effective_to.iloc[-1] == pd.Timestamp("1820-12-31"), (j, r)
        gaps = (g.effective_from.values[1:] - g.effective_to.values[:-1]).astype("timedelta64[D]").astype(int)
        assert (gaps == 1).all(), (j, r, gaps)
        assert (g.effective_to >= g.effective_from).all(), (j, r)
    assert sp.status.isin(["P", "U", "R"]).all()
    assert sp.loc[sp.status == "R", "block"].notna().all() and sp.loc[sp.status != "R", "block"].isna().all()
    assert set(sp.right) == {"pub", "perf"} and (sp.groupby("jur").right.nunique() == 2).all()


def annual_status(sp, years=YEARS):
    """Status in force on 1 July of each year, per jurisdiction and right."""
    rows = []
    for y in years:
        d = pd.Timestamp(f"{y}-07-01")
        s = sp[(sp.effective_from <= d) & (sp.effective_to >= d)]
        assert s.groupby(["jur", "right"]).size().max() == 1
        rows.append(s.assign(year=y)[["jur", "right", "year", "status", "law", "block"]])
    out = pd.concat(rows, ignore_index=True)
    assert len(out) == sp.groupby(["jur", "right"]).ngroups * len(years)
    return out


def scenario_d(st, rights, laws=None, drop_laws=(), high=()):
    """City-jurisdiction treatment: P rows (allowed law) are 1, R rows are 1 only if their block is switched high."""
    x = st[st.right.isin(rights)].copy()
    ok = ~x.law.isin(drop_laws) & (x.law.isin(laws) if laws is not None else True)
    x["d"] = (ok & ((x.status == "P") | ((x.status == "R") & x.block.isin(high)))).astype(float)
    return x.groupby(["jur", "year"]).d.max().reset_index()


def relevant_blocks(st, rights, laws=None, drop_laws=()):
    x = st[(st.status == "R") & st.right.isin(rights) & ~st.law.isin(drop_laws)]
    if laws is not None:
        x = x[x.law.isin(laws)]
    return sorted(x.block.unique())


# ---------- tests ----------
def run_tests():
    t = pd.DataFrame([
        ("T", "pub", "1781-01-01", "1801-06-30", "U", "none", None),
        ("T", "pub", "1801-07-01", "1805-06-30", "P", "x", None),      # adoption on 1 July: 1801 treated; ends before 1 July 1805
        ("T", "pub", "1805-07-01", "1810-07-02", "U", "none", None),
        ("T", "pub", "1810-07-03", "1812-12-31", "R", "x", "B1"),       # adoption after 1 July 1810: 1810 untreated
        ("T", "pub", "1813-01-01", "1820-12-31", "P", "x", None),       # restoration of the right
        ("T", "perf", "1781-01-01", "1820-12-31", "U", "none", None),
    ], columns=["jur", "right", "effective_from", "effective_to", "status", "law", "block"])
    for c in ["effective_from", "effective_to"]:
        t[c] = pd.to_datetime(t[c])
    validate_spells(t)
    st = annual_status(t)
    lo = scenario_d(st, ["pub", "perf"]).set_index("year").d
    hi = scenario_d(st, ["pub", "perf"], high=("B1",)).set_index("year").d
    assert lo[1800] == 0 and lo[1801] == 1 and lo[1804] == 1 and lo[1805] == 0, "adoption/termination at 1 July"
    assert lo[1810] == 0 and lo[1811] == 0 and hi[1811] == 1 and hi[1810] == 0, "unresolved low/high, adoption after 1 July"
    assert lo[1813] == 1 and lo[1820] == 1, "interruption and restoration"
    assert scenario_d(st, ["perf"]).d.sum() == 0
    bad = t.copy(); bad.loc[2, "effective_from"] = pd.Timestamp("1805-07-05")
    try:
        validate_spells(bad); raise RuntimeError("gap not detected")
    except AssertionError:
        pass
    cw = crosswalk()
    assert cw[cw.pcity.notna()].city.nunique() == 24, "24 canonical paper cities (Reggio aliases merged)"
    assert cw.city.nunique() == len(cw) - 4, "four alias pairs merged"
    print("tests passed")


# ---------- data ----------
def load():
    sp = pd.read_csv(O + "legal_spells.csv", parse_dates=["effective_from", "effective_to"])
    sp["block"] = sp.block.where(sp.block.notna() & (sp.block != ""), None)
    validate_spells(sp)
    cw = crosswalk()
    assert set(cw.jur) <= set(sp.jur), set(cw.jur) - set(sp.jur)
    cities = cw.drop_duplicates("city")[["city", "pcity", "state", "jur"]].reset_index(drop=True)

    c = pd.read_csv(O + "raw/corago_melodramma_prima_assoluta_1781_1821.csv")
    c = c[c.titolo.notna() & (c.titolo != "ERROR")].copy()
    c["year"] = pd.to_numeric(c.data_ord.astype(str).str[:4], errors="coerce")
    c = c[(c.year >= 1781) & (c.year <= 1820)].drop_duplicates(["titolo", "autore", "data_ord", "luogo"])
    c = c.merge(cw[["luogo", "city"]], on="luogo", how="inner")
    cc = c.groupby(["city", "year"]).size().rename("corago")

    raw = pd.read_stata(R + "downloads/pkg_opera/x/Raw Data/operas_raw_data.dta", convert_categoricals=True)
    raw = raw[(raw.year >= 1781) & (raw.year <= 1820)]
    pmap = cities.dropna(subset=["pcity"]).set_index("pcity").city
    assert set(raw.city.astype(str)) <= set(pmap.index), set(raw.city.astype(str)) - set(pmap.index)
    raw["city"] = raw.city.astype(str).map(pmap)
    pc = raw.groupby(["city", "year"]).size().rename("paper")

    grid = pd.MultiIndex.from_product([cities.city, YEARS], names=["city", "year"])
    panel = pd.DataFrame(index=grid).join(cc).join(pc).fillna(0).reset_index().merge(cities, on="city", validate="many_to_one")
    panel[["corago", "paper"]] = panel[["corago", "paper"]].astype(int)

    est = pd.read_stata(R + "11_opera_sensitivity/base/Intermediate Data/operas_1781_1820.dta", convert_categoricals=True)
    est = est[est.year <= 1820][["state", "year", "operas", "copyright_post1801"]].copy()
    est["state"] = est.state.astype(str); est["year"] = est.year.astype(int)
    assert len(est) == 320
    # consistency of the rebuilt city panel with A and B
    assert panel.corago.sum() == 2083 and panel[panel.pcity.notna()].corago.sum() == 1993, "Corago totals differ from B"
    chk = panel[panel.pcity.notna()].groupby(["state", "year"]).paper.sum().reset_index().merge(est, on=["state", "year"], validate="one_to_one")
    assert (chk.paper == chk.operas).all(), "paper raw records by city do not add up to the estimation file"
    return sp, cities, panel, est


# ---------- estimation ----------
def fit(df, y, d, fe, cl):
    f = f"{y} ~ {d} + " + " + ".join(f"C({v})" for v in fe)
    r = dict(n=len(df), treated_obs=int((df[d] > 0).sum()), mean_d=df[d].mean())
    resid = smf.ols(f"{d} ~ " + " + ".join(f"C({v})" for v in fe), df).fit().resid
    r["resid_sd_d"] = resid.std()
    if r["resid_sd_d"] < 1e-8:
        return {**r, "note": "no identifying variation"}
    groups = pd.factorize(df[cl])[0]
    o = smf.ols(f, df).fit(cov_type="HC1")
    oc = smf.ols(f, df).fit(cov_type="cluster", cov_kwds={"groups": groups})
    r.update(ols_b=o.params[d], ols_se_hc1=o.bse[d], ols_se_cl=oc.bse[d])
    unit = fe[0]
    keep = df.groupby(unit)[y].transform("sum") > 0
    dp = df[keep]
    r["pois_dropped_allzero_units"] = int(df.loc[~keep, unit].nunique())
    try:
        p = smf.poisson(f, dp).fit(disp=0, maxiter=200, cov_type="HC1")
        pc = smf.poisson(f, dp).fit(disp=0, maxiter=200, cov_type="cluster", cov_kwds={"groups": pd.factorize(dp[cl])[0]})
        r.update(pois_b=p.params[d], pois_se_hc1=p.bse[d], pois_se_cl=pc.bse[d], pois_rel=np.exp(p.params[d]) - 1,
                 pois_converged=bool(p.mle_retvals.get("converged", False)))
    except Exception as ex:  # separation or non-convergence is recorded, not hidden
        r["note"] = f"poisson failed: {type(ex).__name__}"
    return r


def city_d(panel, st_jur_d):
    return panel.merge(st_jur_d, on=["jur", "year"], how="left", validate="many_to_one")


def designs(panel, est, dcity, label, w0, exclude_verona=False):
    """dcity: panel rows with column d. Returns list of result dicts for S24, SW24, SALL, CITY24, CITYALL."""
    p = dcity.copy()
    assert p.d.notna().all() and p.d.between(0, 1).all(), "treatment missing or outside [0, 1]"
    if exclude_verona:
        p = p[~((p.city == "Verona") & p.year.between(1801, 1806))]
    out = []
    p24 = p[p.pcity.notna()]
    # state-year designs
    s_eq = p24.groupby(["state", "year"]).d.mean().rename("d_eq")
    w = p24.assign(w=p24.city.map(w0).fillna(0))
    zero_w = sorted(w.groupby("state").w.sum().loc[lambda s: s == 0].index)
    w["w"] = np.where(w.state.isin(zero_w), 1.0, w.w)
    s_w = w.groupby(["state", "year"]).apply(lambda z: np.average(z.d, weights=z.w)).rename("d_w")
    s_all = p.groupby(["state", "year"]).d.mean().rename("d_all")
    oc24 = p24.groupby(["state", "year"]).corago.sum().rename("corago24")
    ocall = p.groupby(["state", "year"]).corago.sum().rename("coragoall")
    e = est.merge(pd.concat([s_eq, s_w, s_all, oc24, ocall], axis=1).reset_index(), on=["state", "year"], how="left",
                  validate="one_to_one", indicator=True)
    assert e._merge.eq("both").all() and e[["d_eq", "d_w", "d_all"]].notna().all().all()
    for dz, y, des, ol in [("d_eq", "operas", "S24", "paper (C)"), ("d_eq", "corago24", "S24", "Corago (D)"),
                           ("d_w", "operas", "SW24", "paper (C)"), ("d_w", "corago24", "SW24", "Corago (D)"),
                           ("d_all", "coragoall", "SALL", "Corago (D)")]:
        out.append(dict(scenario=label, design=des, outcome=ol, zero_weight_states=";".join(zero_w) if des == "SW24" else "",
                        **fit(e, y, dz, ["state", "year"], "state")))
    for dset, des in [(p24, "CITY24"), (p, "CITYALL")]:
        for y, ol in ([("paper", "paper (C)"), ("corago", "Corago (D)")] if des == "CITY24" else [("corago", "Corago (D)")]):
            out.append(dict(scenario=label, design=des, outcome=ol, switching_cities=int(dset.groupby("city").d.nunique().gt(1).sum()),
                            **fit(dset, y, "d", ["city", "year"], "state")))
    return out


def main():
    run_tests()
    sp, cities, panel, est = load()
    st = annual_status(sp)
    st.to_csv(OUT + "annual_legal_status.csv", index=False)
    w0 = panel[panel.year <= 1800].groupby("city").corago.sum()

    # benchmarks with the paper's treatment inside the new pipeline
    paper_d = panel[["city", "year", "state"]].assign(d=lambda z: (z.state.isin(TREATED_PAPER) & (z.year >= 1801)).astype(float))
    res = designs(panel, est, panel.merge(paper_d[["city", "year", "d"]], on=["city", "year"]), "PAPER", w0)
    bm = {(r["design"], r["outcome"]): r["ols_b"] for r in res}
    assert abs(bm[("S24", "paper (C)")] - 2.2417) < 6e-4, bm
    assert abs(bm[("S24", "Corago (D)")] - 2.708) < 6e-4, bm
    assert abs(bm[("SALL", "Corago (D)")] - 2.825) < 6e-4, bm
    print("benchmarks A and B reproduced:", {k: round(v, 3) for k, v in bm.items() if k[0] in ("S24", "SALL")})

    specs = {
        "H1": dict(rights=["pub", "perf"], laws={"cis1801", "unknown"}),
        "H2": dict(rights=["pub", "perf"]),
        "H2_perf": dict(rights=["perf"]),
        "H2_pub": dict(rights=["pub"]),
        "H2_noNaples": dict(rights=["pub", "perf"], drop_laws={"nap1811"}),
    }
    cover = []
    for name, sp_ in specs.items():
        blocks = relevant_blocks(st, sp_["rights"], sp_.get("laws"), sp_.get("drop_laws", ()))
        variants = [("low", ()), *[(f"high:{b}", (b,)) for b in blocks], ("allhigh", tuple(blocks))]
        for vlab, high in variants:
            jd = scenario_d(st, sp_["rights"], sp_.get("laws"), sp_.get("drop_laws", ()), high)
            dc = city_d(panel, jd)
            res += designs(panel, est, dc, f"{name} | {vlab}", w0)
            cover.append(dict(scenario=name, variant=vlab, treated_city_years=int(dc.d.sum()),
                              treated_cities=int(dc.groupby("city").d.max().sum()),
                              treated_paper_city_years=int(dc[dc.pcity.notna()].d.sum())))
            if vlab == "low" and name in ("H1", "H2"):
                res += designs(panel, est, dc, f"{name} | low, Verona 1801-06 excluded", w0, exclude_verona=True)
                dc[dc.pcity.notna()].pivot_table(index="city", columns="year", values="d").to_csv(OUT + f"treatment_{name}_low_paper_cities.csv")
    out = pd.DataFrame(res)
    out.to_csv(OUT + "estimates_full_precision.csv", index=False)
    pd.DataFrame(cover).to_csv(OUT + "treatment_coverage.csv", index=False)
    show = out[out.design.isin(["S24", "CITY24", "CITYALL"]) & ~out.scenario.str.contains("high:")][["scenario", "design", "outcome", "ols_b", "ols_se_hc1", "ols_se_cl",
                                                               "pois_rel", "pois_se_cl", "n"]]
    print(show.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
