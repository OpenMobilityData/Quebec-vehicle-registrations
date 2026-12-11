# Checker R: independent recount of the enhanced region video's classes and retirements (report)

December 10, 2026. Report written at 17:41 EST, read from `date`. The last run of `recount.py` started at 17:40:58
and finished at 17:41:09 EST, both read from `date` and printed in `recount_log.txt`.

**How it was done:**
- Own code only: `recount.py`, run as `python -B region/enhanced/recount/recount.py` from
  `vehicle-registrations-history/`, about 11 s.
- No file under `enhanced/colour/` or `enhanced/lifespan/` ending in `.py` was opened, imported or copied. Their CSV
  and Markdown outputs were read only as values to check against.
- No git command was run. Nothing was downloaded. No input was modified. The only folder written is this one.

**Result: 70 ASSERT OK and 1 FAIL.** The FAIL is one dot in Mirabel at the end of 2021, a near-tie in the rounding. It
is explained in section 2.

## 1. Choices where the brief left one

1. **« Pooled » shares**
   - A blank municipality takes builder F's vehicles summed by class over the other municipalities of the same pool
     that year that have a share, divided by their total.
   - For pool R that is the 14 island municipalities other than Montréal and L'Île-Dorval. For the ring it is the 64
     other ring municipalities.
   - This matches C's `share_used` to 4.9e-09.
   - The other reading, the island's 15 others with Montréal included, would change L'Île-Dorval's target in 6 years
     (2012, 2013, 2019, 2020, 2021, 2022; each by one dot).
2. **F's shares as printed and the rounding**
   - Targets = F's `share` column as printed × living dots.
   - Largest remainder, ties to the class order other, hybrid, bev.
   - One tie occurred: Saint-Mathieu, 2019, where hybrid and bev are both 23.40076032 and there is 1 dot to give. It
     went to hybrid; the dots agree.
3. **The island, 2023–2025**
   - Targets come from C's `after_*`.
   - I also refitted the island with my own two-margin proportional fitting, run to convergence (1e-9, 4–5
     iterations). It differs from `after_*` by at most 0.0005 (their 3-decimal rounding) and gives identical targets in
     all 48 municipality-years.
   - Published margins:
     - bev = électrique;
     - hybrid = hybride + hybride branchable;
     - other = total − the two.
   - The published totals equal the dots' totals in all three years (island and Laval), so no scaling was needed.
4. **Pool R municipalities:** point-in-polygon with shapely (STRtree, « within »). 1,118 rows lie in none of the 15
   polygons, all inside Montréal's. Each goes to the nearest polygon: median 7.1 m, largest 122.1 m. This is the same
   as builder C.
5. **Hazards**
   - A dot of age a at the end of 2025 meets h(group, min(a + j, 40)) in year 2026 + j: the age at the start of the
     year, ages 40 and over as « 40+ ».
   - Age −1 (model year 2026) is a row of its own, with hazard 0.
   - Remaining at the end of Y = the rows with t_leave > Y + 1, the never-leaving rows included.
6. **Frames**
   - The brief's rule is floor((t − 2012) × 15), and floor((t − 2026) × 30) for the retirements.
   - I also ran ceil(…) − 1, which keeps each frame inside the (Y, Y+1] convention.
   - Both give K = 121 and K' = 156.
7. **Calibration bands:** I added a band for age −1, which the brief's bands (0–4 …) do not cover.
8. **Reversals:** every change away from hybrid or bev, hybrid→bev and bev→hybrid included. That makes 510: 338 to
   other, 116 hybrid→bev, 56 bev→hybrid.

## 2. The FAIL and every difference

**FAIL, check B: Mirabel (74005), end of 2021.**

| Source | other | hybrid | bev |
|---|---|---|---|
| The dots hold | 55,879 | 982 | 808 |
| My target, F's share column as printed | 55,878 | 982 | 809 |
| Its expected counts (× 57,669 dots) | 55,878.51191877 | 981.97504482 | 808.51245972 |

