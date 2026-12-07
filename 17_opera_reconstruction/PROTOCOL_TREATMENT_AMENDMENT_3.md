# Treatment protocol, amendment 3 (2026-12-06, historical corrections, version R6b)

Written before any R6b estimate was seen. Inputs: legal_spells_r6b.csv, city_jurisdiction_r6b.csv. Outputs: round6/R6b/.
R6a is the implementation-only baseline; differences between R6a and R6b come from the legal changes below and nothing else.
The research agent's targets were chosen after round 5 estimates were seen (amendment 2). Every coding below follows the
documents, whichever way the coefficient moves. Sources: treatment_sources_round5.md and the source column of the spells file.

Legal changes:
- French departments named in the imperial decree of 30 June 1810 (Bulletin des lois 4e serie t. XII pp. 547-548, art. 1, text
  verified on the scan): Tuscany (Arno, Mediterranee, Ombrone), Liguria (Genes, Montenotte, Apennins), Parma (Taro), Piedmont
  (Doire, Marengo, Po, Sesia, Stura). French laws in force and not yet declared executory there become binding on publication.
  Publication and performance rights coded P from 1 January 1811, the first full year after the decree. Before that the
  existing R blocks stay, ending 31 December 1810. The date of local publication is not verified. Rome (Tibre, Trasimene) is
  not named, so FRENCH_ANNEX_ROME is unchanged.
- Austrian Venetia 1801-1806: no general author right (1803 penal code treats reprinting as a censorship offence; the 1806
  decree speaks of privileges). Publication R as block AUSTRIAN_PRIVILEGES, low = 0, high = privileges count. Performance U.
- 1806 extension decree (text verified, art. I): effective early July 1806, so 1806 is U in Venetia and reunited Verona.
  The VEN1806_EFFECTIVE block is closed. 1807 stays the first treated year.
- Lombardy-Venetia: 1814-15 stays R (LV_TRANSITION_CIS, no repeal of the 1801 law found). From 1816 publication is R
  (LV_CENSOR_PUB: censorship-based reprint permission for the first printer or the author, Milan 1818, Venice 1819, text
  verified) and performance is U (no performance clause in the ABGB or the censorship rules).
- City jurisdictions: Novara follows Piedmont from 21 May 1814 (handover date approximate). Massa moves to the Principality
  of Lucca from 30 March 1806 (R, law of the principality unverified). Guastalla moves to the Kingdom of Italy from 24 May 1806
  (R, no decree publishing the 1801 law there found). All three are outside the 24 paper cities.

Still unresolved: Naples 1811 performance right (H2_noNaples is the stricter benchmark), the 22 April 1816 Milan censorship
instructions, local publication of the 1810 decree in Florence, Restoration dates in Modena and the Legations.
