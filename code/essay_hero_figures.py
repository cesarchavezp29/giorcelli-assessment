"""Two candidate lead images for the essay (prototypes, not in the technical PDF).
(1) hero_thor_map.png: every THOR mission over Italy after 3 September 1943, sized by tonnage, on the 1991 municipal
    boundaries, with municipalities coloured by agreement between the package and the reconstruction.
(2) hero_prodfn_tables.png: Table C.1 of the first NBER version of the Sino-Soviet paper next to Table B2 of the TWI
    supplement, standard errors and coefficients shaded by whether they coincide position by position."""
import sys, glob, csv
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Patch
from matplotlib.lines import Line2D
ROOT = "D:/Giorcelli_Audit/"
OUT = ROOT + "16_essay/fig/"
plt.rcParams.update({"font.family": "Georgia", "font.size": 11})
PAPER, INK, NAVY, RUST, OCHRE, GREY = "#faf6ee", "#2b2b2b", "#1f3a5f", "#b5482a", "#d9a441", "#b8b2a6"

def thor_map():
    import geopandas as gpd
    shp = glob.glob(ROOT + "27_independent_exposure/istat_geo/x/**/*.shp", recursive=True)
    com = [f for f in shp if "com" in f.lower()]
    g = gpd.read_file(com[0] if com else shp[0])
    code = [c for c in g.columns if c.upper() in ("PRO_COM", "PRO_COM_T", "PROCOM")][0]
    g["pc"] = pd.to_numeric(g[code], errors="coerce")
    c = pd.read_csv(ROOT + "27_independent_exposure/v3_compare_municipal_0903_B.csv")
    xw = pd.read_csv(ROOT + "27_independent_exposure/v3_crosswalk_1991_to_package.csv")
    print("crosswalk columns", list(xw.columns)[:6], "| shp", len(g), g.crs)
    m = pd.read_csv(ROOT + "27_independent_exposure/v3_missions.csv", parse_dates=["date"])
    m = m[(m.date > "1943-09-03") & m.LATITUDE.notna() & m.LONGITUDE.notna() & (m.tons > 0)]
    pts = gpd.GeoDataFrame(m, geometry=gpd.points_from_xy(m.LONGITUDE, m.LATITUDE), crs=4326).to_crs(g.crs)
    fig, ax = plt.subplots(figsize=(8.2, 10), facecolor=PAPER)
    ax.set_facecolor(PAPER)
    g.plot(ax=ax, color="#efe8d8", edgecolor="#d8cfbb", linewidth=0.08)
    sz = 1.2 + 2.2 * np.sqrt(pts.tons.clip(upper=600))
    ax.scatter(pts.geometry.x, pts.geometry.y, s=sz, color=RUST, alpha=0.16, linewidths=0)
    ax.set_axis_off()
    x0, x1 = ax.get_xlim(); y0, y1 = ax.get_ylim()
    ax.text(x0 + 0.50 * (x1 - x0), y1 - 0.03 * (y1 - y0), "Every bombing mission over Italy\nafter the armistice", fontsize=19, color=INK, va="top", ha="left", linespacing=1.15)
    ax.text(x0 + 0.50 * (x1 - x0), y1 - 0.135 * (y1 - y0),
            f"{len(pts):,} mission records from the US Air Force\nTHOR file, 3 September 1943 to May 1945.\nEach dot is one mission, sized by tonnage.\n\nRebuilt total: 329,855 tons\nReplication package: 327,689 tons",
            fontsize=10.5, color="#555", va="top", ha="left", linespacing=1.45)
    fig.savefig(OUT + "hero_thor_map.png", dpi=200, bbox_inches="tight", facecolor=PAPER)
    print("map saved", len(pts))

def prodfn():
    d = pd.read_csv(ROOT + "22_sino_checks/prodfn_table_compare.csv", dtype=str).fillna("")
    secs = list(dict.fromkeys(zip(d.sino_sector, d.twi_sector)))
    meth = ["GNR", "LP", "OP", "OLS"]
    fig, axes = plt.subplots(1, 2, figsize=(13, 7.6), facecolor=PAPER)
    for ax, side, title, sub in [(axes[0], "sino", "Chinese plants, 1950s", "Giorcelli and Li, NBER WP 29455 (first version, 2021), Table C.1"),
                                 (axes[1], "twi", "US war contractors, 1940s", "Bianchi and Giorcelli, JPE 2022, supplement Table B2")]:
        ax.set_facecolor(PAPER); ax.set_xlim(-2.6, 12.2); ax.set_ylim(-0.6, 17.2); ax.invert_yaxis(); ax.set_axis_off()
        ax.text(-2.5, -1.9, title, fontsize=16, color=INK, va="bottom"); ax.text(-2.5, -1.25, sub, fontsize=9.5, color="#666", va="bottom")
        for band in range(2):
            y0 = band * 9
            for k in range(4):
                si = band * 4 + k; name = secs[si][0 if side == "sino" else 1]
                ax.text(k * 3 + 1.5, y0 - 0.05, name.split(".", 1)[1].strip(), ha="center", va="bottom", fontsize=9.5, color=INK, fontweight="bold")
                for r, mt in enumerate(meth):
                    if k == 0: ax.text(-0.35, y0 + r * 2 + 0.55, mt, ha="right", va="center", fontsize=9.5, color="#555")
                    for j, co in enumerate("lkm"):
                        row = d[(d.sino_sector == secs[si][0]) & (d.method == mt) & (d.coef == "beta_" + co)].iloc[0]
                        x = k * 3 + j
                        veq, seq = row.value_equal == "1", row.se_equal == "1"
                        ax.add_patch(Rectangle((x + 0.04, y0 + r * 2 + 0.08), 0.92, 0.84, color=OCHRE if veq else "#f1ead9", lw=0))
                        ax.add_patch(Rectangle((x + 0.04, y0 + r * 2 + 1.0), 0.92, 0.84, color=RUST if seq else "#f1ead9", lw=0))
                        ax.text(x + 0.5, y0 + r * 2 + 0.5, row[side + "_value"], ha="center", va="center", fontsize=8.6, color=INK)
                        ax.text(x + 0.5, y0 + r * 2 + 1.42, "(" + row[side + "_se"] + ")", ha="center", va="center", fontsize=8.6, color="white" if seq else INK)
    fig.legend(handles=[Patch(color=RUST, label="standard error identical in the two tables (96 of 96)"), Patch(color=OCHRE, label="coefficient identical (26 of 96)"), Patch(color="#f1ead9", label="different")],
               loc="lower center", ncol=3, frameon=False, fontsize=10.5, bbox_to_anchor=(0.5, 0.01))
    fig.subplots_adjust(top=0.84, bottom=0.08, left=0.02, right=0.99, wspace=0.03)
    fig.savefig(OUT + "hero_prodfn_tables.png", dpi=200, facecolor=PAPER)
    print("tables saved")

if __name__ == "__main__":
    prodfn()
    thor_map()
