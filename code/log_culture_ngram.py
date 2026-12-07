"""Log the Culture (JoEG 2022) Ngram rebuild: Table 1, Table 2 fiction columns, corpus sensitivity, placebo knots.
All numbers are read from 26_culture_ngram/spline_results.csv and placebo_knots.csv."""
import sys
import pandas as pd
sys.path.insert(0, "D:/Giorcelli_Audit/code")
from checks import log_finding

D = "D:/Giorcelli_Audit/26_culture_ngram/"
r = pd.read_csv(D + "spline_results.csv")
dw = r[r.group == "darwinian"]
CALC = ("Public Google Books Ngram JSON (raw responses and SHA-256 in 26_culture_ngram/raw_json and retrieval_manifest.csv), no smoothing, "
        "per million words; OLS y = a + b1 min(t,59) + b2 (max(t,59)-59), t = 20..99, HC1 SEs (code/culture_ngram_test.py, plan "
        "26_culture_ngram/PLAN.md fixed before estimates). A case-insensitive query that returns no aggregate series is recorded as unresolved")

# Table 1
m = dw[(dw.corpus == "en-2012") & (dw.case_insensitive)]
parts = [f"{t.term} {t.slope_pre:.3f}/{t.slope_post:.3f}/{t.diff:.3f} (printed {t.printed_pre:.3f}/{t.printed_post:.3f}/{t.printed_diff:.3f})" for t in m.itertuples()]
x = m[m.term != "Adaptation"]
mx = dict(pre=(x.slope_pre - x.printed_pre).abs().max(), post=(m.slope_post - m.printed_post).abs().max(), diff=(m["diff"] - m.printed_diff).abs().max())
log_finding({
    "paper": "JoEG2022_Culture", "id": "RES-culture-ngram-table1", "category": "NULL_RESULT",
    "location": "JoEG 2022 Table 1 (p. 18), spline slopes of six Darwinian terms 1820-1899, knot 1859",
    "printed": "slopes 1820-59 / 1860-99 / difference per term, robust SEs",
    "calculation": CALC + ". Corpus en-2012, case-insensitive aggregate",
    "result": "Table 1 reproduces from public data: " + "; ".join(parts) + f". Largest gap to the printed values: pre-1859 slopes {mx['pre']:.3f} "
              f"(leaving Adaptation aside), post-1859 slopes {mx['post']:.3f}, slope differences {mx['diff']:.3f}. Adaptation's pre-1859 slope is 0.117, "
              "so the printed 0.177 is a typographical error, which confirms PDF2-G1 (Appendix A8 prints 0.117). This reproduces one table from "
              "independently retrieved public series; it does not reproduce the whole paper. HC1 SEs ignore serial correlation and are used only "
              "to match the table",
    "innocent_explanation": "", "resolving_evidence": "n/a, check passed"})

# Table 2 fiction columns
f = dw[(dw.corpus == "en-fiction-2012") & (dw.case_insensitive)]
fp = [f"{t.term} {t.slope_pre:.3f}/{t.slope_post:.3f}/{t.diff:.3f} (printed {t.printed_fiction_pre:.3f}/{t.printed_fiction_post:.3f}/{t.printed_fiction_diff:.3f})" for t in f.itertuples()]
fm = max((f.slope_pre - f.printed_fiction_pre).abs().max(), (f.slope_post - f.printed_fiction_post).abs().max(), (f["diff"] - f.printed_fiction_diff).abs().max())
log_finding({
    "paper": "JoEG2022_Culture", "id": "RES-culture-ngram-table2-fiction", "category": "NULL_RESULT",
    "location": "JoEG 2022 Table 2, fiction columns (2), (4), (6), (8), (10), (12)",
    "printed": "fiction slopes 1820-59 / 1860-99 / difference per term",
    "calculation": CALC + ". Corpus en-fiction-2012, case-insensitive aggregate (test R2 of the plan)",
    "result": "The fiction columns of Table 2 reproduce: " + "; ".join(fp) + f". Largest gap {fm:.3f}. The non-fiction columns were not rebuilt "
              "because the endpoint offers no non-fiction corpus",
    "innocent_explanation": "", "resolving_evidence": "n/a, check passed"})

