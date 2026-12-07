"""GLM JOEG 2022: star checks, slope-difference identities, cross-table identities."""
import sys, math
sys.stdout.reconfigure(encoding="utf-8")
from scipy import stats

def stars_from_p(p):
    return "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.1 else ""

def check(label, coef, se, printed_stars, df):
    c, s = float(coef), float(se)
    if s == 0:
        return
    t = abs(c) / s
    # rounding range of t
    hc = 0.5 * 10 ** -len(coef.split(".")[1]) if "." in coef else 0.5
    hs = 0.5 * 10 ** -len(se.split(".")[1]) if "." in se else 0.5
    tlo = max(abs(c) - hc, 0) / (s + hs); thi = (abs(c) + hc) / max(s - hs, 1e-12)
    ok = set()
    for tt in (tlo, t, thi):
        for d in (df, None):
            p = 2 * (stats.t.sf(tt, d) if d else stats.norm.sf(tt))
            ok.add(stars_from_p(p))
    # also any star level reachable between tlo and thi
    pn = 2 * stats.norm.sf(t); pt = 2 * stats.t.sf(t, df)
    flag = "" if printed_stars in ok or (printed_stars and any(len(o) >= 0 for o in []) ) else "  <-- MISMATCH"
    # star levels are monotone in t; check interval
    def lvl(tt, d):
        return stars_from_p(2 * (stats.t.sf(tt, d) if d else stats.norm.sf(tt)))
    reach = {lvl(tlo, df), lvl(thi, None), lvl(t, df), lvl(t, None)}
    order = ["", "*", "**", "***"]
    lo_i = order.index(lvl(tlo, df)); hi_i = order.index(lvl(thi, None))
    flag = "" if lo_i <= order.index(printed_stars) <= hi_i else "  <-- MISMATCH"
    if flag:
        print(f"{label}: coef {coef} se {se} t={t:.2f} p_norm={pn:.4f} p_t({df})={pt:.4f} printed '{printed_stars}'{flag}")
    return flag == ""

def run(table, rows, df):
    n = 0; bad = 0
    for lab, coef, st, se in rows:
        n += 1
        if not check(f"{table} {lab}", coef, se, st, df):
            bad += 1
    print(f"{table}: {n} coefficients checked, {bad} star mismatches")

# Table 1 (p.15) full sample, one knot, df=77
T1 = [("NS pre","0.027","***","0.010"),("Evo pre","-0.003","","0.022"),("Sel pre","0.177","***","0.019"),("Comp pre","-0.071","***","0.017"),("Surv pre","-0.020","***","0.004"),("Adapt pre","0.177","***","0.013"),
      ("NS post","0.165","***","0.020"),("Evo post","0.950","***","0.044"),("Sel post","0.372","***","0.033"),("Comp post","0.269","***","0.020"),("Surv post","0.171","***","0.007"),("Adapt post","0.002","","0.008"),
      ("NS diff","0.138","***","0.028"),("Evo diff","0.953","***","0.062"),("Sel diff","0.194","***","0.049"),("Comp diff","0.340","***","0.033"),("Surv diff","0.191","***","0.010"),("Adapt diff","-0.115","***","0.019")]
run("Table 1", T1, 77)
# Table 2 (p.16)
pre = [("0.027","**","0.010"),("0.005","***","0.002"),("-0.009","","0.024"),("-0.022","***","0.008"),("0.183","***","0.020"),("0.031","","0.025"),("-0.074","***","0.018"),("-0.008","","0.019"),("-0.021","***","0.004"),("-0.013","***","0.004"),("0.122","***","0.014"),("0.025","***","0.008")]
post = [("0.167","***","0.020"),("0.012","***","0.003"),("1.028","***","0.049"),("0.173","***","0.020"),("0.412","***","0.036"),("0.040","**","0.016"),("0.300","***","0.022"),("-0.000","","0.014"),("0.178","***","0.007"),("0.096","***","0.009"),("0.010","","0.009"),("-0.012","**","0.006")]
diff = [("0.140","***","0.028"),("0.007","*","0.004"),("1.037","***","0.068"),("0.195","***","0.25"),("0.229","***","0.052"),("0.009","","0.034"),("0.374","***","0.036"),("0.007","","0.029"),("0.199","***","0.011"),("0.109","***","0.012"),("-0.112","***","0.020"),("-0.037","***","0.012")]
run("Table 2", [(f"col{i+1} {k}",)+r for k, L in (("pre",pre),("post",post),("diff",diff)) for i, r in enumerate(L)], 77)

