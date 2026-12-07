"""Ledger entry for the round 7 opera dynamics (JPE2020_Opera / RECON-opera-dynamics). All numbers are read from
17_opera_reconstruction/round7_dynamics/*.csv (written by opera_dynamics_est.py). Classification rule: PROTOCOL_DYNAMICS.md."""
import os, sys
import pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from checks import log_finding

R = os.environ.get("AUDIT_ROOT", "D:/Giorcelli_Audit") + "/"
D = R + "17_opera_reconstruction/round7_dynamics/"
co, te, cn = pd.read_csv(D + "coefficients.csv"), pd.read_csv(D + "pretrend_tests.csv"), pd.read_csv(D + "sample_counts.csv")
f3, ad, ads = pd.read_csv(D + "figure3_reproduction.csv"), pd.read_csv(D + "adoption_table.csv"), pd.read_csv(D + "adoption_states.csv")
BS, BC = "B state S24", "B city CITY24"
C1, C2, C2B = "C1 city event time", "C2 stacked, clean controls (never + not yet treated)", "C2b stacked, never-treated controls only"
C3 = "C3 state, 1781-1810, dose = share treated in 1802"
PC, CD = "paper (C)", "Corago (D)"


def c(design, outcome, param, lead):
    x = co[(co.design == design) & (co.outcome == outcome) & (co.param == param) & (co.period == ("lead" if lead else "post"))]
    if param == "collapsed":
        x = x[x.term != "after_repeal"]
        assert len(x) == 1
        return x.iloc[0]
    return x


def t(design, outcome, test):
    x = te[(te.design == design) & (te.outcome == outcome) & te.test.str.startswith(test)]
    assert len(x) == 1
    return x.iloc[0]


def cell(design, outcome):
    """lead and post of the collapsed specification plus T1 and T2."""
    l, p = c(design, outcome, "collapsed", True), c(design, outcome, "collapsed", False)
    t1, t2 = t(design, outcome, "T1"), t(design, outcome, "T2")
    return (f"post {p.b:.3f} (CR1 SE {p.se_cr1:.3f}, HC1 SE {p.se_hc1:.3f}, wild bootstrap p {p.p_wcr_rademacher_enum:.3f} Rademacher, {p.p_wcr_webb:.3f} Webb), "
            f"lead {l.b:.3f} ({l.se_cr1:.3f}, p {l.p_wcr_rademacher_enum:.3f}), binned leads jointly p {t2.p_wcr_rademacher_enum:.3f} (analytic F(2,{int(t2.clusters) - 1}) "
            f"p {t2.p_analytic:.3f}), annual leads HC1 F = {t1.stat_F:.2f}, p {t1.p_analytic:.3f}, N = {int(p.n)}, {int(p.clusters)} clusters")


# --- classification rule ---
rule = {}
for lab, des in [("PAPER", BS), ("RECON", C1)]:
    for o in (PC, CD):
        t2, p = t(des, o, "T2"), c(des, o, "collapsed", False)
        rule[(lab, o)] = dict(pre_ok=bool(t2.p_wcr_rademacher_enum >= 0.10), post_ok=bool((p.b > 0) and (p.p_wcr_rademacher_enum < 0.10)))
passes = all(v["pre_ok"] and v["post_ok"] for v in rule.values())
category = "NULL_RESULT" if passes else "4"
print(rule, "->", category)

n_never_states = int((ads.max_share == 0).sum())
never = ad[ad.adoption_year.isna()].city.tolist()
coh = ad.dropna(subset=["adoption_year"]).groupby("adoption_year").city.count()
coh_txt = ", ".join(f"{int(k)}: {int(v)}" for k, v in coh.items())
k1801 = lambda o, lead_: c("C2 cohort 1801", o, "collapsed", lead_)
c3p, c3c = c(C3, PC, "collapsed", False), c(C3, CD, "collapsed", False)
c3lc = c(C3, CD, "collapsed", True)
c2b_p, c2b_c = c(C2B, PC, "collapsed", False), c(C2B, CD, "collapsed", False)
short = lambda x: (f"{x.b:.3f} (CR1 SE {x.se_cr1:.3f}, wild bootstrap p {x.p_wcr_rademacher_enum:.3f} Rademacher, {x.p_wcr_webb:.3f} Webb, "
                   f"N = {int(x.n)}, {int(x.clusters)} clusters)")
assert n_never_states == 0

