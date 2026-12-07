# Documentary audit of the identifying reform: Bianchi and Giorcelli, "Scientific Education and Innovation", JEEA 18(5) 2020

Scope: the paper's description of Law 685/1961, its 1961-65 quota, the 1969 liberalization, and the national enrollment numbers it uses to motivate the design. This is a favorable-control audit with no replication package. Confirmations are reported with the same weight as discrepancies. Categories: 1 Impossible, 2 Contradicts primary source, 3 Unverifiable, 4 Unusual but possible, 5 Typo, NULL_RESULT = consistent.

Page references are to the journal pagination (PDF page + 2607) for the paper, and to the appendix page labels (A1, A3). All ISTAT numbers were read on page images rendered from the scans (folder `src_istat/`). All arithmetic is in `verify_numbers.py` (run with `python -I`), and each number below was transcribed twice from the images and re-summed by the script.

## Headline

The legal description of the reform is corroborated by the statute in all elements that matter for identification: which diploma (industrial) gained access to which faculties (sciences and engineering), the 1961-62 to 1964-65 competitive quota with a written exam, the end of the quota in 1965-66, and the 1969 liberalization of access and curricula (Law 910/1969, which explicitly reopened enrollment for 1969-70 until 31 December 1969, so the 1969 cohort could use it). The treated-cohort definition (Post 1961 = high-school completion 1961-64, Post 1965 = 1965-68, Post 1969 = 1969-73) lines up exactly with the academic years of the quota if students enroll immediately.

The two headline aggregate numbers, 12,222 STEM freshmen in 1960 and 38,627 in 1968, are reproduced exactly from ISTAT's Annuario Statistico Italiano (first-year students, AY 1960-61 and AY 1968-69), with one consistent STEM definition: the scientific group minus pharmacy (and pharmaceutical chemistry), plus the engineering biennio, plus agrarian sciences. The ISTAT series also confirms the timing that motivates the three phases. STEM freshmen rose 36% between 1960-61 and 1964-65 and then 64% in one year, 1964-65 to 1965-66, when the cap ended. Industrial-diploma holders were absent from science and engineering before 1961, and commercial-diploma holders stayed out until 1969.

Discrepancies are descriptive and secondary to identification:
- Figure A.1 and footnote 1 say the 1961 law made only one change, but the statute changed several other access rules.
- Figure A.1 lists agricultural science among the majors opened to industrial students. The law did not open it to them.
- Figure A.1 gives the industrial track as 19% of high-school students in 1960. ISTAT national figures are 8% of 1960-61 graduates and 14% of enrollment. The 19% may be a Milan figure or a late-1960s one, but the paper does not say.
- The text says academic schools gave access to any major. In 1960, maturità scientifica did not admit to law or letters.
- The series of industrial students in STEM (Figure A.3B) is 1.4 to 1.8 times ISTAT's industrial-diploma counts in every year that can be checked. It matches the pooled counts for industrial, nautical and surveyor diplomas more closely.
- The text says the industrial share "did not decrease through 1973", but the paper's own Figure A.3B shows 1973 below 1965.

## 1. Sources and how they were read

