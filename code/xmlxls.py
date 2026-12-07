"""Read outreg2 SpreadsheetML .xls into rows of strings."""
import re, sys, html
def rows(path):
    t = open(path, encoding="latin-1").read()
    out = []
    for r in re.findall(r"<Row[^>]*>(.*?)</Row>", t, re.S):
        out.append([html.unescape(re.sub(r"<[^>]+>", "", c)).strip() for c in re.findall(r"<Cell[^>]*>(.*?)</Cell>", r, re.S)])
    return out
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for r in rows(sys.argv[1]): print(" | ".join(r))