log_finding({
    "paper": "JPE2020_Opera", "id": "RECON-opera-dynamics", "category": category,
    "location": ("JPE 128(11) Figure 3 and p. 4186 (time-varying estimates, equation 2), dynamics under the published and the reconstructed treatment; "
                 "17_opera_reconstruction/PROTOCOL_DYNAMICS.md (fixed before estimation, deviations listed); code/opera_dynamics_est.py; "
                 "17_opera_reconstruction/round7_dynamics/. The reproduction of the printed Figure 3 is entry CODE-opera-figure3-coefficients"),
    "printed": ("p. 4186: annual coefficients for 1791-1800 'close to zero and not statistically significant'; they 'increase to one additional opera in 1801 and "
                "remain positive and statistically significant in all years except 1806, 1808, and 1811 until 1820'. Static Table 3 col. 1: 2.201 (.404)"),
    "calculation": ("OLS event studies, 8 states x 1781-1820 (320 state-years) and 24 paper cities x 1781-1820, paper counts (C) and Corago counts in the 24 paper cities (D). "
                    "Published treatment (Lombardy and Venetia from 1801): annual, five-year-bin and collapsed versions, reference 1781-1790, at state level and, as a "
                    "bridge, at city level. Reconstructed treatment: all results are conditional on legal scenario H2 | low (R6b). In that scenario adoption is staggered "
                    f"(cities per adoption year {coh_txt}), ends in 1814 everywhere but Naples, and no state remains permanently untreated ({n_never_states} of 8), so the "
                    "conventional event study with never-treated states cannot be replicated directly. Estimated instead at city level: C1 event time relative to each "
                    f"city's adoption (reference more than 10 years before adoption, {len(never)} never-treated cities {', '.join(never)} as controls, post-repeal city-years "
                    "dropped), C2 stacked by cohort with clean controls (never treated and not yet treated), cohort-specific stacks, and C3, a state-level dose design on "
                    "1781-1810. HC1 and state-clustered CR1 SEs, null-restricted wild cluster bootstrap (256 Rademacher vectors enumerated, 9,999 Webb draws, seed 20261206), "
                    "validated against the R6b battery. Joint pre-trend tests: HC1 Wald on the 10 annual leads (a cluster-robust version does not exist with 8 clusters) and "
                    "cluster Wald on two binned leads with bootstrap p"),
    "result": ("Mixed. Collapsed coefficients, reference = the excluded early period. (1) Published treatment, state level. Paper counts: "
               f"{cell(BS, PC)}. Corago counts: {cell(BS, CD)}. With Corago counts the lead is three quarters of the post coefficient. "
               f"(2) City level, 24 cities. Bridge, published treatment: post {short(c(BC, PC, 'collapsed', False))} paper, {short(c(BC, CD, 'collapsed', False))} Corago. "
               f"Reconstructed treatment, event time C1: paper {cell(C1, PC)}. Corago {cell(C1, CD)}. Reconstructed, stacked C2: paper {cell(C2, PC)}. Corago {cell(C2, CD)}. "
               f"Never-treated controls only (C2b): post {short(c2b_p)} paper, {short(c2b_c)} Corago. Cohort 1801 alone (9 cities, 4 treated states): post "
               f"{k1801(PC, False).b:.3f} ({k1801(PC, False).se_cr1:.3f}, p {k1801(PC, False).p_wcr_rademacher_enum:.3f}) with lead {k1801(PC, True).b:.3f} "
               f"({k1801(PC, True).se_cr1:.3f}, p {k1801(PC, True).p_wcr_rademacher_enum:.3f}) for paper counts, post {k1801(CD, False).b:.3f} ({k1801(CD, False).se_cr1:.3f}, p "
               f"{k1801(CD, False).p_wcr_rademacher_enum:.3f}) for Corago. (3) State-level dose design C3 (1781-1810): post {short(c3p)} paper, {short(c3c)} Corago with lead "
               f"{c3lc.b:.3f} ({c3lc.se_cr1:.3f}, p {c3lc.p_wcr_rademacher_enum:.3f}). Reading: moving the published treatment from states to cities keeps a positive post "
               "coefficient with bootstrap p near 0.05. Under the reconstructed treatment the collapsed post coefficients are positive and none is "
               "distinguishable from zero with state clustering. The main reconstructed-treatment designs do not reject the joint absence of pre-adoption coefficients, "
               f"but the estimates are imprecise. The one rejection is the 1807 cohort stack (four Venetian cities, one treated cluster, "
               f"{int(t('C2 cohort 1807', PC, 'T2').clusters)} clusters): binned leads p {t('C2 cohort 1807', PC, 'T2').p_wcr_rademacher_enum:.3f} paper, "
               f"{t('C2 cohort 1807', CD, 'T2').p_wcr_rademacher_enum:.3f} Corago, which a bootstrap with one treated cluster cannot support either way. Pre-specified rule: "
               f"the published-treatment cells pass, the reconstructed-treatment cells pass on pre-trends and fail on the post coefficient, hence category {category}"),
    "innocent_explanation": ("Eight clusters and four never-treated cities give little power, so the reconstructed-treatment estimates do not contradict a positive effect. "
                             "They hold for one legal scenario"),
    "resolving_evidence": ("city-level legal dates for the unresolved items of amendment 3 and the other legal scenarios; more clusters are not available"),
})
print("logged RECON-opera-dynamics, category", category)
