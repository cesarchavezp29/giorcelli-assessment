"""PLAN.md addendum 4: re-identify the package's matching sample, test whether its stated matching returns the published pairs
(R1), and run the frozen protocol with the published covariates (C3 THOR targets, C4 package flag). No outcome is read."""
import sys
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.optimize import linear_sum_assignment

sys.stdout.reconfigure(encoding="utf-8")
R = "D:/Giorcelli_Audit/"
O = R + "27_independent_exposure/"
d = pd.read_stata(R + "06_FD/work/data/matching_sample.dta", convert_categoricals=False).reset_index().rename(columns={"index": "row"})
c = pd.read_stata(R + "06_FD/work/data/census_8mila.dta", convert_categoricals=False)
c = c[c.year == 1991].copy()
c["pro_com"] = c.pro_com.astype(int)
I = pd.read_csv(O + "istat1991_municipalities.csv")
XW = pd.read_csv(O + "v3_crosswalk_1991_to_package.csv")
area = XW.merge(I[["pro_com", "area_km2"]], on="pro_com").groupby("pkg_code").area_km2.sum()
c["area"] = c.pro_com.map(area)
regcols = [f"regd{i}" for i in range(1, 21)]
d["reg"] = d[regcols].to_numpy().argmax(1) + 1
d["pop"] = (d.pop_1000 * 1000).round()
# region dummies are numbered in an unknown order: learn the mapping from unique population links
k = c[["pro_com", "pop_residente", "bombed_after_arm", "cod_reg", "area"]].rename(columns={"pop_residente": "pop"})
m = d.merge(k, on=["pop", "bombed_after_arm"], how="left")
n = m.groupby("row").pro_com.transform("nunique")
regmap = m[n == 1].groupby("reg").cod_reg.agg(lambda x: x.value_counts().index[0])
purity = m[n == 1].assign(ok=lambda x: x.cod_reg == x.reg.map(regmap)).ok.mean()
print("region-dummy mapping learned from unique links; share consistent:", round(purity, 4))
m = m[m.cod_reg == m.reg.map(regmap)].copy()
m["da"] = (m.area - m.superficie_census).abs() / m.superficie_census
m = m.sort_values(["row", "da"])
n2 = m.groupby("row").pro_com.transform("nunique")
first = m.drop_duplicates("row")
second = m[m.duplicated("row")].drop_duplicates("row").set_index("row").da
first = first.assign(da2=first.row.map(second))
okk = (n2.loc[first.index] == 1) | ((first.da < 0.05) & ((first.da2.isna()) | (first.da2 > 3 * first.da + 0.02)))
L = first[okk & first.pro_com.notna()].drop_duplicates("pro_com", keep=False)
print("matching-sample rows:", len(d), "| re-identified:", len(L), "| bombed among them:", int(L.bombed_after_arm.sum()))
S = d.merge(L[["row", "pro_com"]], on="row")
S["pro_com"] = S.pro_com.astype(int)
S = S.merge(c[["pro_com", "matched_bomb", "matched_nobomb", "capoluogo", "tonnage_bombs_after_arm", "layer1_matched_bomb", "layer1_matched_nobomb"]], on="pro_com")
print("published targets in re-identified sample:", int(S.matched_bomb.sum()), "of 314 | published controls:", int(S.matched_nobomb.sum()), "of 314",
      "| capitals:", int(S.capoluogo.sum()), "| non-bombed rows in a treated layer:", int(((S.bombed_after_arm == 0) & (S.layer1_matched_bomb == 1)).sum()))
S.to_csv(O + "v4_matching_sample_identified.csv", index=False)

COV = ["pop_1000", "pop_1000_2", "superficie_census", "superficie_2", "densita", "tot_abitazioni", "share_ab_proprieta", "share_sotto_3"]


def score(D, tcol, model):
    D = D.dropna(subset=COV + [tcol]).copy()
    X = D[COV + regcols].astype(float)
    X = X.loc[:, X.std() > 0]
    reg = [x for x in X.columns if x.startswith("regd")]
    bad = [x for x in reg if D.loc[X[x] == 1, tcol].nunique() < 2]
    keep = X[bad].sum(axis=1) == 0 if bad else pd.Series(True, index=X.index)
    D, X = D[keep], X.loc[keep].drop(columns=bad)
    X = X.drop(columns=[r for r in X.columns if r.startswith("regd")][:1])
    X = sm.add_constant(X)
    fit = (sm.Probit if model == "probit" else sm.Logit)(D[tcol], X).fit(disp=0, maxiter=500)
    D["ps"] = fit.predict(X)
    D["lin"] = X @ fit.params
    return D


out, info = [], []
pubT, pubC = set(S[S.matched_bomb == 1].pro_com), set(S[S.matched_nobomb == 1].pro_com)

# ---- R1 exploratory: package probit, nearest neighbour on the propensity score, caliper 0.15, common support
D = score(S, "bombed_after_arm", "probit")
lo, hi = max(D[D.bombed_after_arm == 1].ps.min(), D[D.bombed_after_arm == 0].ps.min()), min(D[D.bombed_after_arm == 1].ps.max(), D[D.bombed_after_arm == 0].ps.max())
for cs in [True, False]:
    for cal in [0.15, None]:
        for repl in [False, True]:
            for order in ["descending", "file"]:
                Dx = D[D.ps.between(lo, hi)] if cs else D
                t = Dx[Dx.bombed_after_arm == 1]; cc = Dx[Dx.bombed_after_arm == 0]
                t = t.sort_values("ps", ascending=False) if order == "descending" else t.sort_values("row")
                used, pairs = set(), []
                cps, cid = cc.ps.to_numpy(), cc.pro_com.to_numpy()
                for pid, ps in zip(t.pro_com, t.ps):
                    dd = np.abs(cps - ps)
                    if not repl and used:
                        dd[list(used)] = np.inf
                    j = int(dd.argmin())
                    if np.isfinite(dd[j]) and (cal is None or dd[j] <= cal):
                        pairs.append((pid, cid[j])); used.add(j)
                T_, C_ = {a for a, _ in pairs}, {b for _, b in pairs}
                info.append(dict(variant=f"R1 probit NN, support={cs}, caliper={cal}, replacement={repl}, order={order}", pairs=len(pairs), distinct_controls=len(C_),
                                 targets_also_published=len(T_ & pubT), controls_also_published=len(C_ & pubC)))
