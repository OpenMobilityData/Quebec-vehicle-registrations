# Historical series: the island of Montréal from 1980, per 1,000 residents, and the long record from 1899

This folder holds the provenance of the series that go back before the open data
of 2011: where each figure was published, on which page, how it was read, and
which tests were run before a source was joined to another. The figures
themselves are in `derived/tables/` (the files whose name begins with
`history_`), the charts in `derived/figures/island-series/`,
`derived/figures/per-1000-residents/` and `derived/figures/long-record/`, and
the text in the note (sections « The island of Montréal, 1980–2025 », « Per
1,000 residents » and « The long record, 1899–2025 »).

The sources are publications of public bodies and one doctoral thesis. They
are named here with a link where one exists; **their files are not reproduced
in this repository.** The tables were assembled from them on December 6, 2026.
On December 7, 2026 two sets of rows of the long record were taken from their
primary pages, read that day: the City's rows of 1907–1923 and the registration
figures of 1965–1971 (see « The long record » and « Rows revised on December 7,
2026 »). In a second revision the same day, the City's rows of 1924–1938 were
taken from the yearbook's volumes of 1925 to 1939, and seven rows were added
for the island, 1932–1938, sums of the yearbook's rows made for this record
(see « Rows revised on December 7, 2026, second revision »).

## Two territories, never mixed

- **The island of Montréal** is the SAAQ's administrative region 06 (MRC 66):
  the municipality of Montréal and the fifteen other municipalities of the
  island. It is the territory of the long series, because the SAAQ publishes
  vehicles in circulation by administrative region.
- **The municipality of Montréal** (code 66023) has no published series of
  vehicles before 2011 that was found. Its lines begin in 2011 (the open data)
  and its automobiles and light trucks of 2023 and 2024 are inferred, as
  everywhere in this repository.

No figure of one is used for the other.

## Status words

