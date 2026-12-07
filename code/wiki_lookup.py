"""Look up titles on Wikipedia search (one call per query, snippet only), save JSON.

Usage: python -I wiki_lookup.py out.json "query 1" "query 2" ...
"""
import json, re, sys, time, urllib.parse, urllib.request
sys.stdout.reconfigure(encoding="utf-8")


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "research-client/1.0"})
    for k in range(5):
        try:
            return json.load(urllib.request.urlopen(req, timeout=60))
        except Exception as e:
            err = e
            time.sleep(10 * (k + 1))
    return {"error": str(err)}


out = {}
for q in sys.argv[2:]:
    u = "https://en.wikipedia.org/w/api.php?" + urllib.parse.urlencode(
        {"action": "query", "list": "search", "srsearch": q, "srlimit": 3, "srprop": "snippet|timestamp", "format": "json"})
    d = get(u)
    hits = d.get("query", {}).get("search", [])
    out[q] = [{"title": h["title"], "pageid": h["pageid"], "timestamp": h.get("timestamp"),
               "snippet": re.sub(r"<[^>]+>", "", h["snippet"])} for h in hits]
    print("##", q, d.get("error", ""))
    for h in out[q]:
        print("   ->", h["title"], "|", h["snippet"][:230])
    time.sleep(4)
json.dump(out, open(sys.argv[1], "w", encoding="utf8"), ensure_ascii=False, indent=1)