| Source | What it is | Read directly | Location |
|---|---|---|---|
| Legge 21 luglio 1961 n. 685, GU n. 191, 3 Aug 1961, pp. 3050-3051 | statute, official gazette scan | yes (page image) | `src_gu/gu_1961_191.pdf`, https://www.gazzettaufficiale.it/eli/gu/1961/08/03/191/sg/pdf |
| Law 685/1961 art. 2 as amended by L. 25 luglio 1966 n. 602 | consolidated text, Edizioni Europee | yes (web page, summarized by fetch tool) | https://www.edizionieuropee.it/LAW/HTML/31/zn57_11_044.html |
| R.D. 31 agosto 1933 n. 1592 (Testo unico istruzione superiore), art. 143 | pre-reform access rules (original 1933 text) | yes (PDF text) | `src_td/rd1592.pdf` (copy hosted by Univ. Palermo) |
| Legge 11 dicembre 1969 n. 910, arts. 1-2 | 1969 liberalization | yes (Normattiva, art. 1 and art. 2 pages) | https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:legge:1969-12-11;910 |
| ISTAT, Annuario Statistico Italiano 1962-1970 | first-year students by group and course, graduates by school type, first-year students by diploma (survey) | yes (page images) | `src_istat/asi_*.pdf`, ebiblio.istat.it |
| ISTAT, Annuario statistico dell'istruzione italiana vols. XX-XXII (1968-1970) | first-year students by diploma and course (administrative), exam results | yes (page images) | `src_istat/asii_*.pdf` |
| ISTAT Annuario dell'istruzione for the 1950s to 1967 editions | the series the paper cites | not accessible (only vols. XX-XXII are on ebiblio.istat.it) | n/a |
| Ministerial decrees fixing the annual number of quota places, 1961-64 | implementing acts of art. 3 | not found and not accessible in the searches run | n/a |
| Parliamentary papers on the 1961 bill (parlamento.it PDFs) | legislative history | not accessible (server returned an HTML/403 page, not bypassed) | n/a |
| Tecnica della Scuola article on the 65th anniversary of Law 685 | secondary press | search snippet only | tecnicadellascuola.it |

## 2. Claims in the paper about the reform (with quotes)

C1, p. 2609-2610: "Until 1960, only students who graduated from university-prep high schools ... could enroll in university STEM majors."
C2, p. 2609: "Students enrolled in any other type of high school, 69% of the student population, were prevented from enrolling in STEM majors."
C3, p. 2610: "In 1961, an important reform ... allowed industrial students to enroll in university STEM majors for the first time." Footnote 1: "This policy did not change any other restriction in the access to university majors."
C4, p. 2610: "The number of STEM freshmen rose from 12,222 students in 1960 to 38,627 students in 1968, a 216% increase in only 8 years."
C5, p. 2612: "At the top, graduates of academic schools could choose any university major. In the middle, graduates of technical schools could enroll only in business economics, statistics, and a few other minor programs." Professional-school graduates "could not enroll in any university major".
C6, p. 2612: academic schools amounted "to 30.9% of all high school graduates in 1960".
C7, p. 2612: "between 1958 and 1960, the enrollment share in STEM majors was constant at 11%".
C8, p. 2612: "a 1961 reform known as 'legge 685/61' allowed industrial students to enroll in university STEM majors".
C9, p. 2612-2613: "The affected majors were engineering, mathematics, physics, natural sciences, biology, geology, and chemistry."
C10, p. 2613: "Between 1961 and 1964, industrial students competed for a restricted number of available slots and were selected with an exam."
C11, p. 2613: "Starting in 1965, industrial students were fully equated to academic students and stopped facing an enrollment cap."
C12, p. 2613: "In 1969, a reform known as 'legge Codignola' allowed all students to modify the previously rigid university curricula". Footnote 4: it "granted all high school graduates access to any university major".
C13, p. 2613: "The enrollment share in university STEM majors increased from 11.1% in 1960 to 12.9% in 1964 ... increased to 18.6%" in 1965, and "persisted at least until 1973".
C14, p. 2613: industrial STEM share "grew from 1.7% in 1963 to 2% in 1964. In 1965, it increased dramatically to 6.8% and did not decrease through 1973."
C15, p. 2614 fn. 5: Bocconi "offered only a business economics major (accessible to technical students before 1961)".
C16, p. 2617 and fn. 7: Post 1961 = completed high school 1961-64, Post 1965 = 1965-68, Post 1969 = 1969-73. "the reform granted every cohort of industrial students access to STEM degrees."
C17, p. 2618 (Figure 1 notes) and p. 2629: "Commercial students ... could not enroll in university STEM majors until 1969". Footnote 16: the 1961-64 cohorts "were still facing enrollment caps".
C18, Appendix Figure A.1, p. A1: before the reform, academic schools are 31%, industrial-track 19% and commercial-track 23% of the high-school population in 1960. STEM majors include "Agricultural science". "The bold arrow describes the only change caused by the 1961 reform." Graduates of industrial and commercial schools "could enroll only in the third group of majors" (accounting, business economics, statistics).
C19, Appendix Figure A.3, p. A3: the shares are first-year STEM enrollment (panel A) and first-year industrial STEM enrollment (panel B), each over all high-school graduates "in the corresponding year". The 1962 observation is missing in A, and 1961-62 in B. Source: "Annals of Education Statistics, ISTAT."

