# Independent recount of the dots, second run: dots_v12.parquet

*Copy for the public repository: the tables that hold coordinates (the densest 100 m cells; the non-residential units with dots; the views' centres) and the logs are not included; coordinates in the text are replaced by « [coordinates not published] »; « placement program » stands for the program and for its author's reports.*

Started Tue 8 Dec 2026 11:12:12 EST; report written Tue  8 Dec 2026 11:21:15 EST.
Scripts `density_check_v12.py` and `piles_v12.py` (my own; no script of the placement opened, `place_dots_v12.py` included), logs `density_check_v12_log.txt`, `piles_v12_log.txt`; tables `totals_by_year_v12.csv`, `fsa_dots_vs_saaq_2024_v12.csv`, `views_2025_old_new.csv`, `dots_per_dwelling_by_municipality_2025_old_new.csv`, `births_deaths_by_year_old_new.csv`, `densest_100m_cells_2025_v12.csv`, `nonresidential_units_with_dots_2025_v12.csv`. The first run's files are untouched. "Old" = dots.parquet, "new" = dots_v12.parquet; every figure is computed by these scripts from the files named.

## Conventions found

- New file: 1,343,969 rows (M 1,106,043; R 237,926), same columns, EPSG:32188, y on a 0.5 m grid. 348,277 rows have a finite death.
- Living at the end of Y: birth <= Y+1 and death > Y+1, unchanged (0 years of 127 differ; the four other forms tried fail in 55 to 127 years).
- `stack_pos` as observed: the living dots of a pool still carry distinct values at all 127 year ends, but they are 0…n−1 exactly in only 73 (M) and 75 (R) of them; one value serves several positions (250,771 of 837,227 values in M) and one position several values. It is no longer a strict slot; I ignored it.
- Rows per position (same stored x, y): 902,234 positions with one row, 118,799 with two, up to 7, and one with 21: a dot does have several lives.

## 1. Is there a bug that overcounts? No. One small placement defect (a pile).

- Totals: living dots equal `interpolation_values.csv` at all 127 year ends and the M and R targets of `dots_by_year_check.csv` in all 127 (2025: 995,692 = 829,344 + 166,348; 2024: 995,777; 2021: 1,007,274; 1899: 1). Largest number living at any instant: 1,007,274.
- No row with death <= birth, none born before 1899.888 or after 2026.0, none never living at a year end, no missing coordinate.
- Land: 0 rows outside the land polygons (old file: 546). The placement program's assertion holds.
- Two rows living at once at one position: 292 rows are born where an earlier row is still living, at 173 positions. By chance alone the old file, of the same size, had 103 exact pairs. The excess is not from re-birth: 207 of the 292 are on lots without dwellings whose median area is 4 m², i.e. many dots drawn at random inside a lot too small to separate them on the 0.5 m grid; 153 of the 292 are born in the 1970s. No sign of a dot re-born before its death in the ordinary case (266,200 successive lives at one position: 265,961 start after the earlier one ended, gap median 8.4 years, minimum 0.01).
- THE PILE: one roll unit of 4 m² without dwellings in H2Y (use « Administration publique provinciale », centroid about [coordinates not published] holds 286 living dots at the end of 2025; 330 dots there have 50 or more others within 2 m (329 at most). A second point in H1J holds 19 dots at exactly one position (the position with 21 rows). On screen these several hundred dots show as one. It does not change any count. Apart from these: end of 2025, exact same point as another dot: 391 dots (old 206); another within 2 m: 91,342 dots, 103,935 pairs (old 133,558 dots, 76,675 pairs).
- Lots too small for their dots generally (end of 2025): 16,071 units without dwellings hold dots (171,363 dots lie inside one; a dot offset from a residence can fall in a neighbour's lot, so this is not the count of dots placed there). 20 units have less than 12.6 m² per dot (2,926 dots) and 431 have less than 39.4 m² per dot, the area of the disc drawn in the close view (26,568 dots): almost all in H2Z, H3B, H3C, H2Y. The largest: a commercial building of 21,822 m² in H3C with 1,893 dots (this is where H5A's vehicles went), office buildings in H2Z with 1,251 and 1,047.
- Dots more than 30 m from every roll unit with dwellings: 53,417 at the end of 2024 and 53,234 at the end of 2025 (55,343 and 55,152 at 25 m); all but 87 (86) are inside a unit without dwellings; every living dot is inside or within 25 m of some roll unit. The placement program's « about 68,800 » is NOT what this measure gives: mine is a lower bound of the dots placed on non-residential lots (those within 30 m of a residence are not counted), and the upper bound from geometry is 104,892 (inside a unit without dwellings and not inside one with). 68,800 lies between; not established by me.
- Construction year (sample of 20,000 rows, the 18,950 within 25 m of a unit with dwellings): a unit there built by the birth year for 98.3 %; 324 fail, 158 of them beside units of unknown year only; 166 (0.8 %) unexplained, as in the first run (0.45 %).
- Pools: 1,374 pool-R rows fall in Montréal's polygon and 842 pool-M rows in another municipality's, all within 25 m of their own territory.

## 2. How far does local density now depart from registrations by postal area? Very little.

End of 2024, dots by their own point in the FSA polygons, against `final_fsa_choice.csv` (111 FSAs, sum of n 984,889; scaled to the island's 995,777 by the factor 1.011055).

| | old | new |
|---|---|---|
| dots in no H polygon | 3 | 0 |
| ratio dots / SAAQ n, 97 FSAs with n >= 1,000 and a dwelling: p10 / median / p90 | 0.28 / 0.96 / 2.48 | 0.999 / 1.011 / 1.023 |
| lowest and highest ratio (same 97) | 0.008 (H4S), 4.77 (H2X) | 0.928 (H2Y), 1.250 (H3B) |
| FSAs within ±10 % after scaling (of 97) | 8 | 95 |
| dots that would have to move, all 111 FSAs | 302,868 = 30.4 % | 5,558 = 0.56 % |
| the same without the six fleet FSAs | 293,161 = 29.9 % | 4,476 = 0.47 % |
| correlation of dots with SAAQ n (111 FSAs; the 97) | 0.37; 0.11 | 0.999; 0.999 |

- FSAs off by more than 5 % AND more than 100 dots from the scaled SAAQ count (new): five, all around the centre and all an effect of lots crossing the postal polygons, not of the count: H5A 601 against 2,477 (−1,876: the placement program's figure confirmed), H2Y 8,681 against 9,460 (−779), H3C 11,017 against 9,495 (+1,522), H3B 4,366 against 3,531 (+835), H2L 7,660 against 7,197 (+463). For H5A (polygon of 7,478 m²): the six roll units touching it, none with dwellings, cover 166,374 m² and hold 2,475 dots, of which 601 fall inside H5A, 1,109 in H3C and 765 in H3B. The largest difference outside these five is 318 dots (H9A, 3.4 %). Twelve more FSAs of the table differ by more than 5 % with fewer than 100 dots at stake: the ten H7 slivers (93 vehicles in all, no dot), H5B (17 dots against 25) and H4Y (236 against 218).
- Named FSAs, ratio dots / scaled SAAQ, old → new: H4A 1.93 → 1.008; H4B 1.38 → 1.001; H3S 1.51 → 0.996; H3T 2.45 → 1.015; H3V 2.01 → 0.979; H3W 1.65 → 1.000; H3X 1.57 → 0.997; H4V 1.36 → 0.994; H3G 1.46 → 0.988; H3H 2.80 → 1.005; H3A 1.03 → 0.980; H3B 0.10 → 1.237; H2X 4.72 → 1.041; H2L 2.60 → 1.064.
- The age effect is gone: in 500 m cells wholly in Montréal with 500 dwellings or more, dots per dwelling by mean construction year (before 1930, 1930–50, 1950–70, 1970–90, after 1990): old 1.73, 1.40, 0.95, 0.57, 0.24 (correlation −0.96); new 0.54, 0.62, 0.78, 0.93, 0.92 (correlation +0.36).
- Dots per roll dwelling, end of 2025: island 0.953; Montréal 0.882; the fifteen others 1.584 (by pool 0.882 and 1.587): unchanged, as they must be (the pools' totals are the counts). By municipality old → new: Westmount 3.10 → 1.12; Montréal-Ouest 2.96 → 1.32; Hampstead 2.25 → 1.66; Mont-Royal 2.21 → 1.68; Côte-Saint-Luc 1.28 → 1.14; Dollard-des-Ormeaux 1.00 → 1.75; Kirkland 0.73 → 2.17.

## 3. The three views, end of 2025 (3,399 m × 1,133 m)

| view | dots old | dots new | roll dwellings | dots per dwelling old → new | dots per km² of land, new | land pixels under a disc (r = 2 px) old → new | new dots > 30 m from a residence |
|---|---|---|---|---|---|---|---|
| borough hold | 22,910 | 11,908 | 14,296 | 1.60 → 0.83 | 3,092 | 18.3 % → 10.6 % | 18 |
| pan at 5,000 m | 25,759 | 14,656 | 31,934 | 0.81 → 0.46 | 3,806 | 16.1 % → 10.5 % | 1,491 |
| pan end, 7,550 m | 11,263 | 8,609 | 15,466 | 0.73 → 0.56 | 3,091 | 11.3 % → 8.7 % | 847 |

The placement program's 11,908; 14,656; 8,609 are reproduced exactly. Along the pan (every 50 m) the new file runs from 7,096 (at 2,700 m) to 17,372 (at 5,450 m). The hold is about half as full as before (island average 1,995 dots per km²). New dots at the hold by FSA: H3X 4,990, H3W 2,731, H3Y 1,570, H4A 1,287, H4V 1,225.

## (e) Dots removed in years when the pool's total rises (new file; the old file has none in any year)

Deaths in year Y = rows with Y < death <= Y+1; a pool's year "rises" when its living dots at the end of Y exceed those at the end of Y−1. Share = those deaths over the decade, both pools, divided by the mean of the living dots at the decade's year ends: 1910s 5.7 % (341 dots), 1930s 3.3 %, 1940s 3.6 %, 1950s 1.5 %, 1960s 19.3 % (67,315 dots; M 19.8 %, R 16.2 %), 1970s 0, 1980s 2.1 %, 1990s 0.5 %, 2000s 0.7 %, 2010s 1.2 %, 2020s 0.03 %. As a mean yearly rate the 1960s are 2.1 % a year, at most 3.6 % (M, 1962). The placement program's « 17 % in the 1960s, about 3 % or less otherwise » holds in order of size; by my definition the 1960s are 19 % and the 1910s (small numbers) and 1940s exceed 3 %. The placement program's exact denominator is not known to me.

## (f) 100 m × 100 m cells, end of 2025

Largest number of living dots in a cell: old 602, new 789. Cells with more than 200 dots: old 339, new 123; more than 500: 8 and 8; 99th percentile 211 and 144. The ten densest of the new file (`densest_100m_cells_2025_v12.csv`): 789 (x0 299700, y0 5039900; H3C 539, H5A 242, H3B 8; no dwelling, all on lots without dwellings), 640 (H9B; 393 dwellings), 608 (H3B 378, H5A 217, H3C 13), 575 (H1S; 570 dwellings), 537 (H2Z), 535 (H1G 330, H1E 205), 505 and 505 (H2Z, non-residential), 474 (H3C 240, H3B 234), 464 (H1E). So the densest spots are now the Bonaventure block (H5A's 2,450 vehicles and its neighbours) and the business district of H2Z, where the SAAQ's own counts are high, plus a few large apartment complexes.

## Odd, failed or not done

- The 4 m² lot in H2Y with 286 dots (and the 19 at one point in H1J): worth a minimum-area rule or spreading.
- The « 68,800 » could not be confirmed by geometry (bounds 55,343 to 104,892 at the end of 2024).
- Not established: the placement program's denominator in (e); how unknown-year units are made eligible; the 0.8 % of sampled residential rows with no building of their birth year within 25 m.
- Not checked: the modelled automobiles-per-household rate by dissemination area (I did not read `roll_all_da_fsa.parquet` or any census table); the match "by the unit's FSA" (I worked by the dot's own point only); the rendered frames.
- Dwellings by the unit's centroid; no polygon of the postal file written out.
