"""Arithmetic checks for the STEM reform audit (Bianchi and Giorcelli, JEEA 2020).
All inputs are transcribed by hand from ISTAT page images saved under src_istat/.
Run: python -I verify_numbers.py
"""
import sys

sys.stdout.reconfigure(encoding="utf-8")

# ---- First-year university enrolment, ISTAT Annuario Statistico Italiano (ASI),
# table "Studenti iscritti per anno di corso ... per gruppo e corso di laurea", column 1 anno.
# STEM definition that reproduces the paper: scientific group minus pharmacy minus
# chimica e tecnologia farmaceutica, plus engineering biennio (no architecture), plus scienze agrarie.
adm = {
    # AY: (sci group, farmacia, CTF, biennio ing, scienze agrarie, source)
    "1960-61": (6941, 1034, 0, 5676, 639, "ASI 1962 Tav.112 p.117"),
    "1961-62": (7590, 922, 0, 6753, 806, "ASI 1963 Tav.111 p.119"),
    "1962-63": (8708, 972, 0, 7085, 696, "ASI 1964 Tav.106 p.110"),
    "1963-64": (9176, 846, 0, 6786, 657, "ASI 1965 Tav.108 p.121"),
    "1964-65": (9418, 776, 0, 7088, 913, "ASI 1966 Tav.110 p.116"),
    "1965-66": (14928, 991, 0, 12147, 1283, "ASI 1967 Tav.116 p.130"),
    "1967-68": (22275, 1133, 1, 13799, 1757, "ASI 1969 Tav.97 p.99"),
    "1968-69": (23301, 1484, 91, 14991, 1910, "ASI 1970 Tav.98 p.101"),
}
stem = {}
for ay, (sci, far, ctf, bi, agr, src) in adm.items():
    stem[ay] = sci - far - ctf + bi + agr
    print(f"STEM-def {ay}: {sci}-{far}-{ctf}+{bi}+{agr} = {stem[ay]}  [{src}]")
assert stem["1960-61"] == 12222, stem["1960-61"]
assert stem["1968-69"] == 38627, stem["1968-69"]
print("216% check:", round((38627 / 12222 - 1) * 100, 2))

# ---- High-school graduates (abilitati + maturi, all candidates), ASI "C - Esami" sections
# and Annuario statistico dell'istruzione (ASII) Tav.25. Excludes scuole magistrali (3-year)
# and istruzione professionale; licei artistici not available in the pages read.
grads = {
    "1959-60": dict(agr=1609, ind=7142, nau=1341, com=24444, geo=7054, fem=2708, mag=23044, sci=7994, cla=24023),
    "1960-61": dict(agr=1828, ind=8092, nau=1353, com=24957, geo=7751, fem=3138, mag=22734, sci=8274, cla=23680),
    "1961-62": dict(agr=1698, ind=8880, nau=1541, com=26138, geo=7609, fem=3512, mag=22111, sci=8514, cla=23913),
    "1963-64": dict(agr=1631, ind=12575, nau=1492, com=25984, geo=7858, fem=3416, mag=24960, sci=10038, cla=24106),
    "1964-65": dict(agr=1874, ind=16435, nau=1511, com=29143, geo=8873, tur=106, paz=1691, fem=3213, mag=28516, sci=12177, cla=27187),
    "1965-66": dict(tec=73005, mag=31358, acad=42310),
    "1967-68": dict(tec=92241, mag=42869, acad=48513),
}
G = {k: sum(v.values()) for k, v in grads.items()}
for k in G:
    print(f"HS graduates {k}: {G[k]}")

for k in ("1959-60", "1960-61"):
    acad = grads[k]["sci"] + grads[k]["cla"]
    print(f"academic share {k}: {acad}/{G[k]} = {acad / G[k] * 100:.2f}%  industrial share = {grads[k]['ind'] / G[k] * 100:.2f}%  commercial = {grads[k]['com'] / G[k] * 100:.2f}%")
acad_6061_with_sm = 31954 / (G["1960-61"] + 2668)
print(f"academic share 1960-61 incl. scuole magistrali: {acad_6061_with_sm * 100:.2f}%")
print(f"academic share 1967-68: {48513 / G['1967-68'] * 100:.2f}%  industrial 1967-68: {33246 / G['1967-68'] * 100:.2f}%")

# HS enrolment shares 1960-61 (alunni), ASI 1963 Tav.103-106
enr = dict(sci=62122, cla=147243, agr=11597, ind=90068, nau=9341, com=153381, geo=44430, fem=17099, mag=106460)
E = sum(enr.values())
print(f"HS enrolment 1960-61 total {E}: academic {(enr['sci'] + enr['cla']) / E * 100:.2f}%, industrial {enr['ind'] / E * 100:.2f}%, commercial {enr['com'] / E * 100:.2f}%")

