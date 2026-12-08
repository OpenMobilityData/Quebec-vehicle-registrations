# Independent recount of the dots, third run: dots_v12_final.parquet

*Copy for the public repository: the tables that hold coordinates (the densest 100 m cells; the non-residential units with dots; the views' centres) and the logs are not included; coordinates in the text are replaced by « [coordinates not published] »; « placement program » stands for the program and for its author's reports.*

Started Tue 8 Dec 2026 11:40:54 EST; report written Tue  8 Dec 2026 11:48:00 EST.
Scripts `density_check_final.py` and `piles_final.py` (my own, adapted from my second run; no script of the placement opened), logs `density_check_final_log.txt`, `piles_final_log.txt`; tables `totals_by_year_final.csv`, `fsa_dots_vs_saaq_2024_final.csv`, `views_2025_old_final.csv`, `dots_per_dwelling_by_municipality_2025_old_final.csv`, `births_deaths_by_year_old_final.csv`, `densest_100m_cells_2025_final.csv`, `nonresidential_units_with_dots_2025_final.csv`. Three files compared: OLD = dots.parquet (1,104,687 rows), R19 = dots_v12.parquet (the previous placement (R19), 1,343,969 rows, recomputed here), FINAL = dots_v12_final.parquet (1,343,284 rows; M 1,105,634, R 237,650; 347,592 with a finite death). Every figure is computed by these scripts from the files named.

## Conventions

EPSG:32188, y on a 0.5 m grid. Living at the end of Y: birth <= Y+1 and death > Y+1 (0 of 127 years differ; four other forms fail in 55 to 127). `stack_pos`: as in the previous placement (R19), distinct among living dots at every year end, 0…n−1 exactly in only 73 (M) and 75 (R) year ends; ignored. Rows per position: at most 7 (R19: one position with 21).

## 1. Is there a bug that overcounts? No, and the pile is gone.

- Totals: living dots equal `interpolation_values.csv` at all 127 year ends and the M and R targets in all 127 (2025: 995,692 = 829,344 + 166,348; 2024: 995,777; 2021: 1,007,274; 1899: 1). Largest number living at any instant 1,007,274.
- No death <= birth, no birth outside 1899.888–2026.0, no row never living at a year end, no missing coordinate. Rows outside the land polygons: OLD 546, R19 0, FINAL 0.
- The 286-dot pile in H2Y [coordinates not published]: living dots within 25 m of that point at the end of 2025: R19 330, FINAL 0. GONE. The 19-dot point in H1J [coordinates not published]: R19 19 within 2 m, FINAL 0 within 25 m. GONE.
- Largest number of living dots within 2 m of one another, end of 2025, ALL dots (a 2 m disc centred on a dot, that dot included): OLD 9, R19 330, FINAL 12. The 12 are at about [coordinates not published] in H9B, beside a large residential complex and not inside a unit without dwellings; it is the only dot with 10 or more others within 2 m. On units without dwellings I find at most 6 others, i.e. 7 dots: the placement program's 7 is confirmed.
- Coincident dots, end of 2025 (OLD / R19 / FINAL): exact same stored point as another: 206 / 391 / 138 dots, largest group 2 / 19 / 2; another within 0.5 m: 6,839 / 5,214 / 4,865, with three or more others: 1 / 358 / 0; pairs within 2 m: 76,675 / 103,935 / 54,562.
- Rows born at a position where an earlier row is still living: OLD 110, R19 292 (173 positions), FINAL 113 (85 positions). FINAL is at the level chance gives on the 0.5 m grid (the old file, where every row has its own draw, has 110); 16 of the 113 lie inside a unit without dwellings (median area 2,583 m²), 66 on residential units, 31 in none. I cannot tell from the dots alone whether those 16 are lives placed on that lot or residential dots offset into it, so « every life on such a lot has its own point » is consistent with the data, not proved. 251,362 successive lives at one position; 251,272 start after the earlier one ended (gap median 8.5 years).
- « Lots under 40 m² take none »: units without dwellings under 40 m² containing a living dot at the end of 2025: R19 66 units with 410 dots (one with 286); FINAL 56 units with 60 dots, at most 3 in one, which is what stray residential dots offset by up to 25 m would give. Consistent.
- « Confined to building footprints »: NOT checked (I used no footprint layer). What I can say: the least lot area per dot among units without dwellings is 9.5 m² (the commercial building of 21,822 m² in H3C, now 2,309 dots, 1,893 in R19); 9 units have less than 12.6 m² per dot (2,532 dots; R19: 20 units, 2,926 dots); 417 have less than 39.4 m², the disc drawn in the close view (26,800 dots; R19 431 and 26,568). So the business-district lots are still drawn fuller than their discs can show, but no longer as single points.
- Dots more than 30 m from every roll unit with dwellings: end of 2024 OLD 0, R19 53,417, FINAL 52,716; end of 2025 0, 53,234, 52,583 (FINAL at 25 m: 54,485 and 54,351); all but 9 are inside a unit without dwellings and every living dot is inside or within 25 m of some roll unit. As before this is a lower bound of the dots on non-residential lots (upper bound from geometry 103,654 at the end of 2024); the placement program's « about 68,800 » lies between and is not established by me.
- Construction year (sample of 20,000 rows; 18,970 within 25 m of a unit with dwellings): a unit there built by the birth year for 98.5 %; 287 fail, 146 beside units of unknown year only, 141 (0.7 %) unexplained.
- Pools: 1,356 pool-R rows in Montréal's polygon, 890 pool-M rows in another's, all within 25 m of their own territory.

## 2. How far does local density now depart from registrations by postal area?

End of 2024, by the dot's own point; SAAQ counts of `final_fsa_choice.csv` (111 FSAs, sum 984,889) scaled to 995,777 (factor 1.011055).

| | OLD | R19 | FINAL |
|---|---|---|---|
| dots in no H polygon | 3 | 0 | 0 |
| ratio dots / SAAQ n, 97 FSAs with n >= 1,000 and a dwelling: p10 / median / p90 | 0.28 / 0.96 / 2.48 | 0.999 / 1.011 / 1.023 | 1.001 / 1.011 / 1.023 |
| lowest, highest (same 97) | 0.008 H4S, 4.77 H2X | 0.928 H2Y, 1.250 H3B | 0.965 H2Y, 1.155 H3B |
| FSAs within ±10 % after scaling (of 97) | 8 | 95 | 95 |
| dots to move, all 111 FSAs | 302,868 = 30.4 % | 5,558 = 0.56 % | 4,845 = 0.49 % |
| the same without the six fleet FSAs | 293,161 = 29.9 % | 4,476 = 0.47 % | 4,123 = 0.43 % |
| correlation with SAAQ n (111 FSAs) | 0.367 | 0.9989 | 0.9992 |

- FSAs off by more than 5 % AND more than 100 dots from the scaled count, FINAL: four (R19: five). H5A 791 against 2,477 (−1,686; R19 −1,876); H3C 10,848 against 9,495 (+1,353; R19 +1,522); H3B 4,035 against 3,531 (+504; R19 +835); H2L 7,587 against 7,197 (+390; R19 +463). H2Y is now 9,029 against 9,460 (−431, 4.6 %; R19 −779, 8.2 %) and leaves the list. All are lots crossing postal polygons: the six units touching H5A (polygon of 7,478 m²) hold 2,476 dots, 791 inside H5A, 1,201 in H3C, 484 in H3B. Largest difference elsewhere 277 dots (H9A, 2.9 %). Twelve more FSAs differ by over 5 % with fewer than 100 dots at stake (the ten H7 slivers, H5B, H4Y).
- Named FSAs, ratio to the scaled SAAQ count, OLD / R19 / FINAL: H4A 1.93 / 1.008 / 1.007; H4B 1.38 / 1.001 / 1.001; H3S 1.51 / 0.996 / 0.998; H3T 2.45 / 1.015 / 1.014; H3V 2.01 / 0.979 / 0.985; H3W 1.65 / 1.000 / 1.000; H3X 1.57 / 0.997 / 0.997; H4V 1.36 / 0.994 / 0.994; H3G 1.46 / 0.988 / 0.989; H3H 2.80 / 1.005 / 1.008; H3A 1.03 / 0.980 / 0.972; H3B 0.10 / 1.237 / 1.143; H2X 4.72 / 1.041 / 1.037; H2L 2.60 / 1.064 / 1.054.
- Dots per dwelling by construction era, 500 m cells of Montréal (before 1930, 1930–50, 1950–70, 1970–90, after 1990): OLD 1.73, 1.40, 0.95, 0.57, 0.24; R19 0.54, 0.62, 0.78, 0.93, 0.92; FINAL 0.54, 0.62, 0.78, 0.94, 0.91.
- Dots per roll dwelling, end of 2025: island 0.953, Montréal (pool M) 0.882, the fifteen others (pool R) 1.587, the same in the three files.

## 3. The three views, end of 2025 (3,399 m × 1,133 m)

| view | dots OLD | R19 | FINAL | roll dwellings | dots per dwelling FINAL | dots per km² of land FINAL | land pixels under a disc (r = 2 px) OLD / R19 / FINAL | FINAL dots > 30 m from a residence |
|---|---|---|---|---|---|---|---|---|
| borough hold | 22,910 | 11,908 | 11,914 | 14,296 | 0.83 | 3,094 | 18.3 / 10.6 / 10.6 % | 13 |
| pan at 5,000 m | 25,759 | 14,656 | 14,572 | 31,934 | 0.46 | 3,784 | 16.1 / 10.5 / 10.2 % | 1,134 |
| pan end, 7,550 m | 11,263 | 8,609 | 8,327 | 15,466 | 0.54 | 2,990 | 11.3 / 8.7 / 8.3 % | 403 |

The placement program's 11,914; 14,572; 8,327 are reproduced exactly, and so is the pan range: 7,090 (at 2,700 m) to 17,172 (at 5,450 m), sampled every 50 m.

## (e) Dots removed in a pool's rising years (FINAL)

Same definition as the second run (deaths in each pool's rising years over the decade, divided by the mean living dots at the decade's year ends, both pools): 1910s 5.1 % (306 dots), 1930s 3.5 %, 1940s 3.4 %, 1950s 1.5 %, 1960s 19.2 % (67,164 dots), 1970s 0, 1980s 2.1 %, 1990s 0.5 %, 2000s 0.7 %, 2010s 1.1 %, 2020s 0.03 %; at most 3.6 % in one year for M (1961, 1962). Practically unchanged from R19 (19.3 % in the 1960s). OLD: none.

## (f) 100 m × 100 m cells, end of 2025

Largest number of living dots in a cell: OLD 602, R19 789, FINAL 1,065. Cells above 200 dots: 339 / 123 / 123; above 500: 8 / 8 / 8; above 1,000: 0 / 0 / 1; 99th percentile 211 / 144 / 145. The ten densest of FINAL (dots; R19 in brackets): 1,065 [789] at x0 299700, y0 5039900 (H3C 732, H5A 327, H3B 6; no dwelling: the Bonaventure block); 705 [537] H2Z; 641 [640] H9B (393 dwellings); 600 [608] H3B 318, H5A 266, H3C 16; 579 [505] H2Z; 570 [505] H2Z; 552 [575] H1S (570 dwellings); 532 [444] H2Z 515, H2Y 17; 493 [535] H1G, H1E; 423 [340] H2Z. Confining the dots to building footprints has made the downtown cells denser, not lighter: the densest cell holds 35 % more dots than in the previous placement (R19), every dot at its own point.

## Odd, failed or not done

- Not checked: the footprint confinement itself and the cap by area available (no footprint layer read); the modelled rate by dissemination area; the match by the unit's FSA; the rendered frames.
- Not established: the « 68,800 »; whether the 16 overlapping rows inside units without dwellings are lives placed there; the 0.7 % of sampled residential rows with no building of their birth year within 25 m; the placement program's denominator in (e).
- Dwellings by the unit's centroid, dots by their own point; no polygon of the postal file written out.