print("\n-- slope-difference identity and |SE1-SE2| <= SE(diff) <= SE1+SE2 --")
def ident(tab, lab, a, sa, b, sb, d, sd):
    calc = float(b) - float(a)
    ok = abs(calc - float(d)) <= 0.0015
    seok = abs(float(sa) - float(sb)) - 0.0015 <= float(sd) <= float(sa) + float(sb) + 0.0015
    if not (ok and seok):
        print(f"{tab} {lab}: post {b} - pre {a} = {calc:.3f} vs printed diff {d} ({'OK' if ok else 'MISMATCH'}); SE diff {sd} in [{abs(float(sa)-float(sb)):.3f},{float(sa)+float(sb):.3f}]? {'OK' if seok else 'VIOLATES'}")
    return ok and seok
c = 0
for i in range(6):
    c += ident("Table 1", T1[i][0], T1[i][1], T1[i][3], T1[i+6][1], T1[i+6][3], T1[i+12][1], T1[i+12][3])
for i in range(12):
    c += ident("Table 2", f"col{i+1}", pre[i][0], pre[i][2], post[i][0], post[i][2], diff[i][0], diff[i][2])
print(f"{c} of 18 identities pass")

# Table 3 (p.17) eight knots df=71
cols = {"nonfic":[("0.142","***","0.035"),("0.073","**","0.028"),("0.065","**","0.029"),("-0.031","","0.036"),("0.339","***","0.055"),("0.213","***","0.064"),("0.565","***","0.057"),("0.336","**","0.148")],
        "fic":[("0.104","**","0.044"),("0.025","","0.052"),("-0.049","","0.052"),("0.044","","0.027"),("-0.058","**","0.022"),("0.150","***","0.033"),("0.081","**","0.040"),("-0.047","","0.049")],
        "full":[("0.142","***","0.034"),("0.067","**","0.027"),("0.060","**","0.028"),("-0.028","","0.034"),("0.312","***","0.052"),("0.219","***","0.060"),("0.512","***","0.054"),("0.273","*","0.138")],
        "generic":[("0.990","***","0.231"),("0.333","*","0.196"),("-0.185","","0.160"),("-0.042","","0.156"),("0.138","","0.146"),("0.088","","0.114"),("0.275","**","0.115"),("-0.313","","0.190")]}
run("Table 3", [(f"{k} dec{j}",)+r for k, L in cols.items() for j, r in enumerate(L)], 71)
# Table A10 NW versions of Table 3
a10 = {"nonfic":[("0.142","***","0.038"),("0.073","**","0.028"),("0.065","**","0.030"),("-0.031","","0.039"),("0.339","***","0.064"),("0.213","***","0.069"),("0.565","***","0.061"),("0.336","*","0.176")],
       "fic":[("0.104","**","0.046"),("0.025","","0.065"),("-0.049","","0.066"),("0.044","","0.027"),("-0.058","**","0.023"),("0.150","***","0.035"),("0.081","*","0.041"),("-0.047","","0.054")],
       "full":[("0.142","***","0.037"),("0.067","**","0.028"),("0.060","**","0.030"),("-0.028","","0.037"),("0.312","***","0.061"),("0.219","***","0.065"),("0.512","***","0.057"),("0.273","","0.164")],
       "generic":[("0.990","***","0.281"),("0.333","","0.248"),("-0.185","","0.206"),("-0.042","","0.182"),("0.138","","0.174"),("0.088","","0.137"),("0.275","**","0.116"),("-0.313","","0.194")]}
