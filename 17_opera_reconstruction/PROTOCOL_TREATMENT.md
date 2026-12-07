# Treatment reconstruction protocol (fixed 2026-12-06, before any re-estimation with a rebuilt treatment)

Goal: rebuild the copyright treatment of Giorcelli and Moser (2020) from historical legislative sources, state by state and
year by year, 1781-1820, and re-estimate Table 3 column 1 (OLS with constant) and column 5 (Poisson) with (i) the paper's
counts and (ii) Corago counts, under the paper's treatment and under the rebuilt treatment. Report all four, whatever they show.

Paper's coding: copyright_post1801 = 1 for Lombardy and Venetia from 1801, 0 for the other six states in all years.
Paper's stated basis: Legge 19 Fiorile anno IX (9 May 1801) of the Cisalpine Republic; the claim that "copyrights and other
laws of the Cisalpine Republic applied to Venetia in 1801" although Venice was Austrian until Pressburg (1805); the claim that
the other states that came under French rule had no copyright law (Foa 2001b, 64).

Definition fixed in advance: a city-year is treated if a statute granting authors or composers an exclusive right over their
works (printing/engraving and/or public performance) was legally in force in the territory containing that city for the
majority of the year (in force by 1 July). Sources must be the legal text (Bollettino delle leggi, Bulletin des lois,
Raccolta degli atti) or a scholarly legal history that cites it. A claim without such a source is coded "unresolved".

Questions, one per territory:
Q1 Lombardy cities (Milan, Mantua, Brescia, Bergamo): date the 1801 law took effect, continuity through the Italian Republic
   (1802-05), Kingdom of Italy (1805-14), Austrian restoration (1814-20).
Q2 Venetia cities (Venice, Padova, Vicenza, Rovigo, Verona): which law applied 1798-1805 under Austria; when Cisalpine/Italian
   copyright law was extended after Pressburg (1806); Verona split at the Adige (1801).
Q3 Piedmont/Liguria (Turin, Genoa): did the French 1791/1793 laws (and Code penal 1810 arts. 425-429) apply after annexation
   (Piedmont 1802, Liguria 1805)? Until when (restoration 1814)?
Q4 Duchy of Parma (Parma, Piacenza): French annexation 1808, same question.
Q5 Tuscany (Florence, Livorno): annexation 1808, same question.
Q6 Papal State (Rome, Bologna, Ferrara, Ancona): Legations in the Cisalpine Republic 1797-1814 (Bologna, Ferrara), Rome annexed
   1809, Ancona in the Kingdom of Italy 1808.
Q7 Modena/Reggio: part of the Cisalpine Republic from 1797, so did the 1801 law apply there?
Q8 Two Sicilies (Naples, Messina, Palermo): any author-right law under Joseph/Murat (1806-15)?

Aggregation: state-year treatment = share of the paper's cities of that state that are treated (variant S), and an
indicator for any treated city with a premiere-weighted share (variant W, weights = paper's 1781-1800 premieres by city).
The paper's state boundaries are kept so the outcome is unchanged. City-level estimation is a further variant.

No coding decision is revised after seeing estimates. Unresolved items get both codings, reported separately.
