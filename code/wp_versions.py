"""Compare key sample sizes / headline numbers between NBER working-paper versions and published versions."""
import sys, re, fitz, os
sys.stdout.reconfigure(encoding="utf-8")
WP = "00_inventory/wp/"
for f in os.listdir(WP):
    if f.endswith(".pdf") and not os.path.exists(WP + f[:-4] + ".txt"):
        d = fitz.open(WP + f)
        open(WP + f[:-4] + ".txt", "w", encoding="utf8").write("".join(f"<<<PAGE {i+1}>>>\n" + p.get_text() for i, p in enumerate(d)))
pairs = {
    "w29537": "bianchi_giorcelli_marshall_plan_italy", "w28833": "bianchi_giorcelli_twi_paper",
    "w26885": "giorcelli_moser_copyright_creativity", "w25928": "bianchi_giorcelli_stem_paper",
    "w29538": "bianchi_giorcelli_fd_paper", "w31980": "giorcelli_creating_american_way",
    "w31959": "giorcelli_closingproductivitygapwithus", "w29455": "Giorcelli_Li_Technology_Transfer_China",
    "w25429": "glm_joeg_published",
}
def bignums(t):
    t = " ".join(t.split())
    return {x for x in re.findall(r"\b\d{1,3}(?:,\d{3})+\b", t)}
def ctx(t, x, w=90):
    t = " ".join(t.split()); i = t.find(x); return t[max(0, i - w): i + len(x) + 40]
for w, pub in pairs.items():
    a = open(WP + w + ".txt", encoding="utf8").read(); b = open(f"00_inventory/txt/{pub}.txt", encoding="utf8").read()
    # numbers stated with "firms|workers|operas|observations|students|projects|..." nouns
    pat = r"\b(\d{1,3}(?:,\d{3})+|\d{3,})\s+(firms|companies|workers|operas|composers|observations|students|projects|plants|municipalities|provinces|managers|individuals|facilities|patents|books|cities|counties|employees|applicants|enterprises|projects)"
    A = {(m.group(1), m.group(2)) for m in re.finditer(pat, " ".join(a.split()), re.I)}
    B = {(m.group(1), m.group(2)) for m in re.finditer(pat, " ".join(b.split()), re.I)}
    print(f"\n=== {w} vs {pub}")
    print("  only in WP:", sorted(A - B)[:25])
    print("  only in published:", sorted(B - A)[:25])
