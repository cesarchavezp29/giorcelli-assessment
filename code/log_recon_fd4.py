"""Ledger row for the regional wild cluster bootstrap of the FD reconstructed variants. Numbers from wcr/wcr_results.csv."""
import sys
import pandas as pd
sys.path.insert(0, "D:/Giorcelli_Audit/code")
from checks import log_finding
W = pd.read_csv("D:/Giorcelli_Audit/27_independent_exposure/wcr/wcr_results.csv").set_index("case")
nm = {"v0": "package layers", "v1": "C1 (B) published pairs, layers rebuilt", "v18": "C3 (B) rebuilt matching, published covariates", "v7": "C2 (B) rebuilt matching, reduced covariates", "v21": "C5 (B) fully official design"}
parts = []
for v, lab in nm.items():
    parts.append(f"{lab}: revenue {W.loc[v+'_rev','b']:.2f}, p {W.loc[v+'_rev','p_wcr']:.3f}; nursery {W.loc[v+'_nursery','b']:.2f}, p {W.loc[v+'_nursery','p_wcr']:.3f}; "
                 f"women 2001 {W.loc[v+'_women2001','b']:.2f}, p {W.loc[v+'_women2001','p_wcr']:.3f}; 2011 {W.loc[v+'_women2011','b']:.2f}, p {W.loc[v+'_women2011','p_wcr']:.3f}")
log_finding({"paper": "EJ2023_FD", "id": "RECON-fd-regional-bootstrap", "category": "4",
    "location": "EJ 2023 Table 5 and Figure 3, published and rebuilt treatments, inference with 20 regional clusters",
    "printed": "standard errors clustered by municipality",
    "calculation": "Wild cluster restricted bootstrap by region, Webb weights, null imposed, bootstrap outcome re-projected on all fixed effects and nuisance regressors in every draw, 99,999 draws, three seeds "
                   "(code/indep_exposure_fd_wcr.do and .py; same algebra as the implementation validated earlier, whose package-layer revenue p of 0.023 is reproduced here)",
    "result": "Coefficient and bootstrap p-value. " + ". ".join(parts) + f". Package flag as target with rebuilt matching (C4u): revenue p {W.loc['v28_rev','p_wcr']:.3f}, nursery p {W.loc['v28_nursery','p_wcr']:.3f}, women 2001 p {W.loc['v28_women2001','p_wcr']:.3f}, 2011 p {W.loc['v28_women2011','p_wcr']:.3f}. Package layers, nursery pupils per 100 children under three in 1991: {W.loc['v0_nurseryrate','b']:.2f}, p {W.loc['v0_nurseryrate','p_wcr']:.3f}; pupil count with log 1936 population x year: {W.loc['v0_nurserycount36','b']:.2f}, p {W.loc['v0_nurserycount36','p_wcr']:.3f}. Local-tax revenue stays below 5% with the published pairs and with both rematchings inside the package universe, not in the fully official design. "
              "Nursery pupils stay below 1% with the published pairs and the published covariates, not otherwise. Women in the labour force is not significant under regional inference in any design, including the published one",
    "innocent_explanation": "twenty clusters give little power", "resolving_evidence": "n/a"})
print("logged 1")