- **Under F's share column as printed, bev's fractional part wins the second remainder.** The margin is 0.00054.
- **F's own vehicles give the same result:** 57,018 / 1,002 / 825 of 58,845, so 0.51206 for other against 0.51262 for
  bev.
- **The dots follow F's shares rescaled to add to 1.** F's printed shares add to 0.99999999. Rescaled, other wins by
  0.0000097. C's `share_used_other` is 0.96895234, against F's 0.96895233.
- **Under that rescaled reading the dots equal the targets in all 1,230 municipality-years.**
- **The effect:** one dot is navy instead of green in Mirabel from the end of 2021. Every territory total of check C
  stays within rounding.
- This is the only municipality-year where my targets and C's targets differ.

**No other difference with the rules.**

## 3. Checks run (all OK unless said)

**F. Nothing living twice.**
- At every year end from 1899 to 2025, within each pool, no stack_pos is held by two living rows.
- The living dots by part equal `region_values_by_year.csv` at every year end from 1899 to 2025.

**A. Structure of the events** (302,610 events):
- They are sorted by (row, t), and t increases strictly within a row.
- No event comes before 2012.0, and every row exists.
- Every event has birth <= t < death. None has t == death.
- The newborn flag equals « born in (Y, Y+1] ».
- All 3,728 newborn events of 2012–2025 have t == birth. The 91 newborn onset events (year end 2011) are at t = 2012.0,
  not at birth, as the schema says.
- prev_cls is right on every event, and no event leaves cls unchanged.
- The onset's 7,010 events are at exactly 2012.0. Every other event falls in (Y, Y+1].
- There is at most one event per row per year end.
- One event falls exactly on an integer time other than 2012.0: row 3,045,509, born at t = 2024.000000, year_end 2023.
  It is the only change on a frame boundary. Under the floor rule it falls into the first frame of 2024.

**B. Classes by municipality and year end.**
- 1,230 municipality-years were compared. They differ only in Mirabel 2021 (section 2).
- Totals at the end of 2025: other 2,278,911, hybrid 146,334, bev 151,833.

**B2. Added: a dot keeps its class unless the targets require it.**
- In every municipality-year, the number of changes equals the fewest the year-end counts require, counted from the
  classes just before the year's changes.
- Changes leave only the classes in surplus, by exactly their surplus. They enter only the classes in deficit.
- Every event is on a row living at the end of its year.
- Newborns are drawn at the same chance as the other « other » dots: 3,819 observed against 3,793.8 expected (z +0.42).
  So « among ALL living dots of the class » holds.
- The non-newborn change times are uniform inside the year (chi-square 7.4 on 9 df).

**C. Territory totals.**

| Year end | Island: other / hybrid / bev against published | Laval |
|---|---|---|
| 2023 | +1 / −1 / 0 | 0 / 0 / 0 |
| 2024 | 0 / 0 / 0 | 0 / 0 / 0 |
| 2025 | 0 / −1 / +1 | 0 / 0 / 0 |

- The dots' totals equal the published totals exactly in every one of these years.
- The class differences are the per-municipality rounding of the island's 16 municipalities.
- For 2011–2022, and for the ring, every total is within rounding of F's shares × dots summed. The largest
  |dots − expected| is 7.844 (the ring, 2011, 65 municipalities).
- The 82 at the end of 2011: other 2,213,102, hybrid 6,908, bev 102. F's shares × dots give 109.331 for bev.
- Reversals: 510, by year and territory as builder C reports.

**D. K.**
- There are 295,262 changes to hybrid or bev after 2012.0: 141,706 to hybrid and 153,556 to bev, of which 172 come from
  the other coloured class.
- K = 121 is the smallest K with every frame at 40 or fewer (K = 120 gives 41). 12 frames of 2024 hold 40.
- Pulses by year equal C's.

**E. Retirements.**