## 3. Checks against the statute and implementing law

**Law 685/1961 text** (GU n. 191, 3 Aug 1961, p. 3050 col. 2 to p. 3051 col. 1, read on the page image):
- Art. 1: "I diplomati degli Istituti tecnici hanno diritto di accedere alle Facoltà universitarie".
- Art. 2 opens:
  - scienze agrarie to "Istituti tecnici agrari e per geometri";
  - scienze matematiche, fisiche e naturali to "Istituti tecnici industriali, nautici, agrari e per geometri";
  - economia e commercio to commercial, geometri, industrial, nautical and agrarian diplomas;
  - foreign languages (Venice, Naples Oriental Institute) to technical diplomas "di ogni tipo";
  - ingegneria to "Istituti tecnici industriali, nautici, e per geometri";
  - scienze statistiche to commercial, geometri, agrarian, industrial and nautical diplomas;
  - the Naples Istituto universitario navale.
- Art. 3: "Limitatamente agli anni accademici dal 1961-62 al 1964-65 incluso" admission is by "appositi concorsi" for a number of places "determinato annualmente con decreto del Ministro", with ranking from "una prova scritta di esame e dalla media dei voti riportati nel diploma".
- Art. 4: no transfer to another seat for at least one year during the quota period.
- Art. 5: repeals the penultimate paragraph of art. 143 of the 1933 Testo unico, and "La presente legge entra in vigore dall'anno accademico 1961-62."

**Law 602/1966** amended art. 2. Per Edizioni Europee's consolidated text, it added girls' technical institutes for biology, natural sciences and chemistry, and the tourism institute for economics and statistics. It did not open sciences or engineering to commercial diplomas, and it did not open agrarian sciences to industrial diplomas.

**Pre-1961 rule** (R.D. 1592/1933 art. 143, original text):
- maturità classica gives access to "tutte le Facoltà".
- maturità scientifica gives access to every faculty "eccezion fatta per le Facoltà di giurisprudenza e di lettere e filosofia".
- agrarian technical diplomas give access to agraria "previo esame di cultura generale". This is the paragraph repealed in 1961.
- "agrari, industriali, nautici, commerciali e per geometri" diplomas give access to the "Facoltà di scienze economiche e commerciali". I read the 1933 original only; amendments between 1933 and 1961 were not checked.

**Law 910/1969**, GU n. 314, 13 Dec 1969:
- Art. 1: "possono iscriversi a qualsiasi corso di laurea" all graduates of five-year secondary schools. The enrollment deadline "per l'anno accademico 1969-1970" was set at 31 December 1969.
- Art. 2: "lo studente può predisporre un piano di studio diverso da quelli previsti dagli ordinamenti didattici in vigore".

