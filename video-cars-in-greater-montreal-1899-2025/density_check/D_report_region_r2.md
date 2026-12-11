# Independent recount, second run: dots_region_r2.parquet

Started Wed 9 Dec 2026 12:07:08 EST; computation ended 12:08:02 EST (`date`). Script `check_region_r2.py` (my own; no builder program opened; the r2 schema note not needed and not read), log `check_region_r2_log.txt`. Tables: `totals_by_year_region_r2.csv`, `ring_by_municipality_2024_r2.csv`, `crowding_r2.csv`, `moved_rows_by_municipality_r2.csv`. Inputs and layers as in `D_report_region.md` (census subdivisions 2021, digital boundaries; my own OpenStreetMap `natural = water` extract, 6,387 polygons; the roll read by me; my SAAQ count by name within region); first file `dots_region.parquet`, revised file `dots_region_r2.parquet` (both 3,102,707 rows, same columns), compared row by row in file order.

## 1. What differs from the first file

228 rows differ, all of pool C, and only in position (x and y, both changed on each of the 228). 0 rows differ in pool, birth, death, stack_pos or muni_code. 0 rows of pools M, R or L differ.
Of the 228, 227 were inside a polygon of my water extract in the first file and none is after; the first file had exactly 227 ring rows in my water, all of them moved. (The 228th was not in my extract's water: the builder's layer and mine differ by that one row.)

## 2. Points 1, 3, 5 and 6 on the revised file

- Totals: with birth <= Y+1 < death, island, Laval, ring and total equal the values file at all 127 year ends (2025: 995,692 + 310,449 + 1,270,937 = 2,577,078). No missing value, no death <= birth.
- Ring at the end of 2024, by my point in polygon: 1,254,814 dots; 0 in a polygon other than their muni_code's, 0 outside the 65, 0 outside the 82 (also 0 over all 1,413,417 ring rows); dots = my SAAQ count in all 65 municipalities (65 rows, every difference 0; sums 1,254,814). No Laval row outside Laval, no ring row on the island or in Laval.
- Crowding, end of 2025, most dots within 2 m of one dot (itself included): Montréal 7, rest of the island 12, Laval 13, ring 32 (unchanged; median 1 and 99th percentile 3 in each pool). Densest 100 m cells of the ring unchanged: 662 and 659 (Brossard), 595 (Mirabel), 585 (Longueuil), 577 (Saint-Jean-Baptiste).
- Duplicates: ring 1,413,417 rows on 1,413,417 distinct positions, Laval 343,188 on 343,188: none at any year end; the moved rows landed on no occupied position. Montréal and the rest of the island as before (115 and 65 year ends with a position carrying two living dots, at most 53 and 20 surplus dots, never more than two): inherited. No position shared by two pools.

## 3. Ring dots in my water extract

End of 2024: 0 of 1,254,814. End of 2025: 0 of 1,270,937. Over all ring rows, whatever their life: 0. So « how far inside » has no case left (first file: 201 and 205, 23 more than 25 m inside).
Unchanged, inherited pools (end of 2024 and of 2025 alike): Montréal 138 (26 more than 5 m inside, deepest 19 m), rest of the island 6 (deepest 4 m), Laval 4 (2 more than 5 m inside, deepest 9.5 m); none more than 25 m inside.

## 4. How far the 228 moved

Distance between the old and new position: smallest 8.1 m, median 31.9 m, 90th percentile 71.3 m, largest 223.2 m; 8 moved more than 100 m, none more than 500 m. Each kept its muni_code, and each is inside that municipality's polygon before and after (228 of 228). Distance to the nearest roll point after the move: median 18 m, largest 86 m (before: 19 m and 89 m). By municipality: `moved_rows_by_municipality_r2.csv`.

## Not checked

As in the first report (the builder's rules, building outlines, rivers mapped only as lines, the frames). Points 2, 4, 7 and 8 of the first run were not rerun: the 228 moves stay inside their municipalities and change no time, so the per-municipality figures of those points cannot change; the 100 m test of point 7 was not redone for the moved rows born before 1940.