What the file holds:
- The rows are exactly the 2,577,078 rows living at the end of 2025, each once, and all have death = inf.
- The class and the municipality equal mine on every row.
- t_leave is above 2026.0 on every row (earliest 2026.000001).
- 112,294 rows never leave, all automobiles and light trucks: 105,172 other (93.7 %), 3,593 hybrid, 3,529 bev. My
  expected count is 112,758.2 (z −1.57).

Against builder L's fleet:
- Age × group equals L's fleet in every municipality × class cell outside the 21 listed cells (17,454 cells compared).
- In the 21 listed cells the direction is right, and the excess equals the 52 dots drawn with replacement.

The survival model:
- No dot leaves in a year whose hazard is 0.
- My own survival, applied to L's fleet, reproduces L's expected pooled totals for 2026–2060 to 4.7e-10.
- Remaining against my expectation from the dots' own ages: z between −1.74 and +0.49 in 2026–2047. These are
  cumulative and correlated.
- Departures year by year: chi-square 21.2 on 22 degrees of freedom.

| Year end | Remaining | My expected | z | L pooled | Dots − L |
|---|---|---|---|---|---|
| 2026 | 2,394,966 | 2,395,113.9 | −0.37 | 2,395,116.5 | −150.5 |
| 2030 | 1,705,661 | 1,706,667.8 | −1.47 | 1,706,677.6 | −1,016.6 |
| 2035 | 1,009,415 | 1,009,910.4 | −0.72 | 1,009,922.1 | −507.1 |
| 2040 | 515,252 | 515,426.1 | −0.30 | 515,430.9 | −178.9 |
| 2047 | 254,353 | 254,612.2 | −0.61 | 254,611.0 | −258.0 |

Calibration for 2026: 32 group × age-band cells, |z| at most 2.61 (automobiles aged 20–29: 16.691 % against 17.071 %).

**G. K'.**
- There are 2,322,725 retirements in 2026–2047.
- K' = 156 is the smallest with every frame at 40 or fewer (K' = 155 gives 41). 17 frames hold 40.
- The row uniqueness assert passes.

## 4. Builder C's own check files against my numbers

- **`classes_by_year_check_v2.csv`**
  - Living dots and dots by class are identical in all 1,230 municipality rows and in all part rows.
  - The targets are identical except Mirabel 2021 (section 2).
  - Shares are identical to 1.0e-08 outside the island fit. In the fit rows they differ by at most 6.0e-06, from
    `after_*` printed to 3 decimals on L'Île-Dorval's 75–78 dots.
- **`pulses_by_year_v2.csv`:** changes to hybrid or bev and pulses by year are identical (295,262 in all).
- **`retirements_by_year_check.csv`**
  - The remaining dots are identical in 2026–2060.
  - The expected values and the standard deviations are within 0.05, C's rounding.
- **`retirement_pulses_by_year.csv`:** retirements and pulses by year are identical.
- **One slip in C's report text, not in the data.** `C_report_phase2.md` says the busiest K' frame, « frame 5 of
  2026 », holds 6,285 retirements.
  - I read that as 0-based frame 4, which holds 6,174.
  - 6,285 is the most retirements in any frame: frame 51, year 2027, frame 21, also at 40 pulses.

## 5. Outputs (this folder)

- `recount.py`
- `recount_log.txt`: every ASSERT, INFO and COMPARE line, with the dates read at start and end.
- `classes_by_muni_year_recount.csv`: 1,230 rows. Living dots, dots, expected counts and targets by class, the
  differences, ties, the share source, and the targets under the rescaled-share reading.
- `territory_class_totals_recount.csv`: island, Laval, ring and the 82, by class and year, with:
  - expected and published counts;
  - changes into and out of each class.
- `retirements_by_year_recount.csv`: 2025–2060, with:
  - the remaining dots;
  - my expected value, sd and z;
  - L's pooled value, and my survival applied to L's fleet;
  - the remaining dots by class;
  - C's values.
- `calibration_2026.csv`