# ---- Paper Figure A.3 bar heights (pixel-measured at 400 dpi; 0.05 = 188.1 px)
A = {1960: .1098, 1961: .1215, 1963: .1364, 1964: .1284, 1965: .1855, 1966: .2044, 1967: .1925, 1968: .1823}
B = {1963: .0167, 1964: .0194, 1965: .0675, 1966: .0755, 1967: .0893, 1968: .0750}
ay = {1960: "1960-61", 1961: "1961-62", 1963: "1963-64", 1964: "1964-65", 1965: "1965-66", 1967: "1967-68", 1968: "1968-69"}
print("\nImplied denominators (paper STEM-def numerator / paper share) vs ISTAT graduates")
for y in (1960, 1961, 1963, 1964, 1965, 1967, 1968):
    imp = stem[ay[y]] / A[y]
    same = G.get(ay[y])
    print(f"  {y}: implied {imp:,.0f}; ISTAT grads same school year {same if same else 'n/a'}" + (f" ratio {imp / same:.3f}" if same else ""))
print("  1960 with text value 11.1%:", round(12222 / 0.111))
print("  1964 with text value 12.9%:", round(stem['1964-65'] / 0.129), " 1965 with 18.6%:", round(stem['1965-66'] / 0.186))

# Cohort-aligned shares (freshmen in AY t/t+1 over graduates of school year t-1/t)
print("\nCohort-aligned STEM shares")
for a, g in (("1960-61", "1959-60"), ("1961-62", "1960-61"), ("1962-63", "1961-62"), ("1964-65", "1963-64"), ("1965-66", "1964-65"), ("1968-69", "1967-68")):
    print(f"  {a}: {stem[a]}/{G[g]} = {stem[a] / G[g] * 100:.2f}%")

# ---- Industrial-diploma freshmen in STEM, ISTAT by diploma presented
# 1964-65 from ASI 1966 Tav.111 (student-form survey, groups only): sci+ing columns.
# 1966-67, 1967-68, 1968-69 from ASII 1968 Tav.192, ASII 1969 Tav.192, ASII 1970 Tav.189 (administrative).
ind = {
    "1964-65": dict(ind=959 + 424, nau=105 + 31, geo=277 + 345 + 163, tot=None),
    "1966-67": dict(ind=4525 + 3449 + 0, nau=247 + 158, geo=1902 + 2024 + 478, tot=18324 - 996 + 12083 + 1329),
    "1967-68": dict(ind=6788 + 4971 + 39, nau=345 + 158, geo=2375 + 2132 + 721, tot=21924 - 1133 - 58 + 13267 + 1757),
    "1968-69": dict(ind=6255 + 4832 + 0, nau=244 + 108, geo=1949 + 2114 + 566, tot=22097 - 1397 - 90 + 13889 + 1654),
}
print("\nIndustrial share of STEM freshmen (denominator-free test)")
paper_ratio = {"1964-65": B[1964] / A[1964], "1966-67": B[1966] / A[1966], "1967-68": B[1967] / A[1967], "1968-69": B[1968] / A[1968]}
for k, v in ind.items():
    tot_iscr = stem.get(k)
    pooled = v["ind"] + v["nau"] + v["geo"]
    line = f"  {k}: paper B/A = {paper_ratio[k]:.3f}; ISTAT industrial {v['ind']}, ind+naut+geom {pooled}"
    if v["tot"]:
        line += f"; over immatricolati STEM-def {v['tot']}: ind {v['ind'] / v['tot']:.3f}, pooled {pooled / v['tot']:.3f}"
    if tot_iscr:
        line += f"; over iscritti STEM-def {tot_iscr}: ind {v['ind'] / tot_iscr:.3f}, pooled {pooled / tot_iscr:.3f}"
    print(line)
survey_cov = (7914 + 7767) / (9418 + 8833)
print(f"  1964-65 survey coverage sci+ing survey/admin = {survey_cov:.3f}; coverage-adjusted industrial = {1383 / survey_cov:.0f}")
print(f"  1964-65 paper implied industrial count = {B[1964] * stem['1964-65'] / A[1964]:.0f} (text 2% x implied denominator {stem['1964-65'] / 0.129:.0f} = {0.02 * stem['1964-65'] / 0.129:.0f})")
for y, k in ((1967, "1967-68"), (1968, "1968-69")):
    print(f"  {y}: paper implied industrial count = {B[y] / A[y] * stem[k]:.0f} vs ISTAT industrial {ind[k]['ind']} (ratio {B[y] / A[y] * stem[k] / ind[k]['ind']:.2f})")
print(f"  industrial STEM freshmen 1964-65 / industrial graduates 1963-64 = 1383/12575 = {1383 / 12575 * 100:.1f}%")
print(f"  industrial STEM freshmen 1968-69 / industrial graduates 1967-68 = 11087/33246 = {11087 / 33246 * 100:.1f}%")
print(f"  STEM-def growth 1964-65 -> 1965-66: {(stem['1965-66'] / stem['1964-65'] - 1) * 100:.1f}%;  1960-61 -> 1964-65: {(stem['1964-65'] / stem['1960-61'] - 1) * 100:.1f}%")