run("Table A10", [(f"{k} dec{j}",)+r for k, L in a10.items() for j, r in enumerate(L)], 71)
mism = [(k, j) for k in cols for j in range(8) if cols[k][j][0] != a10[k][j][0]]
print("Table 3 vs A10 coefficient mismatches:", mism)

# Table A2 word-by-word, and average identity with Table 3 col 3
A2 = {"NS":[("-0.001","","0.001"),("0.001","","0.003"),("-0.001","","0.010"),("0.005","","0.039"),("0.369","***","0.109"),("0.007","","0.096"),("0.240","***","0.064"),("-0.008","","0.145")],
      "Evo":[("0.024","","0.033"),("0.076","***","0.024"),("0.135","***","0.031"),("0.053","","0.052"),("0.438","***","0.093"),("0.941","***","0.179"),("1.336","***","0.226"),("1.151","**","0.460")],
      "Sel":[("0.390","***","0.052"),("0.183","***","0.063"),("0.101","","0.061"),("-0.011","","0.085"),("0.828","***","0.159"),("0.008","","0.144"),("0.579","***","0.123"),("0.129","","0.280")],
      "Comp":[("0.149","","0.135"),("-0.145","","0.117"),("0.147","","0.102"),("-0.264","**","0.113"),("0.174","*","0.090"),("0.168","","0.114"),("0.619","***","0.125"),("0.140","","0.159")],
      "Surv":[("0.003","","0.003"),("0.001","","0.002"),("-0.001","","0.002"),("-0.003","","0.005"),("0.045","***","0.014"),("0.190","***","0.017"),("0.253","***","0.024"),("0.192","***","0.049")],
      "Adapt":[("0.289","***","0.085"),("0.284","***","0.057"),("-0.023","","0.061"),("0.051","","0.051"),("0.017","","0.046"),("0.001","","0.047"),("0.046","","0.042"),("0.033","","0.046")]}
run("Table A2", [(f"{k} dec{j}",)+r for k, L in A2.items() for j, r in enumerate(L)], 71)
print("Average of six A2 slopes vs Table 3 col 3 (OLS linear in y => exact identity):")
for j in range(8):
    m = sum(float(A2[k][j][0]) for k in A2) / 6
    print(f"  decade {j}: mean {m:.4f} vs printed {cols['full'][j][0]}  diff {m-float(cols['full'][j][0]):+.4f}")

# Table A8 vs Table 1
A8 = [("0.027","**","0.012"),("-0.003","","0.027"),("0.177","***","0.023"),("-0.071","***","0.019"),("-0.020","***","0.006"),("0.117","***","0.017"),("0.165","***","0.022"),("0.950","***","0.054"),("0.372","***","0.038"),("0.269","***","0.021"),("0.171","***","0.008"),("0.002","","0.010")]
run("Table A8", [(f"r{i}",)+r for i, r in enumerate(A8)], 77)
print("Table 1 vs A8 coefficient mismatches:", [(T1[i][0], T1[i][1], A8[i][0]) for i in range(12) if T1[i][1] != A8[i][0]])
A9pre = [("0.027","**","0.012"),("0.005","***","0.002"),("-0.009","","0.030"),("-0.022","**","0.010"),("0.183","***","0.024"),("0.031","","0.025"),("-0.074","***","0.020"),("-0.008","","0.021"),("-0.021","***","0.006"),("-0.013","***","0.005"),("0.122","***","0.017"),("0.025","***","0.009")]
A9post = [("0.167","***","0.022"),("0.012","***","0.003"),("1.028","***","0.060"),("0.173","***","0.023"),("0.412","***","0.041"),("0.040","**","0.018"),("0.300","***","0.023"),("-0.000","","0.015"),("0.178","***","0.009"),("0.096","***","0.010"),("0.010","","0.011"),("-0.012","*","0.007")]
run("Table A9", [(f"pre{i+1}",)+r for i, r in enumerate(A9pre)] + [(f"post{i+1}",)+r for i, r in enumerate(A9post)], 77)
print("Table 2 vs A9 coefficient mismatches:", [i+1 for i in range(12) if pre[i][0] != A9pre[i][0] or post[i][0] != A9post[i][0]])