Claim-by-claim results:
- **C8, C3 (industrial students admitted to STEM for the first time in 1961): NULL_RESULT.** Art. 2 and art. 5 support it. ISTAT shows 0 industrial-diploma first-year students in engineering and 29 (1959-60) or 31 (1960-61) in the scientific group. Those are likely nautical-discipline courses or residual cases (ASI 1962 Tav. 114 p. 119, ASI 1963 Tav. 113 p. 121).
- **C3 footnote 1 and C18 "only change": category 2.** The same article also opened sciences to nautical, agrarian and surveyor diplomas, engineering to nautical and surveyor diplomas, agrarian sciences to surveyors, and foreign languages to every technical diploma. That includes commercial diplomas, which gained the Venice and Naples language faculties. Consequence for identification is low, because the comparisons are industrial against academic and industrial against commercial. It matters only if surveyor or nautical graduates sit in the "technical" sample.
- **C9 (majors): NULL_RESULT.** Engineering plus the courses of the Facoltà di scienze MFN (mathematics, physics, chemistry, geology, natural sciences, biology). ISTAT 1966-67 shows industrial-diploma freshmen in exactly these courses and none in pharmacy, medicine or architecture (ASII vol. XX 1968, Tav. 192 p. 292).
- **C18 "Agricultural science" in the STEM box opened to industrial students: category 2.** Art. 2 opens scienze agrarie only to agrarian and surveyor diplomas. ISTAT shows "—" industrial freshmen in scienze agrarie in 1966-67 and 1968-69 (ASII 1968 Tav. 192, ASII 1970 Tav. 189 p. 288), and 39 in 1967-68 (ASII 1969 Tav. 192 p. 294). The main text list (C9) correctly omits it. The aggregate STEM series in Figure A.3 includes agrarian sciences (section 4).
- **C10 (1961-64 quota with exam): NULL_RESULT.** Art. 3 covers AY 1961-62 to 1964-65. Selection combined a written exam with the diploma grade average, which the paper shortens to "selected with an exam".
- How binding the quota was cannot be checked against the decrees (not accessible). ISTAT is consistent with a binding cap. In 1964-65 only 1,383 industrial-diploma students were first-year in sciences or engineering, against 12,575 industrial graduates in 1963-64 (11.0%), per the student-form survey in ASI 1966 Tav. 111 p. 117 and ASI 1966 p. 147. After the cap, 11,087 entered in 1968-69, against 33,246 graduates in 1967-68 (33.3%).
- **C11 (cap ends 1965): NULL_RESULT on the cap, category 4 on "fully equated".** The quota lapses after 1964-65. Industrial diplomas still gave no access to medicine, law, letters, pharmacy or architecture until 1969, which the paper's own Figure A.1 shows, so "fully equated" holds only for the STEM faculties.
- **C12 (1969 law): NULL_RESULT.** Art. 1 gives access to any course and art. 2 gives individual study plans. "Legge Codignola" is the conventional name.
- **C16 (treated cohorts can enroll): NULL_RESULT.** The law was promulgated on 21 July and published on 3 August 1961, and it is in force from AY 1961-62. The summer-1961 graduates (first Post 1961 cohort) could therefore sit the autumn 1961 concorso. Cohorts 1961-64 entering immediately face the quota years 1961-62 to 1964-65. Cohort 1965 enters 1965-66, after the quota. Cohort 1969 enters 1969-70, covered by Law 910's 31 December 1969 deadline. Art. 1 has no cohort restriction, so earlier cohorts (1958-60) were also eligible, as the paper states.
- The paper's treatment definition does reflect the quota: Post 1961 is a separate phase, and footnote 16 attributes the weaker 1961-64 effects to the caps.
- **C17 (commercial students excluded from STEM until 1969): NULL_RESULT.** Art. 2 and Law 602/1966 give commercial diplomas no science or engineering faculty. ISTAT shows commercial-diploma freshmen in the scientific group at 0 (1959-60, 1960-61), 6 (1966-67), 4 (1967-68) and 4 (1968-69), all in "discipline nautiche", and in engineering at 0-1.
- **C5 and C15 (technical diplomas gave access to business economics before 1961): NULL_RESULT.** TU 1933 art. 143, last paragraph, lists industrial and commercial diplomas for economics. ISTAT 1959-60 shows 1,094 industrial and 8,166 commercial diplomas among first-year economics students (ASI 1962 Tav. 114 p. 119).
- The "statistics" part of C5 is consistent with Law 685 listing statistics. Whether it was open before 1961 was not checked.
- **C1 and C5 ("academic schools could choose any university major"): category 2, low consequence.** In the 1933 rule, maturità scientifica excludes law and letters-philosophy. ISTAT 1959-60 and 1960-61 show "—" maturità-scientifica students in the law group (ASI 1962 Tav. 114, ASI 1963 Tav. 113). By 1964-65 there were 849 (ASI 1966 Tav. 111), so the rule changed in between. I did not identify the amending act.
- The statement is correct for STEM, which is what the design uses.

