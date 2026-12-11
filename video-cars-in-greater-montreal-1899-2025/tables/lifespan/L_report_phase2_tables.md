# Generated tables, lifespan model phase 2 (written by fleet_2025.py; do not edit)


### Dots living at the end of 2025, by part (dots_region_r2.parquet)

| part | dots |
|---|---|
| island | 995,692 |
| laval | 310,449 |
| ring | 1,270,937 |


### 2025 fleet by part and class: targets (F's shares x dots), F's own 2025 counts, and the fleet

| part | cls | target | F_vehicles_2025 | fleet |
|---|---|---|---|---|
| island | bev | 47,328 | 47,314.0 | 47,328 |
| island | hybrid | 60,905 | 60,870.9 | 60,905 |
| island | other | 887,459 | 887,506.1 | 887,459 |
| laval | bev | 17,446 | 17,446.0 | 17,446 |
| laval | hybrid | 17,710 | 17,710.0 | 17,710 |
| laval | other | 275,293 | 275,293.0 | 275,293 |
| ring | bev | 87,072 | 87,044.7 | 87,072 |
| ring | hybrid | 67,754 | 67,727.9 | 67,754 |
| ring | other | 1,116,111 | 1,115,782.2 | 1,116,111 |


### Survivors of the aged 2024 fleet and intake of model years 2025-2026, by part and class

| part | cls | base_2024 | survivors | intake | target |
|---|---|---|---|---|---|
| island | bev | 36,253.8 | 35,205.2 | 12,146.7 | 47,328 |
| island | hybrid | 36,425.1 | 34,800.0 | 26,105.0 | 60,905 |
| island | other | 923,097.1 | 850,982.5 | 42,664.7 | 887,459 |
| laval | bev | 12,590.2 | 12,236.4 | 5,209.6 | 17,446 |
| laval | hybrid | 10,649.7 | 10,194.3 | 7,515.7 | 17,710 |
| laval | other | 285,353.1 | 263,907.6 | 11,385.4 | 275,293 |
| ring | bev | 59,672.4 | 57,978.3 | 29,093.7 | 87,072 |
| ring | hybrid | 43,385.1 | 41,602.0 | 26,152.0 | 67,754 |
| ring | other | 1,151,756.6 | 1,071,653.1 | 44,457.9 | 1,116,111 |


### Municipality x class cells with a note (survivors scaled down, or the intake split by a wider template)

| muni_code | muni_name | part | cls | base_2024 | survivors | target | intake | note |
|---|---|---|---|---|---|---|---|---|
| 66047 | Montréal-Ouest | island | other | 2,591.2 | 2,411.6 | 2,279 | 0.0 | survivors above target: scaled down |
| 66087 | Dorval | island | bev | 1,245.7 | 1,199.0 | 1,175 | 0.0 | survivors above target: scaled down |
| 66087 | Dorval | island | other | 22,026.8 | 20,832.7 | 15,232 | 0.0 | survivors above target: scaled down |
| 66092 | L'Île-Dorval | island | bev | 0.0 | 0.0 | 3 | 3.0 | intake split by the part's template |
| 66092 | L'Île-Dorval | island | hybrid | 0.0 | 0.0 | 5 | 5.0 | intake split by the part's template |
| 66092 | L'Île-Dorval | island | other | 0.0 | 0.0 | 67 | 67.0 | intake split by the part's template |
| 66112 | Baie-D'Urfé | island | other | 3,249.1 | 3,041.9 | 2,587 | 0.0 | survivors above target: scaled down |


### 2025 fleet by part and group

| part | automobiles and light trucks | motorcycles and mopeds | off-road vehicles | buses, heavy and other |
|---|---|---|---|---|
| island | 910,957 | 22,378 | 14,246 | 48,111 |
| laval | 282,812 | 7,342 | 6,546 | 13,749 |
| ring | 1,111,177 | 45,609 | 51,132 | 63,019 |


### 2025 fleet of the 82 by age at the end of 2025 and group

