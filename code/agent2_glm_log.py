import sys, os
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from agent2_log import log
P = "GLM_JOEG2022"
log(paper=P, id="G1", category="5", location="JOEG p.429 (PDF p.15) Table 1 col 6 Adaptation, Slope(1820-59)",
    printed="Slope(1820-59) 0.177*** (0.013); Slope(1860-99) 0.002; difference -0.115***",
    calculation_result="0.002-0.177=-0.175, not -0.115. Appendix Table A8 (same regression, Newey-West SEs) prints 0.117; 0.002-0.117=-0.115 matches; 0.177 also lies outside the non-fiction/fiction range [0.025,0.122] of Table 2. Innocent: digit transposition 0.117->0.177 (duplicate of Selection's 0.177 in the adjacent column).",
    png="07_pdf_checks/glm/paper_p15.png; 07_pdf_checks/glm/appx_p19.png")
log(paper=P, id="G2", category="5", location="JOEG p.430 (PDF p.16) Table 2 col 4 Evolution/Fiction, Slope difference SE",
    printed="0.195*** (0.25); component SEs 0.008 and 0.020",
    calculation_result="t=0.78 is inconsistent with ***; SE of a difference must lie in [|0.008-0.020|, 0.008+0.020]=[0.012,0.028], so 0.25 is impossible as printed. Innocent: dropped zero, 0.025 (t=7.8, *** consistent).",
    png="07_pdf_checks/glm/paper_p16.png")
log(paper=P, id="G3", category="1", location="JOEG p.434 (PDF p.20) Table 4 col 3 Constant and 1(Darwinian word)",
    printed="col1 Constant 9.482 (0.038); col2 Constant 2.011 (0.129); col3 Constant 4.886 (0.038), 1(Darwinian) -4.668 (0.134)",
    calculation_result="Col 3 is the fully interacted pooled model of cols 1-2 (slopes reproduce exactly: 0.405-0.042=0.363, 1.723+0.021=1.744; SEs sqrt(.010^2+.035^2)=0.036, sqrt(.020^2+.092^2)=0.094). OLS then forces Constant(col3)=9.482 and 1(Darwinian)=2.011-9.482=-7.471 (SE sqrt(.038^2+.129^2)=0.134, matches printed SE). Printed 4.886 and -4.668 (sum 0.218 vs 2.011) cannot both hold under the stated specification. Innocent: point estimates for these two rows taken from a different run (e.g. different time-variable scaling) or transcription error; SEs match the stated model. Does not affect the reported interaction coefficients.",
    png="07_pdf_checks/glm/paper_p20.png")
log(paper=P, id="G4", category="5", location="JOEG p.430 (PDF p.16) Table 2 col 1 vs p.429 Table 1 col 1 Natural Selection Avg. frequency (1820-1859)",
    printed="Full corpus (Table 1) 0.2; non-fiction 0.02; fiction 0.001 (Table 2)",
    calculation_result="If fiction and non-fiction partition the corpus, each year's full-corpus frequency is a weighted average of the two, so the 1820-59 average must be <= 0.02+0.001=0.021. All other 23 word/row combinations satisfy the bound. Innocent: 0.02 printed as 0.2 (or non-fiction defined as a subcorpus that does not partition the corpus).",
    png="07_pdf_checks/glm/paper_p15.png; 07_pdf_checks/glm/paper_p16.png")
log(paper=P, id="G5", category="5", location="JOEG text p.429 (Table 4 discussion); p.436 sec 4.1.3; Table 3 note p.431",
    printed="'Columns (1) and (2) of Table 2 display estimates of a simplified version of the model'; 'difference in the increase of diffusion after 1989'; spline term '(Max{min{t,69},59} -99)'",
    calculation_result="Refers to Table 4 (Table 2 is the fiction/non-fiction spline); 1989 should be 1859; -99 should be -59 (same typo repeated in appendix notes A2, A3, A5, A10). Note also writes beta_1w on both spline terms in Tables 1-2/A8-A9. Presentation only.",
    png="07_pdf_checks/glm/paper_p15.png; 07_pdf_checks/glm/paper_p17.png; 07_pdf_checks/glm/paper_p22.png")
print("logged")
