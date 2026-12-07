# Bianchi and Giorcelli (JEH 2023, 83(2): 501-537): test for the C1-C4 pattern

Scope: institutional claims behind the identifying variation, aggregate counts, cited sources and archives, and the province aid variables in openICPSR 167821 (read only). Scripts in this folder (`diag_pkg.py`, `diag_totals.py`, `diag_regularity.py`, `diag_regularity2.py`, `diag_official.py`, `diag_transport_total.py`, `fetch_nl.py`), all run with `python -I`. Downloaded primary sources are in `src/`. Page numbers are journal pages; "App." means the online appendix PDF page. The existing ledger items HIST-mp-channel and HIST-mp-country-study-date are built on here, not repeated.

## 1. What the paper claims

### Identification and institutions

- Identification does not rest on an allocation rule. Grants are instrumented with post-armistice tactical Allied bombing (pp. 502-503 and 511-513, Table 2). The paper states no formula that allocated grants to provinces by damage.
- Funding channel, p. 508: "Data on financial grants ... come from the 'Mutual Security Agency' bulletins." The paper says these bulletins give "the type, cost, and location of each reconstruction project".
- Approval process, p. 508: the "ECA and the Italian government jointly elaborated annual programs, each divided into four quarters". Then: "Each quarter, the ECA approved each individual project ... without further influence from the Italian government." The paper adds: "Within 20 days of approval, the ECA had to transfer the grant money ... start the project within four months (Fauri 2006)."
- Pp. 513-515: "Each year ... the ECA set a national quarterly budget and picked the projects ... according to the results of a yearly Country Study (ECA 1951)."
- Fn. 5 (p. 506): "the country did not get pre-Marshall-Plan aid for reconstruction." Also: "road and railroad reconstruction did not start before the Marshall Plan."
- In-kind aid (p. 508) was delivered "between March and December 1948 (after which the delivery of in-kind aid stopped)".
- War damage (pp. 511 and 513, App. Fig. A2) comes from "the 1947 and 1949 'Italy's country studies,' compiled by the ECA".
- Sources for grants and projects (Tables 2-3, App. Figs. A1 and A3): "Missione Americana ERP in Italia", "Mutual Security Agency" bulletins, and "the historical archive of the Istituto Mobiliare Italiano".

### Aggregate counts and totals (2010 USD unless stated)

| Claim | Page |
|---|---|
| Europe received $130 bn, about 5% of 1948 US GDP | pp. 501, 506 |
| Italy received $12 bn, 2.3% of GDP a year (Fauri 2006). Third largest recipient with 10.6% of ERP funds (ECA 1951). 11.5% of 1948 GDP | pp. 502, 507 |
| Split: reconstruction grants 74%, in-kind 24%, loans 2% | pp. 502, 508 |
| 14,912 reconstruction projects | pp. 502, 508 |
| 52% transport, 32% public buildings, 15% sanitation (Table 3: 0.52, 0.32, 0.15). "More than half (52 percent)" went to roads and railways | pp. 503, 515-516 |
| 77% of roads and 44% of railroads unusable "according to both the 1947 and 1949" country studies | p. 513 |
| Fauri: 70% of roads damaged and 45% of railroads unusable | p. 505 |
| Table 2 means (N = 79): damages 42,127,685; reconstruction grants 78,745,789; food and drugs 41,623,094; loans 1,910,392; all grants 162,751,795; unusable roads 73 and railways 44 | p. 514 |
| 1 SD of grants is $29 M; 1 SD of transport grants is $15 M | pp. 517, 528-529 |

## 2. C1 and C3: institutional claims against primary sources

**(a) How ERP "grants" worked. Category 2 (LEGAL and OFFICIAL), read directly.**

The Economic Cooperation Act of 1948, sec. 115(b)(6), sets up the counterpart fund (62 Stat. 151-152, govinfo PDF, `src/eca_act_1948.pdf`).
- When goods are furnished "on a grant basis", the country places "in a special account a deposit in the currency of such country".
- That account "shall be held or used within such country for such purposes as may be agreed to between such country and the Administrator".

The MSA's Second Report to Congress (six months to 30 June 1952, p. 12, archive.org `reporttocongress1952unit`) describes the same mechanism.
- The account is "built up primarily from funds obtained from business firms ... which import goods financed by" the MSA.
- "Use of the balance ... by the governments ... is subject to the concurrence of the United States."

So the ECA did not wire grant money to Italy for each project. Grant dollars bought imported commodities, and the lira proceeds formed a fund whose uses were agreed jointly.

