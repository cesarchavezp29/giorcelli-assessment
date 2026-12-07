"""Sino-Soviet (RES 2026) Table 2 crude steel vs national output read on original pages, 2026-12-06.

Supersedes the national benchmark of log_sino_table2_units.py (same ledger id). National figures below were read on the
page itself (scan image or the official NBS table), each twice (OCR text or parsed table, then the image or raw cells).
Writes 22_sino_checks/national_steel_verified.csv, T2_output_units_verified.csv, sources_output/SOURCES.csv and the ledger.
"""
import os, sys, hashlib, io
import pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from checks import log_finding

R = os.environ.get("AUDIT_ROOT", "D:/Giorcelli_Audit") + "/"
S = R + "22_sino_checks/"
SRC = S + "sources_output/"
SHORT = 0.90718474  # metric tons per short ton
DATE = "2026-12-06"


def sha(f):
    return hashlib.sha256(open(SRC + f, "rb").read()).hexdigest()


sources = [
    dict(key="TGY1960", file="tgy1960.pdf", url="https://archive.org/download/dli.ernet.51833/51833-Ten%20Great%20Years%20%281960%29.pdf",
         what="State Statistical Bureau, Ten Great Years (Peking: Foreign Languages Press, 1960), scan, printed p. 95 = PDF page 142, "
              "table 'Increase in the output of major products', Steel (thousand tons)"),
    dict(key="TGY1960", file="tgy1960_djvu.txt", url="https://archive.org/download/dli.ernet.51833/51833-Ten%20Great%20Years%20%281960%29_djvu.txt",
         what="OCR text of the same scan"),
    dict(key="TGY1960", file="tgy1960_pdfpage142_printed_p95.png", url="rendered locally from tgy1960.pdf", what="image of printed p. 95"),
    dict(key="NBS2001", file="nbs_yb2001_m1322c.htm", url="https://www.stats.gov.cn/sj/ndsj/2001c/m1322c.htm",
         what="NBS, China Statistical Yearbook 2001, table 13-22 'Output of major industrial products', columns pig iron, steel, finished steel (10,000 tons)"),
    dict(key="USBM1962", file="usbm_my1962_v1_leaf710.jpg",
         url="https://archive.org/download/pub_usgov-minerals-yearbook_1962_1/page/n710_w1400.jpg",
         what="US Bureau of Mines, Minerals Yearbook 1962 vol. I, p. 703, table 18 'World production of steel ingots and castings by countries' (thousand short tons)"),
    dict(key="USBM1962", file="usbm_my1962_v1_djvu.txt",
         url="https://archive.org/download/pub_usgov-minerals-yearbook_1962_1/Minerals_Yearbook_US_1962_v1_djvu.txt", what="OCR text of the same volume"),
]
for s in sources:
    s.update(date=DATE, user_agent="research-client", sha256=sha(s["file"]))
failed = [
    dict(key="CORE", file="", url="https://core.ac.uk/download/232707203.pdf", what="1974 reprint of Ten Great Years: HTTP 403, nothing kept", date=DATE,
         user_agent="research-client", sha256=""),
    dict(key="UW", file="", url="https://search.library.wisc.edu/digital/ABZGHCTAHGCYHK8P/text/A3ISE5TOQWE2SQ85",
         what="UW Madison Minerals Yearbook 1963 page: HTTP 200 but 'browser not allowed', no content, nothing kept", date=DATE, user_agent="research-client", sha256=""),
    dict(key="UW", file="", url="https://search.library.wisc.edu/digital/ASZDXFRGTEMYGN8E/text/AXY6K4F42VIOE48T",
         what="UW Madison Minerals Yearbook page: same block, nothing kept", date=DATE, user_agent="research-client", sha256=""),
    dict(key="NBS", file="", url="https://www.stats.gov.cn/sj/ndsj/2001c/m1322e.htm", what="English version of table 13-22: HTTP 404", date=DATE,
         user_agent="research-client", sha256=""),
    dict(key="CIA", file="", url="https://www.cia.gov/readingroom/document/cia-rdp79r01141a002200050001-0",
         what="CIA reading room document: redirected to the reading room home page, no document", date=DATE, user_agent="research-client", sha256=""),
]
pd.DataFrame(sources + failed).to_csv(SRC + "SOURCES.csv", index=False)

