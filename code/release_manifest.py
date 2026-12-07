"""Release files: INPUT_MANIFEST.csv, SHA256SUMS, requirements.txt, stata_packages.txt.
README.md and RUN_ORDER.md are written by hand next to them."""
import glob, hashlib, os, sys
import importlib.metadata as md
import pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
R = "D:/Giorcelli_Audit/"


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


INPUTS = [
 ("27_independent_exposure/thor_raw/THOR_WWII_DATA_CLEAN.csv", "USAF THOR, WWII missions", "https://github.com/dlozeve/ww2-bombings", "public copy, redistributable with attribution"),
 ("27_independent_exposure/istat_geo/Limiti1991.zip", "ISTAT administrative boundaries 1991", "https://www.istat.it/storage/cartografia/confini_amministrativi/non_generalizzati/Limiti1991.zip", "public, ISTAT terms"),
 ("27_independent_exposure/istat_cpa1991/dati-cpa_1991.zip", "ISTAT 1991 census by census section", "https://www.istat.it/storage/cartografia/variabili-censuarie/dati-cpa_1991.zip", "public, ISTAT terms"),
 ("27_independent_exposure/istat_pop1936/Pop_res_cens_1861_1991.pdf", "ISTAT, Popolazione residente dei comuni 1861-1991", "https://ebiblio.istat.it/digibib/Censimenti%20popolazione/Censimentipopolazioneresidentedal1861/RML0050288Pop_res_cens_1861_1991.pdf", "public scan"),
 ("27_independent_exposure/istat/comuni.csv", "ISTAT list of municipalities", "https://www.istat.it/storage/codici-unita-amministrative/Elenco-comuni-italiani.csv", "public"),
 ("downloads/site/papers/giorcelli_moser_copyright_creativity.pdf", "Giorcelli and Moser (2020), published JPE article, source of the digitised Figure 3 (PDF p. 24)", "https://doi.org/10.1086/710534", "not redistributed"),
 ("downloads/site/papers/giorcelli_moser_defund.pdf", "Giorcelli and Moser, (De)Funding the Arts, archived copy", "https://web.archive.org/web/20260302171819/http://www.giorcellimichela.com/uploads/8/3/7/0/83709646/giorcelli_moser_defund.pdf", "not redistributed; link only"),
]
rows = []
for p, what, url, status in INPUTS:
    f = R + p
    rows.append(dict(file=p, description=what, url=url, redistribution=status, bytes=os.path.getsize(f) if os.path.exists(f) else None, sha256=sha(f) if os.path.exists(f) else "missing"))
for log in ["27_independent_exposure/marshall/download_log.csv", "22_sino_checks/sources_output/SOURCES.csv", "26_culture_ngram/retrieval_manifest.csv"]:
    if os.path.exists(R + log):
        rows.append(dict(file=log, description="per-file download log with URL, date and SHA-256 (see inside)", url="", redistribution="log", bytes=os.path.getsize(R + log), sha256=sha(R + log)))
rows.append(dict(file="06_FD/, 01_AER2019/, 05_Opera/, downloads/pkg_*", description="authors' replication packages (openICPSR, journal sites)", url="see the data availability statement of each paper", redistribution="not redistributed; obtain from the journals", bytes=None, sha256=""))
pd.DataFrame(rows).to_csv(R + "INPUT_MANIFEST.csv", index=False)
OUT = ["findings_ledger.csv", "findings_ledger_metadata.csv", "24_github_doc/audit_documentation.pdf", "24_github_doc/audit_documentation.tex", "24_github_doc/findings_ledger.pdf",
       "24_github_doc/tables/matrix_cells.csv", "24_github_doc/tables/sd_bounds_cells.csv", "27_independent_exposure/PLAN.md", "INPUT_MANIFEST.csv", "README.md", "RUN_ORDER.md",
       "17_opera_reconstruction/round7_dynamics/figure3_published_vs_series.csv", "17_opera_reconstruction/round7_dynamics/figure3_match_summary.csv",
       "17_opera_reconstruction/round7_dynamics/figure3_reproduction.csv", "17_opera_reconstruction/round7_dynamics/fig3_raster/figure3_embedded.png",
       "22_sino_checks/T2_output_units_cumulative.csv", "22_sino_checks/national_steel_verified.csv"] + sorted(
       os.path.relpath(f, R).replace("\\", "/") for f in glob.glob(R + "code/*.py") + glob.glob(R + "code/*.do"))
with open(R + "SHA256SUMS", "w", encoding="utf-8") as f:
    for p in OUT:
        if os.path.exists(R + p):
            f.write(f"{sha(R + p)}  {p}\n")
pk = ["numpy", "pandas", "scipy", "statsmodels", "matplotlib", "geopandas", "shapely", "pyproj", "PyMuPDF", "Pillow", "xlrd"]
with open(R + "requirements.txt", "w", encoding="utf-8") as f:
    f.write(f"# Python {sys.version.split()[0]}\n")
    for p in pk:
        try:
            f.write(f"{p}=={md.version(p)}\n")
        except Exception:
            f.write(f"# {p}: not found under this name\n")
open(R + "stata_packages.txt", "w", encoding="utf-8").write("Stata 17 (MP or SE), run in batch mode.\nUser-written packages: reghdfe, ftools, ivreghdfe, ivreg2, ranktest, boottest.\n")
print(len(rows), "inputs |", len(OUT), "files hashed")