Table C-4 of the same report (stat. p. 8) shows what Italy's aid consisted of. Cumulative procurement authorizations from 3 April 1948 to 30 June 1952:

| Item | $ M (current) | Share of 1,474.4 |
|---|---|---|
| Total procurement authorizations | 1,474.4 | 100% |
| Commodities | 1,309.2 | 88.8% |
| Food and agricultural commodities | 638.0 | |
| Industrial commodities | 679.0 | |

The paper's 74% "reconstruction grants ... for rebuilding public infrastructure" matches, almost to the digit, a different quantity. In Table C-11, grant aid requiring counterpart is $1,059.1 M. Divided by Italy's MSA/ECA allotment of $1,437.9 M (Table C-1), that is 73.66%, which rounds to 74%. That 74% is the share of commodity aid given on grant terms. It is not money for public works.

**(b) Who decided, and by what rule. Category 2 (LEGAL), read directly.**

Two Italian laws allocated counterpart lire by statute and by minister.

Legge 3 agosto 1949, n. 508 (GU n. 187, 17 August 1949, Normattiva):
- 20 bn lire from the special fund for 1948-49.
- 16.8 bn "saranno assegnate dal Ministro per i trasporti all'Amministrazione delle ferrovie dello Stato per lavori e forniture interessanti l'Italia meridionale ed insulare".
- Of the remaining 3.2 bn, 1.7 bn also went to the South and the islands.

Legge 23 febbraio 1950, n. 55 (GU n. 60, 13 March 1950):
- 70 bn lire from the fund covered the 1948-49 budget item for rebuilding the State Railways' plant and rolling stock.
- It did so "ai sensi dell'art. 2" of D.Lgs.C.P.S. 14 settembre 1947, n. 877.

Implications:
- The paper's statement that the ECA approved each project "without further influence from the Italian government" is contradicted. Allocation went through Italian statute, the Minister of Transport, and the State Railways administration.
- **C1.** The one geographic allocation rule found in the primary law is a **statutory earmark for southern and island Italy**. Those regions had little bombing after February 1944. The paper does not mention this rule. Region fixed effects (Table 2, Panel B) absorb it only in part, because Panel A has no controls.
- No source describes a provincial key based on war damage.

**(c) Pre-Marshall reconstruction (fn. 5). Category 2 (LEGAL, OFFICIAL, SCHOLARLY), read directly.**

- D.Lgs.C.P.S. 14 settembre 1947, n. 877 (GU n. 212, 16 September 1947), art. 1: the Minister of Transport may commit "fino alla concorrenza di L. 165.000.000.0000 (centosessantacinque miliardi) per la ricostruzione degli impianti e dal materiale mobile delle Ferrovie dello Stato". This is an Italian railway reconstruction programme dated before the ERP.
- Sliger (1950, MSU thesis, pp. 96-97): in the first year "only 28 billion lire of counterpart funds ... was actually used". That money went "entirely for financing railroad construction". Fn. 109 says the withdrawals came from "counterpart fund accruals under Public Laws 389 and 84", which is pre-ERP aid.
- MSA Table C-11 shows $173.2 M of Italian deposits "under other public laws" (PL 84 and 389) inside the funds available for country use.

**(d) "Within 20 days ... within four months" (Fauri 2006). Category 3.**

Fauri's book (Il Mulino) was not accessible. A search for the rule in Italian found nothing. Neither the Act nor the MSA reports contain such a deadline. Since the funds were lire generated in Italy, an ECA "transfer" of the grant money does not fit the mechanism in (a).

**(e) "Yearly Country Study" (ECA 1951), and a 1947 study. Category 3, with an anachronism already in the ledger (5).**

- HathiTrust catalogue record 001316465 lists one *Italy, country study, European recovery program* (GPO, 1949, vii + 78 pp., full view mdp.39015055347671).
- Sliger fn. 108 dates it "February 1949". No 1947 edition (the ECA was created in April 1948) and no 1951 edition was found.
- The volume itself sits behind a Cloudflare check and was not read. It is therefore not accessible whether a 78-page national study holds damage values and unusable-road shares for 91 provinces.

**(f) In-kind aid "stopped" after December 1948. Category 2 (OFFICIAL), read directly.**

MSA Table C-3 covers July 1951 to June 1952. For Italy in that year:
- Procurement authorizations for food and agricultural commodities: $70.761 M.
- Paid commodity shipments: $181.995 M.
- Of which food, feed and fertilizer: $3.565 M.

