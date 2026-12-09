# Independent recount of the dots: the island of Montréal and Laval (dots_two_islands_final.parquet)

Started Wed 9 Dec 2026 08:22:44 EST; report written Wed  9 Dec 2026 08:26:22 EST.
Script `density_check_two_islands.py` (the checker's own; it shares no code with the placement program, and neither the placement's scripts nor the program that computes the values were opened); tables `totals_by_year_two_islands.csv`, `laval_fsa_dots_vs_saaq_2024.csv`, `laval_births_deaths_by_year.csv`. Every figure is computed by that script from the files named. The script also writes a log and a table of the densest 100 m cells, which holds coordinates and is not in this repository. This is the fourth run of the same checker; the first three, on the island's dots alone, are in the companion folder (`../../video-cars-in-montreal-1899-2025/density_check/`).

The script was run again on December 9, 2026 from this folder, on a dots file written by this folder's own copy of the placement program (a file identical, byte for byte, to the one the video is drawn from): its four tables were identical, byte for byte, to those of the run reported here.

## Conventions and layers

- File: 1,689,290 rows; pool M 1,108,181, R 237,921, L 343,188; same columns; EPSG:32188, y on a 0.5 m grid.
- Living at the end of Y: birth <= Y+1 and death > Y+1; it matches `two_islands_values_by_year.csv` for the island (M + R) and for Laval (L) in all 127 years; three other forms fail in 39 to 126 years.
- `stack_pos`: living values distinct at every year end in the three pools; exactly 0…n−1 in 72 (M), 74 (R) and 83 (L) of 127 year ends; ignored.
- Laval's roll (Role_2026_2.gpkg, code_mun 65005): 154,876 points (stored as one-point MultiPoints, EPSG:4269), all joined by mat18; 190,380 dwellings in 130,482 units with dwellings (the placement's 190,380 confirmed); year of construction present for all of those.
- Laval's land for this check: the 637 dissemination areas of census division 2465 dissolved, 265.7 km² (a digital boundary: it includes water along the shore; their LANDAREA sums to 246.1 km²).
- SAAQ 2024, region 13 (the vehicle file of 2024 released under the Act; in this folder its counts by postal area are `../tables/saaq_2024_laval_by_fsa.csv`): 308,593 rows as expected; 307,303 in the 19 H7 postal areas, 1,290 with another or no postal area.

## 1. Is there a bug that overcounts? No, in none of the three pools.

**(a) Totals.** Island dots (M + R) equal the table's island value, L dots equal Laval's, and their sum equals the total at all 127 year ends (2025: 995,692 + 310,449 = 1,306,141; 2024: 995,777 + 308,593 = 1,304,370; 2021: 1,007,274 + 307,938; 1899: 1 + 0). Laval's first dot is living at the end of 1904 (births from 1905.0 in data time); its largest count is the last, 310,449. M and R equal `dots_by_year_check.csv` in 123 years and differ only in 1943–1946:

| end of | island in the table | v12 target | difference | M | R |
|---|---|---|---|---|---|
| 1943 | 82,350 | 84,883 | −2,533 | −2,298 | −235 |
| 1944 | 81,908 | 84,495 | −2,587 | −2,345 | −242 |
| 1945 | 82,731 | 85,411 | −2,680 | −2,423 | −257 |
| 1946 | 94,476 | 97,294 | −2,818 | −2,547 | −271 |

The 2,818 at the end of 1946 is confirmed. Observation: in each of the four years the difference equals Laval's own count in the table for that year (2,533; 2,587; 2,680; 2,818), so the two islands' total in those years equals the earlier island-only value.

**(b) M and R against dots_v12_final.parquet.** 1,340,466 rows are identical (x, y, pool, birth, death, and stack_pos). 2,818 rows of the earlier file (M 2,547, R 271; born 1903.1 to 1942.9, never dying) are each replaced by two rows at the same position: the first keeps the birth and dies between 1943.0 and 1947.0 (2,531 during 1943, 54 in 1944, 93 in 1945, 138 in 1946, 2 at 1947.0), the second is born between 1947.0004 and 1948.0 and never dies. Nothing else differs: the two files have the same 1,091,922 distinct positions, no position added or lost; living counts are equal at the ends of 1941, 1942, 1947 and 1948. So « position for position, except 1943–1946, put back during 1947 » is exact.