# corpus sensitivity
def row(c, ci=True):
    g = dw[(dw.corpus == c) & (dw.case_insensitive == ci)]
    return ", ".join(f"{t.term} {t.diff:.3f}" for t in g.itertuples())
log_finding({
    "paper": "JoEG2022_Culture", "id": "RES-culture-corpus-sensitivity", "category": "4",
    "location": "JoEG 2022 Tables 1-2: slope changes at 1859 by corpus vintage",
    "printed": "positive slope changes for Natural selection, Evolution, Selection, Competition, Survival; negative for Adaptation",
    "calculation": CALC + ". Same spline on en-2019, en-fiction-2019 and case-sensitive en-2012 and en-2019 queries",
    "result": "Slope changes (1860-99 minus 1820-59). en-2012: " + row("en-2012") + ". en-2019: " + row("en-2019") + ". en-fiction-2012: " + row("en-fiction-2012")
              + ". en-fiction-2019: " + row("en-fiction-2019") + ". In the general corpus the 2019 vintage keeps every sign with smaller magnitudes for "
              "Natural selection and Evolution. In fiction, Evolution and Survival rise and Adaptation falls in both vintages, while Natural selection, "
              "Selection and Competition are near zero in 2012 and turn negative in the 2019 fiction corpus. Mixed: the main result does not depend on "
              "the vintage, the fiction result for three of the six terms does. Control words (test R3) in per-million levels: Number and Life show "
              "significant slope changes in en-2012, but the paper's comparison with controls is in logs, so R3 is not informative in levels",
    "innocent_explanation": "The paper used the corpus available at the time; Google reprocessed OCR and genre classification in 2019",
    "resolving_evidence": "The authors' statement of corpus version and case handling"})

# placebo knots
R = pd.read_csv(D + "placebo_knots.csv")
g = R[R.series == "darwin_log"]
best = g.loc[g.rss.idxmin()]
a = g[g.knot == 1859].iloc[0]
pre = g[g.knot < 1855]
k50 = g[g.knot == 1850].iloc[0]
c = R[R.series == "control_log"]
cb = c.loc[c.rss.idxmin()]
log_finding({
    "paper": "JoEG2022_Culture", "id": "ID-culture-placebo-knots", "category": "4",
    "location": "JoEG 2022 Tables 1 and 3: 1859 (publication of On the Origin of Species) as the break in the use of Darwinian terms",
    "printed": "slopes change at the 1859 knot, control words show no change",
    "calculation": "Index = average per-million frequency of the six Darwinian terms (Ngram en-2012, case-insensitive), in logs and levels; "
                   "one-knot spline with the knot moved over 1835-1885; residual sum of squares and slope change by knot "
                   "(code/culture_placebo_knots.py, plan addendum written before running it; the RSS profile was added afterwards)",
    "result": f"Mixed, mostly favourable to the timing. In logs the best-fitting knot is {int(best.knot)}, and 1859 fits almost as well (RSS "
              f"{a.rss_rel_best:.3f} times the best), while a knot at 1850 raises the RSS to {k50.rss_rel_best:.3f} times the best, so the data "
              f"do discriminate against early breaks. The pre-specified rule also asked for clearly smaller slope changes before 1855, and that fails: "
              f"knots before 1855 give {pre.change_rel_1859.min():.2f} to {pre.change_rel_1859.max():.2f} of the 1859 slope change. A real break at "
              f"one date produces similar slope changes at nearby knots, so the fit profile is the better evidence. The control-word index also has "
              f"its best knot at {int(cb.knot)}, with a slope change of {c[c.knot == 1859].slope_change.iloc[0]:.4f} against {a.slope_change:.4f} "
              "for the Darwinian index. The rise is reproducible and the best-fitting break is close to 1859, but the acceleration is not uniquely "
              "tied to that year. Not a data anomaly and not evidence against Darwin's influence",
    "innocent_explanation": "Ideas about evolution circulated before 1859 (the paper says so), so a gradual acceleration is expected",
    "resolving_evidence": "Darwinian and control-word indices in one log specification with yearly coefficients around 1859"})
print("logged 4")
