"""Ledger rows for the independent reconstruction of FD bombing exposure (27_independent_exposure). Numbers read from outputs."""
import sys
import pandas as pd
sys.path.insert(0, "D:/Giorcelli_Audit/code")
from checks import log_finding

O = "D:/Giorcelli_Audit/27_independent_exposure/"
P = "EJ2023_FD"
S = pd.read_csv(O + "v3_compare_summary.csv", dtype={"window": str})
S = S[S.package_indicator == "pkg tonnage>0"]


def s(w, m, ind):
    return S[(S.window == w) & (S.method == m) & (S.thor_indicator == ind)].iloc[0]


a, b, b8 = s("0903", "A", "tons"), s("0903", "B", "tons"), s("0908", "B", "tons")
bm = s("0903", "B", "mission")
cov = pd.read_csv(O + "v3_coverage_ledger.csv").set_index("status")
SRC = ("THOR WWII mission file (public GitHub copy of the USAF release, SHA-256 archived), 23,689 records over Italy; geography = official ISTAT 1991 "
       "municipal boundaries (Limiti1991.zip, SHA-256 archived); package codes (2011) linked by interior point. Plan and four dated addenda in "
       "27_independent_exposure/PLAN.md; code/indep_exposure_fd_v3.py and _v3_compare.py. No bombing column of the package is used to build the THOR side")
log_finding({"paper": P, "id": "RECON-fd-thor-bombing", "category": "NULL_RESULT",
    "location": "EJ 2023 section 1 and Figure 2: tons of Allied bombs by municipality after the Armistice of Cassibile (package variable tonnage_bombs_after_arm)",
    "printed": f"package: {int(b.common + b.pkg_only)} municipalities with positive tonnage, {b.pkg_tons:,.0f} tons",
    "calculation": SRC + ". Assignment A = coordinates only; B = THOR target name matched to a 1991 municipality name within 10 km, coordinates otherwise "
                   "(adopted after A, because THOR coordinates are rounded; both kept). Windows after 1943-09-03 and after 1943-09-08",
    "result": (f"The package's bombing input is corroborated from the source it cites. Assignment B, after 3 Sept 1943: THOR {b.thor_tons:,.0f} tons against {b.pkg_tons:,.0f}; "
               f"{int(b.common)} municipalities bombed in both, {int(b.pkg_only)} only in the package, {int(b.thor_only)} only in THOR; Jaccard overlap {b.jaccard:.3f}; "
               f"{b.pkg_found:.1%} of package-bombed municipalities found; tonnage identical in {int(b.exact_equal)}; Pearson {b.pearson:.3f}, Spearman {b.spearman:.3f}. "
               f"Assignment A: Jaccard {a.jaccard:.3f}, {int(a.exact_equal)} identical, Spearman {a.spearman:.3f}. Window after 8 Sept (B): {b8.thor_tons:,.0f} tons, Jaccard {b8.jaccard:.3f}, "
               f"{int(b8.exact_equal)} identical. Overall flag agreement {b.agreement:.1%} passes the pre-fixed 90% rule but is dominated by never-bombed municipalities, so the overlap "
               f"figures are the informative ones. None of the 314 matched control cities has a THOR mission; {int(bm.targets_found)} of the 314 target cities are found "
               f"({int(bm.targets_pkg_zero_tons)} target cities carry zero tonnage in the package itself). Coverage: {int(cov.loc['no coordinates, not identified','records'])} THOR records "
               f"without coordinates ({cov.loc['no coordinates, not identified','tons']:,.0f} tons) and {int(cov.loc['coordinates, no municipality within 2 km','records'])} with coordinates "
               "outside any municipality could not be assigned. This is an independent processing of the database the paper cites, not a separate archive"),
    "innocent_explanation": "", "resolving_evidence": "n/a, check passed. Remaining differences: spelling variants of target names, rounded coordinates"})

