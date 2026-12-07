"""Look up DOIs in Crossref by title for the papers cited in the audit. Neutral client name, no personal data."""
import urllib.request, urllib.parse, json, sys, csv
sys.stdout.reconfigure(encoding="utf-8")
Q = [("aer2019", "The Long-Term Effects of Management and Technology Transfers Giorcelli", "American Economic Review"),
     ("cantoni", "The Long-Term Effects of Management and Technology Transfers: Comment Cantoni", "American Economic Review"),
     ("retraction", "Retraction of The Long-Term Effects of Management and Technology Transfers", "American Economic Review"),
     ("twi", "The Dynamics and Spillovers of Management Interventions: Evidence from the Training within Industry Program", "Journal of Political Economy"),
     ("opera", "Copyrights and Creativity: Evidence from Italian Opera in the Napoleonic Age", "Journal of Political Economy"),
     ("stem", "Scientific Education and Innovation: From Technical Diplomas to University STEM Degrees", "Journal of the European Economic Association"),
     ("fd", "The Effects of Fiscal Decentralization on Publicly Provided Services and Labor Markets", "Economic Journal"),
     ("marshall", "Reconstruction Aid, Public Infrastructure, and Economic Development: The Case of the Marshall Plan in Italy", "Journal of Economic History"),
     ("culture", "How does scientific progress affect cultural changes? A digital text analysis", "Journal of Economic Growth"),
     ("sino", "Technology Transfer and Early Industrial Development: Evidence from the Sino-Soviet Alliance", "Review of Economic Studies"),
     ("closinggap", "Closing the Productivity Gap with the US: Causes and Consequences of the Productivity Program in Western Europe", "Manchester School"),
     ("angrist", "Wanna Get Away? Regression Discontinuity Estimation of Exam School Effects Away From the Cutoff", "Journal of the American Statistical Association")]
out = []
for key, title, journal in Q:
    url = "https://api.crossref.org/works?rows=3&query.bibliographic=" + urllib.parse.quote(title) + "&query.container-title=" + urllib.parse.quote(journal)
    try:
        r = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research-client"}), timeout=40))
        for it in r["message"]["items"]:
            t = (it.get("title") or [""])[0]; j = (it.get("container-title") or [""])[0]
            y = (it.get("issued", {}).get("date-parts") or [[None]])[0][0]
            au = ", ".join(a.get("family", "") for a in it.get("author", []))
            print(f"{key:10s} | {it['DOI']} | {y} | {j} | {au} | {t[:95]} | vol {it.get('volume')} ({it.get('issue')}) pp {it.get('page')}")
            out.append([key, it["DOI"], y, j, au, t, it.get("volume"), it.get("issue"), it.get("page")])
    except Exception as e:
        print(key, "ERR", e)
    print()
with open("D:/Giorcelli_Audit/24_github_doc/tables/doi_lookup.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["key", "doi", "year", "journal", "authors", "title", "volume", "issue", "pages"]); w.writerows(out)
