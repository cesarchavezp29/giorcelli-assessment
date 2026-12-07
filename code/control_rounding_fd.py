"""Negative control for the too-close test: FD (EJ 2023) Table 1 census rows, reproduced from real data."""
import csv, re, numpy as np
rows = [r for r in csv.reader(open("06_FD/work/rerun/table_1.csv", encoding="latin-1"))]
clean = lambda s: s.replace('="', "").replace('"', "")
d = []
for r in rows:
    r = [clean(x) for x in r]
    if len(r) >= 16 and r[0] not in ("", "N") and r[1] not in ("mean",) and r[6] not in (".", ""):
        try:
            tot, n, m1, n1, m2, n2 = float(r[1]), int(r[3]), float(r[6]), int(r[8]), float(r[11]), int(r[13])
        except ValueError:
            continue
        if n1 + n2 == n:
            wm = (m1 * n1 + m2 * n2) / n
            d.append((r[0], wm, tot, abs(wm - round(wm, 2))))
for x in d: print(f"{x[0]:22s} weighted {x[1]:12.5f} printed {x[2]:10.2f} dist {x[3]:.5f}")
dist = np.array([x[3] for x in d]); null = np.random.default_rng(3).uniform(0, .005, (1_000_000, len(dist))).mean(1)
print("n vars", len(dist), "mean dist", dist.mean().round(5), "p(mean<=obs)", (null <= dist.mean()).mean())