## 4. Aggregate numbers against ISTAT

**C4 (12,222 in 1960 and 38,627 in 1968): NULL_RESULT, exact reproduction.**

The definition is first-year students ("iscritti al 1° anno") in the scientific group minus Farmacia minus Chimica e tecnologia farmaceutica, plus the Ingegneria biennio propedeutico, plus Scienze agrarie.

- AY 1960-61 (ASI 1962, Tav. 112, p. 117): 6,941 − 1,034 + 5,676 + 639 = **12,222**. The course lines sum to the group total of 6,941.
- AY 1968-69 (ASI 1970, Tav. 98, p. 101): 23,301 − 1,484 − 91 + 14,991 + 1,910 = **38,627**.
- 38,627 / 12,222 = 3.1604, a 216.0% increase.

So the paper's year label t refers to academic year t/t+1. The same definition gives these totals:

| AY | 1960-61 | 1961-62 | 1962-63 | 1963-64 | 1964-65 | 1965-66 | 1967-68 | 1968-69 |
|---|---|---|---|---|---|---|---|---|
| STEM freshmen | 12,222 | 14,227 | 15,517 | 15,773 | 16,643 | 27,367 | 36,697 | 38,627 |

Sources: ASI 1963 Tav. 111 p. 119, ASI 1964 Tav. 106 p. 110, ASI 1965 Tav. 108 p. 121, ASI 1966 Tav. 110 p. 116, ASI 1967 Tav. 116 p. 130, ASI 1969 Tav. 97 p. 99. Growth was +36.2% from 1960-61 to 1964-65 (quota years) and +64.4% from 1964-65 to 1965-66 (cap lifted). This corroborates the narrative in C13. AY 1962-63 is published in ASI 1964, so the gap in Figure A.3A is a gap in the paper's source, not in ISTAT publication.

**C6 (academic schools = 30.9% of graduates in 1960): NULL_RESULT within definitional range.**

