"""Prints each short sentence of the document with the raw text before and after it. Edits nothing."""
import io, re, sys
sys.stdout.reconfigure(encoding="utf-8")
N = int(sys.argv[1]) if len(sys.argv) > 1 else 12
t = io.open("D:/Giorcelli_Audit/24_github_doc/audit_documentation.tex", encoding="utf-8").read()
a = t.index(r"\section{Scope and rules}"); b = t.index(r"\section*{References}")
k = 0
for p in t[a:b].split("\n") + t[t.index(r"\appendix"):].split("\n"):
    if not p or p.startswith("\\") or p.count("&") > 2: continue
    ss = re.split(r"(?<=[.])\s+(?=[A-Z])", p)
    for i, s in enumerate(ss):
        plain = re.sub(r"\\href\{[^}]*\}\{([^}]*)\}", r"\1", s)
        if 0 < len(plain.split()) <= N:
            k += 1
            prev = ss[i - 1][-110:] if i > 0 else "<<PARAGRAPH START>>"
            nxt = ss[i + 1][:170] if i + 1 < len(ss) else "<<PARAGRAPH END>>"
            print(f"[{k}] ...{prev}\n    >>> {s}\n    ... {nxt}\n")