| band | automobiles and light trucks | motorcycles and mopeds | off-road vehicles | buses, heavy and other | all |
|---|---|---|---|---|---|
| -1 to 4 | 775,423 | 16,480 | 16,847 | 39,110 | 847,860 |
| 5-9 | 661,776 | 18,527 | 13,004 | 34,182 | 727,489 |
| 10-14 | 528,663 | 14,400 | 10,661 | 20,847 | 574,571 |
| 15-19 | 257,927 | 11,891 | 10,763 | 13,430 | 294,011 |
| 20-29 | 66,083 | 10,300 | 14,865 | 10,095 | 101,343 |
| 30-34 | 4,546 | 809 | 2,480 | 1,671 | 9,506 |
| 35-39 | 3,645 | 507 | 1,868 | 1,710 | 7,730 |
| 40+ | 6,883 | 2,415 | 1,436 | 3,834 | 14,568 |


### The model's totals by year for the 82, 2025 to the end year 2060 (expected values)

| year | remaining_pooled | departures_pooled | pct_of_start_pooled | remaining_latest5 | departures_latest5 | pct_of_start_latest5 |
|---|---|---|---|---|---|---|
| 2025 | 2,577,078.0 |  |  | 2,577,078.0 |  |  |
| 2026 | 2,395,116.5 | 181,961.5 | 7.061 | 2,429,753.2 | 147,324.8 | 5.717 |
| 2027 | 2,211,184.7 | 183,931.9 | 7.679 | 2,275,721.7 | 154,031.5 | 6.339 |
| 2028 | 2,033,300.2 | 177,884.5 | 8.045 | 2,125,429.4 | 150,292.4 | 6.604 |
| 2029 | 1,865,674.0 | 167,626.1 | 8.244 | 1,982,143.7 | 143,285.7 | 6.741 |
| 2030 | 1,706,677.6 | 158,996.4 | 8.522 | 1,843,482.2 | 138,661.4 | 6.996 |
| 2031 | 1,553,823.2 | 152,854.4 | 8.956 | 1,707,544.9 | 135,937.4 | 7.374 |
| 2032 | 1,407,279.4 | 146,543.8 | 9.431 | 1,574,504.6 | 133,040.3 | 7.791 |
| 2033 | 1,267,726.1 | 139,553.3 | 9.917 | 1,445,365.2 | 129,139.4 | 8.202 |
| 2034 | 1,135,296.6 | 132,429.5 | 10.446 | 1,320,913.2 | 124,452.0 | 8.610 |
| 2035 | 1,009,922.1 | 125,374.5 | 11.043 | 1,201,615.7 | 119,297.5 | 9.031 |
| 2036 | 891,385.2 | 118,536.9 | 11.737 | 1,087,215.5 | 114,400.2 | 9.521 |
| 2037 | 781,157.3 | 110,227.9 | 12.366 | 978,530.5 | 108,685.1 | 9.997 |
| 2038 | 681,017.2 | 100,140.1 | 12.819 | 876,640.2 | 101,890.3 | 10.413 |
| 2039 | 592,195.7 | 88,821.5 | 13.042 | 782,817.5 | 93,822.7 | 10.703 |
| 2040 | 515,430.9 | 76,764.8 | 12.963 | 698,464.0 | 84,353.5 | 10.776 |
| 2041 | 450,747.0 | 64,683.9 | 12.549 | 624,676.8 | 73,787.2 | 10.564 |
| 2042 | 397,468.0 | 53,279.0 | 11.820 | 561,683.1 | 62,993.7 | 10.084 |
| 2043 | 354,415.6 | 43,052.4 | 10.832 | 509,205.7 | 52,477.5 | 9.343 |
| 2044 | 320,125.1 | 34,290.6 | 9.675 | 466,366.1 | 42,839.6 | 8.413 |
| 2045 | 293,004.4 | 27,120.7 | 8.472 | 431,891.3 | 34,474.8 | 7.392 |
| 2046 | 271,562.2 | 21,442.2 | 7.318 | 404,266.9 | 27,624.4 | 6.396 |
| 2047 | 254,611.0 | 16,951.1 | 6.242 | 382,445.1 | 21,821.8 | 5.398 |
| 2048 | 241,093.1 | 13,518.0 | 5.309 | 365,267.6 | 17,177.5 | 4.491 |
| 2049 | 230,152.3 | 10,940.8 | 4.538 | 351,669.3 | 13,598.2 | 3.723 |
| 2050 | 221,252.4 | 8,899.9 | 3.867 | 340,946.3 | 10,723.0 | 3.049 |
| 2051 | 213,918.8 | 7,333.6 | 3.315 | 332,354.0 | 8,592.3 | 2.520 |
| 2052 | 207,875.8 | 6,043.0 | 2.825 | 325,417.8 | 6,936.2 | 2.087 |
| 2053 | 202,918.0 | 4,957.9 | 2.385 | 319,904.8 | 5,513.0 | 1.694 |
| 2054 | 198,805.2 | 4,112.7 | 2.027 | 315,356.5 | 4,548.3 | 1.422 |
| 2055 | 195,336.4 | 3,468.9 | 1.745 | 311,547.3 | 3,809.2 | 1.208 |
| 2056 | 192,390.1 | 2,946.3 | 1.508 | 308,411.2 | 3,136.1 | 1.007 |
| 2057 | 189,825.4 | 2,564.6 | 1.333 | 305,745.6 | 2,665.6 | 0.864 |
| 2058 | 187,598.6 | 2,226.8 | 1.173 | 303,499.7 | 2,245.9 | 0.735 |
| 2059 | 185,618.2 | 1,980.4 | 1.056 | 301,563.3 | 1,936.4 | 0.638 |
| 2060 | 183,891.2 | 1,727.0 | 0.930 | 299,887.3 | 1,676.0 | 0.556 |