| In this file | In the tables' `status` column | Meaning |
|---|---|---|
| read on the page | `Claude` | read on the page image, in the born-digital text or in the cells of the file, on December 6, 2026 (the yearbook's pages of 1907–1923, its table by city for 1924, 1929 and 1932–1938, its tables of the towns and of the counties for the island's sums of 1932–1938, and the registrar's table of 1965–1971: on December 7, 2026) |
| read on the scanned page by eye | `reader` | read by eye on a rendered image of a scanned page, in a separate reading pass, and not read a second time; the scans' text layers were too poor to confirm these figures by program. Since the second revision of December 7, 2026 also: the yearbook's table by city for 1925–1928, 1930 and 1931, read by eye by a reader only on the page images of BAnQ numérique |
| secondary source | `Claude (thesis page)` | a table in a thesis that cites the original publication; the thesis page was read. Since December 7, 2026 only the island's rows of 1915–1931 have this status: the thesis adds up rows of the original publication, and its sums were re-added on the original's pages for 1915 and 1923, and from the readers' figures of the original's rows for 1924–1931 |

The readings were made by Claude (Anthropic), which wrote this repository's
code under the author's direction; a figure was entered only from the page or
the file, never from a search result or a summary.

## The rule for joining a source (written before any source was read)

A source is joined to the open-data series only on evidence, in this order:

1. its own definition (what is counted, on what date, how a vehicle is assigned
   to a place);
2. overlap years: where the source also gives years from 2011 on, its figure is
   set beside the open-data count for the same territory. A difference of 1 %
   or less in every overlap year: the same series. More than 1 % and at most
   3 %, with a stable sign: a separate, labelled series, never spliced. More
   than 3 %, or an unstable sign: not joined;
3. a chain: a source that ends before 2011 must overlap a source that passed
   test 2, and pass the same thresholds against it;
4. a source with no overlap and no chain is shown as context, never on the
   same line.

The thresholds (1 % and 3 %) were written before any source was read. The
author confirmed them after the first results had been seen; they were not
changed. Where two sources give the same year, the SAAQ's own publication is
the series and the other is a check.

## Sources of the island's series (`history_island_series.csv`)

| Years | Issuer, title, edition | Table, page | Read | Link |
|---|---|---|---|---|
| 1980–1988 | Régie de l'assurance automobile du Québec, « Statistiques du parc des véhicules routiers au Québec, 1970-1988 » (Dossier statistique, 1990; ISSN 1180-5870) | Tableau 31, printed p. 70: region of residence Montréal, total and categories « Promenade », « Commercial », « Transport de personnes » | read on the page (page image); the table adds up to its printed totals in every year | <http://www.santecom.qc.ca/Bibliothequevirtuelle/santecom/35567000015567.pdf> |
| 1992–1995 | Statistics Canada, « Road Motor Vehicles, Registrations », catalogue 53-219, yearly issues | Table 2, Québec by region of residence, row « Communauté urbaine de Montréal »: passenger automobiles, trucks and buses, total (PDF p. 18) | read on the scanned page by eye; 1992, 1994 and 1995 also found in the text layer; 1993 by eye only | <https://publications.gc.ca/site/eng/9.818517/publication.html> |
| 1996–1998 | the same, issues for 1996, 1997 and 1998 | Table 2, same row (PDF pp. 17, 16 and 18) | read on the page, in a browser | the 1997 issue: <https://www150.statcan.gc.ca/n1/pub/53-219-x/53-219-x1997000-eng.pdf> |
| 1998–1999 | SAAQ, « Bilan 2003 : accidents, parc automobile et permis de conduire » (ISSN 1200-2593) | Tableau 86, rows « Montréal (06) », printed pp. 150–155 (1998–2003); definition, printed p. 122 | read on the page (born-digital text) | <http://www.bv.transports.gouv.qc.ca/per/0791025/02_2003.pdf> |
| 2000–2010 | SAAQ table republished by the Ville de Montréal (Montréal en statistiques): « Nombre de véhicules en circulation selon le lieu de résidence du propriétaire, agglomération de Montréal », workbook 2000–2020, 45 rows by type of use and type of vehicle; file last saved February 16, 2022 | the whole sheet; its notes: « Nombre de véhicules autorisés à circuler au 31 décembre de chaque année », « Source : Société de l'assurance automobile du Québec » | read on the page (every cell, by program) | <https://ville.montreal.qc.ca/portal/page?_pageid=6897%2C67889677&_dad=portal&_schema=PORTAL> |
| 2011–2022 | SAAQ, open data « Véhicules en circulation » (files of December 18, 2023) | counted here for region 06 and for the municipality | this repository's pipeline | see the main README |
| 2023–2025 | SAAQ, tables released under the access Act to another requester, file 03.06.35334 (reply of July 20, 2026) | rows of region 06 | this repository, [`saaq-released-tables-03.06.35334/`](../saaq-released-tables-03.06.35334/README.md) | there |
| 2023–2024, municipality | SAAQ, files released under the access Act, file 03.06.34729 | all vehicles counted; automobiles and light trucks **inferred** | this repository's pipeline | see the main README |

**What the SAAQ counts** (Bilan 2003, printed p. 122): « Le nombre de véhicules
en circulation correspond au nombre des véhicules dont la plaque
d'immatriculation est en vigueur en date du 31 décembre de chaque année. Les
véhicules remisés, mis au rancart ou dont la plaque a été annulée pour toute
autre raison avant cette date ne sont donc pas inclus dans le total. De plus,
les remorques et les véhicules utilisés exclusivement dans les gares, les
ports et les aéroports n'ont pas été considérés ». A business's vehicle is
assigned to « le lieu de localisation du siège social ou d'une succursale »
(its glossary).

**Columns.** `island_all_vehicles`; `island_automobiles_light_trucks_every_use`
(personal, institutional or commercial, taxi, restricted and off-network; for
1998–1999 without the restricted and off-network ones, 755 in 2000);
`island_automobiles_light_trucks_personal_use` (« promenade »; from 2000);
`island_automobiles_trucks_buses_road_network` (automobiles and light trucks,
taxis, buses, school buses, trucks and road tractors: the federal table's
measure, without motorcycles, mopeds, tool vehicles and off-road vehicles;
from 1998 computed from the SAAQ's categories);
`context_regie_promenade_commercial_transport_de_personnes` (the sum of three
of the Régie's six categories, context only); the two municipality columns;
`source` and `status` for each year.

## The tests and their results (`history_tests_island.txt`)

- **2000–2010, the same series.** In the ten years 2011 to 2020 that the
  workbook shares with the open data, every one of the 320 cells compared
  (32 rows, ten years) equals the open-data count for region 06. The
  workbook's own sums hold in all 21 years. Its automobiles and light trucks
  of every use lack the 27 to 47 automobiles a year that the open data class
  under « autres ». The SAAQ's own editions print the same totals for the
  years read (2011 edition, 2006–2011; 2017 edition, 2012–2017); the total of
  2011 is 899,220 in the 2011 edition and 899,221 in the open data.
- **1998–1999, joined by a chain.** In 2000–2003 the 2003 edition is within
  0.01 % of the workbook on the total (+0.007 to +0.008 %) and within 0.03 %
  on automobiles and light trucks on the road network (+0.023 to +0.028 %).
  Its personal-use class alone is 1.9 to 2.2 % lower (616,719 against
  628,780 in 2000; 648,371 against 663,274 in 2003; an earlier classification): by the rule it is not joined, and the personal-use line
  begins in 2000.
- **1992–1997, a third measure with one overlap year.** In 1998 Statistics
  Canada's total (733,903) is within 12 vehicles of the SAAQ's automobiles and
  light trucks, taxis, buses, school buses and trucks of the 2003 edition
  (733,915); its passenger automobiles are 600,715 against 600,722 and its
  trucks and buses 133,188 against 133,193. The federal table is therefore
  the SAAQ's count of road vehicles of four wheels or more. Neither « all
  vehicles » nor « automobiles and light trucks of every use » can be derived
  from it: it is drawn as its own line. Before 1995 light trucks are in its
  passenger column, so only its total is comparable across 1992–1998; that
  the total's definition did not change in 1992–1994 rests on continuity
  (712,678 in 1994, 712,236 in 1995), not on a test.
- **1980–1988, context only.** The Régie's categories come from plate
  prefixes; « Promenade » does not separate automobiles from light trucks and
  has a break in 1987; no year is shared with a source that passed a test.
  Its total and the sum of three of its categories are drawn dotted, with
  hollow markers, and joined to nothing.
- **2023–2025.** The SAAQ's published total for the island equals the number
  of rows of the released file for 2023 (998,639) and is one more for 2024
  (995,777 against 995,776).
- **The tables against this repository's own tables.** `scripts/history.py`
  checks, at each run, the municipality's two columns against
  `vehicles_by_municipality.csv` and `type_by_municipality.csv`, the island's
  automobiles and light trucks of 2011–2022 against the sum of its
  municipalities, the island's 2023–2025 against
  `published_montreal_region_2023_2025.csv`, every rate per 1,000 residents
  against the counts and the residents, and the long record against the
  island table.

## Population (`history_island_per_1000.csv`, `history_island_per_1000_aged_14_and_over.csv`, `history_municipality_per_1000.csv`)

Institut de la statistique du Québec, estimates of July 1, on the boundaries
of 2025; 2022 to 2024 marked revised, 2025 provisional. Read on the page, in a
browser (a program receives the pages without their tables).

| Series | Table | Link |
|---|---|---|
| Region 06, all ages, 1986–2025 | « Estimations de la population et indicateurs d'accroissement des régions administratives » | <https://statistique.quebec.ca/fr/produit/tableau/3595> |
| Region 06, by single year of age, 1996–2025 (ages 0 to 13 summed here and taken from the total; the table's totals equal the first table's in every year) | « Estimations de la population des régions administratives selon l'âge et le genre » | <https://statistique.quebec.ca/en/produit/tableau/population-age-sex-median-administrative-regions-quebec> |
| Municipality of Montréal: 2001, 2006, 2011, 2016 and 2021 to 2025 only | « Estimations de la population des municipalités de 25 000 habitants et plus » | <https://statistique.quebec.ca/fr/produit/tableau/estimations-de-la-population-des-municipalites-de-25-000-habitants-et-plus> |

A rate is the vehicles of December 31 over the residents of July 1 of the same
year. Residents aged 14 and over are the denominator of the Institut's own
rate of vehicles in circulation; by age the estimates begin in 1996. These are
counts of registered vehicles over a population estimate; they are not a
measure of use. A rate moves with the estimate as much as with the vehicles,
and the estimates of 2022 to 2024 can be revised again.

## The long record (`history_long_record.csv`)

Segments that count different things, for territories that changed. Nothing
is joined and no gap is filled.

| Series in the table | Years | What is counted | Source | Read |
|---|---|---|---|---|
| `city` | 1907–1923 | motor vehicles registered in the year by owners domiciled in the City of Montréal (the 1915 volume, p. 538: « par des propriétaires ayant leur domicile »), trucks and motorcycles included, farm tractors included where the table has them (2 in 1919, 3 in 1922, 6 in 1923) | Québec, Bureau des statistiques, « Annuaire statistique », volumes of 1915 to 1924, on BAnQ numérique (volumes and pages below) | read on the page, December 7, 2026 |
| `island` | 1915–1931 | cities, towns or counties of the island as the yearbook grouped them (the territory varies): the thesis's sums of the yearbook's rows, farm tractors left out where it could | D. Veilleux, PhD thesis, McGill University, 1998, Tableau 2.2, p. 120, citing « Québec, Annuaire statistique » (<https://escholarship.mcgill.ca/concern/theses/cv43nz905>) | secondary source: the thesis page was read; the sums of 1915 and 1923 were re-added on the yearbook's pages; those of 1924–1931 were re-added from the yearbook's rows as the readers read them and agree with the thesis's, that of 1928 to within one (second revision, below); those of 1916–1922 were not re-added |
| `city` | 1924–1938 | motor vehicles (« automobiles ») registered in the year: the City's row of the yearbook's table by city (1924 and 1925: by kind of vehicle, trucks, motorcycles and taxis included, and 8 farm tractors in 1924; from 1926 one figure a city; 1936: the volume says trailers are included). The federal reports (catalogue 53-201, the row of 1939–1944 below; read on the scanned page by eye) print the same figure for 1926–1935 and 31,787 (1924), 36,274 (1925), 68,064 (1936), 70,145 (1937), 70,741 (1938). No sentence on the owner's domicile was found in these volumes (reader only) | Québec, Bureau des statistiques, « Annuaire statistique », volumes of 1925 to 1939, on BAnQ numérique, the table of motor vehicles registered by city (volumes and pages below, second revision) | 1924, 1929 and 1932–1938 read on the page, December 7, 2026; 1925–1928, 1930 and 1931 read by eye by a reader only, the same day |
| `island` | 1932–1938 | sums made for this record, by the construction of the thesis table: the island's five cities (Montréal, Lachine, Outremont, Verdun, Westmount), its towns as printed (16 to 18 rows, Île-Dorval included) and the rural municipalities of the counties of Hochelaga and Jacques-Cartier; 1936: the volume says trailers are included | the same yearbook, volumes of 1933 to 1939: the tables of motor vehicles registered in the cities, in the towns and in the counties (pp. 405–407; 395–397; 386–387; 365–367; 394–395; 378–380; 393–394) | the five cities, the towns and the counties read on the page, December 7, 2026 (the towns and the counties first by eye by a reader, then on the page the same day: every figure the same); the sums carry the status « read on the page » |
| `city` | 1939–1944 | registrations as compiled by the province; the headings vary (sums with trailers) | Dominion Bureau of Statistics, « The Highway, the Motor Vehicle and the Tourist in Canada » (1924–1927) and « The Highway and the Motor Vehicle in Canada » (1928–1944), catalogue 53-201, table of registrations by cities or municipalities (<https://publications.gc.ca/site/eng/9.843811/publication.html>, <https://publications.gc.ca/site/eng/9.817942/publication.html>) | read on the scanned page by eye |
| `city` | 1945–1953 | licences issued, by issuing office (1945: a sum of three columns, trailers included) | Dominion Bureau of Statistics, « The Motor Vehicle in Canada », catalogue 53-203, Table 4 (<https://publications.gc.ca/site/eng/9.818005/publication.html>) | read on the scanned page by eye |
| `island` | 1941–1946 | county rows; with Île Jésus in 1943–1946; sums with trailers where no total is printed | catalogues 53-201 and 53-203 | read on the scanned page by eye |
| `island` | 1947–1956 | licences issued by issuing office, counties of the island (1947–1948: Hochelaga and Jacques-Cartier) | catalogue 53-203, Table 4 | read on the scanned page by eye |
| `city`, `island` | 1957–1959 | vehicles by the owner's home address (a private list company) | catalogue 53-203, Table 4 | read on the scanned page by eye |
| `transactions` | 1961–1964, 1972–1976 | « Metropolitan », « Island » or « Islands »: registration transactions, by owner's address to 1963, by issuing office from 1964, trailers included. **In the table, not drawn** | Dominion Bureau of Statistics, then Statistics Canada, « The Motor Vehicle, Part III, Registrations », catalogue 53-219 (<https://publications.gc.ca/site/eng/9.818515/publication.html>, <https://publications.gc.ca/site/eng/9.818517/publication.html>) | read on the scanned page by eye |
| `transactions` | 1965–1971 | row « Montréal (l'archipel) » (1965), then « Montréal "Les Iles" »: registrations issued in the calendar year at the offices, trailers, snowmobiles and farm tractors included; from 1968 the plates issued by mail are a separate line, not shared among counties (428,498 in 1968). The reports do not define « l'archipel » or « Les Iles »; the name, and the absence of any row for Laval or Île Jésus in the lists of counties (read by eye on the scanned pages), point to more than the island of Montréal. **In the table, not drawn** | the registrar's own table: annual reports of the ministère des Transports et Communications (1964-65 to 1969) and of the ministère des Transports (1970 and 1971-72), chapter « Bureau des véhicules automobiles », table « Immatriculation (par comté) des véhicules automobiles » (the ministry's digital library: <http://www.bv.transports.gouv.qc.ca/per/1161046/>, <http://www.bv.transports.gouv.qc.ca/per/0575911/>) | 1965, 1967, 1968, 1969 and 1970 read on the page, December 7, 2026; 1966 and 1971 read on the scanned page by eye |
| `circulation` | 1980–1988 | vehicles in circulation at the end of December, region of Montréal, total | Régie, 1990, Tableau 31 (above) | read on the page |
| `fourwheel` | 1992–1997 | vehicles in circulation, Communauté urbaine de Montréal: automobiles, trucks and buses | Statistics Canada, 53-219, Table 2 (above) | as above |
| `circulation` | 1998–2025 | vehicles authorized to circulate on December 31, island (region 06), all vehicles | the SAAQ's series of `history_island_series.csv` | as above |

The federal reports say of the Québec figures before 1980 that they are
registration transactions and that « the transactions count tended to overstate
the number of vehicles on the road in Quebec » (catalogue 53-219, issue for
1980; from the scan's text layer): the figures of 1961–1976 are not a count of vehicles and are not drawn.
Nothing was found in the reports of 1924–1944 on how a vehicle is assigned to a
city or on the date in the year. The City's territory grew by annexation over
these years.

### Rows revised on December 7, 2026

**The City, 1907–1923: Québec's « Annuaire statistique » itself.** Until
December 7, 2026 these rows came from the thesis table (a secondary source).
They now come from the yearbook's own pages, read on BAnQ numérique that day,
one record a volume (`https://numerique.banq.qc.ca/patrimoine/details/52327/<id>`):

| Year of the count | Volume (record id) | Page | Figure for the City of Montréal |
|---|---|---|---|
| 1907–1914 | 1915 ([4782850](https://numerique.banq.qc.ca/patrimoine/details/52327/4782850)) | p. 539; the definition on p. 538 | 162, 210, 306, 489, 1,234, 2,260, 3,328, 3,931 |
| 1915 | 1916 ([4782851](https://numerique.banq.qc.ca/patrimoine/details/52327/4782851)) | p. 484 | 4,035 |
| 1916 | 1917 ([4782852](https://numerique.banq.qc.ca/patrimoine/details/52327/4782852)) | p. 433 | 5,491 |
| 1917 | 1918 ([4782853](https://numerique.banq.qc.ca/patrimoine/details/52327/4782853)) | PDF p. 456 | 6,859 |
| 1918 | 1919 ([4782854](https://numerique.banq.qc.ca/patrimoine/details/52327/4782854)) | PDF p. 471 | 9,167 |
| 1919 | 1920 ([4782855](https://numerique.banq.qc.ca/patrimoine/details/52327/4782855)) | p. 381 | 11,256, of which 2 farm tractors |
| 1920 | 1921 ([4782856](https://numerique.banq.qc.ca/patrimoine/details/52327/4782856)) | p. 400 | 13,550 |
| 1921 | 1922 ([4782857](https://numerique.banq.qc.ca/patrimoine/details/52327/4782857)) | p. 278 | 19,032 |
| 1922 | 1923 ([4782858](https://numerique.banq.qc.ca/patrimoine/details/52327/4782858)) | p. 338 | 21,764, of which 3 tractors |
| 1923 | 1924 ([4782859](https://numerique.banq.qc.ca/patrimoine/details/52327/4782859)) | p. 392 | 25,997, of which 6 tractors |

The 1915 volume says of its table (p. 538): « Le tableau II fait connaître le
nombre d'automobiles enregistrés par des propriétaires ayant leur domicile dans
les 25 cités et villes les plus populeuses de la province de Québec, depuis
1907 »: a vehicle is placed by its owner's domicile. A note on the same page
names the director of the Bureau des automobiles, Département du Trésor, as the
source of the figures of its Tableau I (the province). The tables are titled
« automobiles » or « véhicules-moteurs »; the breakdowns by kind that were read
(1915 and 1923) include trucks and motorcycles.

One figure was printed and later replaced: the 1917 volume's table « depuis
1907 » prints 7,403 for Montréal in 1916, where its own table by kind of
vehicle (p. 433) and the volumes of 1919 and 1922 print 5,491. The row is
5,491.

Three values changed with the source: 1919 is 11,256 (the thesis table prints
11,254), 1922 is 21,764 (21,761) and 1923 is 25,997 (25,991). The yearbook's
totals include 2, 3 and 6 farm tractors, which the thesis table leaves out. The
other fourteen years are the same in both. On the charts these years are now
drawn like the City's other years (solid line, filled markers).

**The island, 1915–1931: unchanged.** The values and the source are the thesis
table's, which adds up the yearbook's rows for the island's cities and towns.
Its sums of 1915 (5,109) and 1923 (29,589) were re-added on the yearbook's
pages on December 7, 2026 and give the thesis's figures (1915: the rows of the
island's cities and towns that were read; 1923: the island's five cities, less
11 tractors); the sums of 1916–1922 were not re-added. These rows stay a
secondary source, drawn dotted with hollow markers.

**Registrations issued, 1965–1971: the registrar's own table.** Until December
7, 2026 these rows came from the federal reports (catalogue 53-219), which
print « 780,000 », « Estimated », for 1968 and are not legible for 1970 in the
scan read. They now come from the table by county of the ministry's annual
reports (above): 608,460 (1965), 596,246 (1966), 737,557 (1967), 446,403
(1968), 476,243 (1969), 509,269 (1970), 557,324 (1971). The federal reports
print the same figures for 1965, 1966, 1967, 1969 and 1971. From 1968 the
plates issued by mail are a separate line of the registrar's table, not shared
among counties (428,498 in 1968). These are registrations issued, not a count
of vehicles, for a territory the reports do not define; they stay in the table
and are not drawn.

### Rows revised on December 7, 2026, second revision: the yearbook's volumes of 1925 to 1939

**The City, 1924–1938: the yearbook's table by city.** Until this revision
these rows came from the federal reports (catalogue 53-201, read on the scanned
page by eye). They now come from the table of motor vehicles registered by
city in Québec's « Annuaire statistique », volumes of 1925 to 1939, read on
BAnQ numérique on December 7, 2026, one record a volume
(`https://numerique.banq.qc.ca/patrimoine/details/52327/<id>`). The volumes
were read by eye in two separate reading passes (first those of 1925, 1930,
1935 and 1939, then the eleven others; the second pass was not given the
figures already held); the tables of the cities for nine of the fifteen
years were then read on the page. The printed page is that of the table of
the cities:

| Year of the count | Volume (record id) | Page | Figure for the City of Montréal | Read |
|---|---|---|---|---|
| 1924 | 1925 ([4782860](https://numerique.banq.qc.ca/patrimoine/details/52327/4782860)) | p. 436, « 20—Véhicules automobiles enregistrés dans la province de Québec, en 1924-25. », stub « ENREGISTRÉS A » | 31,742 (23,869 voitures de promenade, 5,474 camions, 40 autobus, 1,103 motocyclettes, 8 tracteurs, 1,248 taxis) | read on the page |
| 1925 | 1926 ([4782861](https://numerique.banq.qc.ca/patrimoine/details/52327/4782861)) | p. 392 | 36,222 | reader only |
| 1926 | 1927 ([4782862](https://numerique.banq.qc.ca/patrimoine/details/52327/4782862)) | p. 386 | 40,280 | reader only |
| 1927 | 1928 ([4782863](https://numerique.banq.qc.ca/patrimoine/details/52327/4782863)) | p. 361 | 47,140 | reader only |
| 1928 | 1929 ([4782864](https://numerique.banq.qc.ca/patrimoine/details/52327/4782864)) | p. 369 | 55,347 | reader only |
| 1929 | 1930 ([4782865](https://numerique.banq.qc.ca/patrimoine/details/52327/4782865)) | p. 371, « 14—Nombre d'automobiles enregistrés dans les cités de la Province, en 1929. » | 62,627 | read on the page |
| 1930 | 1931 ([4782866](https://numerique.banq.qc.ca/patrimoine/details/52327/4782866)) | p. 386 | 65,667 | reader only |
| 1931 | 1932 ([4782867](https://numerique.banq.qc.ca/patrimoine/details/52327/4782867)) | p. 382 | 65,321 | reader only |
| 1932 | 1933 ([4782868](https://numerique.banq.qc.ca/patrimoine/details/52327/4782868)) | p. 406 | 62,539 | read on the page |
| 1933 | 1934 ([4782869](https://numerique.banq.qc.ca/patrimoine/details/52327/4782869)) | p. 396 | 60,472 | read on the page |
| 1934 | 1935 ([4782870](https://numerique.banq.qc.ca/patrimoine/details/52327/4782870)) | p. 386 | 60,783 | read on the page |
| 1935 | 1936 ([4782871](https://numerique.banq.qc.ca/patrimoine/details/52327/4782871)) | p. 366 | 60,974 | read on the page |
| 1936 | 1937 ([4782872](https://numerique.banq.qc.ca/patrimoine/details/52327/4782872)) | p. 394 | 66,164 | read on the page |
| 1937 | 1938 ([4782873](https://numerique.banq.qc.ca/patrimoine/details/52327/4782873)) | p. 379 | 68,725 | read on the page |
| 1938 | 1939 ([4782874](https://numerique.banq.qc.ca/patrimoine/details/52327/4782874)) | p. 393, « 14 — Nombre d'automobiles enregistrés dans les cités de la province, en 1938. » | 69,338 | read on the page |

*The form of the tables.* To the 1926 volume (counts of 1924 and 1925) there
is one table by city and by kind of vehicle; in the 1925 volume it has twelve
cities and « Autres endroits ». From the 1927 volume (count of 1926) there are
three tables with one figure a place: the counties, the cities and the towns
(reader only). Under the table of the counties, read on the page in two
volumes: « Le tableau ci-dessus établit le nombre des automobiles enregistrés
dans les comtés de la Province, en 1929, à l'exception des cités et villes. »
(1930 volume) and « … dans les municipalités rurales de la province, groupées
par comtés, en 1938. » (1939 volume); the second wording is used from the 1935
volume (reader only). The 1937 volume says of its figures for 1936: « Les
remorques sont incluses dans ces chiffres » (reader only). The province's
total of the year « Ne comprend pas les licences spéciales émises aux
commerçants d'automobiles » (reader only). **No sentence on the owner's
domicile or on the office of issue was found in these volumes** (reader only):
the definition of the 1915 volume quoted above is not printed in them, and the
rows of 1924–1938 are described as the City's row of the yearbook's table by
city.

*Check 1: the federal reports.* The federal figures for the City (catalogue
53-201, read on the scanned page by eye on December 6, 2026; the readers of
the yearbook did not have them) are identical to the yearbook's in the ten
years 1926 to 1935 and different in five:

| Year | Yearbook (the row) | Federal reports |
|---|---|---|
| 1924 | 31,742 | 31,787 |
| 1925 | 36,222 | 36,274 |
| 1936 | 66,164 | 68,064 |
| 1937 | 68,725 | 70,145 |
| 1938 | 69,338 | 70,741 |

Why they differ in those five years is not established. The federal figures
stay recorded in the text of the rows. The City's rows of 1939–1944 are still
the federal reports'.

*Check 2: the thesis's sums for the island, 1924–1931, re-added from the
yearbook's rows.* The cities of 1924 and 1929 were read on the page; the
cities of the other years, and every table of towns and of counties, by a
reader only.

| Year | Sum of the yearbook's rows | Thesis table (the row) |
|---|---|---|
| 1924 | the five cities 35,696, less the 11 farm tractors printed (8, 1 and 2) = 35,685 | 35,685 |
| 1925 | 40,677 | 40,677 |
| 1926 | cities 44,854 + towns 1,542 + counties 412 = 46,808; 46,812 with « Laval-de-Montréal » (4) | 46,812 |
| 1927 | 52,562 + 1,819 + 433 + 1 (« Laval-de-Montréal ») = 54,815 | 54,815 |
| 1928 | 61,468 + 1,968 + 505 = 63,941 | 63,940: one apart, not resolved (Westmount, 1,753 that year, rests on one enlargement of the page) |
| 1929 | the five cities 70,685 (read on the page) + sixteen towns 2,758 + the rural municipalities of the counties of Hochelaga (4) and Jacques-Cartier (628) = 74,075 | 74,075 |
| 1930 | 74,366 + 2,838 + 671 = 77,875 | 77,875 |
| 1931 | 74,606 + 3,071 + 808 = 78,485; 78,484 without Île-Dorval (1) | 78,484 |

For 1926 the reader also read 80 for Isle-Dorval, a doubtful reading, which is
not in the thesis's sum. The values of the island's rows of 1915–1931 are
unchanged: they are the thesis table's, a secondary source, drawn dotted with
hollow markers.

*Check 3: the three tables against the province's total* (the reader's
arithmetic, reader only). The totals of the tables of the counties, the cities
and the towns add up to the province's total of the year in 1926, 1927, 1928,
1929 (169,105), 1931, 1932, 1933, 1934 (165,286), 1935 and 1938 (205,463).
They are 219 apart in 1930, 8 in 1937, and 6,579 in 1936, the year whose
figures the 1937 volume says include trailers.

**The island, 1932–1938: seven rows added.** Sums made for this record from
the yearbook's three tables, by the construction the thesis table uses for
1926–1931, except that Île-Dorval is counted where the yearbook prints a
figure for it (the thesis's sum of 1931 equals the yearbook's rows without
it): the island's five cities (Montréal, Lachine, Outremont, Verdun,
Westmount), its towns as printed (16 to 18 rows; Île-Dorval, which is in
today's region 06, is included) and the rural municipalities of the counties
of Hochelaga and Jacques-Cartier:

| Year | Island (the row) | Parts: the five cities + the towns + the two counties (Hochelaga, Jacques-Cartier) |
|---|---|---|
| 1932 | 74,459 | 70,907 + 3,000 + 552 (18 and 534) |
| 1933 | 73,393 | 69,300 + 3,332 + 761 (6 and 755) |
| 1934 | 74,450 | 70,118 + 3,493 + 839 (7 and 832) |
| 1935 | 75,168 | 70,681 + 3,539 + 948 (74 and 874) |
| 1936 | 80,664 | 75,991 + 3,544 + 1,129 (137 and 992); trailers included, by the 1937 volume's sentence |
| 1937 | 83,990 | 79,253 + 3,449 + 1,288 (219 and 1,069) |
| 1938 | 85,333 | 80,357 (Montréal 69,338, Lachine 1,431, Outremont 2,145, Verdun 4,022, Westmount 3,421: read on the page) + 3,681 + 1,295 (286 and 1,009) |

The five cities were read on the page for every year. **The towns and the
counties were read by eye by a reader** (those of 1934 and 1938 in two reading
passes) **and then read on the page the same day: every figure is the same**,
and the seven rows carry the status « read on the page ». These are
counts of the same kind as the island's rows of 1915–1931, for seven years
that had no island figure; they are joined to nothing. On the chart they are
drawn with a solid line and filled markers, as a line of their own after the
dotted years of the thesis table. 1939 and 1940 have no island figure, and no
line is drawn across them.

*Figures the reader flagged as odd.* Those of 1932–1938 were re-read on the
page and are what the pages print, for 1932 to 1938 in order: among the towns,
Montréal-Ouest 383, 455, 480, 447, 435, 235, 168; Montréal-Est 99, 113, 135,
140, 97, 110, 36; Montréal-Nord 145, 169, 201, 206, 189, 111, 96; Mont-Royal
233, 277, 282, 277, 317, 332, 496; Hampstead 49, 58, 71, 118, 161, 248, 279; and, in 1936,
St-Léonard-de-Port-Maurice 74 and St-Michel 74, two rows with the same figure; among the counties, Hochelaga 18, 6, 7, 74,
137, 219, 286, and Jacques-Cartier 534 in 1932. Why three towns
(Montréal-Ouest, Montréal-Est and Montréal-Nord) fall after 1936 is not
established. Not re-read: among the towns of 1926, Isle-Dorval 80 and five
others out of line; Jacques-Cartier 799 (1931); and two tables of the cities
whose rows as the reader read them do not add up to the printed total (637
short for the count of 1927, 81 short for the count of 1937), in which the
island's five cities are not the rows in doubt as far as the reader could
tell, except that the island's five cities of 1937 were read on the page and
are as the reader read them; the other rows of that table were not re-added.

### The three dates marked on the charts

| Date | What | Source | Read |
|---|---|---|---|
| November 21, 1899 | The first automobile in Montréal's streets, reported the next day: « Hier après-midi, le premier automobile est passé par nos rues principales »; the machine « n'est pas mue par l'électricité »; « La force motrice est la vapeur générée par la gazoline » (a steam car whose steam was raised with gasoline). The report names neither the driver nor the make | *La Patrie*, Wednesday, November 22, 1899, p. 1, « L'automobilisme — Première expérience du véhicule à Montréal — La voiture sans cheval a fait son apparition à Montréal » (BAnQ numérique, <https://numerique.banq.qc.ca/patrimoine/details/52327/4313361>) | read on the page, December 7, 2026 |
| the same event in later accounts | a steam car by the City museum's account; « mue par la gazoline » in an account quoted by Bussière 1989 from J.-P. Dagenais, *L'Ironie du char*, 1982, p. 68: each gives half of the 1899 report | Ville de Montréal, MEM – Centre des mémoires montréalaises, « Encyclopédie du MEM », article « Ucal-Henri Dandurand » (December 11, 2015): « en cette fin de novembre 1899 »; the page cites no source (<https://ville.montreal.qc.ca/memoiresdesmontrealais/ucal-henri-dandurand>) | a secondary source, read as text |
| the same day, in print again in 1903 | « C'était le 21 novembre 1899 », with the names of U.-H. Dandurand and mayor Préfontaine | *Album universel*, vol. 20, no 54 (May 9, 1903), p. 41, « Les progrès de l'automobilisme » (Canadiana, <https://www.canadiana.ca/view/oocihm.8_06344_56/18>); Bibliothèque et Archives nationales du Québec catalogues its illustration under the title « Vue du premier automobile inauguré dans les principales rues de Montréal, le 21 novembre 1899, par M. U.-H. Dandurand, accompagné du maire Préfontaine » | the top of the page's left column read on the page (a soft scan), December 7, 2026; BAnQ's catalogue record read on December 6, 2026 |
| May 1, 1904 | A by-law of the City of Montréal amending by-law No. 236 requires a licence of « Proprietors of automobiles or other similar vehicles »; « This by-law shall come into force on the first day of May next » | Gazette municipale de Montréal / The Municipal Gazette of Montreal, No. 12 (April 25, 1904), pp. 268–275 (<https://www.canadiana.ca/view/oocihm.8_06865_12>) | read on the scanned page by eye (pp. 268, 269, 271, 274, 275). The pages show a licence and a fee, not a register or a number |
| May 31, 1904 | Québec's first act on automobiles has no registration provision | 4 Éd. VII, chap. 30, « Loi concernant les automobiles » (<https://recherchedocumentaire.assnat.qc.ca/DocumentPublique/Publique/Lois_annuelles_du_Qc/1904%20%284%20EdVII%29/1904_chap._030_fr.pdf>) | p. 60 read on the scanned page by eye; p. 61 from the text layer |
| March 9, 1906 | Registration made compulsory with the provincial treasurer, who is to « enregistrer ce véhicule-moteur dans un livre tenu à cette fin dans le département, et lui assigner un numéro distinct » (s. 3); municipal by-laws on registration or numbering annulled (s. 31) | 6 Éd. VII, chap. 13, « Loi concernant les véhicules-moteurs » (<https://recherchedocumentaire.assnat.qc.ca/DocumentPublique/Publique/Lois_annuelles_du_Qc/1906%20%286%20EdVII%29/1906_chap._013_fr.pdf>) | read on the scanned page by eye (pp. 76, 83, 84) |

**No date is established for the first registered vehicle in Montréal.** No
register entry, certificate or official statement of a first registration
(owner, date) was found in what was read.

## Gaps

- **1989–1991, the island:** nothing was found. The SAAQ's printed editions for
  those years (« Bilan 1993 » to « Bilan 2002 ») were not consulted; they would
  also give the SAAQ's own categories for 1992–1997.
- **The municipality of Montréal before 2011:** no published series was found.
- **Automobiles and light trucks separately before 1998:** not found.
- **1960–1979:** no count of registered vehicles was found in the sources read (household travel surveys give the island's automobiles for 1970 and 1978: see « Earlier work »); the figures published are registration
  transactions.
- **Québec's statistical yearbook, what remains:** the City's rows of
  1907–1938 were read in the volumes of 1915 to 1939 (above), six of the
  years 1924–1938 by a reader only. The island's sums of 1916–1922 were not
  re-added on the yearbook's pages. The table of motor vehicles by place was
  last seen in the 1939 volume: it was not found in the 1940 volume (contents
  and automobile section) nor in the later volumes opened (1945-46, 1950,
  1955, 1960, and « Annuaire du Québec » 1962, 1966-67, 1968 and 1970), in the
  pages seen (reader only), except that the 1970 volume reprints the
  registrar's table by county of 1968 (above). The volumes of 1941 to 1944 and
  the other volumes after 1940 were not opened.
- **1939–1940, the island:** no figure in the record. The yearbook's tables
  by place were not found after the 1939 volume, and the island's rows from
  the federal reports begin in 1941.
- **1904–1905:** the number of licences the City issued to owners of
  automobiles was not found.
- **The first automobile:** one report of 1899 was read (*La Patrie*, November
  22, 1899, p. 1); it names neither the driver nor the make. The other
  Montréal dailies of those days were not read.

## Earlier work

Yves Bussière, « L'automobile et l'expansion des banlieues : le cas de Montréal,
1901-2001 », *Urban History Review / Revue d'histoire urbaine*, vol. 18, no 2
(October 1989), pp. 159–165 ([Érudit](https://www.erudit.org/en/journals/uhr/1989-v18-n2-uhr0767/1017753ar/),
DOI 10.7202/1017753ar). Read by eye on the page images on December 7, 2026,
in two sittings; not read: the publisher's cover page and parts of the text of
p. 165. Its figures for the island are in
`derived/tables/history_prior_work.csv`:

- 1911–1951, automobiles on the island: **estimates**, Québec's ratio of
  automobiles per resident applied to the island's population (« faute de
  données disponibles »; « une approximation grossière »): 217 (1911), 12,753
  (1921), 62,350 (1931), 78,958 (1941), 148,180 (1951).
- 1970, 1978 and 1987, automobiles of the island's households, from the
  origin-destination surveys of the CTCUM and the STCUM: 472,960, 598,318 and
  650,089. A household survey, not registrations: not joined and not drawn.

Its series for the province (1910–1980) is taken from Gouvernement du Québec,
*Rapport du groupe de travail sur l'urbanisation* (1979), p. 224, not read here.
The record of this folder is of another kind: counts of registrations found in
official publications, none joined.

Yves Bussière and Yves Dallaire, « Étalement urbain et motorisation : où se
situe Montréal par rapport à d'autres agglomérations ? », *Cahiers de
géographie du Québec*, vol. 38, no 105 (December 1994), pp. 327–343
(DOI 10.7202/022453ar, Érudit). Read by eye on the page images on December 7,
2026 (its Tableaux 1, 6 and 11 and the text around them; the employment and
trip tables at page scale only). It prints no count of vehicles. Its Tableau 6
gives automobiles per person for « Montréal (CUM) »: 0,22 (1960), 0,24 (1970),
0,32 (1980), with « Bussière, 1989 » as the source for Montréal; its Tableau
11 gives 0,32 (1982) and 0,37 (1987), from the 1989 article and the
origin-destination surveys of 1982 and 1987. Rates from household surveys and
from the earlier article: not registrations, not in the tables, not drawn.

## A fleet in the island's count of 2021 and 2022

In this repository's files the town of Mont-Royal has 20,442 vehicles in 2020,
32,364 in 2021, 33,991 in 2022 and 14,892 in 2023
(`vehicles_by_municipality.csv`): a fleet of new commercial vehicles registered
in the town in 2021 and 2022. The island's rise of 24,044
vehicles in 2021 and its fall of 7,376 in 2023 are in part this fleet. No
adjustment is made to any series. The personal-use count is the one a fleet
does not move.

Where those vehicles went is not established. In the files released for 2023 and 2024, 21,813 and 19,843 vehicles carry no Québec region and the postal area B3J, which is in Halifax, Nova Scotia; in the 2023 file 5,986 of them are of model year 2021 and 6,836 of model year 2022, beside 8,773 and 7,612 for the town's commercial automobiles and light trucks in the 2022 file (`derived/tables/mont_royal_fleet_note.csv`, written by `scripts/fleet_note.py`). The files carry no owner and the open data of 2022 carry no postal area: the resemblance is noted, and it is not an identification.

## Scope, as ruled by the author (December 6, 2026)

- The island of Montréal (the SAAQ's region 06) is the long series; the
  municipality is shown beside it from 2011.
- The thresholds of the rule above are 1 % and 3 %.
- The Régie's years 1980–1988 are context only.
- The long record is a second, labelled chart, never the island's series drawn
  longer. Its figures of 1961–1976 (registration transactions) stay in the
  table and are not drawn.
- A further chart carries the two hypothetical limit bands of
  `scripts/street_space.py`. The bands are computed for the municipality of
  Montréal on today's streets: that chart draws the City of Montréal as it
  then was (to 1958) and the municipality (from 2011) only, without the
  island's series and without the enlargement of the first years (ruling of
  December 6, 2026). Two scales at its right give the same counts as a
  percentage of the midpoint of each band: a share of a hypothetical limit,
  never a rate of occupancy or of congestion. Vehicles registered in the island's other towns, and beyond, are also
  driven and parked in the municipality, in numbers not measured here. The
  bands are never measurements of parking or of congestion.

Made after results had been seen, and stated as such: the sum of three of the
Régie's categories drawn as context beside its total (it is close to the
federal total of 1992; no test can be run, and it is joined to nothing); the
rates per 1,000 residents; the long record; the decision not to draw
1961–1976; the version with the limit bands. None of them changes a figure of
the tested series.

## Wording kept in the tables

The six `history_` files are copied as they were assembled
(`history_long_record.csv` as revised twice on December 7, 2026). A few words in
them refer to the working record: in `history_tests_island.txt`, « SCOPE.md,
section 5 » is the rule set out above and « our files » are this repository's
Parquet files of the open data and of the release 03.06.34729; in
`history_long_record.csv`, « island_series.csv » is
`history_island_series.csv`; the status words are those of the table above,
and « read by Claude », « added by Claude » and « the readers' figures » in
its text mean read on the page, added for this record and read by eye by a
reader only.
