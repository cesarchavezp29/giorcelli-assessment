"""AER 2019 (Giorcelli), Table 1, p. 129: SD bounds, binary SDs, subgroup means."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from checks import sd_bound_check, binary_sd, num, log_finding

N = 6065
groups = {"mgmt": 809, "tech": 1190, "comb": 1625, "none": 2441}
assert sum(groups.values()) == N

cont = {  # mean, sd, min, max, then group means
    "Plants per firm": ("1.33", "1.58", "1", "5", ["1.25", "1.45", "1.62", "1.10"]),
    "Employees per firm": ("47.67", "56.39", "15", "250", ["41.27", "59.89", "66.47", "31.32"]),
    "Current assets": ("1,632.59", "2,355.67", "356.72", "9,432.76", ["1,891.49", "1,545.82", "1,932.59", "1,389.37"]),
    "Annual sales": ("1,015.63", "1,956.78", "193.46", "7,487.91", ["915.63", "945.78", "1,293.44", "897.88"]),
    "Value added": ("491.55", "773.45", "60.93", "3,945.09", ["507.55", "558.41", "633.28", "359.30"]),
    "Age": ("12.41", "7.44", "4", "43", ["10.93", "15.67", "9.87", "13.00"]),
    "log TFPR": ("2.48", "0.51", "1.98", "3.71", ["2.67", "2.55", "2.70", "2.24"]),
}
w = [g / N for g in groups.values()]
print(f"{'variable':22s} {'SD':>9s} {'SD max':>9s} possible  wmean vs printed")
for k, (m, s, lo, hi, gm) in cont.items():
    r = sd_bound_check(m, s, lo, hi, N)
    wm = sum(wi * num(x) for wi, x in zip(w, gm))
    print(f"{k:22s} {s:>9s} {r['sd_upper_bound']:9.3f} {str(r['possible']):8s} {wm:10.3f} vs {m}")

print("\nBinary shares (implied SD range vs printed SD)")
for k, p, s in [("Export", "0.13", "0.33"), ("Family managed", "0.43", "0.50"), ("Submit application", "0.59", "0.49"),
                ("Management", "0.13", "0.34"), ("Technology", "0.20", "0.39"), ("Combined", "0.27", "0.44")]:
    lo, hi = binary_sd(p, N)
    print(f"{k:20s} p={p} SD range [{lo:.4f},{hi:.4f}] printed {s}")
print("\nExact shares from column N:", {k: round(v / N, 4) for k, v in groups.items()},
      "applied:", round((N - groups['none']) / N, 4))
fam = sum(wi * num(x) for wi, x in zip(w, ["0.25", "0.33", "0.27", "0.64"]))
print("Family managed weighted:", round(fam, 4))

r = sd_bound_check("1.33", "1.58", "1", "5", N)
log_finding({
    "paper": "AER2019", "id": "T1-plants-sd", "category": "1",
    "location": "AER 109(1), p. 129, Table 1, row 'Plants per firm', cols 1-4",
    "printed": "mean 1.33, SD 1.58, min 1, max 5, N 6,065",
    "calculation": "max SD for a variable in [1,5] with mean 1.33 = sqrt((1.335-1)(5.005-1.335)*N/(N-1))",
    "result": f"upper bound {r['sd_upper_bound']:.3f} < printed SD 1.575 (lowest value rounding to 1.58)",
    "innocent_explanation": "typo in SD, min/max, or mean (e.g., SD of a different variable, or max truncated in the table)",
    "resolving_evidence": "replication data (openICPSR 113184): summarize plants in 1951 cross-section",
})
log_finding({
    "paper": "AER2019", "id": "T1-emp-min", "category": "4",
    "location": "AER 109(1), p. 129, Table 1, 'Employees per firm' min = 15; text fn 9 p. 128: eligibility 10-250 employees",
    "printed": "min 15, max 250",
    "calculation": "none: no eligible firm with 10-14 employees among 6,065",
    "result": "possible but notable given the 10-employee threshold",
    "innocent_explanation": "registry lists firms from 15 employees, or reporting thresholds in Confindustria registries",
    "resolving_evidence": "replication data employee distribution 1951; Confindustria registry inclusion rule",
})
log_finding({
    "paper": "AER2019", "id": "T1-apply-share", "category": "5",
    "location": "AER 109(1), p. 129, Table 1, 'Submit application' mean",
    "printed": "0.59; group Ns 809+1,190+1,625 applied out of 6,065",
    "calculation": "3,624/6,065 = 0.5975",
    "result": "rounds to 0.60, printed 0.59 (truncation)",
    "innocent_explanation": "truncation instead of rounding",
    "resolving_evidence": "none needed",
})
