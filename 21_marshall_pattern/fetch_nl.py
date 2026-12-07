import sys, re, html, urllib.request, http.cookiejar
sys.stdout.reconfigure(encoding="utf-8")
url, out = sys.argv[1], sys.argv[2]
cj = http.cookiejar.CookieJar(); op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
op.addheaders = [("User-Agent", "Mozilla/5.0 (research client)")]
t = op.open(url, timeout=60).read().decode("utf-8", "ignore")
open(out, "w", encoding="utf-8").write(t)
t = re.sub(r"<script.*?</script>", "", t, flags=re.S); t = re.sub(r"<style.*?</style>", "", t, flags=re.S)
t = re.sub(r"<[^>]+>", " ", t); t = html.unescape(t); t = re.sub(r"\s+", " ", t)
i = t.find("PROMULGA"); j = t.find("Realizzazione e gestione")
print(t[max(0,i-600):j if j>0 else i+6000][:8000])
