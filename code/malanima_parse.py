"""Parse Malanima, Italian Urban Population 1300-1861 (database PDF) into CSV."""
import re, sys, csv
lines = [l.strip() for l in open(sys.argv[1], encoding="utf8").read().splitlines()]
lines = [l for l in lines if l and not l.startswith("<<<PAGE")]
rows, i = [], 0
while i < len(lines) - 8:
    name, toks = lines[i], lines[i + 1:i + 9]
    if not re.fullmatch(r"\d+", name) and all(re.fullmatch(r"\d+", t) for t in toks) and 1 <= int(toks[0]) <= 15:
        rows.append([name, int(toks[0])] + [int(t) for t in toks[1:]])
        i += 9
    else:
        i += 1
with open(sys.argv[2], "w", newline="", encoding="utf8") as f:
    w = csv.writer(f); w.writerow(["city", "region", "y1300", "y1400", "y1500", "y1600", "y1700", "y1800", "y1861"]); w.writerows(rows)
print(len(rows), "cities parsed")