L = pd.read_csv(O + "v3_layers_summary.csv").set_index("adjacency")
r, q = L.loc["rook"], L.loc["queen"]
log_finding({"paper": P, "id": "RECON-fd-adjacency-layers", "category": "NULL_RESULT",
    "location": "EJ 2023 section 2.3: target-adjacent and target-distant municipalities (package layer1_matched_bomb, layer1_matched_nobomb)",
    "printed": "1,382 target-adjacent and 1,054 target-distant municipalities",
    "calculation": SRC + ". Neighbours of the 314 published target and control cities rebuilt from official geometry under rook (shared border), queen (shared point) and "
                   "50 m tolerance adjacency; then checked against THOR",
    "result": (f"The exposure layers are built as described. Queen adjacency: {int(q.common)} of 1,382 treated-layer and {int(q.c_common)} of 1,054 control-layer municipalities "
               f"are recovered ({int(q.pkg_only)} and {int(q.c_pkg_only)} package-only). Rook: {int(r.common)} and {int(r.c_common)}. Against THOR (assignment B, after 3 Sept): "
               f"{int(q['0903B treated layer adjacent to THOR-bombed'])} of 1,382 treated-layer municipalities border a municipality with a THOR mission and "
               f"{int(q['0903B treated layer bombed itself'])} have a mission themselves; in the control layer {int(q['0903B control layer adjacent to THOR-bombed'])} of 1,054 border "
               f"one and {int(q['0903B control layer bombed itself'])} have a mission. Median distance from the municipality to the nearest mission coordinate: 2.6 km "
               "(treated layer) against 11.1 km (control layer)"),
    "innocent_explanation": "", "resolving_evidence": "n/a, check passed"})

log_finding({"paper": P, "id": "HIST-fd-target-count", "category": "NULL_RESULT",
    "location": "EJ 2023 p. 1748: 'only 671 were directly targeted by Allied bombings after the Armistice of Cassibile'",
    "printed": "671",
    "calculation": "package census file, 1991 cross-section: municipalities flagged bombed_after_arm, with tonnage > 0, that are not provincial capitals",
    "result": "671 exactly. The package has 764 flagged municipalities, 746 with positive tonnage and 76 flagged provincial capitals; the 671 of the text is the "
              "non-capital, positive-tonnage subset. THOR (assignment B) gives 729 municipalities with positive tonnage. The count is reconciled",
    "innocent_explanation": "", "resolving_evidence": "n/a"})

log_finding({"paper": P, "id": "PDF-fd-armistice-year", "category": "5",
    "location": "EJ 2023 Figure 2 note (p. 1746)",
    "printed": "'Armistice of Cassibile between Italy and the Allied forces (September 3, 1944)'",
    "calculation": "the text (pp. 1745, 1747) gives September 3, 1943; the package's totals match THOR missions after 3 Sept 1943, not 1944",
    "result": "Year misprinted in the figure note. The data use 1943: the THOR total after 3 Sept 1943 reproduces the package total to 0.6%",
    "innocent_explanation": "typographical", "resolving_evidence": "none needed"})

R1 = pd.read_csv(O + "v4_R1_reverse_engineering.csv")
x = R1.iloc[0]
log_finding({"paper": P, "id": "RECON-fd-matching-procedure", "category": "3",
    "location": "EJ 2023 section 2.2 and appendix Table A4: propensity-score matching of target cities, 314 pairs",
    "printed": "314 matched target cities and 314 matched controls; probit covariates and caliper 0.15 in table_a4.do",
    "calculation": "The package's matching file has no municipality identifier; 2,893 of its 2,951 rows were re-identified by population, bombing flag, region and area "
                   "(all 314 targets, 308 of 314 controls). Exploratory reverse-engineering, labelled as such: the package's probit, nearest neighbour on the propensity score, "
                   "common support, caliper 0.15, without replacement, treated units taken in descending score order (code/indep_exposure_fd_match_pub.py)",
    "result": f"The stated procedure returns {int(x.pairs)} pairs against 314 published; {int(x.targets_also_published)} of its targets and {int(x.controls_also_published)} of its "
              "controls are the published ones. The general procedure is implementable and returns a sample of the published size, but the published target-control selection is not reproduced and the exact pair identities are not established (58 rows not re-identified, "
              "undocumented ordering and tie rules). The matching code itself is not in the package",
    "innocent_explanation": "", "resolving_evidence": "the authors' matching script would settle the remaining pair differences"})