Graduates are counted as maturi plus abilitati, all candidates. Liceo graduates are 7,994 + 24,023 = 32,017 in 1959-60 and 8,274 + 23,680 = 31,954 in 1960-61. Technical graduates (agrarian, industrial, nautical, commercial, surveyor, girls') are 44,298 in 1959-60 and 47,119 in 1960-61. Istituti magistrali graduates are 23,044 and 22,734. Sources: ASI 1962 pp. 109-115 and ASI 1963 pp. 109-115, sections "C - Esami".

| School year | Academic share of graduates |
|---|---|
| 1959-60 | 32,017 / 99,359 = 32.22% |
| 1960-61 | 31,954 / 101,807 = 31.39% |
| 1960-61, adding the 2,668 scuole magistrali graduates | 30.59% |

Licei artistici were not in the pages read. The paper's 30.9% falls inside this range. C2's 69% is the complement (100 − 30.9 = 69.1).

**C18 (industrial track = 19%, commercial 23%, academic 31% of the high-school population in 1960): category 4 for the industrial figure.**

| Basis (national, ISTAT) | Industrial | Commercial | Academic |
|---|---|---|---|
| Graduates, 1959-60 | 7.19% | 24.60% | 32.22% |
| Graduates, 1960-61 | 7.95% | 24.51% | 31.39% |
| Enrollment, 1960-61 (641,741 students, ASI 1963 Tav. 103-106) | 14.03% | 23.90% | 32.62% |

The commercial and academic figures are consistent with ISTAT. The industrial 19% matches neither national basis for 1960. It does match the national graduate share in 1967-68 (33,246 / 183,623 = 18.11%, ASII 1970 Tav. 25 p. 20), and it could be a Milan figure. Industrial schools were relatively large in Lombardy: 18,055 of the 1961-62 industrial enrollment (ASI 1963 p. 109). The figure does not state its geography or year basis, so this is not classified as a contradiction.

**C7, C13 (shares 11%, 11.1%, 12.9%, 18.6%): category 4, magnitudes consistent but the denominator is not exactly reproducible.**

Pixel measurement of Figure A.3A at 400 dpi (0.05 = 188.1 px) gives:

| Year | 1960 | 1961 | 1963 | 1964 | 1965 | 1966 | 1967 | 1968 |
|---|---|---|---|---|---|---|---|---|
| Panel A share | .1098 | .1215 | .1364 | .1284 | .1855 | .2044 | .1925 | .1823 |

These match the text values. Dividing the reproduced numerators by the bar heights gives the implied denominators. They are close to ISTAT graduates of the same school year as the freshman year (that is, students graduating in summer t+1, not the cohort that enrolled):

| Year | Implied denominator | ISTAT graduates, same school year | Ratio |
|---|---|---|---|
| 1964 | 129,618 | 130,726 | 0.992 |
| 1965 | 147,531 | 146,673 | 1.006 |
| 1963 | 115,638 | 112,060 | 1.032 |
| 1967 | 190,634 | 183,623 | 1.038 |
| 1960 | 111,311 | 101,807 | 1.093 |
| 1961 | 117,095 | 103,916 | 1.127 |

With the cohort-aligned denominator (graduates of the preceding school year), the shares are 12.30% (1960-61), 13.97% (1961-62), 14.93% (1962-63), 14.85% (1964-65), 20.93% (1965-66) and 21.04% (1968-69). The qualitative pattern the paper describes holds under either denominator: modest growth under the quota and a large step in 1965. The exact level of 11.1% in 1960 needs a denominator of about 110,000, which is roughly 8% more than the graduate counts found.

**C14 (industrial students' STEM share 1.7%, 2%, 6.8%): category 4.**

Panel B bars measure .0167 (1963), .0194 (1964), .0675 (1965), .0755 (1966), .0893 (1967), .0750 (1968), .1039 (1969), .0619 (1973). The ratio B/A is the industrial share of STEM freshmen, which does not depend on the denominator.

| AY | Paper B/A | ISTAT industrial diploma / STEM freshmen | ISTAT industrial + nautical + surveyor / STEM freshmen |
|---|---|---|---|
| 1964-65 | 0.151 | 1,383 / 16,643 = 0.083 (survey, coverage-adjusted about 0.097) | 2,304 / 16,643 = 0.138 |
| 1966-67 | 0.369 | 7,974 / 30,740 = 0.259 | 12,783 / 30,740 = 0.416 |
| 1967-68 | 0.464 | 11,798 / 36,697 = 0.321 | 17,529 / 36,697 = 0.478 |
| 1968-69 | 0.411 | 11,087 / 38,627 = 0.287 | 16,068 / 38,627 = 0.416 |

Sources: ASI 1966 Tav. 111 (survey); ASII 1968 Tav. 192 p. 292; ASII 1969 Tav. 192 p. 294; ASII 1970 Tav. 189 p. 288. Implied industrial counts are 2,515 (1964-65), 17,024 (1967-68) and 15,892 (1968-69), against ISTAT industrial-diploma counts of 1,383 (about 1,610 coverage-adjusted), 11,798 and 11,087. That is 1.4 to 1.6 times (about 1.8 times against the unadjusted 1964-65 survey count).

In three of four years, the pooled count of newly eligible technical diplomas (industrial + nautical + surveyor) is within about 1.5 points of the paper's ratio. In 1966-67 the pooled share overshoots the paper by 4.7 points. One reading is that panel B pools these diplomas under the label "industrial". The paper does not state its numerator, so this stays a hypothesis.

The qualitative claim (small under the cap, about 3-6 times larger after 1965) holds with ISTAT's industrial-only counts as well. In addition, the text's "did not decrease through 1973" conflicts with the paper's own panel B: 1973 = .062 is below 1965 = .068, and the series falls from .104 in 1969 to .062 in 1973.

**Not checked:** the 94.1% (1956) and 93.5% (1967) Milan local-university shares (p. 2614), and Figure A.1's university-side percentages (STEM 23%, non-restricted 23%, restricted 54%). The Annuario dell'istruzione volumes for those years are not online. The 12.7% Milan patent share and the 2.1% population share are outside the reform scope. For reference, the 2.1% matches the comune di Milano 2011 census (1,242,123 / 59,433,744 = 2.09%), not the province.

## 5. Unresolved

1. The ministerial decrees setting the number of quota places for 1961-62 to 1964-65 were not found, so how tight the cap was is shown only indirectly (11% of industrial graduates entering STEM in 1964-65).
2. The numerator of the Figure A.3B industrial series is not identified. ISTAT industrial-diploma counts are 1.4 to 1.6 times lower than the implied numbers in 1964-65, 1967-68 and 1968-69. Industrial + nautical + surveyor fits three of the four checkable years within about 1.5 points, and only the authors' source table would settle it.
3. The exact denominator behind 11.1%, 12.9% and 18.6% is not identified. Graduates of the same school year fit 1963-1967 within 0.8-3.8% (ratios 0.992-1.038), but 1960 and 1961 need denominators 9-13% higher than the graduate counts found.
4. The basis of Figure A.1's 19% industrial share (Milan or national, graduates or enrollment, which year) is not identified.
5. The Annuario dell'istruzione editions before vol. XX (1968), the paper's cited source, are not on ebiblio.istat.it. All pre-1966 diploma-by-course checks use the general Annuario Statistico Italiano, which for 1959-61 and 1964-65 reports a student-form survey with roughly 86% coverage.
6. The act that opened law and letters to maturità scientifica between 1961 and 1964 was not identified.
7. No independent scholarly history of the 1961 law or the 1969 liberalization was read directly. Parliamentary documents on parlamento.it were not accessible.

## Summary table

| claim | paper page | source | verdict (category) | evidence grade | read directly |
|---|---|---|---|---|---|
| Industrial students admitted to university STEM for the first time in 1961 (Law 685/61) | 2610, 2612 | L. 685/1961 arts. 2, 5 (GU 191/1961 pp. 3050-51); TU 1933 art. 143; ASI 1962 Tav.114, ASI 1963 Tav.113 (0 industrial in engineering pre-reform) | NULL_RESULT | LEGAL + OFFICIAL-STATISTIC | yes |
| Affected majors: engineering, mathematics, physics, natural sciences, biology, geology, chemistry | 2612-2613 | L. 685/1961 art. 2; ASII 1968 Tav.192 | NULL_RESULT | LEGAL + OFFICIAL-STATISTIC | yes |
| "This policy did not change any other restriction" / "the only change" | 2610 fn.1; A1 | L. 685/1961 art. 2 (also opens sciences/engineering to nautical, agrarian, surveyor; languages to all technical incl. commercial) | 2 Contradicts primary source (low consequence for identification) | LEGAL | yes |
| Agricultural science among majors opened to industrial students | A1 | L. 685/1961 art. 2 (scienze agrarie: agrari and geometri only); ASII 1968/1970 (no industrial in sc. agrarie) | 2 Contradicts primary source (minor) | LEGAL + OFFICIAL-STATISTIC | yes |
| 1961-64 restricted slots, selection by exam | 2613, 2629 fn.16 | L. 685/1961 art. 3 (AY 1961-62 to 1964-65, written exam + diploma grade) | NULL_RESULT | LEGAL | yes |
| Number of quota places each year | 2613 | ministerial decrees under art. 3 | 3 Unverifiable (not accessible) | n/a | no |
| Cap ends 1965 | 2613 | L. 685/1961 art. 3 | NULL_RESULT | LEGAL | yes |
| Industrial students "fully equated" to academic from 1965 | 2613 | L. 685/1961 art. 2 (no medicine, law, letters, architecture, pharmacy) | 4 Unusual but possible (true for STEM only) | LEGAL | yes |
| Treated cohorts 1961-64, 1965-68, 1969-73 could enroll as described | 2617 fn.7 | L. 685/1961 art. 5 (in force AY 1961-62), art. 3; L. 910/1969 art. 1 (1969-70 enrollment to 31 Dec 1969) | NULL_RESULT | LEGAL | yes |
| 1969 law: access to any major, free curricula | 2613 fn.4 | L. 910/1969 arts. 1-2 | NULL_RESULT | LEGAL | yes |
| Commercial students excluded from STEM until 1969 | 2618, 2629 | L. 685/1961 art. 2; L. 602/1966; ASII 1968-70 (commercial in STEM 0-6) | NULL_RESULT | LEGAL + OFFICIAL-STATISTIC | yes |
| Technical diplomas gave access to business economics before 1961 (incl. Bocconi) | 2612, 2614 fn.5 | TU 1933 art. 143 last para.; ASI 1962 Tav.114 (1,094 industrial in economics 1959-60) | NULL_RESULT | LEGAL + OFFICIAL-STATISTIC | yes |
| Academic schools gave access to any major | 2612, A1 | TU 1933 art. 143 (maturità scientifica excludes law, letters); ASI 1962/1963 (0 sci-maturità in law) | 2 Contradicts primary source (low consequence) | LEGAL + OFFICIAL-STATISTIC | yes |
| 12,222 STEM freshmen in 1960 | 2610 | ASI 1962 Tav.112 p.117 (AY 1960-61): 6,941-1,034+5,676+639 | NULL_RESULT (exact) | OFFICIAL-STATISTIC | yes |
| 38,627 STEM freshmen in 1968; +216% | 2610 | ASI 1970 Tav.98 p.101 (AY 1968-69): 23,301-1,484-91+14,991+1,910 | NULL_RESULT (exact) | OFFICIAL-STATISTIC | yes |
| Academic = 30.9% of HS graduates in 1960; others 69% | 2609, 2612 | ASI 1962/1963 Esami: 30.6-32.2% | NULL_RESULT | OFFICIAL-STATISTIC | yes |
| Industrial track 19% of HS population in 1960 (commercial 23%, academic 31%) | A1 | ASI 1962/1963: industrial 7.2-8.0% of graduates, 14.0% of enrollment; commercial and academic consistent | 4 Unusual but possible (basis unstated, possibly Milan) | OFFICIAL-STATISTIC | yes |
| STEM share 11% 1958-60, 11.1% 1960, 12.9% 1964, 18.6% 1965, persists to 1973 | 2612-2613, A3 | ASI 1962-1970 numerators reproduced; denominators fit within 1-13% | 4 Unusual but possible (denominator not exactly reproducible; pattern confirmed) | OFFICIAL-STATISTIC | yes |
| Big jump in STEM freshmen when cap lifted (1965) | 2613 | ASI 1966/1967: 16,643 to 27,367 (+64.4%) | NULL_RESULT | OFFICIAL-STATISTIC | yes |
| Industrial STEM share 1.7% 1963, 2% 1964, 6.8% 1965 | 2613, A3 | ASI 1966 Tav.111; ASII 1968-70: industrial-only counts 1.4-1.6x below implied (about 1.8x unadjusted in 1964-65); ind+naut+geom fits 3 of 4 years | 4 Unusual but possible (numerator definition unresolved) | OFFICIAL-STATISTIC | yes |
| Industrial share "did not decrease through 1973" | 2613 | paper's own Figure A.3B (1973 = .062 < 1965 = .068) | 4 Unusual but possible (text overstates own figure) | n/a (internal) | yes |
| 1962 (A) and 1961-62 (B) observations missing | A3 | ASI 1964 Tav.106 publishes AY 1962-63 by course | NULL_RESULT (gap is in paper's source series, not ISTAT) | OFFICIAL-STATISTIC | yes |
| 94.1% (1956) / 93.5% (1967) of Milan students at local universities | 2614 | ISTAT Annuario dell'istruzione for those years | 3 Unverifiable (not accessible) | n/a | no |
