# Independent recount of the dots (vehicles long record video)

*Copy for the public repository: the tables that hold coordinates (the densest 100 m cells; the non-residential units with dots; the views' centres) and the logs are not included; coordinates in the text are replaced by « [coordinates not published] »; « placement program » stands for the program and for its author's reports.*

Started Tue 8 Dec 2026 10:34:55 EST; report written Tue  8 Dec 2026 10:41:13 EST.
Script `density_check.py` (shares no code with the placement program; no script of the placement was opened), log `density_check_log.txt`, tables `totals_by_year.csv`, `dots_per_dwelling_by_municipality_2024.csv` and `_2025.csv`, `views_2025.csv`, `fsa_dots_vs_saaq_2024.csv`. Every figure below was computed by this script from the file named; nothing is taken from the placement program except where marked "placement program".

## Conventions found in the data

- Coordinates: EPSG:32188 in the three cache files (checked in their metadata). In `dots.parquet` x and y are float32, so y is stored on a 0.5 m grid and x on a 0.03 m grid (all y values are multiples of 0.5).
- Living at the end of year Y: birth <= Y+1 and death > Y+1. This form matches `interpolation_values.csv` in all 127 years; the three other forms tried fail in 28, 112 and 127 years.
- `stack_pos`: a position in a stack kept separately for each pool (M = municipality of Montréal, R = the fifteen others). At every one of the 127 year ends the living dots of a pool hold exactly the positions 0 to n−1, each once; when the count falls, the dots removed are those with the highest positions (300 of 300 sampled deaths in each pool: last in, first out), and the position is given again to a later dot. It is not a count of dots piled on one point. M: 898,998 rows, positions 0 to 832,053; R: 205,689 rows, positions 0 to 188,134. 108,995 rows have a finite death.

## 1. Is there a bug that overcounts? No.

- Totals (dots.parquet against interpolation_values.csv): living dots equal the record's value at all 127 year ends, 1899 = 1, 1906 = 106, 1914 = 4,977, 1923 = 29,589, 1938 = 85,333, 1958 = 360,939, 1970 = 411,121, 1988 = 776,802, 2000 = 797,757, 2011 = 899,221, 2021 = 1,007,274, 2024 = 995,777, 2025 = 995,692. By pool they equal the placement program's M_target and R_target in all 127 years (2025: 829,344 and 166,348). The largest number living at any instant is 1,007,274.
- No row with death <= birth, none born before 1899.888 or after 2026.0, none that never lives at a year end, no missing coordinate.
- Dots on the same point at the same time (end of 2025, 995,692 dots): 206 dots share their exact stored point with one other (103 pairs; no group of three), which the 0.5 m grid of y explains; 6,839 dots have another within 0.5 m; 133,558 have another within 2 m (76,675 pairs; at most 8 neighbours). My own simulation of the stated rule (unit drawn by dwellings, uniform in a 25 m disc about the unit's centroid) gives MORE coincidence: 594 exact, 234,193 pairs within 2 m. Dots with three or more neighbours within 2 m sit by larger buildings (nearest unit: mean 78 dwellings, against 19 for all dots). No sign of dots duplicated by error. Ends of 1938, 1970 and 2021 give the same picture (2, 50 and 212 exact-duplicate dots).
- Land (dots.parquet against land_32188.parquet): 546 of 1,104,687 dots (0.049 %) are not inside a land polygon; 386 are within 25 m of land (the offset), 6 at 25–30 m, 154 farther (to 132.9 m). All 154 are within 25 m of a roll unit polygon and 119 are inside one: these are very large lots whose polygon reaches over water (median lot 34 ha, 3,100 dwellings). A minor placement defect (0.014 % of dots drawn on water), not a count error.
- Roll: no dot is farther than 30 m from a roll unit polygon with dwellings. In a random sample of 20,000 dots, 72 % are inside a unit polygon and the largest distance to one is 24.0 m. The distance to the nearest unit CENTROID exceeds 25 m for about 10 % of dots (to 496 m): the offset is evidently not taken about the centroid on large lots; what point it is taken from is not established.
- Construction year (sample of 20,000): for 98.7 % a unit polygon within 25 m was built by the dot's birth year. Of the 258 others, 169 have only units of unknown year (9999) nearby (so units of unknown year receive dots; from which year is not established) and 89 (0.45 % of the sample) have only later buildings within 25 m: not explained.
- Pools: 1,601 pool-R dots fall in Montréal's polygon and 730 pool-M dots in another municipality's; all but one are within 25 m of their own territory (the one: 29.1 m).

## 2. How far does local density depart from registrations by postal area? Far.

The island total is right, but where the dots sit follows dwellings and the age of buildings, not registrations.

- SAAQ table (final_fsa_choice.csv): 111 rows, sum of n 984,889; the record's island total for the end of 2024 is 995,777 (10,888 more). Dots living at the end of 2024: 995,777; 3 fall in no H polygon; 995,774 in the table's FSAs. Twelve FSAs of the table (H5A, H5B and ten H7 slivers; 2,568 vehicles, H5A 2,450) hold no dot and no roll dwelling.
- Ratio dots / SAAQ n, the 97 FSAs with at least 1,000 vehicles and a roll dwelling: 10th percentile 0.28, median 0.96, 90th percentile 2.48; lowest 0.008 (H4S), highest 4.77 (H2X). Only 19 of the 97 are within ±25 % after scaling; 58 are beyond ±50 %. Correlation of dots with SAAQ n across these FSAs: 0.11.
- Dots that would have to move between FSAs to match (SAAQ n multiplied by sum of dots / sum of n = 1.0111, all 111 FSAs): 302,868, or 30.4 % of the dots. Without the six fleet FSAs (factor 1.0395): 293,161, or 29.9 %. The fleets are not the cause.
- Most over-filled (dots/n): H2X 4.77, H2W 4.00, H2J 3.45, H2T 3.16, H2H 3.07, H3Z 3.02, H3H 2.83, H2S 2.75, H2L 2.63, H3Y 2.49 (the Plateau, the centre, Westmount). Most under-filled (n >= 1,000): H5A 0, H4S 0.008, H4T 0.009, H3B 0.10, H1C 0.15, H9K 0.16, H2Z 0.18, H9C 0.20, H4R 0.21, H1E 0.23 (industrial or commercial areas with few dwellings, and recent suburbs).
- Named FSAs (dots/n): H4A 1.95, H4B 1.40, H3S 1.53, H3T 2.47, H3V 2.03, H3W 1.66, H3X 1.59, H4V 1.38, H3G 1.48, H3H 2.83, H3A 1.04 (fleet), H3B 0.10 (fleet), H2X 4.77, H2L 2.63.
- Two causes, both visible in the data. (i) Central apartment districts have few vehicles per dwelling (SAAQ n per roll dwelling: H2X 0.21, H3H 0.28, H3G 0.34, H2L 0.39) while the dots give them about one per dwelling. (ii) A dot stays where it was born, so buildings that existed early collect dots from every era: in 500 m cells wholly in Montréal with 500 dwellings or more, dots per dwelling fall from 1.73 where the mean construction year is before 1930 to 1.40 (1930–1950), 0.95 (1950–1970), 0.57 (1970–1990) and 0.24 (after 1990); correlation with the mean construction year −0.96. So even "dots follow dwellings" is not true locally: they follow old dwellings.
- Dots per roll dwelling, end of 2025 (dots by land polygon): island 0.953; Montréal 0.883; the fifteen others together 1.581 (by pool: 0.882 and 1.587). The placement program's 0.89 and 1.6 are confirmed. It means the split between Montréal and the others follows the counts, so a dwelling outside Montréal carries 1.8 times the dots of one inside. By municipality: Westmount 3.10, Montréal-Ouest 2.96, Hampstead 2.25, Mont-Royal 2.21, Côte-Saint-Luc 1.28, Dollard-des-Ormeaux 1.00, Kirkland 0.73 (all 16 in the CSV): the same age effect inside pool R, old towns over-filled.

## 3. The three views, end of 2025 (width 3,399 m, height 1,133 m; views_2025.csv)

| view | living dots | roll dwellings | dots per dwelling | dots per km² of land | land pixels under a disc (r = 2 px) | FSAs (share of view) |
|---|---|---|---|---|---|---|
| borough hold | 22,910 | 14,296 | 1.60 | 5,949 | 18.3 % | H3X 41 %, H3W 22 %, H3Y 17 %, H4A 12 %, H4V 8 % |
| pan at 5,000 m | 25,759 | 31,934 | 0.81 | 6,689 | 16.1 % | H2X 32 %, H3A 21 %, H2V 15 %, H3G 14 %, H2L 6 %, H3H 4 % |
| pan end, 7,550 m | 11,263 | 15,466 | 0.73 | 4,044 (2.79 km² of land) | 11.3 % | H2L 29 %, H3C 26 %, H2K 18 %, H2X 16 % |

- The placement program's 22,910 at the hold is reproduced exactly, as are 19,998 without the 550 m move and 11,263 at the pan's end; along the pan (every 50 m) I find 11,263 to 28,797 (placement program: 28,784; the maximum is at about 5,450 m).
- The island's average is 1,995 dots per km² of land: the views hold about 3.0, 3.4 and 2.0 times that.
- If each FSA's dots were scaled to the SAAQ's share (spread evenly within the FSA; end of 2024), the hold would show about 13,600 dots instead of 22,882, the 5,000 m view about 15,100 instead of 25,812, the pan's end about 6,150 instead of 11,293: the views carry about 1.7, 1.7 and 1.8 times the dots that registrations by postal area would give.
- The discs cover less than a fifth of the land pixels, but the dots are confined to the neighbourhood of residences: among pixels within 25 m of a unit centroid the covered share is 22 %, 41 % and 33 %.

## Odd, failed or not done

- H3X dominates the hold (10,545 of the 22,910 dots) with 1.40 dots per dwelling against 0.88 registered vehicles per dwelling; the slice of Westmount (H3Y) carries 3.85 dots per dwelling.
- The SAAQ's n counts every vehicle type; the six fleet FSAs are flagged, not removed, in the table.
- Not established: the point about which the 25 m offset is taken; how units of unknown construction year are made eligible; the 0.45 % of sampled dots with no building of their birth year within 25 m.
- Dwellings were assigned to FSAs, municipalities and views by the unit's centroid; dots by point-in-polygon. No polygon of the postal file was written out.
- Not done: any reading of the rendered frames (coverage is my rasterisation from the description, 1920 × 640, a pixel counted when its centre is within 2 px of a dot); the near-coincidence statistics for all 127 years (four year ends only).