### Remaining at the end of 2060, pooled hazards, by group and age band at the end of 2060 (expected values)

| band | automobiles and light trucks | motorcycles and mopeds | off-road vehicles | buses, heavy and other | all groups |
|---|---|---|---|---|---|
| 0-9 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 10-19 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 20-29 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 30-34 | 700.6 | 7.9 | 50.2 | 346.8 | 1,105.4 |
| 35-39 | 17,419.6 | 1,823.1 | 3,998.7 | 9,710.6 | 32,951.9 |
| 40-49 | 37,993.5 | 3,763.8 | 6,095.5 | 14,597.6 | 62,450.5 |
| 50-59 | 36,239.6 | 2,983.6 | 7,219.1 | 6,692.8 | 53,135.0 |
| 60+ | 20,916.8 | 2,800.9 | 5,994.9 | 4,535.6 | 34,248.3 |
| all ages | 113,270.1 | 11,379.4 | 23,358.3 | 35,883.4 | 183,891.2 |
| share aged 35+ (%) | 99.4 | 99.9 | 99.8 | 99.0 | 99.4 |


### Remaining at the end of 2060, latest5 hazards, by group and age band at the end of 2060 (expected values)

| band | automobiles and light trucks | motorcycles and mopeds | off-road vehicles | buses, heavy and other | all groups |
|---|---|---|---|---|---|
| 0-9 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 10-19 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 20-29 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 30-34 | 1,626.3 | 17.8 | 66.6 | 295.2 | 2,005.8 |
| 35-39 | 42,501.0 | 4,294.5 | 5,412.2 | 8,101.6 | 60,309.3 |
| 40-49 | 90,525.7 | 7,946.1 | 8,410.6 | 11,821.9 | 118,704.3 |
| 50-59 | 60,801.7 | 5,722.1 | 9,655.2 | 5,224.1 | 81,403.1 |
| 60+ | 23,162.8 | 3,629.6 | 7,091.4 | 3,581.0 | 37,464.8 |
| all ages | 218,617.5 | 21,610.1 | 30,635.9 | 29,023.7 | 299,887.3 |
| share aged 35+ (%) | 99.3 | 99.9 | 99.8 | 99.0 | 99.3 |


### Notes

- dots of pool R outside the 15 polygons (assigned to the nearest): 784 (largest distance 122.1 m; inside Montréal's polygon: 784)
- municipalities with dots but no 2025 share in F's file (given their part's shares): [('66092', 75)]
- 2024 vehicles of the 82 left without a type by the inference, spread over group x class: 9,391.0 (of which spread municipality-wide for want of the same model year: 59.0)
- 2024 vehicles of the 82 with no valid model year, given their municipality's age distribution: 249.0 (missing or below 1900: 184.0, above 2025: 65.0; spread by the whole municipality's model years for want of the same group x class: 0.0)
- the 82's 2024 base 2,559,183.0; survivors after one year of the pooled hazard 2,378,559.4
- class totals of the 82 in 2024, type|fuel inference (unassigned before spreading): bev 107,903.3; hybrid 90,095.2; other 2,351,793.5; unassigned 9,391.0; the fuel inference alone: bev 107,903.3; hybrid 90,095.2; other 2,351,793.5; unassigned 9,391.0
