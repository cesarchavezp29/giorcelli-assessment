"""Tables for the GitHub documentation PDF: category counts by paper and the full findings ledger (24_github_doc/tables)."""
import os
import sys
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
R = "D:/Giorcelli_Audit/"
T = R + "24_github_doc/tables/"
os.makedirs(T, exist_ok=True)
L = pd.read_csv(R + "findings_ledger.csv", keep_default_na=False, dtype=str)
L = L[L.category != "SUPERSEDED"]
SCOPE = [("AER2019", r"AER 2019, management and technology transfers"),
         ("WP2024_ESMWT", r"Business school education (ESMWT), QJE R\&R"),
         ("JPE2022_TWI", r"Training Within Industry, JPE 2022"),
         ("JPE2020_Opera", r"Copyright and opera, JPE 2020"),
         ("JEEA2020_STEM", r"STEM degrees, JEEA 2020"),
         ("EJ2023_FD", r"Fiscal decentralization, EJ 2023"),
         ("JEH2023_Marshall", r"Reconstruction aid, JEH 2023"),
         ("JoEG2022_Culture", r"Science and culture, JoEG 2022"),
         ("RES2026_SinoSoviet", r"Sino-Soviet transfers, RES 2026"),
         ("MS2024_ClosingGap", r"Closing the productivity gap, Manchester School 2024"),
         ("WP_DefundArts", r"(De)Funding the arts, working paper")]
ADDED = []
OTHER = [("WP_FaithInterrupted", r"Faith interrupted, working paper"), ("WP_POW_Australia", r"Prisoners of war in Australia, working paper"),
         ("RP2021_LPG", r"Lean production, Research Policy 2021"), ("WP_CivilianVictimization", r"Civilian victimization, working paper"),
         ("AERPP2024_AmericanWay", r"Creating the American way, AER P\&P 2024"), ("JEH2018_Summary", r"Dissertation summary, JEH 2018"),
         ("WP_LeanProduction", r"Lean production, working paper")]
REPL = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_",
        "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}


def esc(s):
    return "".join(REPL.get(ch, ch) for ch in s)


cats = ["1", "2", "3", "4", "5", "NULL_RESULT"]
rows = []
for p, name in SCOPE:
    g = L[L.paper == p]
    rows.append(name + " & " + " & ".join(str((g.category == c).sum()) for c in cats) + f" & {len(g)} " + r"\\")
tot = L[L.paper.isin([p for p, _ in SCOPE])]
rows.append(r"\midrule" + "\nEleven papers of the audit & " + " & ".join(str((tot.category == c).sum()) for c in cats) + f" & {len(tot)} " + r"\\")
for block, lab in [(OTHER, "Seven other papers, partial checks")]:
    rows.append(r"\midrule")
    for p, name in block:
        g = L[L.paper == p]
        rows.append(name + " & " + " & ".join(str((g.category == c).sum()) for c in cats) + f" & {len(g)} " + r"\\")
    g = L[L.paper.isin([p for p, _ in block])]
    rows.append(r"\midrule" + "\n" + lab + " & " + " & ".join(str((g.category == c).sum()) for c in cats) + f" & {len(g)} " + r"\\")
known = [p for p, _ in SCOPE + ADDED + OTHER]
assert set(L.paper) <= set(known), set(L.paper) - set(known)
rows.append(r"\midrule" + "\nAll papers & " + " & ".join(str((L.category == c).sum()) for c in cats) + f" & {len(L)} " + r"\\")
TAB = (r"\begin{tabular}{@{}lccccccc@{}}" + "\n" + r"\toprule" + "\n"
       + r"Paper & Cat.\ 1 & Cat.\ 2 & Cat.\ 3 & Cat.\ 4 & Cat.\ 5 & Null & Total \\" + "\n" + r"\midrule" + "\n"
       + "\n".join(rows) + "\n" + r"\bottomrule" + "\n" + r"\end{tabular}" + "\n")
open(T + "counts.tex", "w", encoding="utf-8").write(TAB)

CATNAME = {"1": "1", "2": "2", "3": "3", "4": "4", "5": "5", "NULL_RESULT": "Null"}


def block(df):
    out = []
    for _, r in df.iterrows():
        txt = (r"\textit{Location.} " + esc(r.location) + r" \textit{Printed.} " + esc(r.printed)
               + r" \textit{Result.} " + esc(r.result))
        if r.innocent_explanation:
            txt += r" \textit{Innocent explanation.} " + esc(r.innocent_explanation)
        if r.resolving_evidence:
            txt += r" \textit{Resolving evidence.} " + esc(r.resolving_evidence)
        out.append(r"\texttt{\scriptsize " + esc(r.id) + "} & " + CATNAME.get(r.category, esc(r.category)) + " & " + txt + r" \\[3pt]")
    return "\n".join(out)


HEAD = "\n".join([r"\begin{longtable}{@{}p{0.22\textwidth}p{0.05\textwidth}p{0.68\textwidth}@{}}",
                  r"\toprule", r"Id & Cat. & Entry \\", r"\midrule", r"\endfirsthead",
                  r"\toprule", r"Id & Cat. & Entry \\", r"\midrule", r"\endhead",
                  r"\bottomrule", r"\endfoot", ""])
parts = []
for p, name in SCOPE:
    parts.append(r"\subsection*{" + name + "}\n{\\footnotesize\n" + HEAD + block(L[L.paper == p]) + "\n" + r"\end{longtable}}" + "\n")
for p, name in ADDED:
    parts.append(r"\subsection*{" + name + " (added after public reports)}\n{\\footnotesize\n" + HEAD + block(L[L.paper == p]) + "\n" + r"\end{longtable}}" + "\n")
rest = L[L.paper.isin([p for p, _ in OTHER])]
parts.append(r"\subsection*{Other papers, partial checks}" + "\n{\\footnotesize\n" + HEAD + block(rest) + "\n" + r"\end{longtable}}" + "\n")
open(T + "ledger.tex", "w", encoding="utf-8").write("\n".join(parts))
print(TAB)
print(len(L), "rows written,", len(rest), "in other papers")