**(c) Pool L.**
- No death <= birth; births from 1905.0 to 2026.0; no row that never lives at a year end; no missing coordinate.
- Every one of the 343,188 L rows has its own stored point: no position carries two rows, so no two lives at one position and no exact duplicate at any time.
- Outside the dissolved Laval polygon: 0 L rows. No M or R row inside it; no L row inside the island of Montréal's land layer. (Against the placement's own land layer for Laval, `land_laval_32188.parquet`, 247.0 km², also 0 outside; that layer is read as data.) 14 living L dots at the end of 2024 fall in no postal polygon.
- More than 75 m from every Laval roll point with dwellings: 11,662 rows; living at the end of 2024: 10,768 (3.5 %); at the end of 2025: 10,823 (3.5 %); of the latter 2,844 are also more than 75 m from every roll point of any kind (large lots, whose single roll point is far from the building). Median distance to the nearest point with dwellings 14.7 m, 90th percentile 35.9 m. The roll here is points, so « within 25 m of the nearest OpenStreetMap building outline » and « inside an outline » were NOT checked (no building layer was read).
- Construction year: of the L rows within 25 m of a roll point with dwellings, 90.0 % have the nearest point built by the dot's birth year; for 99.96 % of a sample of 20,000 some point with dwellings within 60 m was.
- Near-coincidences, end of 2025, by pool (another dot within 0.5 m; pairs within 2 m): M 4,118 dots, 46,658 pairs; R 747, 7,860; L 2,072, 22,311. Three or more others within 0.5 m: M 0, R 0, L 2.
- Largest number of living dots within 2 m of one another, end of 2025 (a disc centred on a dot, itself included): M 7, R 12, L 13 — the three figures of the placement's log confirmed. The 13 are in H7V, by a roll unit of 810 dwellings; 13 L dots have ten or more others within 2 m. The three pools together: 13.

## 2. How far does Laval's local density depart from registrations by postal area? Hardly at all.

**(d)** Living L dots at the end of 2024: 308,593, by their own point in the 19 H7 polygons (14 in none), against the SAAQ's counts in those postal areas (307,303) multiplied by 1.004198 to Laval's total.
- Ratio dots / SAAQ n: 10th percentile 1.001, median 1.004, 90th percentile 1.007; lowest 0.999 (H7N), highest 1.009 (H7G). Against the scaled counts: 0.997 / 1.000 / 1.003.
- Dots that would have to move between postal areas: 237, or 0.077 %. Correlation 0.99999.
- Postal areas off by more than 5 % and 100 dots: none. The largest difference is H7N, 24,907 dots against 25,033 (−126, 0.5 %); then H7W +68, H7G +65.
- Dots per roll dwelling: 308,593 / 190,380 = 1.621 at the end of 2024 and 310,449 / 190,380 = 1.631 at the end of 2025 (the placement's log: 1.63, confirmed). By postal area (end of 2024) from 1.04 (H7V) and 1.06 (H7N) to 2.45 (H7B) and 2.58 (H7J); the SAAQ's own vehicles per dwelling run from 1.03 to 2.57 over the same areas, so the spread is the record's, not the placement's. Full table in the CSV.

**(e)**
- Age effect: none of the first file's kind. In 385 cells of 500 m with 200 dwellings or more, dots per dwelling have a correlation of +0.28 with the mean construction year (10th percentile 1.16, median 1.69, 90th 2.07); by era: 1950–65 1.36, 1965–75 1.54, 1975–85 1.48, 1985–95 1.62, 1995–2005 1.67, after 2005 1.64 (one cell before 1950: 1.99). Newer areas carry slightly more dots per dwelling, old ones are not over-filled.
- Dots removed while L's total rises, as a share of the decade's mean living dots: 1930s 16.6 % (337 dots), 1940s 25.8 % (792 dots), 1950s 4.0 %, 1960s 6.4 % (2,405), 1970s 0, 1980s 2.4 %, 1990s 3.9 % (7,297), 2000s 0.4 %, 2010s 0.8 %, 2020s 0.9 %. The high shares are in decades of two or three thousand dots; the worst single year is 1940 (332 removed of 2,701). L's total does not rise in 1 year each of the 1920s, 1930s and 1940s, 2 of the 1950s and 2 of the 2020s (and in 4 early years of the 1900s, when it is flat).
- 100 m cells, end of 2025: 12,902 occupied; largest 1,245; 46 above 200 dots, 7 above 500. The ten densest (dots; roll dwellings whose point is in the cell; postal area): 1,245 (0; H7M; 672 of its dots more than 75 m from a residential point) and its neighbour 644 (1,306, one unit of 1,034; H7M): one large complex whose roll point lies in the next cell; 723 (551; H7T); 688 (194; H7T); 676 (810, one unit; H7V); 548 (333, one unit; H7P); 545 (400; H7P); 465 (400, one unit; H7W); 444 (214; H7P); 417 (351, one unit; H7S). All are large residential buildings or condominium groups; every dot has its own point.

## (f) In one sentence each

- Overcount: no bug that overcounts in any pool — M + R and L equal the table at all 127 year ends, M and R are the previous final file row for row except the 2,818 dots taken out for 1943–1946 and put back in 1947, and no L position is used twice.
- Laval's density by postal area: at the end of 2024 the dots match the SAAQ's registrations by postal area to within 0.5 % in every one of the 19 areas (0.08 % of the dots would have to move).

## Odd, failed or not done

- The island's values for 1943–1946 in the table are lower than in the island-only video by exactly Laval's count: a property of the record table, noted, not judged.
- 14 L dots in no postal polygon (end of 2024); 6 roll dwellings in none.
- Not checked: placement against OpenStreetMap building outlines (no building layer read); the rendered frames; any water layer for Laval (none was read: « on land » here means inside the census polygons, which reach into the water at the shore).
- Laval's dwellings are located by the roll's point; dots by their own point; no polygon of the postal file written out.