T = pd.concat([pd.read_csv(O + "v3_regs_table.csv"), pd.read_csv(O + "v4_regs_table.csv"), pd.read_csv(O + "v6_regs_table.csv")])
CL = pd.read_csv(O + "v6_cluster_table.csv")
def cl(v, c, k): return CL[(CL.v == v) & (CL.cl == c)][k].iloc[0]
def row(prefix):
    t = T[T.variant.str.startswith(prefix)].iloc[0]
    return f"revenue {t.rev}, nursery {t.nursery}, women 2001 {t.w2001}, 2011 {t.w2011}, leads p {t.leads_p}"
log_finding({"paper": P, "id": "RECON-fd-rebuilt-treatment", "category": "4",
    "location": "EJ 2023 Table 5 (local-tax revenue per capita, nursery pupils) and Figure 3 (women in the labour force), rebuilt treatment",
    "printed": "12.321 (4.481); 2.475 (0.746); about 15 in 2001 and 23 in 2011",
    "calculation": "Package outcomes and specifications; treatment and control layers rebuilt from official geometry and THOR under variants all listed in PLAN.md addenda 3 and 4 "
                   "before estimation (code/indep_exposure_fd_variants.py, _match_pub.py, _regs.do). Coefficient (SE clustered by municipality) p-value",
    "result": ("Mixed. P0 package layers: " + row("P0") + ". C1 published pairs, layers rebuilt (B, rook): " + row("C1 published pairs, layers rebuilt (B, rook)")
               + ". C1v THOR-confirmed targets with all original controls retained (B): " + row("C1v published pairs with THOR-confirmed target (B")
               + ". C1p published pairs kept only if the target has THOR tonnage, both members dropped otherwise (B, 258 pairs): " + row("C1p")
               + ". C1c published pairs, clean control layer (B): " + row("C1c")
               + ". C3c as C3 with clean control layer (B): " + row("C3c")
               + ". C2u reduced covariates inside the package matching universe (B): " + row("C2u")
               + ". C4u package flag as target with C3 eligibility: " + row("C4u")
               + ". C3 rebuilt matching with the published covariates and THOR targets (B): " + row("C3 frozen protocol, published covariates, THOR targets (B)")
               + "; (A): " + row("C3 frozen protocol, published covariates, THOR targets (A)")
               + ". C4 rebuilt matching, published covariates, package flag: " + row("C4")
               + ". C2 rebuilt matching on population, area, density and region only (B, caliper 0.2): " + row("C2 rebuilt matching (B, 0903, caliper 0.2, without replacement")
               + ". U first layer against second layer, no matching (B): " + row("U first layer vs second layer (B")
               + ". Province / region clustering, C3 (B): revenue " + cl("C3(B) rematch, pub. covariates", "cod_pro", "rev_tax post") + " / " + cl("C3(B) rematch, pub. covariates", "cod_reg", "rev_tax post")
               + ", nursery " + cl("C3(B) rematch, pub. covariates", "cod_pro", "nursery post") + " / " + cl("C3(B) rematch, pub. covariates", "cod_reg", "nursery post")
               + ". Reading, by outcome. Local-tax revenue: positive in every variant, significant in most, and in C3 also under province and region clustering. "
                 "Nursery pupils: hold with the published pairs, with the published covariates and inside the package universe with reduced covariates (C2u), so the smaller C2 "
                 "estimate comes from the wider universe, not from the covariates. Women in the labour force: positive and close to the published size whenever the package's own "
                 "bombing flag defines the targets (P0, C1, C1c, C4, C4u), and much smaller, of either sign and not significant whenever target status comes from THOR "
                 "(C3, C3c, C2, C2u, C1p). C3 against C4u changes target status only, so the sensitivity is to which municipalities count as targets, not to the matching "
                 "algorithm. Assignment A is a measurement sensitivity and does not carry the conclusion. The rebuilt designs change the study population; they do not show "
                 "the published labour-market estimate is wrong, they show it is not robust to an independent classification of targets. Regional wild bootstrap for these variants is pending"),
    "innocent_explanation": "matching options are not fully documented; a different but defensible matched sample estimates a different local effect with different precision",
    "resolving_evidence": "the authors' matching script and seed; 1991 census covariates from ISTAT (8milaCensus refused automated access)"})
print("logged 6")
