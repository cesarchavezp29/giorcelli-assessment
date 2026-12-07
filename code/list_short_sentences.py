"""Lists short sentences of the document prose, so that they can be joined by hand. Edits nothing."""
import io, re, sys
sys.stdout.reconfigure(encoding="utf-8")
N = int(sys.argv[1]) if len(sys.argv) > 1 else 12
t = io.open("D:/Giorcelli_Audit/24_github_doc/audit_documentation.tex", encoding="utf-8").read()
body = t.split(r"\section{Scope and rules}")[1].split(r"\section*{References}")[0] + t.split(r"\appendix")[1]
n = 0
for p in body.split("\n"):
    if not p or p.startswith("\\") or p.count("&") > 2: continue
    q = re.sub(r"\\href\{[^}]*\}\{([^}]*)\}", r"\1", p)
    ss = re.split(r"(?<=[.])\s+(?=[A-Z])", q)
    for i, s in enumerate(ss):
        if 0 < len(s.split()) <= N:
            print(("FIRST | " if i == 0 else "      | ") + s); n += 1
print(n)