print(pd.DataFrame(info).to_string())
print("published targets on common support:", int(D[D.ps.between(lo, hi) & (D.matched_bomb == 1)].shape[0]), "| published targets' pscore range:",
      round(D[D.matched_bomb == 1].ps.min(), 3), round(D[D.matched_bomb == 1].ps.max(), 3), "| all bombed:", round(D[D.bombed_after_arm == 1].ps.min(), 3), round(D[D.bombed_after_arm == 1].ps.max(), 3))
pd.DataFrame(info).to_csv(O + "v4_R1_reverse_engineering.csv", index=False)

# ---- C3 / C4: frozen protocol with published covariates
A = pd.read_csv(O + "v3_adjacency.csv")
XWs = XW.set_index("pro_com").pkg_code
A["l"] = A.pro_com_left.map(XWs); A["r"] = A.pro_com_right.map(XWs)
A = A[A.rook & (A.l != A.r)].dropna(subset=["l", "r"])
e = pd.concat([A[["l", "r"]], A[["r", "l"]].set_axis(["l", "r"], axis=1)])
NB = e.groupby("l").r.apply(lambda x: set(x.astype(int))).to_dict()
M = pd.read_csv(O + "v3_municipal.csv", dtype={"window": str})
M["pk"] = M.pro_com.map(XWs)
cap = set(c[c.capoluogo == 1].pro_com)


def neigh(Sx):
    o = set()
    for s in Sx:
        o |= NB.get(s, set())
    return o


vinfo = []


def run(name, tcol_series, hit):
    D0 = S.copy()
    D0["t"] = tcol_series.reindex(D0.pro_com).to_numpy()
    D0 = D0[(D0.capoluogo != 1) & D0.t.notna()]
    D = score(D0, "t", "logit")
    lo, hi = max(D[D.t == 1].lin.min(), D[D.t == 0].lin.min()), min(D[D.t == 1].lin.max(), D[D.t == 0].lin.max())
    D = D[D.lin.between(lo, hi)]
    t, cc = D[D.t == 1].sort_values("pro_com"), D[D.t == 0].sort_values("pro_com")
    dist = np.abs(t.lin.to_numpy()[:, None] - cc.lin.to_numpy()[None, :])
    adm = dist <= 0.2 * D.lin.std()
    r, k = linear_sum_assignment(np.where(adm, dist, 1e6))
    pr = [(t.pro_com.iloc[i], cc.pro_com.iloc[j]) for i, j in zip(r, k) if adm[i, j]]
    T_, C_ = {a for a, _ in pr}, {b for _, b in pr}
    lt = neigh(T_) - hit - cap - T_ - C_
    lc = neigh(C_) - hit - cap - T_ - C_ - lt
    out.append(pd.concat([pd.DataFrame(dict(pro_com=list(lt), role=1)), pd.DataFrame(dict(pro_com=list(lc), role=0))]).assign(variant=name))
    vinfo.append(dict(variant=name, eligible_targets=int((D0.t == 1).sum()), eligible_controls=int((D0.t == 0).sum()), pairs=len(pr), treated_layer=len(lt), control_layer=len(lc),
                      targets_also_published=len(T_ & pubT), controls_also_published=len(C_ & pubC)))


allc = pd.Series(0.0, index=S.pro_com.unique())
for meth in ["B", "A"]:
    g = M[(M.window == "0903") & (M.method == meth)].dropna(subset=["pk"])
    hit = set(g.pk.astype(int)); pos = set(g[g.tons > 0].pk.astype(int))
    tc = allc.copy(); tc[tc.index.isin(pos)] = 1.0
    tc[tc.index.isin((hit - pos) | (neigh(hit) - pos))] = np.nan  # hit without tonnage, or adjacent to a hit: neither target nor eligible control
    run(f"C3 frozen protocol, published covariates, THOR targets ({meth})", tc, hit)
flag = S.set_index("pro_com").bombed_after_arm.astype(float)
pk_hit = set(c[c.bombed_after_arm == 1].pro_com)
run("C4 frozen protocol, published covariates, package flag as target", flag, pk_hit)
V = pd.concat(out); V["pro_com"] = V.pro_com.astype(int)
V = V.drop_duplicates(["variant", "pro_com"], keep=False)
names = {v: 18 + i for i, v in enumerate(V.variant.drop_duplicates())}
V["vid"] = V.variant.map(names)
W = V.pivot_table(index="pro_com", columns="vid", values="role", aggfunc="first"); W.columns = [f"role{x}" for x in W.columns]
W.reset_index().to_stata(O + "v4_variants_wide.dta", write_index=False)
VI = pd.DataFrame(vinfo); VI.insert(0, "vid", VI.variant.map(names)); VI.to_csv(O + "v4_variants_info.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 80)
print(VI.to_string())