Commodity aid continued through 1952, though food itself had become small.

**(g) Confirmations (NULL_RESULT), read directly from MSA Table C-1.**

- Italy's allotments total $1,475.0 M (MSA/ECA $1,437.9 M plus MDAP $37.1 M).
- That is 11.0% of $13,368.2 M, and third after the UK ($3,175.9 M) and France ($2,706.3 M), ahead of Germany ($1,389.0 M). This is consistent with "third largest" and roughly with 10.6%.
- In 2010 dollars, $1,475.0 M is $12.1-13.5 bn depending on the CPI year (factors 8.23-9.16), which is consistent with "$12 billion".
- The La Stampa article of 15 November 1949, reproduced in Appendix B (App. pp. A35-A37), does mention a Carmagnola-Fossano item of 923.3 M lire approved for the first quarter of 1950. Only the appendix transcription was read.

**(h) Small slips. Category 5.**

- Unusable roads are given as 77% on p. 513, but Table 2 and the package both have a mean of 73.0%, and p. 505 cites 70% from Fauri.
- Carmagnola-Fossano is placed "in the province of Turin", but Fossano is in Cuneo.
- The appendix translation renders "vengono ... alimentati i fondi per la ricostruzione" as "The grants are often used for reconstruction". The original says the grant proceeds *feed* the reconstruction funds, which is the counterpart mechanism.

## 3. C2: counts and totals

**Projects. Category 3, with an internal discrepancy.**

- `projects.dta` contains 6,778 projects in 92 provinces: 503 in 1948, 1,911 in 1949, 2,033 in 1950, 1,628 in 1951 and 703 in 1952. `n_projects` equals the sum of the years.
- That is 45.5% of the 14,912 in the paper. No file in the package reproduces 14,912. An official count of ERP-financed projects was not found.

**Shares within the package. Category 4.**

The package sums, in 2010 USD (`pre_prov.dta`, 91 provinces), are:

| Item | Package sum | Package share | Paper's claim | Package / claim |
|---|---|---|---|---|
| Reconstruction grants | $7,118.5 M | 61.7% | 74% of $12 bn = $8,880 M | 80% |
| Food and drugs | $4,271.6 M | 37.0% | 24% of $12 bn = $2,880 M | 148% |
| Loans | $154.1 M | 1.3% | 2% of $12 bn = $240 M | 64% |
| Total | $11,544 M | 100% | $12 bn | |

