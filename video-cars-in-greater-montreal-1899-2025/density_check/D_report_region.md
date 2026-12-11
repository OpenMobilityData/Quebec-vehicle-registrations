# Independent recount of the dots: the region (dots_region.parquet)

Started Wed 9 Dec 2026 11:51:00 EST; last computation ended 11:55:28 EST (clock read with `date`); report written right after.
Scripts (my own; no builder program opened, nothing under `region/video/`, `laval/video/` or `video/`): `check_region_p1.py` and `p1b.py` (totals, the islands), `p2.py` (boundaries, the roll), `p3.py` (point in polygon, SAAQ, dwellings), `p4.py` (water, crowding, duplicates, time, shares), `p5.py` (follow-ups), `water.py` (water layer); log `check_region_log.txt`. Tables: `totals_by_year_region.csv`, `ring_by_municipality_2024.csv`, `dots_per_dwelling_by_municipality_2024.csv`, `crowding.csv`, `ring_births_removals_by_decade.csv`, `ring_dots_by_municipality_by_year.csv`.

## Inputs

- Dots: `VLR_CACHE/region/dots_region.parquet` (3,102,707 rows: M 1,108,181, R 237,921, L 343,188, C 1,413,417; columns x, y, pool, birth, death, stack_pos, muni_code) and `dots_region_SCHEMA.txt`. No other file of that folder was read (its boundary, land, water, building and unit caches are the builder's and were left alone).
- Values: `vehicle-registrations-history/region/values/region_values_by_year.csv`.
- Accepted two-island file: `…/cache/two_islands/dots_two_islands_final.parquet` (1,689,290 rows).
- The 82 and the 65: `region/isq_units.csv`, met_code 663 (region 06: 16, 13: 1, 14: 6, 15: 14, 16: 45).
- SAAQ: `SAAQ_PARQUET/vehicles_2024.parquet` (7,189,594 rows), counted by me by municipality name within region, names matched to the Institut's names after removing accents, case and punctuation (no duplicate key; 81 of the 82 found, L'Île-Dorval has no row). Cross-checks: `region/vehicles_by_municipality_ring.csv` and `Quebec-vehicle-registrations/derived/tables/municipality_match.csv`: identical to my count for every municipality they hold (the one « difference » is L'Île-Dorval, absent from both).
- Boundaries: Statistics Canada 2021 census subdivisions, `THIRD_PARTY/statcan-census-2021/boundaries/lcsd000a21a_e/` (the DIGITAL boundary file: polygons reach over water at shores), Québec's 1,282 subdivisions reprojected to EPSG:32188; code = last five digits of CSDUID; all 82 found.
- Water: my own extract of `natural = 'water'` multipolygons from `THIRD_PARTY/osm/quebec-geofabrik-2026-11-11/quebec-latest.osm.pbf` in a box around the region (6,387 polygons, 2,909 km²), written to `…/cache/region/check/own_osm_water_32188.parquet`. No land layer of Statistics Canada is on disk.
- Roll: `…/third-party-large/quebec-role-georeference-2026/Role2026_geopackage/Role_2026_2.gpkg`, read by me for the 82 codes: 1,277,825 units, every one with a point; dwellings Laval 190,380, Montréal 933,613, Longueuil 122,927 (as the README). The ring: 608,208 units, 523,357 with dwellings.

## 1. Totals: equal in all 127 years

Convention verified: a dot lives at the end of Y when birth <= Y+1 and death > Y+1 (as the schema note says). With it, island (M + R), Laval (L), ring (C) and total equal the values file at all 127 year ends: no year differs. Three other forms of the test fail in 82 to 127 years. End of 2025: 995,692 + 310,449 + 1,270,937 = 2,577,078; end of 2024: 995,777 + 308,593 + 1,254,814 = 2,559,184; end of 1899: 1. No missing value, no death <= birth, no row that never lives at a year end; living stack_pos distinct in each pool at every year end.

## 2. The two islands: identical

The 1,689,290 rows of pools M, R and L, taken in file order, equal the accepted file row for row: 0 differences in x, y, pool, birth, death and stack_pos. (In the region file the ring's rows are interleaved with them; the relative order of the island rows is kept.) muni_code is empty on all of them.

## 3. The ring at the end of 2024: exact, municipality by municipality

By my own point in polygon: every one of the 1,254,814 living ring dots is inside the census subdivision named by its muni_code (0 in another polygon; 0 outside the 65; 0 outside the 82; 0 outside Québec's subdivisions); the same holds for all 1,413,417 ring rows. Dots per municipality equal my SAAQ count in all 65 municipalities (65 rows with difference 0; `ring_by_municipality_2024.csv`); sums 1,254,814 = 1,254,814.

Water (OpenStreetMap `natural = water`, my extract): living at the end of 2024, in a water polygon: ring 201 of 1,254,814 (0.016 %), Montréal 138, rest of the island 6, Laval 4; at the end of 2025: 205, 138, 6, 4. More than 5 m inside the water's edge: ring 115, Montréal 26, Laval 2; more than 25 m inside: ring 23, others 0. None is in a water body larger than 1 km² (so none in the river, the lakes or the Rivière des Prairies / des Mille Îles as mapped): all are in ponds, basins and small streams. The ring's are spread (Mirabel 39, Vaudreuil-Dorion 19, Saint-Eustache 17, Saint-Lazare 14, Sainte-Thérèse 14 …).

## 4. Overcount, undercount, dots per dwelling

- Ring: no municipality has more dots than its SAAQ count, none fewer (all 65 equal).
- Islands (inherited from the accepted file, which was placed by postal area, not by municipality; by my point in polygon at the end of 2024): Montréal 831,255 dots for 831,205 in the SAAQ file (+50); Laval 308,593 = 308,593; the fifteen other municipalities 164,522 dots for 164,571 rows (the pool has 164,572, the published value). Town by town they differ: Dorval −6,684 (17,603 for 24,287), Baie-D'Urfé −595, Montréal-Ouest −277; Côte-Saint-Luc +1,513, Dollard-des-Ormeaux +1,296, Kirkland +1,255, Pointe-Claire +730, Mont-Royal +578, Hampstead +557, Sainte-Anne-de-Bellevue +422, Montréal-Est +365, Westmount +313, Senneville +243, Beaconsfield +160, L'Île-Dorval +75 (no row in the SAAQ file). Not new in this file.
- Dots per dwelling, end of 2024 (`dots_per_dwelling_by_municipality_2024.csv`; dwellings = the roll's rl0311a summed by code_mun): the ring as a whole 1.77; among the 65 from 1.01 to 3.19; among the 82 from 0.89 to 3.19. Lowest: Montréal 0.89, L'Île-Cadieux 1.01, Westmount 1.12, Côte-Saint-Luc 1.15, Saint-Lambert 1.19 (then L'Île-Dorval 1.29). Highest: Calixa-Lavallée 3.19, Saint-Mathieu-de-Beloeil 3.04, Saint-Isidore 2.87, Les Cèdres 2.52, Senneville 2.48 (then Saint-Joseph-du-Lac 2.44). In the ring the ratio is the SAAQ's count over the roll's dwellings, since the dots equal the count: the high ones are small rural or industrial municipalities.

## 5. Crowding, end of 2025

Largest number of living dots within 2 m of one dot, itself included (KD-tree): Montréal 7, rest of the island 12, Laval 13, ring 32. In every pool the median is 1 and the 99th percentile 3; dots with ten or more within 2 m: 0.02 % in the ring and in Laval, none in M, 0.00 % in R. Median distance to the nearest dot: M 5.8 m, R 7.6 m, L 6.9 m, ring 7.7 m. The ring's 32 is in Oka, at a place where the roll puts 120 units (114 dwellings) on ONE point (another point in Oka carries 236 units); in the ring's roll 9,422 points carry more than one unit, up to 589 units and 720 dwellings on one point. So the pile follows the roll's own points (condominium or leased-lot units sharing a centroid).

Densest 100 m cells of the ring (`crowding.csv`, which also lists the other pools):

| rank | dots | municipality | roll units in the cell | dwellings in the cell | largest unit | dwellings, cell + 25 m |
|---|---|---|---|---|---|---|
| 1 | 662 | Brossard | 473 | 616 | 248 | 616 |
| 2 | 659 | Brossard | 1 | 0 | 0 | 588 |
| 3 | 595 | Mirabel | 373 | 371 | 1 | 403 |
| 4 | 585 | Longueuil | 429 | 428 | 1 | 429 |
| 5 | 577 | Saint-Jean-Baptiste | 344 | 335 | 1 | 335 |

Each stands on several hundred dwellings (apartment or condominium blocks; many one-dwelling units on shared points; uses 1000, 1211, 1212, 9100). In cell 2 the dwellings' points fall just outside the cell (588 within 25 m). 73,315 cells are occupied; the 99th percentile is 91 dots. For comparison the densest cells of the inherited pools: Montréal 1,065 (no dwelling: commercial uses), rest of the island 641, Laval 1,245 (no roll point in or near the cell).

## 6. Exact duplicates

Ring: 1,413,417 rows on 1,413,417 distinct positions: no position is used twice, at any time, so no two living dots share a position at any year end. Laval: the same (343,188 on 343,188). Montréal: 115 of 127 year ends have at least one position with two living dots (never more than two; at most 53 surplus dots at one year end); rest of the island: 65 year ends, at most 20. These are in the accepted file. No position is shared by two pools at the end of 2025.

## 7. Time, the ring

Births and removals by decade of the year end at which a dot first lives / first is absent (`ring_births_removals_by_decade.csv`):

| decade | births | removals | net |
|---|---|---|---|
| 1900s | 50 | 0 | 50 |
| 1910s | 1,732 | 2 | 1,730 |
| 1920s | 8,124 | 0 | 8,124 |
| 1930s | 6,343 | 1,928 | 4,415 |
| 1940s | 20,170 | 7,712 | 12,458 |
| 1950s | 79,390 | 30,324 | 49,066 |
| 1960s | 114,751 | 185 | 114,566 |
| 1970s | 198,133 | 25,797 | 172,336 |
| 1980s | 244,330 | 17,742 | 226,588 |
| 1990s | 179,426 | 17,020 | 162,406 |
| 2000s | 259,970 | 3,688 | 256,282 |
| 2010s | 202,925 | 13,749 | 189,176 |
| 2020–2025 | 98,073 | 24,333 | 73,740 |

142,480 ring rows are removed; a removed position is never used again. Removals exist in decades when the ring's value only rises (1970s to 2010s): they are moves between municipalities or within one, which I cannot tell apart.

Dots born before 1940 (16,248) against the roll: a dot passes if, within 100 m, a roll unit has a year of construction <= floor(birth) + 1, or a unit has no year. Against all units: 15,957 pass by year, 286 only by a unit without a year, 5 fail (0.03 %; 2 have no unit within 100 m). Against units with dwellings only: 15,728 by year, 298 by a unit without a year, 222 fail (1.37 %; 179 have no dwelling unit within 100 m). Defaults: the ring's roll has spikes at 1900 (922 dwelling units, against 20 to 60 in neighbouring years) and 1910 (410); I was ready to count them as defaults, but no dot needed them (0 passed only by a 1900 or 1910 unit); « unknown » = rl0307a empty (4,371 of the dwelling units, 72,834 of all units).

Distance of the ring's living dots (end of 2025) to the nearest roll point: any unit: median 14 m, 99th percentile 60 m, 1,015 dots beyond 100 m, none beyond 500 m (largest 320 m); a unit with dwellings: 13,070 beyond 100 m, 3,086 beyond 500 m (to 2.4 km): dots on non-residential units.

## 8. Other observations

- (a) The split of the ring among its municipalities equals the SAAQ's count only in 2024. Against the earlier independent tabulation of the SAAQ's files, the ring's total is equal in 2011, 2016 and 2022, but all 65 municipalities differ: the sum of absolute differences is 28,470 (2.7 % of the ring) in 2011, 31,481 (2.8 %) in 2016, 31,189 (2.5 %) in 2022. Largest: Longueuil −2,350 (2011) and −3,838 (2016); in 2022 Pincourt 11,190 dots for 19,570 and Notre-Dame-de-l'Île-Perrot 10,096 for 2,102 (the SAAQ's own 2022 file looks odd for that pair: 2,102 against 10,162 in 2024), Vaudreuil-sur-le-Lac about 23 % low in all three years, Saint-Mathieu-de-Beloeil 3,609 for 2,272 in 2016. The split is not simply 2024's proportions either (it departs from them by up to 15,247 dots in 2011). Whether the builder's rule intends municipal counts only for 2024 I cannot tell without its program or protocol: if the frames or a method page say « by municipality as registered », that holds for 2024 only.
- (b) 1957: the ring's value falls from 79,480 to 53,217 (−33 %) and every municipality loses dots that year (ratio 0.56 to 0.96, median 0.66); it rises again to 61,649 and 75,843. The dots follow the values; the fall is in the values file (a change of source or kind there), not in the placement. The ring's other falls: 1932, 1933, 1942, 1947 (−2,105), 2024 (−1,748).
- (c) Pools and territories: no ring dot is on the island or in Laval; no Laval dot is outside Laval. 948 M rows are in other island municipalities (Westmount 222, Mont-Royal 176, Dollard-des-Ormeaux 165, Kirkland 125 …) and 1,118 R rows are in Montréal: inherited, at borders (the accepted file's pools follow postal areas).
- (d) Municipalities with no dot while the ring's value is positive: 64 of 65 at the end of 1901 (value 1), 59 in 1905, 31 in 1910, 6 in 1915, 2 in 1920, then one (Lorraine, first dot at the end of 1943) until 1942; none from 1943. No municipality returns to zero after its first dot.
- (e) Shares by decade end: the one large move is Longueuil, 10.6 % of the ring's dots in 1940 to 21.0 % in 1950, then 17.8 % in 1990 and 13.5 % in 2010; the others move by at most 3.2 points between decade ends (1910–1920, tiny counts). Largest one-year rises of a municipality with 500 dots or more: Pointe-Calumet +91 % (1955), Saint-Bruno-de-Montarville +74 % (1956), McMasterville +63 % (1961).
- (f) Birth times in the ring are spread within the year (0.009 % on a whole year).

## Not checked, and why

- The builder's rule for sharing the ring among municipalities before 2024 and among units (I did not read its program or the protocol): I report what the file does, not whether it follows the rule.
- Placement against building outlines (no building layer read; the OpenStreetMap extract was used for water only).
- Land other than « not in an OpenStreetMap water polygon »: the census file on disk is the digital one; rivers mapped only as lines are not in my water layer.
- Whether a dot is born before ITS unit was built (no link from dot to unit in the file): replaced by the 100 m test of point 7.
- The SAAQ's municipal counts of years other than 2024 by my own count (I used the earlier tabulation for 2011, 2016, 2022); the 2025 split (no 2025 file by municipality: the dots of 2025 are within 195 of 2024's proportions in every municipality).
- The rendered frames and the opacity rule.

## Assumptions

- « Within 2 m of one another » = dots within 2 m of a given dot, itself included.
- 100 m cells: floor(x/100), floor(y/100) in EPSG:32188.
- Birth year of a dot for point 7 = floor(birth); by decade = the first year end at which it lives.
- Municipal code of a census subdivision = last five digits of its CSDUID; SAAQ names matched within the administrative region.
- Coordinates are stored as float32 (about 0.03 to 0.5 m steps at these magnitudes); positions were compared as stored.