# --- national crude steel, as read on the page ---
tgy = {1949: 158, 1950: 606, 1951: 896, 1952: 1349, 1953: 1774, 1954: 2225, 1955: 2853, 1956: 4465, 1957: 5350, 1958: 11080}   # thousand tons
tgy_1958_excl_indigenous = 8000
tgy_pig_1957 = 5936                                                                                                          # thousand tons
usbm = {1958: 8820, 1959: 14720, 1960: 20340, 1961: 15000, 1962: 13000}                                                       # thousand short tons
usbm_world_1960 = 381200
# NBS table parsed again here from the saved official page, not typed
t = pd.read_html(io.StringIO(open(SRC + "nbs_yb2001_m1322c.htm", "rb").read().decode("gb18030", "replace")))[0]
hdr = {j: str(t.iloc[2, j]).replace(" ", "") for j in range(t.shape[1])}
col = {v: k for k, v in hdr.items()}
assert str(t.iloc[4, col["钢"]]) == "(万吨)" and str(t.iloc[4, col["生铁"]]) == "(万吨)" and str(t.iloc[4, col["成品钢材"]]) == "(万吨)"
nb = t[t[0].astype(str).str.fullmatch(r"\d{4}")].set_index(0)
nbs = {int(y): float(nb.loc[y, col["钢"]]) for y in ["1952", "1957", "1962", "1965", "1978"]}                                  # 10,000 tons
nbs_pig_1957, nbs_finished_1957 = float(nb.loc["1957", col["生铁"]]), float(nb.loc["1957", col["成品钢材"]])
assert nbs == {1952: 135.0, 1957: 535.0, 1962: 667.0, 1965: 1223.0, 1978: 3178.0} and nbs_pig_1957 == 594.0 and nbs_finished_1957 == 415.0
assert abs(nbs[1957] * 10 - tgy[1957]) < 1 and abs(nbs[1952] * 10 - tgy[1952]) <= 1, "NBS and Ten Great Years agree for 1952 and 1957"

rows = []
for y, v in tgy.items():
    rows.append(dict(year=y, source="Ten Great Years (1960) p. 95", value=v, unit="thousand tons", mt=v / 1000, note="includes indigenous-method steel" if y == 1958 else ""))
rows.append(dict(year=1958, source="Ten Great Years (1960) p. 95", value=tgy_1958_excl_indigenous, unit="thousand tons", mt=8.0, note="excluding indigenous-method steel"))
for y, v in nbs.items():
    rows.append(dict(year=y, source="NBS China Statistical Yearbook 2001 table 13-22", value=v, unit="10,000 tons", mt=v / 100, note=""))
for y, v in usbm.items():
    rows.append(dict(year=y, source="USBM Minerals Yearbook 1962 vol. I p. 703 table 18", value=v, unit="thousand short tons", mt=v * SHORT / 1000,
                     note="estimate" if y >= 1961 else "from Chinese sources as reported by USBM"))
nat = pd.DataFrame(rows).sort_values(["year", "source"])
nat.to_csv(S + "national_steel_verified.csv", index=False)
print(nat.round(3).to_string(index=False))

# --- plants ---
N = {"know-how": 98, "capital": 91, "none": 115}
steel = {"know-how": 153.49, "capital": 152.82, "none": 154.62}
pig = {"know-how": 96.08, "capital": 101.04, "none": 99.31}
outp = {"know-how": 602.06, "capital": 604.24, "none": 602.85}
tot = lambda d: sum(N[k] * d[k] for k in N)
assert sum(N.values()) == 304
T_steel, T_pig, T_out = tot(steel), tot(pig), tot(outp)
print("sum over 304 plants, printed unit: steel", round(T_steel, 2), "pig iron", round(T_pig, 2), "output", round(T_out, 2))

# benchmark years: t = -1 is plant-specific. Expected arrival of capital has means 1957.08-1957.44 (Table 2) and spans 1954-1963
# (data section), so t = -1 falls in 1953-1962, on average in 1956. Benchmarks: 1956 (mean year), 1957, and the largest national
# figure of 1953-1962 on any source read (1960, USBM), which is the reading most favourable to the table.
bench = {"1956 (Ten Great Years)": tgy[1956] / 1000, "1957 (Ten Great Years, NBS)": tgy[1957] / 1000,
         "1960, highest of 1953-1962 (USBM)": usbm[1960] * SHORT / 1000}