The total is close to $12 bn, but the three shares are not those stated in the paper. Separately, the official loan share is 95.6/1,437.9 = 6.6% (MSA Table C-8: Italy's approved loans $95.6 M). That is more than three times the paper's 2%.

**Package against official counterpart releases. Category 2 (OFFICIAL and PACKAGE).**

MSA Table C-12 gives Italy's cumulative approvals for withdrawal of counterpart funds, 3 April 1948 to 30 June 1952. The figures were read from the page image and checked at 250 dpi:

| Purpose | $ M (current) |
|---|---|
| Total approved | 1,042.4 |
| Transportation and communication | 348.9 |
| Agriculture | 204.8 |
| Other production | 246.5 |
| Manufacturing | 22.6 |
| Power | 1.0 |
| Housing and public buildings | 172.7 |
| Other | 45.9 |

The rows sum to 1,042.4. The total includes the money from PL 84 and PL 389.

I deflated the package's grants year by year (n_projects × average_project_cost × share), using BLS CPI factors 2010/year of 9.048, 9.162, 9.048, 8.387 and 8.229 for 1948-1952:

| Package item | Current USD | Official counterpart figure | Ratio |
|---|---|---|---|
| All grants | $819.1 M | All purposes: $1,042.4 M | 79% |
| Transport grants (province-located) | $430.0 M | Transportation and communication, national: $348.9 M | **123%** |
| Non-transport grants | $389.1 M | Housing and public buildings: $172.7 M | 2.25× |
| Non-transport grants | $389.1 M | Housing and public buildings plus "other": $218.6 M | 1.78× |

- To bring the transport figure down to $348.9 M, the deflator would have to be 10.82, above any 1948-52 CPI factor.
- Dropping all of 1952 still leaves about $401 M of transport grants.
- The official transport figure also covers communications and national rolling stock. Sliger p. 97 says "the largest part" of the railway money went to rolling stock.
- On these figures the package's province totals cannot be reconciled with the official purpose totals unless they include money from outside the counterpart fund. The paper does not say that.

**Timing. Category 4.**

- In the package, calendar 1948 has 503 projects worth $67.2 M current (38.6-42.0 bn lire at 575-625 lire per dollar), and 45% of it is not transport.
- Sliger (p. 96) says the first program year used 28 bn lire, entirely on railways.
- The two can be reconciled only if the paper's figures are approvals and not withdrawals. Sliger also reports approvals of 90.1 bn lire not yet withdrawn by April 1950.

**In-kind food and drugs. Category 4.**

- The package's food and drugs for March-December 1948 total $472 M in 1948 dollars.
- Italy's ERP paid shipments of food, feed and fertilizer for all of April 1948 to June 1952 were $225.2 M (MSA Table C-4).
- Part of March 1948 falls under pre-ERP interim aid, which may explain part of the gap. The gap is not reconciled.

## 4. C4: archives

| Archive | Finding | Category |
|---|---|---|
| IMI historical archive | Exists. Archivio Storico Intesa Sanpaolo, fonds "Archivio Mutui [inventario in corso]", 1932-1970, includes a "Serie Mutui ERP" (asisp.intesasanpaolo.com). For firm loans this is a NULL_RESULT. But Tables 2 and 3 and App. Fig. A3 also cite IMI as a source for public-works grants and project characteristics, which IMI did not administer. | Unusual attribution, 4 |
| "Mutual Security Agency" bulletins giving each project's type, cost and location for 1948-52 | No catalogue entry found. The MSA dates from the Mutual Security Act of October 1951 (MSA report p. 12), so it could only have covered 1948-51 retrospectively. | 3 |
| "Missione Americana per l'ERP in Italia" report | No catalogue entry found. OPAC SBN is rendered by JavaScript, so the search was inconclusive. | 3 |
| ECA Italy Country Study | Exists (1949). Whether it holds province data is not accessible. | 3 |
| ACS, CIR-ERP series | Exists (identified by the earlier agent). Not consulted. | Not tested |

## 5. Data plausibility (package)

- **Category shares on a 1% grid.** `share_transportation` is exactly on the 0.01 grid in **92 of 92** provinces. The values are 0.50-0.55 (counts 15, 17, 14, 15, 17, 13) plus one 0.64. The chi-square test against a uniform spread over 0.50-0.55 gives p = 0.97. `share_public` and `share_hygienic` are on the grid in 90 of 92 provinces. If these shares were sums of about 74 project costs per province, whole-percent ratios would be rare. It is likelier that the category amounts were set as whole-percent shares of each province total, or rounded at source. This sits uneasily with "the type, cost, and location of each reconstruction project". By contrast, `share_new_projects` is on the grid in only 18 of 92. **Category 4.**
- **Grants nearly proportional to damages.** Grants are 1.7-2.2 times damages in 95% of provinces (CV 0.15, corr 0.87). A regression of grants on damages gives grants = 3.07 M + 1.793 × damages, with R² = 0.757. This near-mechanical rule appears in no source and is not mentioned in the paper. **Category 4.**
- **Two provinces with possible tenfold slips.** prov_num 2 (Piemonte, 1,724 IC tons) and prov_num 85 (Friuli, 618 tons) have grant-to-damage ratios of 0.207 and 0.200. Their grants are $10.3 M and $10.2 M. Their average project costs are $229k and $122k, against a median of $1.26 M. Both are in the estimation sample. **Category 4.**
- **War-damage shares.** `perc_roads` takes whole numbers from 65 to 80 and `perc_railroads` from 38 to 51. Both are consistent with a uniform spread (p = 0.33 and 0.92) and both are essentially uncorrelated with bombing (r = -0.02 and -0.24). That matches the paper's own claim of similar disruption everywhere, but it also means these variables carry almost no information. **Category 4.**
- **Damages in unbombed provinces.** All 91 provinces have positive damages, including Sicily, Sardinia and the 14 mainland provinces with zero IC bombing. Their mean damages ($42.13 M) equal those of the bombed provinces ($42.13 M, t-test p = 0.999), even though r = 0.68 among the bombed. **Category 4, weak.**
- **Confirmations.** Table 2 Panel A reproduces from `pre_prov.dta`: the first-stage slope is 10,108.637, the damage slope 5,232.004, and the means 78,745,789 and 42,127,685 (N = 79). IC tonnage sums to 82,520, matching Table 1. **NULL_RESULT.**

## Summary table

| Element | Claim | Paper page | Source | Verdict (category) | Evidence grade | Read directly |
|---|---|---|---|---|---|---|
| C1 | No allocation formula is claimed. Grants are instrumented with IC bombing | 502-503, 513 | - | NULL_RESULT (no rule claimed) | - | yes |
| C1 | No rule by damage is documented. The documented geographic rule is a South and islands earmark, not mentioned in the paper | 508 | L. 508/1949 art. 1 | 2 | LEGAL | yes |
| C3 | The ECA approved each project "without further influence from the Italian government" | 508 | ECA Act 115(b)(6); L. 508/1949; L. 55/1950; MSA report p. 12 | 2 | LEGAL / OFFICIAL | yes |
| C3 | The ECA transferred grant money within 20 days, and works started within 4 months (Fauri 2006) | 508 | Fauri 2006 | 3 (not accessible) | - | no |
| C3 | 74% of aid was grants for public infrastructure | 502, 508 | MSA Tables C-1, C-4, C-11 (73.7% = grant commodity aid) | 2 | OFFICIAL | yes |
| C3 | No pre-Marshall aid for reconstruction; railway rebuilding did not start before the ERP | 506 fn. 5 | D.Lgs.C.P.S. 877/1947; Sliger pp. 96-97 fn. 109; MSA C-11 ($173.2 M under PL 84/389) | 2 | LEGAL / OFFICIAL / SCHOLARLY | yes |
| C3 | In-kind deliveries stopped after December 1948 | 508 | MSA Table C-3 (FY1952 food authorizations $70.8 M) | 2 | OFFICIAL | yes |
| C3 | A yearly Country Study, including a 1947 ECA study, holds province damage data | 511, 513, 515 | HathiTrust catalogue (one 1949 edition, 78 pp.); Sliger fn. 108 | 3 (content not accessible); the 1947 date is the known slip (5) | OFFICIAL (catalogue) | catalogue yes, volume no |
| C2 | Italy third largest, 10.6%, about $12 bn | 502, 507 | MSA Table C-1 (11.0%, third, $1,475 M) | NULL_RESULT | OFFICIAL | yes |
| C2 | Loans were 2% of aid | 502 | MSA Table C-8 (6.6%) | 2 | OFFICIAL | yes |
| C2 | 14,912 projects | 502, 508 | projects.dta (6,778) | 3 (unreconciled with the package) | PACKAGE | yes |
| C2 | Split of 74/24/2 | 502 | pre_prov.dta (61.7/37.0/1.3) | 4 | PACKAGE | yes |
| C2 | Province grants (transport) against official counterpart totals | Table 3 | MSA Table C-12 (transport $348.9 M against package $430.0 M) | 2 | OFFICIAL + PACKAGE | yes |
| C2 | Grants already in calendar 1948, 45% of them not transport | Table 3 | Sliger p. 96 (28 bn lire, all railways) | 4 | SCHOLARLY | yes |
| C2 | In-kind of $472 M in Mar-Dec 1948 | 508 | MSA Table C-4 (food, feed and fertilizer 1948-52: $225.2 M) | 4 | OFFICIAL + PACKAGE | yes |
| C4 | IMI archive | 508, Tables 2-3 | ASISP Archivio Mutui, Serie Mutui ERP | NULL_RESULT for loans; 4 as a source for grants | SECONDARY-WEAK (catalogue) | yes (catalogue) |
| C4 | MSA bulletins and "Missione Americana" report | 508, Tables 2-3 | catalogue searches | 3 | - | searches only |
| data | Transport, public-building and hygiene shares all whole percent | Table 3 | projects.dta | 4 | PACKAGE | yes |
| data | Grants ≈ 1.8-2.0 × damages; two provinces at 0.2× | Table 2 | pre_prov.dta | 4 | PACKAGE | yes |
| data | Unusable roads 77% against 73% (and 70% on p. 505) | 505, 513, 514 | Table 2; pre_prov.dta | 5 | PACKAGE | yes |
| data | Table 2 first stage reproduces | 514 | pre_prov.dta | NULL_RESULT | PACKAGE | yes |

## Unresolved

- The ECA *Italy Country Study* (1949): does it contain province-level damage figures and unusable-road shares? (HathiTrust bot check.)
- Fauri (2006): the 20-day and 4-month rule.
- The MSA bulletins and the "Missione Americana" report: their existence and their project-level content.
- ACS CIR-ERP files: the quarterly programmes.
- What the 14,912 count covers.
- Whether the paper's grants include money from outside the counterpart fund.
- The two possible tenfold slips.
- Martinez (EHR 2025): the server failed the TLS handshake.
- Cosmo (1949): a scanned PDF with no text layer, not read.
