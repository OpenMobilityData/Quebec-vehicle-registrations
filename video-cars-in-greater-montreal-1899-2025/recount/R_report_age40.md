# Checker R, second recount: the fade-out under the age-40 rule (report)

December 10, 2026. Report written at 19:09 EST, read from `date`. The run of `recount_age40.py` started at 19:08:31
and finished at 19:08:38 EST, both read from `date` and printed in `recount_age40_log.txt`.

**What I checked:**
- builder E's `dot_exits_age40.parquet` on the Pegasus;
- E's three tables: `age40/exits_by_year.csv`, `expected_lines.csv` and `pulse_ratio.csv`.

**The rule** (protocol sections 18 to 20):
- A dot of age a at the end of 2025 is in the picture at the end of year Y when t_leave > Y + 1 and
  a + (Y − 2025) < 40.
- Dots aged 40 or more at the end of 2025 are left out of the fade-out.

**How it was done:**
- Own code only, run as `python -B region/enhanced/recount/recount_age40.py` from
  `vehicle-registrations-history/`, in about 8 s.
- No file under `colour/`, `lifespan/` or `age40/` ending in `.py` was opened. Their CSV and Markdown files were read
  only as values to check against.
- No git command was run. Nothing was downloaded. No input was modified. New files only, all named `*_age40*`, in this
  folder.

**Result: 35 ASSERT OK, 0 FAIL.**

## 1. What was checked, and how

1. **Rows and columns.** The rows of `dot_exits_age40.parquet` are those of `dot_retirements.parquet`, in the same
   order (2,577,078). Its cls, group, muni_code and age equal that file's on every row.
2. **Reasons**
   - The counts are as the schema states: model 2,380,490, age40 182,020, age40_at_start 14,568.
   - age40_at_start applies exactly to the dots aged 40 or more, and all of them have t_exit = 2026.0 exactly.
   - Their split is as section 19 states:

     | By class | other | hybrid | bev |
     |---|---|---|---|
     | Dots aged 40 or more | 14,559 | 2 | 7 |

     | By group | automobiles and light trucks | motorcycles and mopeds | off-road | buses, heavy and other |
     |---|---|---|---|---|
     | Dots aged 40 or more | 6,883 | 2,415 | 1,436 | 3,834 |

   - Their ages run from 40 to 117.
3. **t_exit = min(t_leave, the age-40 time), where the age-40 time lies in (2065 − age, 2066 − age].** The draw itself
   cannot be reproduced, so I checked the interval and what follows from it:
   - t_exit is finite everywhere and at most 2066.999621, and t_exit <= t_leave.
   - For reason « model », t_exit == t_leave and t_leave <= 2066 − age.
   - For reason « age40 », t_exit lies in its interval and is below t_leave.
   - The 2,378,898 dots whose t_leave <= 2065 − age all have reason « model ».
   - The 180,438 dots whose t_leave > 2066 − age (never-leaving dots included) all have reason « age40 ».
4. **The year where both times fall in the same interval** (3,174 dots):
   - Reason « model » is right when t_leave comes before the uniform age-40 time, which has chance (2066 − age) − t_leave.
   - Observed: 1,592, against 1,617.0 expected (sd 22.9, z −1.09).
5. **The age-40 times are uniform inside their year.** Tested on the 180,438 dots where the age-40 time is certainly
   the minimum: by tenths of the year, chi-square 10.2 on 9 df.
6. **Remaining in the picture at each year end, 2025–2066**
   - My rule selects exactly the dots with t_exit > Y + 1, in every year.
   - The flow holds: remaining at start, minus those leaving, equals the remaining.
   - `exits_by_year.csv` equals my counts in every column and every year: remaining; by class; leaving by reason;
     remaining at start; and the shares to its 4 decimals.
   - **996 remain at the end of 2065**: other 638, hybrid 156, bev 202, all aged −1 at the end of 2025. **None remain at
     the end of 2066.**