assert max(max(tgy[y] for y in range(1953, 1959)) / 1000, max(usbm.values()) * SHORT / 1000, nbs[1962] / 100) == bench["1960, highest of 1953-1962 (USBM)"]
units = {"million tons (as printed)": 1.0, "10,000 tons (wan dun)": 0.01, "thousand tons": 0.001, "tons": 1e-6}
u = []
for un, f in units.items():
    for bn, nv in bench.items():
        pm = T_steel * f
        u.append(dict(unit_reading=un, plants_crude_steel_Mt=pm, benchmark=bn, national_crude_steel_Mt=nv, ratio_to_national=pm / nv,
                      below_annual_benchmark=pm <= nv))
u = pd.DataFrame(u)
u.to_csv(S + "T2_output_units_verified.csv", index=False)
print(u.to_string(index=False))
g = lambda un, bn: u[(u.unit_reading == un) & (u.benchmark == bn)].ratio_to_national.iloc[0]
b56, b57, b60 = list(bench)
feas = u.groupby("unit_reading").below_annual_benchmark.any()
assert feas.to_dict() == {"million tons (as printed)": False, "10,000 tons (wan dun)": False, "thousand tons": False, "tons": True}
# event time -1 differs by plant (1953-1962), so the conservative limit is national output summed over those calendar years, taking the higher figure where sources differ
nat = pd.read_csv(S.replace("sources_output/", "") + "national_steel_verified.csv") if False else None
cum = sum(tgy[y] for y in range(1953, 1958)) / 1000 + tgy[1958] / 1000 + sum(usbm[y] for y in (1959, 1960, 1961, 1962)) * SHORT / 1000
cumtab = pd.DataFrame([dict(unit_reading=un, plants_crude_steel_Mt=T_steel * f, cumulative_national_1953_1962_Mt=cum, ratio=T_steel * f / cum, below_cumulative_benchmark=T_steel * f <= cum) for un, f in units.items()])
cumtab.to_csv(S + "T2_output_units_cumulative.csv", index=False)
print(cumtab.to_string(index=False))
assert cumtab.set_index("unit_reading").below_cumulative_benchmark.to_dict() == {"million tons (as printed)": False, "10,000 tons (wan dun)": False, "thousand tons": True, "tons": True}
world60 = usbm_world_1960 * SHORT / 1000
stated_unit_feasible = bool(feas["million tons (as printed)"])
category = "1" if not stated_unit_feasible else "4"