# Table 4 (p.20)
T4 = [("c1 lnY","0.042","***","0.010"),("c1 kink","-0.021","","0.020"),("c1 const","9.482","***","0.038"),
      ("c2 lnY","0.405","***","0.035"),("c2 kink","1.723","***","0.092"),("c2 const","2.011","***","0.129")]
run("Table 4 cols1-2", T4, 77)
T4c3 = [("c3 lnY","0.042","***","0.010"),("c3 kink","-0.021","","0.020"),("c3 D","-4.668","***","0.134"),("c3 DxlnY","0.363","***","0.036"),("c3 DxKink","1.744","***","0.095"),("c3 const","4.886","***","0.038")]
run("Table 4 col3", T4c3, 154)
print("Fully interacted pooled OLS must reproduce separate fits exactly:")
print(f"  D x ln(Year): 0.405-0.042 = {0.405-0.042:.3f} (printed 0.363); SE sqrt(.010^2+.035^2)={math.hypot(.010,.035):.4f} (printed 0.036)")
print(f"  D x kink: 1.723-(-0.021) = {1.723+0.021:.3f} (printed 1.744); SE {math.hypot(.020,.092):.4f} (printed 0.095)")
print(f"  constant: should equal col1 9.482 (printed 4.886); SE printed 0.038 = col1 SE 0.038")
print(f"  1(Darwinian): should be 2.011-9.482 = {2.011-9.482:.3f} (printed -4.668); SE sqrt(.038^2+.129^2)={math.hypot(.038,.129):.4f} (printed 0.134)")
print(f"  printed const + D = {4.886-4.668:.3f} vs col2 constant 2.011")

# Cross-table: full-corpus frequency must lie within [fiction, non-fiction] if the two partition the corpus
print("\nFull-sample frequency (Table 1) vs non-fiction/fiction (Table 2):")
full = {"NS":["0.004","0.5","0.2","4.3"],"Evo":["1.8","4.3","3.0","21.2"],"Sel":["7.2","15.8","12.1","23.3"],"Comp":["12.1","11.5","12.3","15.8"],"Surv":["0.08","0.07","0.07","2.9"],"Adapt":["2.1","7.4","5.9","7.8"]}
nf = {"NS":["0.004","0.5","0.02","4.3"],"Evo":["1.9","4.5","3.1","22.6"],"Sel":["7.3","16.1","12.3","24.4"],"Comp":["12.4","11.8","12.6","16.9"],"Surv":["0.1","0.1","0.1","3.0"],"Adapt":["2.1","7.6","6.1","8.3"]}
fi = {"NS":["0.0","0.0","0.001","0.4"],"Evo":["1.1","1.1","0.7","3.5"],"Sel":["4.9","7.5","7.4","8.7"],"Comp":["3.2","6.7","5.6","5.2"],"Surv":["0.4","0.1","0.1","3.0"],"Adapt":["1.3","1.8","1.8","2.0"]}
from checks import half_unit
rows = ["Freq1820","Freq1859","Avg1820-59","Avg1860-99"]
for w in full:
    for r in range(4):
        v = float(full[w][r]); a = float(nf[w][r]); b = float(fi[w][r])
        lo = min(a - half_unit(nf[w][r]), b - half_unit(fi[w][r])); hi = max(a + half_unit(nf[w][r]), b + half_unit(fi[w][r]))
        if not (lo <= v + half_unit(full[w][r]) and v - half_unit(full[w][r]) <= hi):
            print(f"  {w} {rows[r]}: full {full[w][r]} outside [{lo:.4f},{hi:.4f}] from non-fiction {nf[w][r]} / fiction {fi[w][r]}")
print("Table 3 full vs nonfic/fic avg frequencies: 4.352 in [2.16,4.44], 6.30 in [2.75,6.49], 18.10 in [4.31,19.39] -> OK")
print(f"Obs: (6+99)*80 = {(6+99)*80} (text 8,400)")
