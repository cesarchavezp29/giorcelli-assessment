"""Write Faith, Interrupted findings to 07_pdf_checks/agent3_findings.csv (replaces rows for this paper only)."""
import csv, os, sys
sys.stdout.reconfigure(encoding="utf-8")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "07_pdf_checks", "agent3_findings.csv")
FIELDS = ["paper", "id", "category", "location", "printed", "calculation_result", "png"]
P = "Faith_Interrupted_JMP2026"
D = "07_pdf_checks/faith/"
rows = [
    ("F1", "5", "Table 1, col. 2 (Child Muslim), Constant; printed p.13 (PDF p.14)",
     "Constant 0.158*** (1.29); Birth year -0.008*** (0.0007); col. 1 Constant 0.299 (0.845), Birth year -0.0001 (0.0004); N=538,715",
     "t=0.158/1.29=0.12 (p=0.90), so *** is impossible under any SE convention. Both constant SEs equal the birth-year SE times ~1960 (0.0004x1961=0.78 vs 0.845; 0.0007x1961=1.37 vs 1.29), i.e. birth year enters as a calendar year; then the LPM identity mean(y)=const+b'mean(x) gives mean(Child Muslim) between -16.6 and -14.1 with const=0.158, which is impossible for a share. Innocent: decimal slip in the constant (about 15.8 printed as 0.158); 15.8/1.29=12.2 would match *** and give a mean near 0.3.",
     D + "faith_p14.png"),
    ("F2", "5", "Abstract (PDF p.1), Introduction (printed pp.1-2, PDF pp.2-3) vs Sec. 5.3.1 (printed p.22, PDF p.23) and Table A.10 col. 1 (PDF p.53)",
     "Abstract: 'reduced religious names by 46%'; Intro: Christian -20% (5 pp), Muslim -22.6% (7 pp), secular Albanian +46% (12 pp). Sec 5.3.1: Christian -20%, Muslim -26.3%, Albanian +42.6%. Table A.10 col 1: -20.027, -26.323, +42.611",
     "Muslim: 22.6% (intro) vs 26.323 (Table A.10) and 26.3% (Sec 5.3.1). Albanian: 46% (intro) vs 42.611 / 42.6%. No table supports a 46% fall in religious names (Christian -20.0%, Muslim -26.3%); 46% matches nothing printed. pp numbers (5.283, 7.033, 11.999 in Table 2) do match the text. Innocent: headline numbers kept from an earlier draft / digit transposition 26.3->22.6 and 42.6->46.",
     D + "faith_p1.png; " + D + "faith_p2.png; " + D + "faith_p3.png; " + D + "faith_p23.png; " + D + "faith_p53.png"),
    ("F3", "5", "Sec. 5.1 text (printed p.19, PDF p.20) vs Table A.9 pre-ban bins (PDF pp.47-49)",
     "Text: 'The pre-ban coefficients are generally small and statistically indistinguishable from zero.' Table A.9: Albanian pre-ban coefficients 0.692 to 3.981, e.g. 3.431*** (1.161), 3.777*** (0.948), 3.981*** (1.290)",
     "All 40 of 40 pre-ban Albanian coefficients are positive; 36 carry stars and 28 have |t|>2.00 (t(60), 61 district clusters); Muslim 11/40 and Christian 5/40 have |t|>2.00. Stars themselves are consistent with t(60) critical values in every A.9 cell. Table 2 col 1 is reproduced from A.9 as mean(post)-mean(pre incl. reference): -5.285 vs -5.283, -6.989 vs -7.033, 11.922 vs 11.999, so the main estimates are internally consistent. Innocent: the reference bin (Nov 1966-Jan 1967) has an atypically low Albanian residual (about -2.5 pp), shifting all pre coefficients; the text sentence overstates flatness.",
     D + "faith_p20.png; " + D + "faith_p47.png"),
    ("F4", "5", "Table A.3 (PDF pp.40-42), religious buildings by district",
     "Gjirokaster 20+0, Total 21; Sarande 3+1, Total 6; Shkoder 0+2, Total 3; Mallakaster 0+0, Total 1; column totals Christian 171, Muslim 40, Total 216, Lapidare 659",
     "Column sums reproduce 171, 40, 216 and 659 exactly, but 171+40=211 not 216; the 5-building gap sits in the four rows above where Total exceeds Christian+Muslim. Text (p.8) and footnote 5 classify all preserved sites as Christian or Muslim. Innocent: 5 sites of other or unrecorded affiliation counted only in the total.",
     D + "faith_p40.png; " + D + "faith_p41.png; " + D + "faith_p42.png"),
    ("F5", "5", "Table A.2 (PDF p.39) and Table A.3 (PDF pp.41-42) district labels",
     "Two rows labelled 'Kavaje' in A.2: (49.941, 0.089, 1.249, 98.662, 3,362) and (43.630, 0.818, 9.999, 89.183, 20,903); 'Kavaje' twice in A.3; Kamez absent from A.2/A.3",
     "Table A.6 lists Kamez with Muslim share 98.66 and Kavaje with 89.18, matching the two A.2 rows, so the first 'Kavaje' row is Kamez. Label error only; A.1 statistics are reproduced exactly from A.2 (all 5 rows, mean/SD/min/median/max to the last digit).",
     D + "faith_p39.png; " + D + "faith_p41.png; " + D + "faith_p44.png"),
    ("F6", "5", "Tables A.11 and A.12 (PDF pp.54-55)",
     "Two tables with the same title ('Treatment effects by pre-ban majority-religion distribution separated by mother's religion') and identical cells (e.g. Post -25.365*** (4.591) ... Adj. R2 0.060)",
     "All 97 extracted lines of A.11 and A.12 are identical. Duplicate table; one of them presumably was meant to show a different specification. Stars in both are consistent with coef/SE.",
     D + "faith_p54.png; " + D + "faith_p55.png"),
    ("F7", "4", "Observation counts: Table 2 (PDF p.21) vs Tables A.11/A.12 (PDF pp.54-55), A.15/A.16 Panel A (PDF pp.56-57), A.13 (PDF p.55)",
     "Table 2 cells: all fathers 15,112; Christian father 13,030 (+Christian mother 11,452; +Muslim mother 6,225); Muslim father 14,526 (10,929; 13,971). A.11/A.12 subgroup regressions by mother's religion: 15,112 each. A.15 Panel A (same 1957-1977 window) husbands with Christian father: 15,112. A.13: 15,364",
     "Subsamples defined by father x mother religion, or by husband's father's religion, cannot have more non-empty district-month cells than the parent group (13,030 / 14,526 in Table 2), yet carry the full 15,112. A.14 pooled N 27,556 = 13,030+14,526 exactly, so Table 2 counts are the non-empty cells. 15,112 is below the 61x255=15,555 possible cells. Innocent: empty subgroup cells retained (outcome set to zero or deviation defined for all cells) in A.11/A.15; not resolvable from the paper.",
     D + "faith_p54.png; " + D + "faith_p56.png"),
    ("F8", "5", "Table A.7 vs Table A.6 (PDF pp.44-45)",
     "A.6 (sorted by RNI) e.g. Delvine 35.35, Fushe Arrez 23.83, Konispol 39.48, Pustec 17.30, Kavaje 62.64; A.7 (rows 1-61, unnamed) values 27.73, 17.13, 47.02, 24.52, 70.02 at the alphabetical positions",
     "Mapping A.7 rows to districts in alphabetical order, the majority labels agree for 61/61 districts, but the 'average RNI' values differ (mean absolute difference 2.73, up to 7.6 points); ranges 15.90-72.71 vs 15.69-71.60. Appendix E text (range 15.69 to 71) matches A.6. Two versions of the same district statistic; innocent: A.7 from a different birth window or index vintage.",
     D + "faith_p44.png; " + D + "faith_p45.png"),
    ("F9", "2", "Table A.1/A.2 'Share Illiterate Adults' 1945 (PDF p.39) vs Library of Congress, Albania: A Country Study (1994), p.87 (PDF p.131)",
     "District adult illiteracy 1945: mean 42.101, min 24.518, max 54.745; population-weighted from A.2 = 40.85%",
     "LoC Country Study p.87: 'As late as 1946, about 85 percent of the people were illiterate'; p.50 (PDF p.92) says about 90% of women were illiterate before WWII. No district in A.2 exceeds 54.7%. Innocent: the archival register variable may divide illiterate adults by total population (children included), which at an adult share of about 0.55 would correspond to roughly 75% adult illiteracy; or a different literacy definition. Affects interpretation of the illiteracy moderator (Table 3) only through levels, not deciles.",
     D + "faith_p39.png; " + D + "loc_p131.png"),
    ("F10", "2", "Sec. 2.2 (printed pp.5-6, PDF pp.6-7) and Sec. 8 (printed p.30, PDF p.31) vs LoC Country Study p.86 (PDF p.130)",
     "'religious names were not formally prohibited'; 'the state did not formally prohibit religious names or impose legal penalties on parents who used them'",
     "LoC p.86: 'A new decree that in effect targeted Albanians with Christian names stipulated that citizens whose names did not conform to the political, ideological, or moral standards of the state were to change them' (placed after the 1976 constitution and 1977 penal code). Innocent: the decree concerns changing existing names rather than prohibiting newborn names, and LoC places it in the mid-1970s, late in the paper's 1957-1977 naming window; the paper's statement may refer to 1967-69. The paper should still reconcile its 'not formally prohibited' claim with this decree.",
     D + "faith_p6.png; " + D + "faith_p7.png; " + D + "faith_p31.png; " + D + "loc_p130.png"),
    ("F11", "4", "Table A.2 'Kurbinit' row (PDF p.39)",
     "Kurbin: illiterate 49.878, Catholic 97.810, Orthodox 0.243, Muslim 1.946, population 411",
     "411 people is the smallest unit by a factor of 2.5 (next: Pustec 1,007) for a municipality that is a sizeable district today, and 97.8% Catholic. Since A.1/A.2 enter as deciles, one tiny unit is harmless arithmetically, but the 1945-to-municipality mapping for Kurbin looks incomplete. Not verifiable without the 1945 archival register.",
     D + "faith_p39.png"),
    ("F12", "5", "Minor presentation items (various pages)",
     "Figure 4 caption 'Base period is January November 1966 - January 1967' (PDF p.20); Sec 6.3 cites '(Figure 3)' for heterogeneity results that are in Table 3 (PDF p.26); fn.3 'In the same year' has no antecedent year (PDF p.8); App. C says seven categories vs six in Sec 3.2; App. E text 'Christian 42.6% vs Muslim 57.3%' vs A.2 57.378 (rounds to 57.4); Table A.13 reports the 90th percentile (40.59) while the text cites a 44% maximum 'Table A.13'",
     "Presentation only; none changes a result. The 44% maximum prior-secularization share cannot be checked from Table A.13, which prints no maximum.",
     D + "faith_p20.png; " + D + "faith_p55.png"),
]
old = []
if os.path.exists(OUT):
    with open(OUT, newline="", encoding="utf-8") as f:
        old = [r for r in csv.DictReader(f) if r["paper"] != P]
with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=FIELDS)
    w.writeheader()
    w.writerows(old)
    for r in rows:
        w.writerow(dict(zip(FIELDS, (P,) + r)))
print("wrote", len(rows), "rows to", os.path.abspath(OUT))