log_finding({
    "paper": "RES2026_SinoSoviet", "id": "T2-sino-output-scale", "category": category,
    "location": ("RES 2026 Table 2 p. 19, Panel B 'production and productivity at t = -1' (t = -1 is plant-specific: expected arrival of capital "
                 "1957.08-1957.44 on average, 1954-1963 in range, so t = -1 lies in 1953-1962); row labels '(m tons)', notes: quantities 'in million tons'"),
    "printed": ("per-plant means (know-how / capital / none): Output 602.06 (19.43) / 604.24 (18.67) / 602.85 (23.67); Crude steel 153.49 (13.98) / 152.82 (14.18) / "
                "154.62 (14.23); Pig iron 96.08 / 101.04 / 99.31; N = 98 / 91 / 115"),
    "calculation": (f"External feasibility check (subtype 1B). Group means x group sizes, 304 plants: crude steel {T_steel:,.0f}, pig iron {T_pig:,.0f}, output {T_out:,.0f} "
                    "(printed unit). National crude steel read on original pages on 2026-12-06 (code/log_sino_output_verified.py, files and SHA-256 in "
                    "22_sino_checks/sources_output/SOURCES.csv): State Statistical Bureau, Ten Great Years (Peking 1960) p. 95, scan archive.org dli.ernet.51833, "
                    f"steel in thousand tons 1953 {tgy[1953]:,}, 1954 {tgy[1954]:,}, 1955 {tgy[1955]:,}, 1956 {tgy[1956]:,}, 1957 {tgy[1957]:,}, 1958 {tgy[1958]:,} "
                    f"({tgy_1958_excl_indigenous:,} without indigenous-method steel), pig iron 1957 {tgy_pig_1957:,}. NBS China Statistical Yearbook 2001 table 13-22 "
                    f"(stats.gov.cn/sj/ndsj/2001c/m1322c.htm, official table parsed cell by cell): steel in 10,000 tons 1952 {nbs[1952]:.0f}, 1957 {nbs[1957]:.0f}, "
                    f"1962 {nbs[1962]:.0f}, pig iron 1957 {nbs_pig_1957:.0f}, finished steel 1957 {nbs_finished_1957:.0f}. US Bureau of Mines Minerals Yearbook 1962 vol. I "
                    f"p. 703 table 18 (scan archive.org pub_usgov-minerals-yearbook_1962_1), thousand short tons: China 1958 {usbm[1958]:,}, 1959 {usbm[1959]:,}, "
                    f"1960 {usbm[1960]:,}, 1961 {usbm[1961]:,} (est.), 1962 {usbm[1962]:,} (est.), world 1960 {usbm_world_1960:,}. The two Chinese sources agree for 1952 "
                    "and 1957. Benchmarks: 1956 (mean year of t = -1), 1957, and 1960, the highest national figure of 1953-1962 on any source read "
                    f"({bench[b60]:.2f} Mt). Unit-by-benchmark table in 22_sino_checks/T2_output_units_verified.csv"),
    "result": (f"Verified. As printed (million tons) the 304 plants' crude steel at t = -1 is {T_steel:,.0f} Mt a year: {g('million tons (as printed)', b56):,.0f} times China's 1956 "
               f"output ({bench[b56]:.3f} Mt), {g('million tons (as printed)', b57):,.0f} times 1957 ({bench[b57]:.2f} Mt), {g('million tons (as printed)', b60):,.0f} times the 1960 "
               f"peak ({bench[b60]:.2f} Mt), and {T_steel / world60:,.0f} times world output in 1960 ({world60:.0f} Mt). Read as 10,000 tons (wan dun) it is "
               f"{T_steel * 0.01:,.0f} Mt: {g('10,000 tons (wan dun)', b56):.0f}, {g('10,000 tons (wan dun)', b57):.0f} and {g('10,000 tons (wan dun)', b60):.0f} times the three "
               f"benchmarks. Read as thousand tons it is {T_steel * 0.001:.1f} Mt: {g('thousand tons', b56):.1f}, {g('thousand tons', b57):.1f} and "
               f"{g('thousand tons', b60):.1f} times, so it exceeds national output in every year in which t = -1 can fall. Read as tons it is {T_steel * 1e-6:.4f} Mt: "
               f"{100 * g('tons', b56):.2f}% of 1956 output, {100 * g('tons', b57):.2f}% of 1957, {100 * g('tons', b60):.2f}% of 1960, a feasible reading. The year before the transfer differs by plant, so the total is a sum over calendar years and the conservative limit is national output summed over 1953-1962, about 85 Mt; the printed unit (550 times) and the 10,000-ton reading (5.5 times) exceed it, the thousand-ton reading (46.7 Mt, 0.55) does not, so the intended scaling is unresolved, "
               f"Pig iron under the tons reading: {100 * T_pig / (tgy_pig_1957 * 1000):.2f}% of 1957 "
               f"output. The stated unit is therefore infeasible against the verified national series (category 1, external feasibility, 1B), and the "
               "entry is no longer conditional on an unverified benchmark. A mislabelled unit, if confirmed by the authors, would make it category 5. Independently of "
               f"units, 'Output' is {T_out / T_steel:.1f} times crude steel while national finished steel was {nbs_finished_1957 / nbs[1957]:.2f} of crude steel in 1957 (NBS), "
               "and its coefficient of variation is about 3% across 304 plants"),
    "innocent_explanation": ("a unit or scaling error in the table (values in tons, or rescaled), with Output defined differently from steel products. Under the tons reading the "
                             "plants would be small relative to national output, which the data section would need to explain"),
    "resolving_evidence": ("plant-level data (package holds synthetic data only), the authors' statement of the unit, the enterprise part of the CISA Fifty-Year Compilation "
                           "for Anshan, Benxi, Wuhan, Baotou. Annual official figures for 1959-1961 were read only through the USBM yearbook, not on an NBS page"),
})
print("logged T2-sino-output-scale, category", category)