7. **Expected lines under the rule.** Each is a survival × indicator sum: for each cell, the count × S(k) over the cells
   with a <= 39 and a + k < 40.
   - **Hazards:** I read them as in the first recount. A dot of age a at the end of 2025 meets
     h(group, min(a + j, 40)) in year 2026 + j. Pooled = `hazards_by_group_age_2011-2024.csv`; latest5 =
     `hazards_by_group_age_2019-2024.csv`.
   - **My survival without the rule, on L's fleet,** reproduces L's own `fadeout_totals_by_year.csv` for 2025–2060:
     pooled to 4.2e-09, latest5 to 6.5e-09. That confirms the reading of both hazard files.
   - **With the rule, from L's fleet:**
     - `pooled_age40` and `latest5_age40` equal mine to 4.9e-07 for 2025–2066.
     - The no-rule columns equal mine to 4.9e-07.
     - `expected_from_these_dots_pooled_age40` equals my expectation from the dots' own ages to 0.0005 (E prints 3
       decimals).
     - L's fleet holds 2,562,510 vehicles under 40, so both lines start there.
   - **The dots against my own expectation:** z between −1.73 and +0.47 for 2026–2065.
8. **The pulse ratio K'** (sound only, since section 20 withdrew the fade-out flashes). Exits are taken in order of
   (t_exit, row) with the 14,568 left out, frame = floor((t − 2026) × fps).
   - At 30 frames a year: K' = 158 is the smallest keeping every frame at 40 or fewer (157 gives 41). It gives 16,218
     pulses, and the most exits in one frame is 6,326.
   - At 15 frames a year: K' = 311 (310 gives 41). It gives 8,239 pulses, and the most exits in one frame is 12,502.
   - All of these equal `pulse_ratio.csv`.

## 2. Key numbers

| End of | Dots in the picture | Pooled line | Latest5 line | z (dots against own expectation) |
|---|---|---|---|---|
| 2025 | 2,562,510 | 2,562,510.0 | 2,562,510.0 | |
| 2026 | 2,378,955 | 2,379,084.7 | 2,413,723.4 | −0.32 |
| 2030 | 1,684,567 | 1,685,571.2 | 1,822,340.7 | −1.45 |
| 2035 | 981,595 | 982,175.6 | 1,173,321.5 | −0.82 |
| 2040 | 476,353 | 476,603.7 | 656,756.4 | −0.43 |
| 2045 | 231,641 | 232,122.6 | 359,675.2 | −1.12 |
| 2047 | 181,215 | 181,535.6 | 291,680.4 | −0.83 |
| 2060 | 33,917 | 34,057.4 | 62,315.1 | −0.81 |
| 2065 | 996 | 1,008.1 | 1,942.6 | −0.40 |
| 2066 | 0 | 0.0 | 0.0 | |

**The end of 2047 (the owner's milestone frame):**

| Measured against | Dots | Pooled line | Latest5 line |
|---|---|---|---|
| 2,577,078 (the 14,568 aged 40 or more counted as gone) | 2,395,863 gone = **92.968 %** | 92.956 % | 88.682 % |
| 2,562,510 (the vehicles under 40) | 2,381,295 gone = **92.928 %** | 92.916 % | 88.617 % |

Either way « about 93 % » holds for the dots and for the pooled line. The 2019–2024 line gives about 89 %.

**Nine in ten gone:**
- **In the dots: by the end of 2045, against either base.** 231,641 remain; at the end of 2044, 264,271 remained. The
  thresholds are 257,708 and 256,251.
- The pooled line: also the end of 2045.
- The latest5 line: the end of 2049.

## 3. Outputs (this folder)

- `recount_age40.py`
- `recount_age40_log.txt`: every ASSERT and INFO line, with the dates read at start and end.
- `exits_by_year_recount_age40.csv`: my counts by year end for 2025–2066. It holds:
  - remaining in the picture and remaining at start;
  - leaving by reason;
  - remaining by class;
  - the share remaining against 2,577,078, and the share left against both bases.
- `expected_lines_recount_age40.csv`: my pooled and latest5 lines under the rule and without it (from L's fleet); my
  expectation from the dots' own ages, with its sd and z; and E's values beside mine.
