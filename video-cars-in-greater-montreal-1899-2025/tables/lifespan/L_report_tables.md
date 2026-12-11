# Generated tables, lifespan model phase 1 (written by lifespan_model.py; do not edit)


### Rows left out, by year (all groups)

| year | model year above file year + 1 | no model year (missing, or below 1900) | all rows |
|---|---|---|---|
| 2011 | 13 | 17,248 | 5,985,463 |
| 2012 | 13 | 17,530 | 6,082,303 |
| 2013 | 46 | 17,877 | 6,191,286 |
| 2014 | 48 | 17,999 | 6,240,266 |
| 2015 | 29 | 18,414 | 6,310,810 |
| 2016 | 85 | 18,889 | 6,416,349 |
| 2017 | 282 | 19,584 | 6,552,488 |
| 2018 | 362 | 20,048 | 6,608,276 |
| 2019 | 284 | 20,274 | 6,697,819 |
| 2020 | 325 | 20,447 | 6,834,681 |
| 2021 | 378 | 20,827 | 6,995,085 |
| 2022 | 195 | 21,575 | 7,058,605 |
| 2023 | 229 | 775 | 7,169,989 |
| 2024 | 266 | 848 | 7,189,594 |


### Rows left out, by year and group

| year | automobiles and light trucks | buses, heavy and other | motorcycles and mopeds | off-road vehicles | unassigned (2023-2024 inference, no type) |
|---|---|---|---|---|---|
| 2011 | 10 | 17,232 | 0 | 19 | 0 |
| 2012 | 8 | 17,521 | 0 | 14 | 0 |
| 2013 | 7 | 17,901 | 0 | 15 | 0 |
| 2014 | 7 | 18,025 | 0 | 15 | 0 |
| 2015 | 8 | 18,422 | 0 | 13 | 0 |
| 2016 | 9 | 18,950 | 0 | 15 | 0 |
| 2017 | 6 | 19,841 | 2 | 17 | 0 |
| 2018 | 5 | 20,393 | 0 | 12 | 0 |
| 2019 | 4 | 20,530 | 0 | 24 | 0 |
| 2020 | 9 | 20,751 | 0 | 12 | 0 |
| 2021 | 4 | 21,161 | 0 | 40 | 0 |
| 2022 | 6 | 21,728 | 0 | 36 | 0 |
| 2023 | 65 | 792 | 13 | 88 | 46 |
| 2024 | 113 | 786 | 28 | 139 | 48 |


### Group mapping (group_mapping.csv)

| code | meaning_as_printed | group | vehicles_2022 |
|---|---|---|---|
| AU | Automobile ou camion léger | automobiles and light trucks | 5,512,365 |
| MC | Motocyclette | motorcycles and mopeds | 219,072 |
| CY | Cyclomoteur | motorcycles and mopeds | 37,511 |
| MN | Motoneige | off-road vehicles | 237,201 |
| VT | Véhicule tout-terrain | off-road vehicles | 452,913 |
| NV | Autres véhicules hors route | off-road vehicles | 13,925 |
| AB | Autobus | buses, heavy and other | 20,672 |
| CA | Camion ou tracteur routier | buses, heavy and other | 183,221 |
| HM | Habitation motorisée | buses, heavy and other | 12,602 |
| VO | Véhicule-outil | buses, heavy and other | 347,683 |
| SN | Souffleuse à neige | buses, heavy and other | 474 |
| AT | Aucun type spécifique | buses, heavy and other | 20,966 |


### Vehicles the 2023-2024 inference leaves without a type (« unassigned »; in no group)

| year | unassigned_rows | pct_of_file |
|---|---|---|
| 2023 | 32,798 | 0.46 |
| 2024 | 36,104 | 0.50 |


### Every cell where the cap applied (ratio > 1, hazard set to 0), group x age, the four windows

| window | group | age | n_start | n_next | ratio | note |
|---|---|---|---|---|---|---|
| 2011-2019 | automobiles and light trucks | -1 | 665,647 | 3,225,833 | 4.8462 | ratio > 1: hazard set to 0 |
| 2011-2019 | automobiles and light trucks | 0 | 3,191,675 | 3,318,440 | 1.0397 | ratio > 1: hazard set to 0 |
| 2011-2019 | automobiles and light trucks | 40+ | 69,223 | 69,582 | 1.0052 | ratio > 1: hazard set to 0 |
| 2011-2019 | motorcycles and mopeds | -1 | 4,814 | 78,905 | 16.3907 | ratio > 1: hazard set to 0 |
| 2011-2019 | motorcycles and mopeds | 0 | 75,322 | 102,258 | 1.3576 | ratio > 1: hazard set to 0 |
| 2011-2019 | motorcycles and mopeds | 1 | 96,474 | 97,693 | 1.0126 | ratio > 1: hazard set to 0 |
| 2011-2019 | off-road vehicles | -1 | 75,568 | 208,190 | 2.7550 | ratio > 1: hazard set to 0 |
| 2011-2019 | off-road vehicles | 0 | 207,339 | 232,103 | 1.1194 | ratio > 1: hazard set to 0 |
| 2011-2019 | buses, heavy and other | -1 | 57,542 | 184,284 | 3.2026 | ratio > 1: hazard set to 0 |
| 2011-2019 | buses, heavy and other | 0 | 175,861 | 188,459 | 1.0716 | ratio > 1: hazard set to 0 |
| 2017-2019 | automobiles and light trucks | -1 | 136,935 | 807,287 | 5.8954 | ratio > 1: hazard set to 0 |
| 2017-2019 | automobiles and light trucks | 0 | 837,116 | 872,828 | 1.0427 | ratio > 1: hazard set to 0 |
| 2017-2019 | motorcycles and mopeds | -1 | 1,137 | 20,881 | 18.3650 | ratio > 1: hazard set to 0 |
| 2017-2019 | motorcycles and mopeds | 0 | 19,884 | 26,893 | 1.3525 | ratio > 1: hazard set to 0 |
| 2017-2019 | off-road vehicles | -1 | 20,357 | 54,826 | 2.6932 | ratio > 1: hazard set to 0 |
| 2017-2019 | off-road vehicles | 0 | 53,050 | 59,653 | 1.1245 | ratio > 1: hazard set to 0 |
| 2017-2019 | buses, heavy and other | -1 | 17,300 | 54,883 | 3.1724 | ratio > 1: hazard set to 0 |
| 2017-2019 | buses, heavy and other | 0 | 48,487 | 52,012 | 1.0727 | ratio > 1: hazard set to 0 |
| 2019-2024 | automobiles and light trucks | -1 | 329,983 | 1,780,376 | 5.3954 | ratio > 1: hazard set to 0 |
| 2019-2024 | automobiles and light trucks | 0 | 1,765,184 | 1,806,556 | 1.0234 | ratio > 1: hazard set to 0 |
| 2019-2024 | automobiles and light trucks | 34 | 12,349 | 12,354 | 1.0004 | ratio > 1: hazard set to 0 |
| 2019-2024 | automobiles and light trucks | 35 | 10,823 | 10,864 | 1.0038 | ratio > 1: hazard set to 0 |
| 2019-2024 | automobiles and light trucks | 36 | 8,808 | 8,830 | 1.0025 | ratio > 1: hazard set to 0 |
| 2019-2024 | automobiles and light trucks | 37 | 6,867 | 6,923 | 1.0082 | ratio > 1: hazard set to 0 |
| 2019-2024 | automobiles and light trucks | 38 | 5,766 | 5,867 | 1.0174 | ratio > 1: hazard set to 0 |
| 2019-2024 | automobiles and light trucks | 39 | 5,043 | 5,086 | 1.0084 | ratio > 1: hazard set to 0 |
| 2019-2024 | automobiles and light trucks | 40+ | 85,811 | 89,478 | 1.0427 | ratio > 1: hazard set to 0 |
| 2019-2024 | motorcycles and mopeds | -1 | 2,855 | 54,185 | 18.9791 | ratio > 1: hazard set to 0 |
| 2019-2024 | motorcycles and mopeds | 0 | 56,055 | 75,081 | 1.3394 | ratio > 1: hazard set to 0 |
| 2019-2024 | motorcycles and mopeds | 1 | 73,085 | 74,475 | 1.0190 | ratio > 1: hazard set to 0 |
| 2019-2024 | off-road vehicles | -1 | 60,665 | 167,930 | 2.7681 | ratio > 1: hazard set to 0 |
| 2019-2024 | off-road vehicles | 0 | 168,543 | 179,346 | 1.0641 | ratio > 1: hazard set to 0 |
| 2019-2024 | buses, heavy and other | -1 | 38,939 | 139,371 | 3.5792 | ratio > 1: hazard set to 0 |
| 2019-2024 | buses, heavy and other | 0 | 143,084 | 153,902 | 1.0756 | ratio > 1: hazard set to 0 |
| 2011-2024 | automobiles and light trucks | -1 | 995,630 | 5,006,209 | 5.0282 | ratio > 1: hazard set to 0 |
| 2011-2024 | automobiles and light trucks | 0 | 4,956,859 | 5,124,996 | 1.0339 | ratio > 1: hazard set to 0 |
| 2011-2024 | automobiles and light trucks | 40+ | 155,034 | 159,060 | 1.0260 | ratio > 1: hazard set to 0 |
| 2011-2024 | motorcycles and mopeds | -1 | 7,669 | 133,090 | 17.3543 | ratio > 1: hazard set to 0 |
| 2011-2024 | motorcycles and mopeds | 0 | 131,377 | 177,339 | 1.3499 | ratio > 1: hazard set to 0 |
| 2011-2024 | motorcycles and mopeds | 1 | 169,559 | 172,168 | 1.0154 | ratio > 1: hazard set to 0 |
| 2011-2024 | off-road vehicles | -1 | 136,233 | 376,120 | 2.7609 | ratio > 1: hazard set to 0 |
| 2011-2024 | off-road vehicles | 0 | 375,882 | 411,449 | 1.0946 | ratio > 1: hazard set to 0 |
| 2011-2024 | buses, heavy and other | -1 | 96,481 | 323,655 | 3.3546 | ratio > 1: hazard set to 0 |
| 2011-2024 | buses, heavy and other | 0 | 318,945 | 342,361 | 1.0734 | ratio > 1: hazard set to 0 |


### Hazards by group and age, window 2011-2019

| age | automobiles and light trucks | motorcycles and mopeds | off-road vehicles | buses, heavy and other |
|---|---|---|---|---|
| -1 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 0 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 1 | 0.0343 | 0.0000 | 0.0129 | 0.0175 |
| 2 | 0.0511 | 0.0272 | 0.0265 | 0.0277 |
| 3 | 0.0390 | 0.0382 | 0.0281 | 0.0250 |
| 4 | 0.0230 | 0.0400 | 0.0286 | 0.0239 |
| 5 | 0.0290 | 0.0406 | 0.0290 | 0.0209 |
| 6 | 0.0349 | 0.0448 | 0.0298 | 0.0215 |
| 7 | 0.0403 | 0.0380 | 0.0317 | 0.0264 |
| 8 | 0.0488 | 0.0434 | 0.0339 | 0.0301 |
| 9 | 0.0620 | 0.0465 | 0.0313 | 0.0314 |
| 10 | 0.0912 | 0.0434 | 0.0337 | 0.0359 |
| 11 | 0.1234 | 0.0422 | 0.0357 | 0.0484 |
| 12 | 0.1537 | 0.0440 | 0.0367 | 0.0601 |
| 13 | 0.1819 | 0.0534 | 0.0385 | 0.0495 |
| 14 | 0.2058 | 0.0507 | 0.0399 | 0.0450 |
| 15 | 0.2270 | 0.0569 | 0.0426 | 0.0480 |
| 16 | 0.2434 | 0.0521 | 0.0469 | 0.0463 |
| 17 | 0.2519 | 0.0579 | 0.0508 | 0.0480 |
| 18 | 0.2525 | 0.0652 | 0.0519 | 0.0473 |
| 19 | 0.2520 | 0.0571 | 0.0552 | 0.0404 |
| 20 | 0.2403 | 0.0689 | 0.0583 | 0.0391 |
| 21 | 0.2201 | 0.0537 | 0.0598 | 0.0373 |
| 22 | 0.2016 | 0.0678 | 0.0566 | 0.0416 |
| 23 | 0.1844 | 0.0627 | 0.0597 | 0.0432 |
| 24 | 0.1621 | 0.0718 | 0.0705 | 0.0373 |
| 25 | 0.1499 | 0.0886 | 0.0700 | 0.0366 |
| 26 | 0.1300 | 0.1459 | 0.0750 | 0.0368 |
| 27 | 0.1116 | 0.1766 | 0.0716 | 0.0316 |
| 28 | 0.0958 | 0.1806 | 0.0664 | 0.0326 |
| 29 | 0.0842 | 0.1573 | 0.0675 | 0.0266 |
| 30 | 0.0685 | 0.1411 | 0.0618 | 0.0259 |
| 31 | 0.0713 | 0.0798 | 0.0606 | 0.0258 |
| 32 | 0.0510 | 0.0889 | 0.0498 | 0.0275 |
| 33 | 0.0674 | 0.0971 | 0.0494 | 0.0255 |
| 34 | 0.0383 | 0.0893 | 0.0576 | 0.0242 |
| 35 | 0.0484 | 0.0748 | 0.0627 | 0.0256 |
| 36 | 0.0374 | 0.0724 | 0.0439 | 0.0226 |
| 37 | 0.0260 | 0.0428 | 0.0570 | 0.0195 |
| 38 | 0.0170 | 0.0195 | 0.0245 | 0.0229 |
| 39 | 0.0183 | 0.0322 | 0.0596 | 0.0182 |
| 40+ | 0.0000 | 0.0187 | 0.0137 | 0.0171 |


### Hazards by group and age, window 2017-2019

| age | automobiles and light trucks | motorcycles and mopeds | off-road vehicles | buses, heavy and other |
|---|---|---|---|---|
| -1 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 0 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 1 | 0.0391 | 0.0071 | 0.0164 | 0.0318 |
| 2 | 0.0567 | 0.0506 | 0.0231 | 0.0356 |
| 3 | 0.0384 | 0.0627 | 0.0264 | 0.0276 |
| 4 | 0.0217 | 0.0552 | 0.0257 | 0.0278 |
| 5 | 0.0250 | 0.0601 | 0.0271 | 0.0302 |
| 6 | 0.0342 | 0.0584 | 0.0266 | 0.0256 |
| 7 | 0.0403 | 0.0564 | 0.0340 | 0.0273 |
| 8 | 0.0462 | 0.0613 | 0.0345 | 0.0283 |
| 9 | 0.0527 | 0.0735 | 0.0296 | 0.0337 |
| 10 | 0.0786 | 0.0632 | 0.0325 | 0.0401 |
| 11 | 0.1069 | 0.0662 | 0.0362 | 0.0496 |
| 12 | 0.1428 | 0.0668 | 0.0389 | 0.0606 |
| 13 | 0.1743 | 0.0845 | 0.0361 | 0.0489 |
| 14 | 0.1962 | 0.0758 | 0.0359 | 0.0448 |
| 15 | 0.2237 | 0.0841 | 0.0370 | 0.0549 |
| 16 | 0.2493 | 0.0786 | 0.0394 | 0.0537 |
| 17 | 0.2576 | 0.0873 | 0.0409 | 0.0467 |
| 18 | 0.2533 | 0.0848 | 0.0402 | 0.0500 |
| 19 | 0.2527 | 0.0961 | 0.0490 | 0.0445 |
| 20 | 0.2460 | 0.1012 | 0.0504 | 0.0372 |
| 21 | 0.2281 | 0.0778 | 0.0538 | 0.0393 |
| 22 | 0.2110 | 0.0895 | 0.0486 | 0.0429 |
| 23 | 0.1817 | 0.1095 | 0.0564 | 0.0440 |
| 24 | 0.1662 | 0.1186 | 0.0662 | 0.0271 |
| 25 | 0.1504 | 0.0564 | 0.0593 | 0.0283 |
| 26 | 0.1420 | 0.1357 | 0.0652 | 0.0312 |
| 27 | 0.1124 | 0.0906 | 0.0557 | 0.0375 |
| 28 | 0.1064 | 0.1160 | 0.0487 | 0.0352 |
| 29 | 0.1089 | 0.1055 | 0.0644 | 0.0308 |
| 30 | 0.0825 | 0.0901 | 0.0636 | 0.0285 |
| 31 | 0.0910 | 0.1043 | 0.0553 | 0.0298 |
| 32 | 0.0433 | 0.1142 | 0.0474 | 0.0239 |
| 33 | 0.0738 | 0.1223 | 0.0440 | 0.0235 |
| 34 | 0.0366 | 0.1402 | 0.0549 | 0.0243 |
| 35 | 0.0309 | 0.1057 | 0.0571 | 0.0222 |
| 36 | 0.0489 | 0.1243 | 0.0606 | 0.0079 |
| 37 | 0.0241 | 0.0364 | 0.0742 | 0.0174 |
| 38 | 0.0262 | 0.0350 | 0.0707 | 0.0237 |
| 39 | 0.0227 | 0.0599 | 0.0742 | 0.0160 |
| 40+ | 0.0115 | 0.0168 | 0.0259 | 0.0109 |


### Hazards by group and age, window 2019-2024

| age | automobiles and light trucks | motorcycles and mopeds | off-road vehicles | buses, heavy and other |
|---|---|---|---|---|
| -1 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 0 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 1 | 0.0537 | 0.0000 | 0.0248 | 0.0275 |
| 2 | 0.0574 | 0.0154 | 0.0275 | 0.0334 |
| 3 | 0.0377 | 0.0177 | 0.0256 | 0.0377 |
| 4 | 0.0259 | 0.0179 | 0.0268 | 0.0323 |
| 5 | 0.0253 | 0.0162 | 0.0254 | 0.0238 |
| 6 | 0.0277 | 0.0119 | 0.0279 | 0.0295 |
| 7 | 0.0311 | 0.0039 | 0.0289 | 0.0314 |
| 8 | 0.0335 | 0.0085 | 0.0294 | 0.0320 |
| 9 | 0.0354 | 0.0087 | 0.0291 | 0.0338 |
| 10 | 0.0481 | 0.0174 | 0.0290 | 0.0365 |
| 11 | 0.0632 | 0.0127 | 0.0290 | 0.0435 |
| 12 | 0.0832 | 0.0183 | 0.0287 | 0.0509 |
| 13 | 0.1049 | 0.0152 | 0.0344 | 0.0507 |
| 14 | 0.1268 | 0.0271 | 0.0342 | 0.0532 |
| 15 | 0.1461 | 0.0343 | 0.0295 | 0.0615 |
| 16 | 0.1606 | 0.0323 | 0.0303 | 0.0599 |
| 17 | 0.1709 | 0.0315 | 0.0309 | 0.0583 |
| 18 | 0.1762 | 0.0478 | 0.0271 | 0.0537 |
| 19 | 0.1709 | 0.0589 | 0.0253 | 0.0550 |
| 20 | 0.1717 | 0.0581 | 0.0276 | 0.0502 |
| 21 | 0.1626 | 0.0634 | 0.0290 | 0.0470 |
| 22 | 0.1469 | 0.0755 | 0.0267 | 0.0558 |
| 23 | 0.1331 | 0.0659 | 0.0327 | 0.0570 |
| 24 | 0.1124 | 0.0387 | 0.0445 | 0.0498 |
| 25 | 0.0995 | 0.0444 | 0.0410 | 0.0445 |
| 26 | 0.0917 | 0.0624 | 0.0422 | 0.0448 |
| 27 | 0.0593 | 0.0437 | 0.0444 | 0.0411 |
| 28 | 0.0495 | 0.0452 | 0.0389 | 0.0488 |
| 29 | 0.0495 | 0.0675 | 0.0364 | 0.0376 |
| 30 | 0.0311 | 0.0721 | 0.0386 | 0.0324 |
| 31 | 0.0277 | 0.0278 | 0.0363 | 0.0389 |
| 32 | 0.0157 | 0.0316 | 0.0361 | 0.0335 |
| 33 | 0.0089 | 0.0585 | 0.0290 | 0.0449 |
| 34 | 0.0000 | 0.0430 | 0.0236 | 0.0393 |
| 35 | 0.0000 | 0.0580 | 0.0287 | 0.0363 |
| 36 | 0.0000 | 0.0459 | 0.0297 | 0.0372 |
| 37 | 0.0000 | 0.0528 | 0.0397 | 0.0335 |
| 38 | 0.0000 | 0.0468 | 0.0244 | 0.0362 |
| 39 | 0.0000 | 0.0528 | 0.0297 | 0.0300 |
| 40+ | 0.0000 | 0.0081 | 0.0046 | 0.0293 |


### Hazards by group and age, window 2011-2024

| age | automobiles and light trucks | motorcycles and mopeds | off-road vehicles | buses, heavy and other |
|---|---|---|---|---|
| -1 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 0 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 1 | 0.0413 | 0.0000 | 0.0181 | 0.0221 |
| 2 | 0.0534 | 0.0225 | 0.0269 | 0.0302 |
| 3 | 0.0385 | 0.0302 | 0.0271 | 0.0305 |
| 4 | 0.0241 | 0.0311 | 0.0280 | 0.0274 |
| 5 | 0.0275 | 0.0309 | 0.0277 | 0.0220 |
| 6 | 0.0320 | 0.0322 | 0.0291 | 0.0245 |
| 7 | 0.0366 | 0.0251 | 0.0307 | 0.0283 |
| 8 | 0.0429 | 0.0308 | 0.0323 | 0.0308 |
| 9 | 0.0514 | 0.0337 | 0.0306 | 0.0324 |
| 10 | 0.0737 | 0.0337 | 0.0320 | 0.0361 |
| 11 | 0.0984 | 0.0306 | 0.0332 | 0.0464 |
| 12 | 0.1227 | 0.0337 | 0.0336 | 0.0561 |
| 13 | 0.1468 | 0.0364 | 0.0368 | 0.0500 |
| 14 | 0.1688 | 0.0387 | 0.0374 | 0.0489 |
| 15 | 0.1875 | 0.0450 | 0.0366 | 0.0547 |
| 16 | 0.2009 | 0.0408 | 0.0389 | 0.0529 |
| 17 | 0.2097 | 0.0419 | 0.0410 | 0.0528 |
| 18 | 0.2125 | 0.0545 | 0.0394 | 0.0502 |
| 19 | 0.2095 | 0.0582 | 0.0397 | 0.0470 |
| 20 | 0.2042 | 0.0621 | 0.0428 | 0.0442 |
| 21 | 0.1905 | 0.0596 | 0.0446 | 0.0418 |
| 22 | 0.1741 | 0.0725 | 0.0420 | 0.0480 |
| 23 | 0.1600 | 0.0646 | 0.0466 | 0.0491 |
| 24 | 0.1392 | 0.0525 | 0.0585 | 0.0425 |
| 25 | 0.1271 | 0.0653 | 0.0579 | 0.0398 |
| 26 | 0.1132 | 0.1094 | 0.0614 | 0.0398 |
| 27 | 0.0881 | 0.1323 | 0.0601 | 0.0351 |
| 28 | 0.0732 | 0.1430 | 0.0543 | 0.0386 |
| 29 | 0.0661 | 0.1358 | 0.0532 | 0.0307 |
| 30 | 0.0482 | 0.1263 | 0.0507 | 0.0284 |
| 31 | 0.0462 | 0.0694 | 0.0491 | 0.0312 |
| 32 | 0.0306 | 0.0779 | 0.0425 | 0.0300 |
| 33 | 0.0332 | 0.0886 | 0.0355 | 0.0339 |
| 34 | 0.0156 | 0.0761 | 0.0311 | 0.0306 |
| 35 | 0.0184 | 0.0683 | 0.0336 | 0.0299 |
| 36 | 0.0160 | 0.0604 | 0.0315 | 0.0277 |
| 37 | 0.0098 | 0.0482 | 0.0423 | 0.0238 |
| 38 | 0.0017 | 0.0346 | 0.0244 | 0.0268 |
| 39 | 0.0067 | 0.0438 | 0.0398 | 0.0219 |
| 40+ | 0.0000 | 0.0122 | 0.0085 | 0.0230 |


### Inferred group totals of 2023-2024 (all rows; unassigned apart) against the SAAQ's published counts (published_quebec_2023_2025.csv; off-road = snowmobiles + all-terrain as published + NV as inferred; buses, heavy and other = the rest of the published total)

| year | group | inferred_all_rows | published | factor | inferred_minus_published | pct |
|---|---|---|---|---|---|---|
| 2023 | automobiles and light trucks | 5,613,820 | 5,610,044 | 0.9993 | +3,776 | +0.07 |
| 2023 | motorcycles and mopeds | 266,691 | 269,897 | 1.0120 | -3,206 | -1.19 |
| 2023 | off-road vehicles | 705,253 | 710,904 | 1.0080 | -5,652 | -0.79 |
| 2023 | buses, heavy and other | 551,428 | 579,144 | 1.0503 | -27,716 | -4.79 |
| 2023 | unassigned | 32,798 |  |  |  |  |
| 2024 | automobiles and light trucks | 5,630,431 | 5,629,065 | 0.9998 | +1,366 | +0.02 |
| 2024 | motorcycles and mopeds | 264,697 | 268,045 | 1.0126 | -3,348 | -1.25 |
| 2024 | off-road vehicles | 701,125 | 706,190 | 1.0072 | -5,064 | -0.72 |
| 2024 | buses, heavy and other | 557,237 | 586,295 | 1.0521 | -29,058 | -4.96 |
| 2024 | unassigned | 36,104 |  |  |  |  |


### Hold-out, Québec, all cohorts present in the 2019 file (model years <= 2020): by group and year

| group | year | n_2019 | predicted | actual | pred_minus_actual | pct_error | actual_basis |
|---|---|---|---|---|---|---|---|
| automobiles and light trucks | 2020 | 5,331,736 | 4,932,543 | 5,360,821 | -428,278 | -7.99 | types recorded |
| automobiles and light trucks | 2021 | 5,331,736 | 4,530,020 | 5,072,141 | -542,121 | -10.69 | types recorded |
| automobiles and light trucks | 2022 | 5,331,736 | 4,137,756 | 4,765,117 | -627,361 | -13.17 | types recorded |
| automobiles and light trucks | 2023 | 5,331,736 | 3,763,447 | 4,526,343 | -762,896 | -16.85 | types inferred (expected counts) |
| automobiles and light trucks | 2024 | 5,331,736 | 3,403,510 | 4,175,211 | -771,701 | -18.48 | types inferred (expected counts) |
| buses, heavy and other | 2020 | 506,742 | 491,887 | 512,881 | -20,994 | -4.09 | types recorded |
| buses, heavy and other | 2021 | 506,742 | 476,597 | 510,112 | -33,515 | -6.57 | types recorded |
| buses, heavy and other | 2022 | 506,742 | 461,308 | 496,776 | -35,468 | -7.14 | types recorded |
| buses, heavy and other | 2023 | 506,742 | 446,344 | 454,963 | -8,619 | -1.89 | types inferred (expected counts) |
| buses, heavy and other | 2024 | 506,742 | 431,679 | 436,040 | -4,361 | -1.00 | types inferred (expected counts) |
| motorcycles and mopeds | 2020 | 216,219 | 206,984 | 219,405 | -12,421 | -5.66 | types recorded |
| motorcycles and mopeds | 2021 | 216,219 | 197,537 | 231,220 | -33,683 | -14.57 | types recorded |
| motorcycles and mopeds | 2022 | 216,219 | 187,915 | 228,030 | -40,115 | -17.59 | types recorded |
| motorcycles and mopeds | 2023 | 216,219 | 178,413 | 223,479 | -45,066 | -20.17 | types inferred (expected counts) |
| motorcycles and mopeds | 2024 | 216,219 | 169,148 | 209,399 | -40,251 | -19.22 | types inferred (expected counts) |
| off-road vehicles | 2020 | 622,564 | 599,255 | 640,936 | -41,681 | -6.50 | types recorded |
| off-road vehicles | 2021 | 622,564 | 575,466 | 637,184 | -61,718 | -9.69 | types recorded |
| off-road vehicles | 2022 | 622,564 | 551,516 | 614,386 | -62,870 | -10.23 | types recorded |
| off-road vehicles | 2023 | 622,564 | 527,904 | 586,871 | -58,967 | -10.05 | types inferred (expected counts) |
| off-road vehicles | 2024 | 622,564 | 504,747 | 557,858 | -53,111 | -9.52 | types inferred (expected counts) |


### Hold-out, Québec, model years <= 2019: by group and year

| group | year | n_2019 | predicted | actual | pred_minus_actual | pct_error | actual_basis |
|---|---|---|---|---|---|---|---|
| automobiles and light trucks | 2020 | 5,265,652 | 4,866,459 | 5,030,060 | -163,601 | -3.25 | types recorded |
| automobiles and light trucks | 2021 | 5,265,652 | 4,463,936 | 4,728,722 | -264,786 | -5.60 | types recorded |
| automobiles and light trucks | 2022 | 5,265,652 | 4,073,937 | 4,440,948 | -367,011 | -8.26 | types recorded |
| automobiles and light trucks | 2023 | 5,265,652 | 3,702,887 | 4,221,080 | -518,193 | -12.28 | types inferred (expected counts) |
| automobiles and light trucks | 2024 | 5,265,652 | 3,345,310 | 3,887,054 | -541,744 | -13.94 | types inferred (expected counts) |
| buses, heavy and other | 2020 | 498,530 | 483,675 | 486,387 | -2,712 | -0.56 | types recorded |
| buses, heavy and other | 2021 | 498,530 | 468,385 | 480,832 | -12,447 | -2.59 | types recorded |
| buses, heavy and other | 2022 | 498,530 | 453,240 | 468,071 | -14,831 | -3.17 | types recorded |
| buses, heavy and other | 2023 | 498,530 | 438,499 | 428,066 | +10,434 | +2.44 | types inferred (expected counts) |
| buses, heavy and other | 2024 | 498,530 | 424,030 | 410,205 | +13,826 | +3.37 | types inferred (expected counts) |
| motorcycles and mopeds | 2020 | 215,780 | 206,545 | 211,583 | -5,038 | -2.38 | types recorded |
| motorcycles and mopeds | 2021 | 215,780 | 197,098 | 218,778 | -21,680 | -9.91 | types recorded |
| motorcycles and mopeds | 2022 | 215,780 | 187,476 | 215,494 | -28,018 | -13.00 | types recorded |
| motorcycles and mopeds | 2023 | 215,780 | 177,986 | 211,261 | -33,274 | -15.75 | types inferred (expected counts) |
| motorcycles and mopeds | 2024 | 215,780 | 168,737 | 197,780 | -29,043 | -14.68 | types inferred (expected counts) |
| off-road vehicles | 2020 | 611,113 | 587,804 | 610,191 | -22,387 | -3.67 | types recorded |
| off-road vehicles | 2021 | 611,113 | 564,015 | 605,777 | -41,762 | -6.89 | types recorded |
| off-road vehicles | 2022 | 611,113 | 540,212 | 584,135 | -43,923 | -7.52 | types recorded |
| off-road vehicles | 2023 | 611,113 | 516,901 | 557,929 | -41,028 | -7.35 | types inferred (expected counts) |
| off-road vehicles | 2024 | 611,113 | 494,052 | 529,953 | -35,900 | -6.77 | types inferred (expected counts) |


### Hold-out, Québec, cohorts aged 2 or more in 2019 (model years <= 2017): by group and year

| group | year | n_2019 | predicted | actual | pred_minus_actual | pct_error | actual_basis |
|---|---|---|---|---|---|---|---|
| automobiles and light trucks | 2020 | 4,437,774 | 4,053,502 | 4,192,482 | -138,980 | -3.31 | types recorded |
| automobiles and light trucks | 2021 | 4,437,774 | 3,685,904 | 3,927,602 | -241,698 | -6.15 | types recorded |
| automobiles and light trucks | 2022 | 4,437,774 | 3,330,808 | 3,684,414 | -353,606 | -9.60 | types recorded |
| automobiles and light trucks | 2023 | 4,437,774 | 2,982,591 | 3,491,571 | -508,980 | -14.58 | types inferred (expected counts) |
| automobiles and light trucks | 2024 | 4,437,774 | 2,643,811 | 3,188,213 | -544,402 | -17.08 | types inferred (expected counts) |
| buses, heavy and other | 2020 | 441,332 | 426,956 | 427,303 | -347 | -0.08 | types recorded |
| buses, heavy and other | 2021 | 441,332 | 412,933 | 421,908 | -8,975 | -2.13 | types recorded |
| buses, heavy and other | 2022 | 441,332 | 399,252 | 410,570 | -11,318 | -2.76 | types recorded |
| buses, heavy and other | 2023 | 441,332 | 385,832 | 374,244 | +11,589 | +3.10 | types inferred (expected counts) |
| buses, heavy and other | 2024 | 441,332 | 372,548 | 358,256 | +14,292 | +3.99 | types inferred (expected counts) |
| motorcycles and mopeds | 2020 | 191,505 | 182,270 | 181,939 | +331 | +0.18 | types recorded |
| motorcycles and mopeds | 2021 | 191,505 | 173,204 | 187,601 | -14,397 | -7.67 | types recorded |
| motorcycles and mopeds | 2022 | 191,505 | 164,381 | 184,606 | -20,225 | -10.96 | types recorded |
| motorcycles and mopeds | 2023 | 191,505 | 155,798 | 180,882 | -25,085 | -13.87 | types inferred (expected counts) |
| motorcycles and mopeds | 2024 | 191,505 | 147,444 | 168,733 | -21,290 | -12.62 | types inferred (expected counts) |
| off-road vehicles | 2020 | 552,607 | 529,699 | 547,361 | -17,662 | -3.23 | types recorded |
| off-road vehicles | 2021 | 552,607 | 507,077 | 543,792 | -36,715 | -6.75 | types recorded |
| off-road vehicles | 2022 | 552,607 | 484,832 | 524,498 | -39,666 | -7.56 | types recorded |
| off-road vehicles | 2023 | 552,607 | 463,093 | 500,536 | -37,443 | -7.48 | types inferred (expected counts) |
| off-road vehicles | 2024 | 552,607 | 441,796 | 474,722 | -32,926 | -6.94 | types inferred (expected counts) |


### Hold-out, CMM, 82 municipalities (context), all cohorts present in the 2019 file (model years <= 2020): by group and year

| group | year | n_2019 | predicted | actual | pred_minus_actual | pct_error | actual_basis |
|---|---|---|---|---|---|---|---|
| automobiles and light trucks | 2020 | 2,206,780 | 2,048,219 | 2,202,828 | -154,609 | -7.02 | types recorded |
| automobiles and light trucks | 2021 | 2,206,780 | 1,886,227 | 2,076,978 | -190,751 | -9.18 | types recorded |
| automobiles and light trucks | 2022 | 2,206,780 | 1,726,701 | 1,940,027 | -213,326 | -11.00 | types recorded |
| automobiles and light trucks | 2023 | 2,206,780 | 1,573,312 | 1,829,541 | -256,229 | -14.01 | types inferred (expected counts) |
| automobiles and light trucks | 2024 | 2,206,780 | 1,424,831 | 1,681,804 | -256,972 | -15.28 | types inferred (expected counts) |
| buses, heavy and other | 2020 | 120,706 | 117,237 | 119,702 | -2,465 | -2.06 | types recorded |
| buses, heavy and other | 2021 | 120,706 | 113,565 | 117,895 | -4,330 | -3.67 | types recorded |
| buses, heavy and other | 2022 | 120,706 | 109,816 | 112,335 | -2,519 | -2.24 | types recorded |
| buses, heavy and other | 2023 | 120,706 | 106,107 | 96,079 | +10,028 | +10.44 | types inferred (expected counts) |
| buses, heavy and other | 2024 | 120,706 | 102,442 | 89,039 | +13,403 | +15.05 | types inferred (expected counts) |
| motorcycles and mopeds | 2020 | 74,927 | 71,773 | 74,286 | -2,513 | -3.38 | types recorded |
| motorcycles and mopeds | 2021 | 74,927 | 68,538 | 75,479 | -6,941 | -9.20 | types recorded |
| motorcycles and mopeds | 2022 | 74,927 | 65,245 | 71,869 | -6,624 | -9.22 | types recorded |
| motorcycles and mopeds | 2023 | 74,927 | 61,987 | 66,434 | -4,447 | -6.69 | types inferred (expected counts) |
| motorcycles and mopeds | 2024 | 74,927 | 58,805 | 61,115 | -2,310 | -3.78 | types inferred (expected counts) |
| off-road vehicles | 2020 | 67,771 | 65,237 | 68,591 | -3,354 | -4.89 | types recorded |
| off-road vehicles | 2021 | 67,771 | 62,649 | 67,129 | -4,480 | -6.67 | types recorded |
| off-road vehicles | 2022 | 67,771 | 60,045 | 63,519 | -3,474 | -5.47 | types recorded |
| off-road vehicles | 2023 | 67,771 | 57,477 | 61,543 | -4,066 | -6.61 | types inferred (expected counts) |
| off-road vehicles | 2024 | 67,771 | 54,952 | 56,822 | -1,871 | -3.29 | types inferred (expected counts) |


### Hold-out, CMM, 82 municipalities (context), model years <= 2019: by group and year

| group | year | n_2019 | predicted | actual | pred_minus_actual | pct_error | actual_basis |
|---|---|---|---|---|---|---|---|
| automobiles and light trucks | 2020 | 2,176,521 | 2,017,960 | 2,063,420 | -45,460 | -2.20 | types recorded |
| automobiles and light trucks | 2021 | 2,176,521 | 1,855,968 | 1,932,597 | -76,629 | -3.97 | types recorded |
| automobiles and light trucks | 2022 | 2,176,521 | 1,697,479 | 1,805,673 | -108,194 | -5.99 | types recorded |
| automobiles and light trucks | 2023 | 2,176,521 | 1,545,582 | 1,706,082 | -160,500 | -9.41 | types inferred (expected counts) |
| automobiles and light trucks | 2024 | 2,176,521 | 1,398,182 | 1,566,279 | -168,097 | -10.73 | types inferred (expected counts) |
| buses, heavy and other | 2020 | 117,424 | 113,955 | 110,878 | +3,077 | +2.78 | types recorded |
| buses, heavy and other | 2021 | 117,424 | 110,283 | 108,110 | +2,173 | +2.01 | types recorded |
| buses, heavy and other | 2022 | 117,424 | 106,591 | 102,823 | +3,768 | +3.66 | types recorded |
| buses, heavy and other | 2023 | 117,424 | 102,972 | 87,804 | +15,168 | +17.27 | types inferred (expected counts) |
| buses, heavy and other | 2024 | 117,424 | 99,385 | 81,041 | +18,345 | +22.64 | types inferred (expected counts) |
| motorcycles and mopeds | 2020 | 74,700 | 71,546 | 71,565 | -19 | -0.03 | types recorded |
| motorcycles and mopeds | 2021 | 74,700 | 68,311 | 71,216 | -2,905 | -4.08 | types recorded |
| motorcycles and mopeds | 2022 | 74,700 | 65,018 | 67,662 | -2,644 | -3.91 | types recorded |
| motorcycles and mopeds | 2023 | 74,700 | 61,766 | 62,538 | -772 | -1.23 | types inferred (expected counts) |
| motorcycles and mopeds | 2024 | 74,700 | 58,593 | 57,442 | +1,151 | +2.00 | types inferred (expected counts) |
| off-road vehicles | 2020 | 66,798 | 64,264 | 65,697 | -1,433 | -2.18 | types recorded |
| off-road vehicles | 2021 | 66,798 | 61,676 | 64,144 | -2,468 | -3.85 | types recorded |
| off-road vehicles | 2022 | 66,798 | 59,084 | 60,662 | -1,578 | -2.60 | types recorded |
| off-road vehicles | 2023 | 66,798 | 56,542 | 58,473 | -1,931 | -3.30 | types inferred (expected counts) |
| off-road vehicles | 2024 | 66,798 | 54,043 | 53,960 | +83 | +0.15 | types inferred (expected counts) |


### Hold-out, CMM, 82 municipalities (context), cohorts aged 2 or more in 2019 (model years <= 2017): by group and year

| group | year | n_2019 | predicted | actual | pred_minus_actual | pct_error | actual_basis |
|---|---|---|---|---|---|---|---|
| automobiles and light trucks | 2020 | 1,822,330 | 1,670,071 | 1,714,326 | -44,255 | -2.58 | types recorded |
| automobiles and light trucks | 2021 | 1,822,330 | 1,522,985 | 1,600,811 | -77,826 | -4.86 | types recorded |
| automobiles and light trucks | 2022 | 1,822,330 | 1,379,460 | 1,495,622 | -116,162 | -7.77 | types recorded |
| automobiles and light trucks | 2023 | 1,822,330 | 1,237,370 | 1,409,093 | -171,723 | -12.19 | types inferred (expected counts) |
| automobiles and light trucks | 2024 | 1,822,330 | 1,098,000 | 1,282,122 | -184,122 | -14.36 | types inferred (expected counts) |
| buses, heavy and other | 2020 | 98,356 | 95,043 | 91,613 | +3,430 | +3.74 | types recorded |
| buses, heavy and other | 2021 | 98,356 | 91,792 | 88,106 | +3,686 | +4.18 | types recorded |
| buses, heavy and other | 2022 | 98,356 | 88,589 | 83,523 | +5,066 | +6.07 | types recorded |
| buses, heavy and other | 2023 | 98,356 | 85,410 | 71,185 | +14,225 | +19.98 | types inferred (expected counts) |
| buses, heavy and other | 2024 | 98,356 | 82,219 | 65,170 | +17,049 | +26.16 | types inferred (expected counts) |
| motorcycles and mopeds | 2020 | 66,408 | 63,254 | 61,640 | +1,614 | +2.62 | types recorded |
| motorcycles and mopeds | 2021 | 66,408 | 60,156 | 61,069 | -913 | -1.50 | types recorded |
| motorcycles and mopeds | 2022 | 66,408 | 57,137 | 57,959 | -822 | -1.42 | types recorded |
| motorcycles and mopeds | 2023 | 66,408 | 54,195 | 53,493 | +701 | +1.31 | types inferred (expected counts) |
| motorcycles and mopeds | 2024 | 66,408 | 51,328 | 48,875 | +2,453 | +5.02 | types inferred (expected counts) |
| off-road vehicles | 2020 | 60,743 | 58,253 | 59,134 | -881 | -1.49 | types recorded |
| off-road vehicles | 2021 | 60,743 | 55,789 | 57,616 | -1,827 | -3.17 | types recorded |
| off-road vehicles | 2022 | 60,743 | 53,358 | 54,536 | -1,178 | -2.16 | types recorded |
| off-road vehicles | 2023 | 60,743 | 50,978 | 52,465 | -1,487 | -2.83 | types inferred (expected counts) |
| off-road vehicles | 2024 | 60,743 | 48,639 | 48,342 | +297 | +0.61 | types inferred (expected counts) |


### Hold-out, Québec, by group and age band in 2019, year 2022

| group | age band in 2019 | n_2019 | predicted | actual | pred_minus_actual | pct_error | actual_basis |
|---|---|---|---|---|---|---|---|
| automobiles and light trucks | -1 (next model year) | 66,084 | 63,819 | 324,169 | -260,350 | -80.31 | types recorded |
| buses, heavy and other | -1 (next model year) | 8,212 | 8,068 | 28,705 | -20,637 | -71.89 | types recorded |
| motorcycles and mopeds | -1 (next model year) | 439 | 439 | 12,536 | -12,097 | -96.50 | types recorded |
| off-road vehicles | -1 (next model year) | 11,451 | 11,303 | 30,251 | -18,948 | -62.63 | types recorded |
| automobiles and light trucks | 0-4 | 2,009,559 | 1,813,226 | 1,851,578 | -38,352 | -2.07 | types recorded |
| buses, heavy and other | 0-4 | 123,498 | 115,682 | 119,993 | -4,311 | -3.59 | types recorded |
| motorcycles and mopeds | 0-4 | 61,099 | 55,792 | 67,113 | -11,321 | -16.87 | types recorded |
| off-road vehicles | 0-4 | 137,250 | 127,590 | 134,517 | -6,927 | -5.15 | types recorded |
| automobiles and light trucks | 5-9 | 1,638,546 | 1,375,695 | 1,487,994 | -112,299 | -7.55 | types recorded |
| buses, heavy and other | 5-9 | 94,411 | 86,298 | 89,615 | -3,317 | -3.70 | types recorded |
| motorcycles and mopeds | 5-9 | 48,069 | 42,187 | 47,422 | -5,235 | -11.04 | types recorded |
| off-road vehicles | 5-9 | 122,748 | 111,325 | 116,534 | -5,209 | -4.47 | types recorded |
| automobiles and light trucks | 10-14 | 1,131,467 | 648,537 | 804,499 | -155,962 | -19.39 | types recorded |
| buses, heavy and other | 10-14 | 87,081 | 74,794 | 78,461 | -3,667 | -4.67 | types recorded |
| motorcycles and mopeds | 10-14 | 51,282 | 44,141 | 49,021 | -4,880 | -9.95 | types recorded |
| off-road vehicles | 10-14 | 131,165 | 116,561 | 124,465 | -7,904 | -6.35 | types recorded |
| automobiles and light trucks | 15-19 | 364,065 | 156,189 | 200,835 | -44,646 | -22.23 | types recorded |
| buses, heavy and other | 15-19 | 48,013 | 41,878 | 43,160 | -1,282 | -2.97 | types recorded |
| motorcycles and mopeds | 15-19 | 30,398 | 25,338 | 28,822 | -3,484 | -12.09 | types recorded |
| off-road vehicles | 15-19 | 103,031 | 87,840 | 98,059 | -10,219 | -10.42 | types recorded |
| automobiles and light trucks | 20-29 | 92,080 | 52,592 | 62,915 | -10,323 | -16.41 | types recorded |
| buses, heavy and other | 20-29 | 54,332 | 48,666 | 49,903 | -1,237 | -2.48 | types recorded |
| motorcycles and mopeds | 20-29 | 14,291 | 10,754 | 12,981 | -2,227 | -17.16 | types recorded |
| off-road vehicles | 20-29 | 84,321 | 68,915 | 78,504 | -9,589 | -12.22 | types recorded |
| automobiles and light trucks | 30+ | 29,935 | 27,698 | 33,127 | -5,429 | -16.39 | types recorded |
| buses, heavy and other | 30+ | 91,195 | 85,922 | 86,939 | -1,017 | -1.17 | types recorded |
| motorcycles and mopeds | 30+ | 10,641 | 9,263 | 10,135 | -872 | -8.60 | types recorded |
| off-road vehicles | 30+ | 32,598 | 27,981 | 32,056 | -4,075 | -12.71 | types recorded |


### Hold-out, Québec, by group and age band in 2019, year 2024

| group | age band in 2019 | n_2019 | predicted | actual | pred_minus_actual | pct_error | actual_basis |
|---|---|---|---|---|---|---|---|
| automobiles and light trucks | -1 (next model year) | 66,084 | 58,200 | 288,157 | -229,957 | -79.80 | types inferred (expected counts) |
| buses, heavy and other | -1 (next model year) | 8,212 | 7,649 | 25,836 | -18,187 | -70.39 | types inferred (expected counts) |
| motorcycles and mopeds | -1 (next model year) | 439 | 411 | 11,619 | -11,208 | -96.46 | types inferred (expected counts) |
| off-road vehicles | -1 (next model year) | 11,451 | 10,694 | 27,905 | -17,211 | -61.68 | types inferred (expected counts) |
| automobiles and light trucks | 0-4 | 2,009,559 | 1,692,229 | 1,718,927 | -26,698 | -1.55 | types inferred (expected counts) |
| buses, heavy and other | 0-4 | 123,498 | 110,220 | 108,161 | +2,059 | +1.90 | types inferred (expected counts) |
| motorcycles and mopeds | 0-4 | 61,099 | 51,327 | 63,905 | -12,578 | -19.68 | types inferred (expected counts) |
| off-road vehicles | 0-4 | 137,250 | 120,076 | 123,684 | -3,608 | -2.92 | types inferred (expected counts) |
| automobiles and light trucks | 5-9 | 1,638,546 | 1,102,440 | 1,326,795 | -224,355 | -16.91 | types inferred (expected counts) |
| buses, heavy and other | 5-9 | 94,411 | 79,117 | 79,353 | -236 | -0.30 | types inferred (expected counts) |
| motorcycles and mopeds | 5-9 | 48,069 | 38,495 | 45,824 | -7,328 | -15.99 | types inferred (expected counts) |
| off-road vehicles | 5-9 | 122,748 | 103,777 | 105,200 | -1,422 | -1.35 | types inferred (expected counts) |
| automobiles and light trucks | 10-14 | 1,131,467 | 392,235 | 611,806 | -219,571 | -35.89 | types inferred (expected counts) |
| buses, heavy and other | 10-14 | 87,081 | 67,911 | 65,535 | +2,377 | +3.63 | types inferred (expected counts) |
| motorcycles and mopeds | 10-14 | 51,282 | 39,407 | 44,188 | -4,780 | -10.82 | types inferred (expected counts) |
| off-road vehicles | 10-14 | 131,165 | 106,388 | 111,588 | -5,200 | -4.66 | types inferred (expected counts) |
| automobiles and light trucks | 15-19 | 364,065 | 91,177 | 142,956 | -51,779 | -36.22 | types inferred (expected counts) |
| buses, heavy and other | 15-19 | 48,013 | 38,518 | 36,342 | +2,176 | +5.99 | types inferred (expected counts) |
| motorcycles and mopeds | 15-19 | 30,398 | 22,285 | 23,519 | -1,234 | -5.25 | types inferred (expected counts) |
| off-road vehicles | 15-19 | 103,031 | 78,142 | 90,604 | -12,462 | -13.75 | types inferred (expected counts) |
| automobiles and light trucks | 20-29 | 92,080 | 40,401 | 52,620 | -12,218 | -23.22 | types inferred (expected counts) |
| buses, heavy and other | 20-29 | 54,332 | 45,534 | 43,118 | +2,416 | +5.60 | types inferred (expected counts) |
| motorcycles and mopeds | 20-29 | 14,291 | 8,493 | 11,179 | -2,686 | -24.03 | types inferred (expected counts) |
| off-road vehicles | 20-29 | 84,321 | 60,104 | 69,889 | -9,785 | -14.00 | types inferred (expected counts) |
| automobiles and light trucks | 30+ | 29,935 | 26,828 | 33,950 | -7,122 | -20.98 | types inferred (expected counts) |
| buses, heavy and other | 30+ | 91,195 | 82,730 | 77,696 | +5,034 | +6.48 | types inferred (expected counts) |
| motorcycles and mopeds | 30+ | 10,641 | 8,730 | 9,166 | -436 | -4.76 | types inferred (expected counts) |
| off-road vehicles | 30+ | 32,598 | 25,565 | 28,987 | -3,423 | -11.81 | types inferred (expected counts) |


### Hold-out, Québec, automobiles and light trucks, single model years 2010-2020, year 2024

| model year | n_2019 | predicted | actual | pred_minus_actual | pct_error | actual_basis |
|---|---|---|---|---|---|---|
| 2010 | 344,644 | 178,315 | 254,156 | -75,841 | -29.84 | types inferred (expected counts) |
| 2011 | 285,118 | 171,512 | 223,241 | -51,729 | -23.17 | types inferred (expected counts) |
| 2012 | 324,126 | 221,122 | 265,934 | -44,812 | -16.85 | types inferred (expected counts) |
| 2013 | 349,308 | 262,367 | 294,551 | -32,185 | -10.93 | types inferred (expected counts) |
| 2014 | 335,350 | 269,124 | 288,913 | -19,789 | -6.85 | types inferred (expected counts) |
| 2015 | 370,498 | 309,677 | 325,394 | -15,717 | -4.83 | types inferred (expected counts) |
| 2016 | 390,884 | 330,107 | 341,179 | -11,072 | -3.25 | types inferred (expected counts) |
| 2017 | 420,299 | 350,947 | 353,513 | -2,566 | -0.73 | types inferred (expected counts) |
| 2018 | 435,373 | 363,769 | 354,885 | +8,884 | +2.50 | types inferred (expected counts) |
| 2019 | 392,505 | 337,729 | 343,955 | -6,226 | -1.81 | types inferred (expected counts) |
| 2020 | 66,084 | 58,200 | 288,157 | -229,957 | -79.80 | types inferred (expected counts) |


### Sensitivity: 2023-2024 actuals scaled to the SAAQ's published group totals

| group | year | n_2019 | predicted | actual | pred_minus_actual | pct_error | actual_basis |
|---|---|---|---|---|---|---|---|
| automobiles and light trucks | 2023 | 5,331,736 | 3,763,447 | 4,523,298 | -759,852 | -16.80 | types inferred (expected counts) |
| automobiles and light trucks | 2024 | 5,331,736 | 3,403,510 | 4,174,198 | -770,688 | -18.46 | types inferred (expected counts) |
| buses, heavy and other | 2023 | 506,742 | 446,344 | 477,830 | -31,486 | -6.59 | types inferred (expected counts) |
| buses, heavy and other | 2024 | 506,742 | 431,679 | 458,778 | -27,099 | -5.91 | types inferred (expected counts) |
| motorcycles and mopeds | 2023 | 216,219 | 178,413 | 226,166 | -47,752 | -21.11 | types inferred (expected counts) |
| motorcycles and mopeds | 2024 | 216,219 | 169,148 | 212,048 | -42,900 | -20.23 | types inferred (expected counts) |
| off-road vehicles | 2023 | 622,564 | 527,904 | 591,574 | -63,669 | -10.76 | types inferred (expected counts) |
| off-road vehicles | 2024 | 622,564 | 504,747 | 561,887 | -57,141 | -10.17 | types inferred (expected counts) |


### Vehicles of (group, model year) cohorts absent from the 2019 file but present later (model years <= 2020; not in the comparison)

| scope | group | year | vehicles |
|---|---|---|---|
| Québec | automobiles and light trucks | 2023 | 0.0 |
| Québec | automobiles and light trucks | 2024 | 0.0 |
| Québec | buses, heavy and other | 2020 | 1.0 |
| Québec | buses, heavy and other | 2021 | 1.0 |
| Québec | buses, heavy and other | 2022 | 1.0 |
| Québec | buses, heavy and other | 2023 | 38.1 |
| Québec | buses, heavy and other | 2024 | 33.1 |
| Québec | motorcycles and mopeds | 2020 | 1.0 |
| Québec | motorcycles and mopeds | 2021 | 1.0 |
| Québec | motorcycles and mopeds | 2022 | 2.0 |
| Québec | motorcycles and mopeds | 2023 | 4.0 |
| Québec | motorcycles and mopeds | 2024 | 3.0 |
| Québec | off-road vehicles | 2023 | 4.2 |
| Québec | off-road vehicles | 2024 | 1.9 |
| CMM | automobiles and light trucks | 2022 | 1.0 |
| CMM | automobiles and light trucks | 2023 | 2.0 |
| CMM | automobiles and light trucks | 2024 | 1.0 |
| CMM | buses, heavy and other | 2023 | 6.6 |
| CMM | buses, heavy and other | 2024 | 4.6 |
| CMM | motorcycles and mopeds | 2023 | 2.3 |
| CMM | motorcycles and mopeds | 2024 | 2.0 |
| CMM | off-road vehicles | 2020 | 2.0 |
| CMM | off-road vehicles | 2021 | 3.0 |
| CMM | off-road vehicles | 2022 | 4.0 |
| CMM | off-road vehicles | 2023 | 5.4 |
| CMM | off-road vehicles | 2024 | 3.7 |


### Refinement (i), fuel class: group totals, 2020-2022

| model | group | year | predicted | actual | pct_error |
|---|---|---|---|---|---|
| base A: group x age, fitted 2011-2019 (the hold-out model) | automobiles and light trucks | 2020 | 4,932,543 | 5,360,820 | -7.99 |
| base A: group x age, fitted 2011-2019 (the hold-out model) | automobiles and light trucks | 2021 | 4,530,020 | 5,072,138 | -10.69 |
| base A: group x age, fitted 2011-2019 (the hold-out model) | automobiles and light trucks | 2022 | 4,137,756 | 4,765,114 | -13.17 |
| base A: group x age, fitted 2011-2019 (the hold-out model) | buses, heavy and other | 2020 | 491,887 | 512,881 | -4.09 |
| base A: group x age, fitted 2011-2019 (the hold-out model) | buses, heavy and other | 2021 | 476,597 | 510,111 | -6.57 |
| base A: group x age, fitted 2011-2019 (the hold-out model) | buses, heavy and other | 2022 | 461,308 | 496,775 | -7.14 |
| base A: group x age, fitted 2011-2019 (the hold-out model) | motorcycles and mopeds | 2020 | 206,984 | 219,404 | -5.66 |
| base A: group x age, fitted 2011-2019 (the hold-out model) | motorcycles and mopeds | 2021 | 197,537 | 231,216 | -14.57 |
| base A: group x age, fitted 2011-2019 (the hold-out model) | motorcycles and mopeds | 2022 | 187,915 | 228,026 | -17.59 |
| base A: group x age, fitted 2011-2019 (the hold-out model) | off-road vehicles | 2020 | 599,255 | 640,936 | -6.50 |
| base A: group x age, fitted 2011-2019 (the hold-out model) | off-road vehicles | 2021 | 575,466 | 637,182 | -9.69 |
| base A: group x age, fitted 2011-2019 (the hold-out model) | off-road vehicles | 2022 | 551,516 | 614,384 | -10.23 |
| base B: group x age, fitted 2017-2019 | automobiles and light trucks | 2020 | 4,946,324 | 5,360,820 | -7.73 |
| base B: group x age, fitted 2017-2019 | automobiles and light trucks | 2021 | 4,555,573 | 5,072,138 | -10.18 |
| base B: group x age, fitted 2017-2019 | automobiles and light trucks | 2022 | 4,174,782 | 4,765,114 | -12.39 |
| base B: group x age, fitted 2017-2019 | buses, heavy and other | 2020 | 491,042 | 512,881 | -4.26 |
| base B: group x age, fitted 2017-2019 | buses, heavy and other | 2021 | 474,894 | 510,111 | -6.90 |
| base B: group x age, fitted 2017-2019 | buses, heavy and other | 2022 | 459,016 | 496,775 | -7.60 |
| base B: group x age, fitted 2017-2019 | motorcycles and mopeds | 2020 | 202,780 | 219,404 | -7.58 |
| base B: group x age, fitted 2017-2019 | motorcycles and mopeds | 2021 | 189,362 | 231,216 | -18.10 |
| base B: group x age, fitted 2017-2019 | motorcycles and mopeds | 2022 | 176,138 | 228,026 | -22.76 |
| base B: group x age, fitted 2017-2019 | off-road vehicles | 2020 | 601,087 | 640,936 | -6.22 |
| base B: group x age, fitted 2017-2019 | off-road vehicles | 2021 | 579,092 | 637,182 | -9.12 |
| base B: group x age, fitted 2017-2019 | off-road vehicles | 2022 | 556,882 | 614,384 | -9.36 |
| (i): group x fuel class x age, fitted 2017-2019 (cells of >= 1,000; others as base B) | automobiles and light trucks | 2020 | 4,946,195 | 5,360,820 | -7.73 |
| (i): group x fuel class x age, fitted 2017-2019 (cells of >= 1,000; others as base B) | automobiles and light trucks | 2021 | 4,556,129 | 5,072,138 | -10.17 |
| (i): group x fuel class x age, fitted 2017-2019 (cells of >= 1,000; others as base B) | automobiles and light trucks | 2022 | 4,176,370 | 4,765,114 | -12.36 |
| (i): group x fuel class x age, fitted 2017-2019 (cells of >= 1,000; others as base B) | buses, heavy and other | 2020 | 491,030 | 512,881 | -4.26 |
| (i): group x fuel class x age, fitted 2017-2019 (cells of >= 1,000; others as base B) | buses, heavy and other | 2021 | 474,869 | 510,111 | -6.91 |
| (i): group x fuel class x age, fitted 2017-2019 (cells of >= 1,000; others as base B) | buses, heavy and other | 2022 | 458,980 | 496,775 | -7.61 |
| (i): group x fuel class x age, fitted 2017-2019 (cells of >= 1,000; others as base B) | motorcycles and mopeds | 2020 | 202,780 | 219,404 | -7.58 |
| (i): group x fuel class x age, fitted 2017-2019 (cells of >= 1,000; others as base B) | motorcycles and mopeds | 2021 | 189,363 | 231,216 | -18.10 |
| (i): group x fuel class x age, fitted 2017-2019 (cells of >= 1,000; others as base B) | motorcycles and mopeds | 2022 | 176,142 | 228,026 | -22.75 |
| (i): group x fuel class x age, fitted 2017-2019 (cells of >= 1,000; others as base B) | off-road vehicles | 2020 | 601,083 | 640,936 | -6.22 |
| (i): group x fuel class x age, fitted 2017-2019 (cells of >= 1,000; others as base B) | off-road vehicles | 2021 | 579,085 | 637,182 | -9.12 |
| (i): group x fuel class x age, fitted 2017-2019 (cells of >= 1,000; others as base B) | off-road vehicles | 2022 | 556,870 | 614,384 | -9.36 |


### Refinement (i), fuel class: by group and fuel class, 2020

| model | group | value | predicted | actual | pct_error |
|---|---|---|---|---|---|
| base A: group x age, fitted 2011-2019 (the hold-out model) | automobiles and light trucks | bev | 33,771 | 46,781 | -27.81 |
| base A: group x age, fitted 2011-2019 (the hold-out model) | automobiles and light trucks | hybrid | 86,213 | 102,353 | -15.77 |
| base A: group x age, fitted 2011-2019 (the hold-out model) | automobiles and light trucks | other | 4,812,560 | 5,211,686 | -7.66 |
| base A: group x age, fitted 2011-2019 (the hold-out model) | buses, heavy and other | bev | 491 | 539 | -8.94 |
| base A: group x age, fitted 2011-2019 (the hold-out model) | buses, heavy and other | hybrid | 325 | 642 | -49.41 |
| base A: group x age, fitted 2011-2019 (the hold-out model) | buses, heavy and other | other | 491,072 | 511,700 | -4.03 |
| base A: group x age, fitted 2011-2019 (the hold-out model) | motorcycles and mopeds | bev | 290 | 341 | -15.02 |
| base A: group x age, fitted 2011-2019 (the hold-out model) | motorcycles and mopeds | hybrid | 5 | 4 | +21.32 |
| base A: group x age, fitted 2011-2019 (the hold-out model) | motorcycles and mopeds | other | 206,690 | 219,059 | -5.65 |
| base A: group x age, fitted 2011-2019 (the hold-out model) | off-road vehicles | bev | 233 | 268 | -13.10 |
| base A: group x age, fitted 2011-2019 (the hold-out model) | off-road vehicles | hybrid | 8 | 6 | +29.05 |
| base A: group x age, fitted 2011-2019 (the hold-out model) | off-road vehicles | other | 599,014 | 640,662 | -6.50 |
| base B: group x age, fitted 2017-2019 | automobiles and light trucks | bev | 33,734 | 46,781 | -27.89 |
| base B: group x age, fitted 2017-2019 | automobiles and light trucks | hybrid | 86,193 | 102,353 | -15.79 |
| base B: group x age, fitted 2017-2019 | automobiles and light trucks | other | 4,826,397 | 5,211,686 | -7.39 |
| base B: group x age, fitted 2017-2019 | buses, heavy and other | bev | 489 | 539 | -9.25 |
| base B: group x age, fitted 2017-2019 | buses, heavy and other | hybrid | 324 | 642 | -49.46 |
| base B: group x age, fitted 2017-2019 | buses, heavy and other | other | 490,228 | 511,700 | -4.20 |
| base B: group x age, fitted 2017-2019 | motorcycles and mopeds | bev | 285 | 341 | -16.40 |
| base B: group x age, fitted 2017-2019 | motorcycles and mopeds | hybrid | 5 | 4 | +19.42 |
| base B: group x age, fitted 2017-2019 | motorcycles and mopeds | other | 202,490 | 219,059 | -7.56 |
| base B: group x age, fitted 2017-2019 | off-road vehicles | bev | 233 | 268 | -12.98 |
| base B: group x age, fitted 2017-2019 | off-road vehicles | hybrid | 8 | 6 | +29.44 |
| base B: group x age, fitted 2017-2019 | off-road vehicles | other | 600,846 | 640,662 | -6.21 |
| (i): group x fuel class x age, fitted 2017-2019 (cells of >= 1,000; others as base B) | automobiles and light trucks | bev | 34,274 | 46,781 | -26.74 |
| (i): group x fuel class x age, fitted 2017-2019 (cells of >= 1,000; others as base B) | automobiles and light trucks | hybrid | 87,381 | 102,353 | -14.63 |
| (i): group x fuel class x age, fitted 2017-2019 (cells of >= 1,000; others as base B) | automobiles and light trucks | other | 4,824,540 | 5,211,686 | -7.43 |
| (i): group x fuel class x age, fitted 2017-2019 (cells of >= 1,000; others as base B) | buses, heavy and other | bev | 489 | 539 | -9.25 |
| (i): group x fuel class x age, fitted 2017-2019 (cells of >= 1,000; others as base B) | buses, heavy and other | hybrid | 324 | 642 | -49.46 |
| (i): group x fuel class x age, fitted 2017-2019 (cells of >= 1,000; others as base B) | buses, heavy and other | other | 490,216 | 511,700 | -4.20 |
| (i): group x fuel class x age, fitted 2017-2019 (cells of >= 1,000; others as base B) | motorcycles and mopeds | bev | 285 | 341 | -16.40 |
| (i): group x fuel class x age, fitted 2017-2019 (cells of >= 1,000; others as base B) | motorcycles and mopeds | hybrid | 5 | 4 | +19.42 |
| (i): group x fuel class x age, fitted 2017-2019 (cells of >= 1,000; others as base B) | motorcycles and mopeds | other | 202,490 | 219,059 | -7.56 |
| (i): group x fuel class x age, fitted 2017-2019 (cells of >= 1,000; others as base B) | off-road vehicles | bev | 233 | 268 | -12.98 |
| (i): group x fuel class x age, fitted 2017-2019 (cells of >= 1,000; others as base B) | off-road vehicles | hybrid | 8 | 6 | +29.44 |
| (i): group x fuel class x age, fitted 2017-2019 (cells of >= 1,000; others as base B) | off-road vehicles | other | 600,842 | 640,662 | -6.22 |


### Refinement (i), fuel class: by group and fuel class, 2022

| model | group | value | predicted | actual | pct_error |
|---|---|---|---|---|---|
| base A: group x age, fitted 2011-2019 (the hold-out model) | automobiles and light trucks | bev | 31,248 | 47,164 | -33.75 |
| base A: group x age, fitted 2011-2019 (the hold-out model) | automobiles and light trucks | hybrid | 78,038 | 99,434 | -21.52 |
| base A: group x age, fitted 2011-2019 (the hold-out model) | automobiles and light trucks | other | 4,028,470 | 4,618,516 | -12.78 |
| base A: group x age, fitted 2011-2019 (the hold-out model) | buses, heavy and other | bev | 461 | 547 | -15.71 |
| base A: group x age, fitted 2011-2019 (the hold-out model) | buses, heavy and other | hybrid | 310 | 750 | -58.64 |
| base A: group x age, fitted 2011-2019 (the hold-out model) | buses, heavy and other | other | 460,536 | 495,478 | -7.05 |
| base A: group x age, fitted 2011-2019 (the hold-out model) | motorcycles and mopeds | bev | 269 | 452 | -40.44 |
| base A: group x age, fitted 2011-2019 (the hold-out model) | motorcycles and mopeds | hybrid | 4 | 4 | +11.83 |
| base A: group x age, fitted 2011-2019 (the hold-out model) | motorcycles and mopeds | other | 187,641 | 227,570 | -17.55 |
| base A: group x age, fitted 2011-2019 (the hold-out model) | off-road vehicles | bev | 219 | 276 | -20.78 |
| base A: group x age, fitted 2011-2019 (the hold-out model) | off-road vehicles | hybrid | 7 | 6 | +19.73 |
| base A: group x age, fitted 2011-2019 (the hold-out model) | off-road vehicles | other | 551,290 | 614,102 | -10.23 |
| base B: group x age, fitted 2017-2019 | automobiles and light trucks | bev | 31,071 | 47,164 | -34.12 |
| base B: group x age, fitted 2017-2019 | automobiles and light trucks | hybrid | 78,071 | 99,434 | -21.49 |
| base B: group x age, fitted 2017-2019 | automobiles and light trucks | other | 4,065,640 | 4,618,516 | -11.97 |
| base B: group x age, fitted 2017-2019 | buses, heavy and other | bev | 456 | 547 | -16.62 |
| base B: group x age, fitted 2017-2019 | buses, heavy and other | hybrid | 304 | 750 | -59.50 |
| base B: group x age, fitted 2017-2019 | buses, heavy and other | other | 458,256 | 495,478 | -7.51 |
| base B: group x age, fitted 2017-2019 | motorcycles and mopeds | bev | 254 | 452 | -43.72 |
| base B: group x age, fitted 2017-2019 | motorcycles and mopeds | hybrid | 4 | 4 | +5.82 |
| base B: group x age, fitted 2017-2019 | motorcycles and mopeds | other | 175,879 | 227,570 | -22.71 |
| base B: group x age, fitted 2017-2019 | off-road vehicles | bev | 219 | 276 | -20.48 |
| base B: group x age, fitted 2017-2019 | off-road vehicles | hybrid | 7 | 6 | +20.89 |
| base B: group x age, fitted 2017-2019 | off-road vehicles | other | 556,655 | 614,102 | -9.35 |
| (i): group x fuel class x age, fitted 2017-2019 (cells of >= 1,000; others as base B) | automobiles and light trucks | bev | 33,707 | 47,164 | -28.53 |
| (i): group x fuel class x age, fitted 2017-2019 (cells of >= 1,000; others as base B) | automobiles and light trucks | hybrid | 81,880 | 99,434 | -17.65 |
| (i): group x fuel class x age, fitted 2017-2019 (cells of >= 1,000; others as base B) | automobiles and light trucks | other | 4,060,783 | 4,618,516 | -12.08 |
| (i): group x fuel class x age, fitted 2017-2019 (cells of >= 1,000; others as base B) | buses, heavy and other | bev | 456 | 547 | -16.62 |
| (i): group x fuel class x age, fitted 2017-2019 (cells of >= 1,000; others as base B) | buses, heavy and other | hybrid | 304 | 750 | -59.50 |
| (i): group x fuel class x age, fitted 2017-2019 (cells of >= 1,000; others as base B) | buses, heavy and other | other | 458,220 | 495,478 | -7.52 |
| (i): group x fuel class x age, fitted 2017-2019 (cells of >= 1,000; others as base B) | motorcycles and mopeds | bev | 254 | 452 | -43.72 |
| (i): group x fuel class x age, fitted 2017-2019 (cells of >= 1,000; others as base B) | motorcycles and mopeds | hybrid | 4 | 4 | +5.82 |
| (i): group x fuel class x age, fitted 2017-2019 (cells of >= 1,000; others as base B) | motorcycles and mopeds | other | 175,883 | 227,570 | -22.71 |
| (i): group x fuel class x age, fitted 2017-2019 (cells of >= 1,000; others as base B) | off-road vehicles | bev | 219 | 276 | -20.48 |
| (i): group x fuel class x age, fitted 2017-2019 (cells of >= 1,000; others as base B) | off-road vehicles | hybrid | 7 | 6 | +20.89 |
| (i): group x fuel class x age, fitted 2017-2019 (cells of >= 1,000; others as base B) | off-road vehicles | other | 556,643 | 614,102 | -9.36 |


### Refinement (ii), make: the criterion cohorts, automobiles and light trucks, 2020-2024

| model | year | predicted | actual | pct_error |
|---|---|---|---|---|
| main: group x age, fitted 2011-2019 | 2020 | 4,932,543 | 5,360,821 | -7.99 |
| main: group x age, fitted 2011-2019 | 2021 | 4,530,020 | 5,072,141 | -10.69 |
| main: group x age, fitted 2011-2019 | 2022 | 4,137,756 | 4,765,117 | -13.17 |
| main: group x age, fitted 2011-2019 | 2023 | 3,763,447 | 4,526,343 | -16.85 |
| main: group x age, fitted 2011-2019 | 2024 | 3,403,510 | 4,175,211 | -18.48 |
| (ii-a0): age band only, no make (the coarsening alone) | 2020 | 4,953,904 | 5,360,821 | -7.59 |
| (ii-a0): age band only, no make (the coarsening alone) | 2021 | 4,573,070 | 5,072,141 | -9.84 |
| (ii-a0): age band only, no make (the coarsening alone) | 2022 | 4,199,769 | 4,765,117 | -11.86 |
| (ii-a0): age band only, no make (the coarsening alone) | 2023 | 3,829,489 | 4,526,343 | -15.40 |
| (ii-a0): age band only, no make (the coarsening alone) | 2024 | 3,463,964 | 4,175,211 | -17.04 |
| (ii-a): make x age band, as specified | 2020 | 4,952,364 | 5,360,821 | -7.62 |
| (ii-a): make x age band, as specified | 2021 | 4,569,762 | 5,072,141 | -9.90 |
| (ii-a): make x age band, as specified | 2022 | 4,195,203 | 4,765,117 | -11.96 |
| (ii-a): make x age band, as specified | 2023 | 3,823,989 | 4,526,343 | -15.52 |
| (ii-a): make x age band, as specified | 2024 | 3,457,677 | 4,175,211 | -17.19 |
| (ii-b): make x age-band ratio on the single-age hazards (builder's variant) | 2020 | 4,929,388 | 5,360,821 | -8.05 |
| (ii-b): make x age-band ratio on the single-age hazards (builder's variant) | 2021 | 4,522,877 | 5,072,141 | -10.83 |
| (ii-b): make x age-band ratio on the single-age hazards (builder's variant) | 2022 | 4,128,789 | 4,765,117 | -13.35 |
| (ii-b): make x age-band ratio on the single-age hazards (builder's variant) | 2023 | 3,753,265 | 4,526,343 | -17.08 |
| (ii-b): make x age-band ratio on the single-age hazards (builder's variant) | 2024 | 3,392,083 | 4,175,211 | -18.76 |


### Refinement (ii), make: per cent error by make, 2022 (types recorded)

| value | (ii-a): make x age band, as specified | (ii-a0): age band only, no make (the coarsening alone) | (ii-b): make x age-band ratio on the single-age hazards (builder's variant) | main: group x age, fitted 2011-2019 |
|---|---|---|---|---|
| ACURA | -12.13 | -16.76 | -12.42 | -18.18 |
| AUDI | -13.15 | -12.24 | -15.16 | -14.18 |
| BMW | -7.65 | -10.23 | -10.41 | -11.87 |
| BUICK | -13.7 | -11.3 | -15.46 | -13.16 |
| CADIL | -10.17 | -7.13 | -12.3 | -8.68 |
| CHEVR | -10.71 | -8.05 | -12.07 | -9.76 |
| CHRYS | -16.52 | -8.24 | -18.25 | -9.91 |
| DODGE | -12.81 | -11.15 | -13.79 | -11.92 |
| FIAT | -3.72 | -2.18 | -7.41 | -2.26 |
| FORD | -11.11 | -7.16 | -13.09 | -8.53 |
| GMC | -12.57 | -12.07 | -12.02 | -13.74 |
| HONDA | -9.57 | -15.42 | -10.6 | -17.03 |
| HYUND | -14.47 | -10.54 | -15.62 | -11.45 |
| INFIN | -4.6 | -9.05 | -7.58 | -10.41 |
| JEEP | -4.25 | -5.15 | -5.86 | -6.27 |
| KIA | -14.39 | -11.83 | -15.61 | -12.58 |
| LEXUS | -9.63 | -14.05 | -10.2 | -15.09 |
| LINCO | -5.43 | -2.6 | -8.39 | -4.15 |
| MAZDA | -15.65 | -8.67 | -17.86 | -9.82 |
| MERCE | -10.45 | -9.45 | -12.05 | -10.55 |
| MINI | -8.52 | -8.83 | -10.96 | -10.15 |
| MITSU | -12.05 | -14.79 | -13.51 | -15.35 |
| NISSA | -10.79 | -11.62 | -13.17 | -12.88 |
| OTHER (pooled) | -22.47 | -17.74 | -24.72 | -18.64 |
| PONTI | -23.88 | -5.08 | -29.37 | -8.94 |
| PORSC | -12.73 | -20.68 | -15.38 | -22.84 |
| RAM | -11.03 | -8.78 | -14.96 | -10.39 |
| SATUR | -13.05 | 2.25 | -19.34 | -4.23 |
| SUBAR | -13.9 | -14.05 | -14.1 | -15.18 |
| SUZUK | -14.02 | -13.62 | -15.28 | -14.82 |
| TOYOT | -10.25 | -16.91 | -10.69 | -18.17 |
| VOLKS | -14.79 | -12.85 | -16.16 | -14.15 |
| VOLVO | -12.51 | -19.8 | -14.3 | -21.93 |


### Survival from age 0: first age at or below 50 %, 10 %, 5 %, 1 % of a new cohort (and interpolated on the logarithm)

| version | group | age_50pct_first_at_or_below | age_50pct_interpolated | age_10pct_first_at_or_below | age_10pct_interpolated | age_5pct_first_at_or_below | age_5pct_interpolated | age_1pct_first_at_or_below | age_1pct_interpolated |
|---|---|---|---|---|---|---|---|---|---|
| latest five, 2019->2024 | automobiles and light trucks | 15 | 14.34 | 24 | 23.66 | never (40+ hazard is 0) |  | never (40+ hazard is 0) |  |
| latest five, 2019->2024 | motorcycles and mopeds | 25 | 24.48 | 140 (past 60, by the 40+ hazard) | 139.74 | 225 (past 60, by the 40+ hazard) | 224.5 | 422 (past 60, by the 40+ hazard) | 421.3 |
| latest five, 2019->2024 | off-road vehicles | 25 | 24.52 | 268 (past 60, by the 40+ hazard) | 267.62 | 417 (past 60, by the 40+ hazard) | 416.54 | 763 (past 60, by the 40+ hazard) | 762.33 |
| latest five, 2019->2024 | buses, heavy and other | 18 | 17.69 | 61 (past 60, by the 40+ hazard) | 60.92 | 85 (past 60, by the 40+ hazard) | 84.25 | 139 (past 60, by the 40+ hazard) | 138.43 |
| all transitions, 2011->2024 | automobiles and light trucks | 14 | 13.17 | 21 | 20.66 | 25 | 24.26 | never (40+ hazard is 0) |  |
| all transitions, 2011->2024 | motorcycles and mopeds | 21 | 20.47 | 40 | 39.34 | 95 (past 60, by the 40+ hazard) | 94.08 | 226 (past 60, by the 40+ hazard) | 225.29 |
| all transitions, 2011->2024 | off-road vehicles | 22 | 21.43 | 128 (past 60, by the 40+ hazard) | 127.61 | 209 (past 60, by the 40+ hazard) | 208.72 | 398 (past 60, by the 40+ hazard) | 397.05 |
| all transitions, 2011->2024 | buses, heavy and other | 19 | 18.64 | 76 (past 60, by the 40+ hazard) | 75.98 | 106 (past 60, by the 40+ hazard) | 105.82 | 176 (past 60, by the 40+ hazard) | 175.09 |
| sensitivity: latest five, 2023-2024 group counts scaled to published totals | automobiles and light trucks | 15 | 14.34 | 24 | 23.65 | never (40+ hazard is 0) |  | never (40+ hazard is 0) |  |
| sensitivity: latest five, 2023-2024 group counts scaled to published totals | motorcycles and mopeds | 26 | 25.95 | 209 (past 60, by the 40+ hazard) | 208.02 | 336 (past 60, by the 40+ hazard) | 335.55 | 632 (past 60, by the 40+ hazard) | 631.65 |
| sensitivity: latest five, 2023-2024 group counts scaled to published totals | off-road vehicles | 26 | 25.32 | 384 (past 60, by the 40+ hazard) | 383.45 | 597 (past 60, by the 40+ hazard) | 596.58 | 1092 (past 60, by the 40+ hazard) | 1091.46 |
| sensitivity: latest five, 2023-2024 group counts scaled to published totals | buses, heavy and other | 22 | 21.61 | 93 (past 60, by the 40+ hazard) | 92.51 | 129 (past 60, by the 40+ hazard) | 128.2 | 212 (past 60, by the 40+ hazard) | 211.1 |


### Survival S(age), selected ages

| version | age | automobiles and light trucks | motorcycles and mopeds | off-road vehicles | buses, heavy and other |
|---|---|---|---|---|---|
| all transitions, 2011->2024 | 0 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| all transitions, 2011->2024 | 2 | 0.9587 | 1.0000 | 0.9819 | 0.9779 |
| all transitions, 2011->2024 | 3 | 0.9075 | 0.9775 | 0.9555 | 0.9484 |
| all transitions, 2011->2024 | 5 | 0.8515 | 0.9185 | 0.9035 | 0.8942 |
| all transitions, 2011->2024 | 10 | 0.7010 | 0.7865 | 0.7756 | 0.7774 |
| all transitions, 2011->2024 | 15 | 0.3642 | 0.6594 | 0.6504 | 0.6094 |
| all transitions, 2011->2024 | 20 | 0.1163 | 0.5153 | 0.5327 | 0.4678 |
| all transitions, 2011->2024 | 25 | 0.0448 | 0.3736 | 0.4189 | 0.3713 |
| all transitions, 2011->2024 | 30 | 0.0273 | 0.1999 | 0.3117 | 0.3078 |
| all transitions, 2011->2024 | 40 | 0.0217 | 0.0971 | 0.2114 | 0.2307 |
| all transitions, 2011->2024 | 50 | 0.0217 | 0.0859 | 0.1941 | 0.1829 |
| all transitions, 2011->2024 | 60 | 0.0217 | 0.0760 | 0.1782 | 0.1450 |
| latest five, 2019->2024 | 0 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| latest five, 2019->2024 | 2 | 0.9463 | 1.0000 | 0.9752 | 0.9725 |
| latest five, 2019->2024 | 3 | 0.8920 | 0.9846 | 0.9484 | 0.9400 |
| latest five, 2019->2024 | 5 | 0.8361 | 0.9499 | 0.8993 | 0.8754 |
| latest five, 2019->2024 | 10 | 0.7158 | 0.9040 | 0.7798 | 0.7514 |
| latest five, 2019->2024 | 15 | 0.4574 | 0.8249 | 0.6660 | 0.5907 |
| latest five, 2019->2024 | 20 | 0.1856 | 0.6691 | 0.5760 | 0.4389 |
| latest five, 2019->2024 | 25 | 0.0845 | 0.4899 | 0.4892 | 0.3361 |
| latest five, 2019->2024 | 30 | 0.0588 | 0.3737 | 0.3977 | 0.2693 |
| latest five, 2019->2024 | 40 | 0.0540 | 0.2261 | 0.2885 | 0.1862 |
| latest five, 2019->2024 | 50 | 0.0540 | 0.2083 | 0.2754 | 0.1383 |
| latest five, 2019->2024 | 60 | 0.0540 | 0.1920 | 0.2628 | 0.1028 |
| sensitivity: latest five, 2023-2024 group counts scaled to published totals | 0 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| sensitivity: latest five, 2023-2024 group counts scaled to published totals | 2 | 0.9463 | 1.0000 | 0.9767 | 0.9813 |
| sensitivity: latest five, 2023-2024 group counts scaled to published totals | 3 | 0.8919 | 0.9868 | 0.9511 | 0.9584 |
| sensitivity: latest five, 2023-2024 group counts scaled to published totals | 5 | 0.8359 | 0.9574 | 0.9046 | 0.9130 |
| sensitivity: latest five, 2023-2024 group counts scaled to published totals | 10 | 0.7154 | 0.9234 | 0.7899 | 0.8238 |
| sensitivity: latest five, 2023-2024 group counts scaled to published totals | 15 | 0.4571 | 0.8529 | 0.6792 | 0.6806 |
| sensitivity: latest five, 2023-2024 group counts scaled to published totals | 20 | 0.1855 | 0.7011 | 0.5918 | 0.5342 |
| sensitivity: latest five, 2023-2024 group counts scaled to published totals | 25 | 0.0844 | 0.5205 | 0.5064 | 0.4308 |
| sensitivity: latest five, 2023-2024 group counts scaled to published totals | 30 | 0.0587 | 0.4026 | 0.4147 | 0.3633 |
| sensitivity: latest five, 2023-2024 group counts scaled to published totals | 40 | 0.0539 | 0.2492 | 0.3055 | 0.2772 |
| sensitivity: latest five, 2023-2024 group counts scaled to published totals | 50 | 0.0539 | 0.2361 | 0.2958 | 0.2283 |
| sensitivity: latest five, 2023-2024 group counts scaled to published totals | 60 | 0.0539 | 0.2236 | 0.2863 | 0.1880 |


### The tail (1): hazard by single age 25-39 and pooled 40+, window 2019-2024 (vehicles = at the start of the transitions, summed over the window)

| age | automobiles and light trucks: hazard | automobiles and light trucks: vehicles | motorcycles and mopeds: hazard | motorcycles and mopeds: vehicles | off-road vehicles: hazard | off-road vehicles: vehicles | buses, heavy and other: hazard | buses, heavy and other: vehicles |
|---|---|---|---|---|---|---|---|---|
| 25 | 0.0995 | 36,227 | 0.0444 | 7,868 | 0.0410 | 43,676 | 0.0445 | 27,345 |
| 26 | 0.0917 | 28,612 | 0.0624 | 6,513 | 0.0422 | 40,246 | 0.0448 | 24,317 |
| 27 | 0.0593 | 24,185 | 0.0437 | 5,131 | 0.0444 | 37,152 | 0.0411 | 22,435 |
| 28 | 0.0495 | 22,551 | 0.0452 | 4,209 | 0.0389 | 33,756 | 0.0488 | 21,076 |
| 29 | 0.0495 | 20,344 | 0.0675 | 3,483 | 0.0364 | 30,539 | 0.0376 | 19,986 |
| 30 | 0.0311 | 18,263 | 0.0721 | 2,835 | 0.0386 | 27,590 | 0.0324 | 19,779 |
| 31 | 0.0277 | 17,354 | 0.0278 | 2,362 | 0.0363 | 23,334 | 0.0389 | 20,757 |
| 32 | 0.0157 | 15,481 | 0.0316 | 2,123 | 0.0361 | 22,279 | 0.0335 | 21,238 |
| 33 | 0.0089 | 13,987 | 0.0585 | 2,291 | 0.0290 | 24,230 | 0.0449 | 21,894 |
| 34 | 0.0000 | 12,349 | 0.0430 | 2,714 | 0.0236 | 23,649 | 0.0393 | 20,992 |
| 35 | 0.0000 | 10,823 | 0.0580 | 3,451 | 0.0287 | 22,572 | 0.0363 | 19,583 |
| 36 | 0.0000 | 8,808 | 0.0459 | 3,852 | 0.0297 | 20,084 | 0.0372 | 16,707 |
| 37 | 0.0000 | 6,867 | 0.0528 | 4,277 | 0.0397 | 15,693 | 0.0335 | 14,729 |
| 38 | 0.0000 | 5,766 | 0.0468 | 4,079 | 0.0244 | 8,810 | 0.0362 | 13,915 |
| 39 | 0.0000 | 5,043 | 0.0528 | 3,748 | 0.0297 | 5,012 | 0.0300 | 14,275 |
| 40+ | 0.0000 | 85,811 | 0.0081 | 24,959 | 0.0046 | 22,702 | 0.0293 | 290,576 |


### The tail (1): hazard by single age 25-39 and pooled 40+, window 2011-2024 (vehicles = at the start of the transitions, summed over the window)

| age | automobiles and light trucks: hazard | automobiles and light trucks: vehicles | motorcycles and mopeds: hazard | motorcycles and mopeds: vehicles | off-road vehicles: hazard | off-road vehicles: vehicles | buses, heavy and other: hazard | buses, heavy and other: vehicles |
|---|---|---|---|---|---|---|---|---|
| 25 | 0.1271 | 80,327 | 0.0653 | 14,913 | 0.0579 | 104,213 | 0.0398 | 67,872 |
| 26 | 0.1132 | 65,045 | 0.1094 | 14,897 | 0.0614 | 96,793 | 0.0398 | 63,688 |
| 27 | 0.0881 | 53,826 | 0.1323 | 15,391 | 0.0601 | 88,110 | 0.0351 | 60,476 |
| 28 | 0.0732 | 46,174 | 0.1430 | 15,140 | 0.0543 | 76,811 | 0.0386 | 56,801 |
| 29 | 0.0661 | 38,963 | 0.1358 | 14,592 | 0.0532 | 66,404 | 0.0307 | 52,937 |
| 30 | 0.0482 | 33,646 | 0.1263 | 13,231 | 0.0507 | 57,776 | 0.0284 | 51,047 |
| 31 | 0.0462 | 30,151 | 0.0694 | 11,790 | 0.0491 | 49,142 | 0.0312 | 50,771 |
| 32 | 0.0306 | 26,789 | 0.0779 | 11,088 | 0.0425 | 41,872 | 0.0300 | 50,950 |
| 33 | 0.0332 | 23,979 | 0.0886 | 10,365 | 0.0355 | 35,608 | 0.0339 | 50,675 |
| 34 | 0.0156 | 21,088 | 0.0761 | 9,502 | 0.0311 | 30,364 | 0.0306 | 49,788 |
| 35 | 0.0184 | 18,813 | 0.0683 | 8,907 | 0.0336 | 26,368 | 0.0299 | 48,936 |
| 36 | 0.0160 | 16,432 | 0.0604 | 8,449 | 0.0315 | 22,977 | 0.0277 | 47,969 |
| 37 | 0.0098 | 14,482 | 0.0482 | 7,949 | 0.0423 | 18,397 | 0.0238 | 47,291 |
| 38 | 0.0017 | 12,933 | 0.0346 | 7,366 | 0.0244 | 11,425 | 0.0268 | 46,503 |
| 39 | 0.0067 | 11,647 | 0.0438 | 6,663 | 0.0398 | 7,578 | 0.0219 | 45,821 |
| 40+ | 0.0000 | 155,034 | 0.0122 | 40,543 | 0.0085 | 39,535 | 0.0230 | 603,629 |


### The tail (2): cells at ages 25+ where the cap at 0 applied (both fitted versions)

| window | group | age | n_start | n_next |
|---|---|---|---|---|
| 2019-2024 | automobiles and light trucks | 34 | 12,349 | 12,354 |
| 2019-2024 | automobiles and light trucks | 35 | 10,823 | 10,864 |
| 2019-2024 | automobiles and light trucks | 36 | 8,808 | 8,830 |
| 2019-2024 | automobiles and light trucks | 37 | 6,867 | 6,923 |
| 2019-2024 | automobiles and light trucks | 38 | 5,766 | 5,867 |
| 2019-2024 | automobiles and light trucks | 39 | 5,043 | 5,086 |
| 2019-2024 | automobiles and light trucks | 40+ | 85,811 | 89,478 |
| 2011-2024 | automobiles and light trucks | 40+ | 155,034 | 159,060 |


### The tail (3a): the 2024 file, vehicles aged 40 and over by decade of age (types inferred: expected counts)

| decade of age | automobiles and light trucks | motorcycles and mopeds | off-road vehicles | buses, heavy and other |
|---|---|---|---|---|
| 40-49 | 10,447.7 | 5,286.8 | 5,927.4 | 29,151.1 |
| 50-59 | 7,398.8 | 1,419.7 | 1,803.8 | 19,820.6 |
| 60-69 | 1,837.4 | 150.7 | 91.1 | 7,782.8 |
| 70-79 | 1,201.4 | 75.0 | 184.8 | 2,392.9 |
| 80-89 | 396.9 | 33.3 | 15.0 | 137.8 |
| 90-99 | 484.3 | 4.0 | 0.7 | 26.0 |
| 100-109 | 42.8 | 1.0 | 1.0 | 25.2 |
| 110-119 | 3.0 | 0.0 | 0.1 | 6.9 |
| 120-129 | 0.0 | 0.0 | 0.0 | 2.0 |
| all 40+ | 21,812.2 | 6,970.6 | 8,023.9 | 59,345.3 |


### The tail (3b): the 2024 file, the eight oldest model years present (1900 or later; expected count of 0.5 or more), by group

| group | oldest model years present in 2024 (expected count) |
|---|---|
| automobiles and light trucks | 1908: 1.0; 1913: 2.0; 1915: 2.0; 1916: 3.0; 1917: 4.0; 1918: 3.0; 1919: 3.0; 1920: 3.0 |
| motorcycles and mopeds | 1922: 1.0; 1929: 1.0; 1931: 2.0; 1933: 1.0; 1937: 1.0; 1938: 1.0; 1939: 2.0; 1940: 9.0 |
| off-road vehicles | 1915: 1.0; 1929: 0.7; 1937: 2.0; 1939: 2.0; 1940: 2.0; 1941: 0.8; 1942: 3.1; 1944: 5.1 |
| buses, heavy and other | 1900: 2.0; 1905: 1.0; 1907: 1.0; 1908: 1.0; 1912: 1.0; 1913: 1.0; 1914: 2.0; 1915: 1.0 |


### The tail (4)-(5): a cohort of 2,600,000 new vehicles under the chained survival: first age at which fewer than 1 vehicle remains

| window | group | variant | hazard_40plus_used | vehicles_left_at_age_40 | first_age_with_fewer_than_1 |
|---|---|---|---|---|---|
| 2019-2024 | automobiles and light trucks | as fitted (pooled 40+ hazard) | 0.00000 | 140,403 | never |
| 2019-2024 | automobiles and light trucks | variant: 40+ replaced by the unweighted mean hazard of ages 30-39 | 0.00834 | 140,403 | 1455 |
| 2019-2024 | motorcycles and mopeds | as fitted (pooled 40+ hazard) | 0.00814 | 587,767 | 1665 |
| 2019-2024 | motorcycles and mopeds | variant: 40+ replaced by the unweighted mean hazard of ages 30-39 | 0.04894 | 587,767 | 305 |
| 2019-2024 | off-road vehicles | as fitted (pooled 40+ hazard) | 0.00464 | 750,050 | 2947 |
| 2019-2024 | off-road vehicles | variant: 40+ replaced by the unweighted mean hazard of ages 30-39 | 0.03158 | 750,050 | 462 |
| 2019-2024 | buses, heavy and other | as fitted (pooled 40+ hazard) | 0.02927 | 484,063 | 481 |
| 2019-2024 | buses, heavy and other | variant: 40+ replaced by the unweighted mean hazard of ages 30-39 | 0.03622 | 484,063 | 395 |
| 2011-2024 | automobiles and light trucks | as fitted (pooled 40+ hazard) | 0.00000 | 56,469 | never |
| 2011-2024 | automobiles and light trucks | variant: 40+ replaced by the unweighted mean hazard of ages 30-39 | 0.02265 | 56,469 | 518 |
| 2011-2024 | motorcycles and mopeds | as fitted (pooled 40+ hazard) | 0.01219 | 252,376 | 1055 |
| 2011-2024 | motorcycles and mopeds | variant: 40+ replaced by the unweighted mean hazard of ages 30-39 | 0.06935 | 252,376 | 214 |
| 2011-2024 | off-road vehicles | as fitted (pooled 40+ hazard) | 0.00851 | 549,705 | 1587 |
| 2011-2024 | off-road vehicles | variant: 40+ replaced by the unweighted mean hazard of ages 30-39 | 0.03805 | 549,705 | 381 |
| 2011-2024 | buses, heavy and other | as fitted (pooled 40+ hazard) | 0.02297 | 599,870 | 613 |
| 2011-2024 | buses, heavy and other | variant: 40+ replaced by the unweighted mean hazard of ages 30-39 | 0.02842 | 599,870 | 502 |


### Diagnostic (not in the brief): automobiles and light trucks, hazard at selected ages, each transition (2022->2023 and 2023->2024 use inferred types)

| transition | age 1 | age 3 | age 5 | age 8 | age 10 | age 12 | age 15 | age 18 | age 20 | age 25 | age 30 | age 35 | 40+ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2011->2012 | 0.0221 | 0.0457 | 0.0251 | 0.0547 | 0.1098 | 0.1608 | 0.2598 | 0.2809 | 0.2530 | 0.1838 | 0.0956 | 0.0764 | 0.0031 |
| 2012->2013 | 0.0230 | 0.0252 | 0.0248 | 0.0532 | 0.1145 | 0.1685 | 0.2376 | 0.2638 | 0.2551 | 0.1559 | 0.1240 | 0.0562 | 0.0000 |
| 2013->2014 | 0.0284 | 0.0352 | 0.0323 | 0.0554 | 0.1058 | 0.1774 | 0.2308 | 0.2645 | 0.2649 | 0.1857 | 0.1089 | 0.1183 | 0.0401 |
| 2014->2015 | 0.0400 | 0.0505 | 0.0318 | 0.0509 | 0.0946 | 0.1721 | 0.2164 | 0.2488 | 0.2261 | 0.1502 | 0.0699 | 0.0497 | 0.0102 |
| 2015->2016 | 0.0458 | 0.0404 | 0.0342 | 0.0460 | 0.0795 | 0.1381 | 0.2118 | 0.2301 | 0.2032 | 0.1037 | 0.0340 | 0.0106 | 0.0000 |
| 2016->2017 | 0.0366 | 0.0386 | 0.0329 | 0.0388 | 0.0699 | 0.1350 | 0.2265 | 0.2357 | 0.2182 | 0.1222 | 0.0118 | 0.0000 | 0.0000 |
| 2017->2018 | 0.0389 | 0.0420 | 0.0273 | 0.0503 | 0.0823 | 0.1536 | 0.2432 | 0.2623 | 0.2602 | 0.1603 | 0.1038 | 0.0487 | 0.0335 |
| 2018->2019 | 0.0392 | 0.0350 | 0.0227 | 0.0427 | 0.0747 | 0.1307 | 0.2067 | 0.2447 | 0.2336 | 0.1386 | 0.0643 | 0.0157 | 0.0000 |
| 2019->2020 | 0.0323 | 0.0204 | 0.0138 | 0.0274 | 0.0502 | 0.0997 | 0.1619 | 0.1959 | 0.1729 | 0.0624 | 0.0000 | 0.0000 | 0.0000 |
| 2020->2021 | 0.0387 | 0.0248 | 0.0158 | 0.0291 | 0.0497 | 0.1023 | 0.1788 | 0.2132 | 0.1963 | 0.1030 | 0.0261 | 0.0000 | 0.0000 |
| 2021->2022 | 0.0561 | 0.0494 | 0.0307 | 0.0332 | 0.0444 | 0.0746 | 0.1395 | 0.1652 | 0.1606 | 0.1014 | 0.0361 | 0.0069 | 0.0000 |
| 2022->2023 | 0.0683 | 0.0423 | 0.0242 | 0.0293 | 0.0369 | 0.0598 | 0.1110 | 0.1323 | 0.1306 | 0.0485 | 0.0000 | 0.0000 | 0.0000 |
| 2023->2024 | 0.0829 | 0.0560 | 0.0409 | 0.0468 | 0.0582 | 0.0842 | 0.1489 | 0.1878 | 0.1913 | 0.1573 | 0.1055 | 0.0969 | 0.0365 |


### Diagnostic: net departure rate of all cohorts aged 2 or more, each transition and group (1 - SUM N(t+1, a+1) / SUM N(t, a), a >= 2, uncapped)

| transition | automobiles and light trucks | motorcycles and mopeds | off-road vehicles | buses, heavy and other |
|---|---|---|---|---|
| 2011->2012 | 0.0825 | 0.0385 | 0.0461 | 0.0314 |
| 2012->2013 | 0.0794 | 0.0459 | 0.0336 | 0.0272 |
| 2013->2014 | 0.0871 | 0.0576 | 0.0566 | 0.0427 |
| 2014->2015 | 0.0853 | 0.0449 | 0.0480 | 0.0367 |
| 2015->2016 | 0.0780 | 0.0322 | 0.0354 | 0.0296 |
| 2016->2017 | 0.0755 | 0.0319 | 0.0245 | 0.0204 |
| 2017->2018 | 0.0867 | 0.0432 | 0.0398 | 0.0378 |
| 2018->2019 | 0.0767 | 0.0960 | 0.0350 | 0.0296 |
| 2019->2020 | 0.0553 | 0.0499 | 0.0095 | 0.0318 |
| 2020->2021 | 0.0618 | -0.0310 | 0.0071 | 0.0124 |
| 2021->2022 | 0.0609 | 0.0150 | 0.0357 | 0.0265 |
| 2022->2023 | 0.0501 | 0.0199 | 0.0448 | 0.0841 |
| 2023->2024 | 0.0778 | 0.0621 | 0.0485 | 0.0411 |


### Diagnostic: automobiles and light trucks, 2024, per cent error by fitting window

| diagnostic | all cohorts present in the 2019 file (model years <= 2020) | model years <= 2019 | cohorts aged 2 or more in 2019 (model years <= 2017) |
|---|---|---|---|
| fitted 2014->2019 (five transitions before the base) | -17.49 | -12.85 | -15.36 |
| fitted 2016->2019 (three transitions) | -16.54 | -11.84 | -14.36 |
| fitted 2018->2019 (one transition) | -14.91 | -10.08 | -12.40 |
| fitted 2019->2024 (IN-SAMPLE: the test years themselves) | -6.91 | -1.47 | -1.30 |


### Diagnostic: all groups, 2024, all cohorts present in 2019, per cent error by fitting window

| diagnostic | automobiles and light trucks | motorcycles and mopeds | off-road vehicles | buses, heavy and other |
|---|---|---|---|---|
| fitted 2014->2019 (five transitions before the base) | -17.49 | -20.02 | -7.55 | -0.35 |
| fitted 2016->2019 (three transitions) | -16.54 | -22.84 | -5.76 | +0.41 |
| fitted 2018->2019 (one transition) | -14.91 | -36.95 | -6.67 | +0.45 |
| fitted 2019->2024 (IN-SAMPLE: the test years themselves) | -6.91 | -8.45 | -3.83 | -4.77 |


### Refinement (i): cells

group x fuel class x age cells fitted: 312; with >= 1,000 vehicles at the start: 182; capped among those: 15

| grp | fclass | cellage | n_start | ratio |
|---|---|---|---|---|
| automobiles and light trucks | bev | -1 | 2455.0 | 8.299 |
| automobiles and light trucks | bev | 0 | 8750.0 | 1.0709 |
| automobiles and light trucks | bev | 1 | 5879.0 | 1.0053 |
| automobiles and light trucks | bev | 2 | 4513.0 | 1.2422 |
| automobiles and light trucks | bev | 3 | 3607.0 | 1.0984 |
| automobiles and light trucks | hybrid | -1 | 3601.0 | 8.6048 |
| automobiles and light trucks | hybrid | 0 | 26908.0 | 1.1172 |
| automobiles and light trucks | other | -1 | 130879.0 | 5.7758 |
| automobiles and light trucks | other | 0 | 801458.0 | 1.0398 |
| buses, heavy and other | other | -1 | 17271.0 | 3.1595 |
| buses, heavy and other | other | 0 | 48427.0 | 1.0723 |
| motorcycles and mopeds | other | -1 | 1137.0 | 18.3034 |
| motorcycles and mopeds | other | 0 | 19785.0 | 1.3525 |
| off-road vehicles | other | -1 | 20349.0 | 2.6915 |
| off-road vehicles | other | 0 | 52996.0 | 1.1245 |

### Refinement (ii): 32 makes with >= 10,000 automobiles and light trucks in the 2019 file (99.2 % of them; others pooled)

ACURA, AUDI, BMW, BUICK, CADIL, CHEVR, CHRYS, DODGE, FIAT, FORD, GMC, HONDA, HYUND, INFIN, JEEP, KIA, LEXUS, LINCO, MAZDA, MERCE, MINI, MITSU, NISSA, PONTI, PORSC, RAM, SATUR, SUBAR, SUZUK, TOYOT, VOLKS, VOLVO

Capped make x age-band cells (ratio > 1, hazard 0):

| make2 | cellage | n_start | ratio |
|---|---|---|---|
| ACURA | -1 (next model year) | 13578.0 | 2.1971 |
| ACURA | 30+ | 8.0 | 1.25 |
| AUDI | -1 (next model year) | 20893.0 | 2.8624 |
| BMW | -1 (next model year) | 14634.0 | 3.6818 |
| BUICK | -1 (next model year) | 3759.0 | 8.0519 |
| CADIL | -1 (next model year) | 3742.0 | 4.6146 |
| CHEVR | -1 (next model year) | 35904.0 | 5.1238 |
| CHRYS | -1 (next model year) | 4320.0 | 3.5815 |
| CHRYS | 0-4 | 113233.0 | 1.0101 |
| DODGE | -1 (next model year) | 19304.0 | 5.8016 |
| FIAT | -1 (next model year) | 3108.0 | 3.4685 |
| FIAT | 0-4 | 58973.0 | 1.0238 |
| FIAT | 15-19 | 17.0 | 1.2353 |
| FORD | -1 (next model year) | 59128.0 | 5.6934 |
| GMC | -1 (next model year) | 16218.0 | 6.0218 |
| HONDA | -1 (next model year) | 40842.0 | 7.8489 |
| HYUND | -1 (next model year) | 94506.0 | 3.4107 |
| INFIN | -1 (next model year) | 3407.0 | 4.7496 |
| JEEP | -1 (next model year) | 18696.0 | 4.5041 |
| KIA | -1 (next model year) | 65107.0 | 3.0092 |
| LEXUS | -1 (next model year) | 4903.0 | 4.3114 |
| LINCO | -1 (next model year) | 3163.0 | 3.1789 |
| MAZDA | -1 (next model year) | 46765.0 | 3.9185 |
| MERCE | -1 (next model year) | 16682.0 | 3.8474 |
| MINI | -1 (next model year) | 2990.0 | 4.3572 |
| MINI | 20-29 | 62.0 | 1.0645 |
| MITSU | -1 (next model year) | 6877.0 | 8.0096 |
| MITSU | 0-4 | 301415.0 | 1.0169 |
| NISSA | -1 (next model year) | 27949.0 | 8.3106 |
| OTHER (pooled) | -1 (next model year) | 3694.0 | 6.2921 |
| PORSC | -1 (next model year) | 2984.0 | 2.6867 |
| RAM | -1 (next model year) | 9441.0 | 8.04 |
| SUBAR | -1 (next model year) | 34011.0 | 3.5088 |
| SUBAR | 30+ | 54.0 | 1.037 |
| SUZUK | -1 (next model year) | 249.0 | 10.0361 |
| TOYOT | -1 (next model year) | 51761.0 | 6.8745 |
| VOLKS | -1 (next model year) | 33223.0 | 4.8843 |
| VOLKS | 30+ | 10578.0 | 1.009 |
| VOLVO | -1 (next model year) | 3809.0 | 3.4001 |
| VOLVO | 0-4 | 67116.0 | 1.0047 |

Age-band hazards, all makes together (variant ii-a0):

| cellage | n_start | n_next | ratio | hazard |
|---|---|---|---|---|
| -1 (next model year) | 665647.0 | 3225833.0 | 4.8462 | 0.0 |
| 0-4 | 15584839.0 | 15251988.0 | 0.9786 | 0.0214 |
| 10-14 | 8169856.0 | 7017440.0 | 0.8589 | 0.1411 |
| 15-19 | 2217884.0 | 1683123.0 | 0.7589 | 0.2411 |
| 20-29 | 611056.0 | 495757.0 | 0.8113 | 0.1887 |
| 30+ | 164442.0 | 160136.0 | 0.9738 | 0.0262 |
| 5-9 | 12990347.0 | 12440364.0 | 0.9577 | 0.0423 |

Variant (ii-b): observed / expected departures by make and band (R), first rows:

| make2 | band | O | E | R |
|---|---|---|---|---|
| ACURA | 0-4 | 2936.0 | 4083.89 | 0.719 |
| ACURA | 10-14 | 10877.0 | 18807.402 | 0.578 |
| ACURA | 15-19 | 10449.0 | 10205.038 | 1.024 |
| ACURA | 20-29 | 1392.0 | 1210.045 | 1.15 |
| ACURA | 30+ | -2.0 | 0.557 | -3.593 |
| ACURA | 5-9 | 3601.0 | 5986.826 | 0.601 |
| AUDI | 0-4 | 7985.0 | 5557.342 | 1.437 |
| AUDI | 10-14 | 4680.0 | 6774.416 | 0.691 |
| AUDI | 15-19 | 2207.0 | 2561.837 | 0.861 |
| AUDI | 20-29 | 262.0 | 260.181 | 1.007 |
| AUDI | 30+ | 5.0 | 3.991 | 1.253 |
| AUDI | 5-9 | 4569.0 | 3968.753 | 1.151 |
| BMW | 0-4 | 12331.0 | 6776.366 | 1.82 |
| BMW | 10-14 | 4801.0 | 9614.049 | 0.499 |
| BMW | 15-19 | 3224.0 | 5185.342 | 0.622 |
| BMW | 20-29 | 1129.0 | 1651.811 | 0.683 |
| BMW | 30+ | 23.0 | 45.921 | 0.501 |
| BMW | 5-9 | 7402.0 | 5773.033 | 1.282 |
| BUICK | 0-4 | 3825.0 | 3156.924 | 1.212 |
| BUICK | 10-14 | 12874.0 | 12705.553 | 1.013 |
| BUICK | 15-19 | 7730.0 | 6642.5 | 1.164 |
| BUICK | 20-29 | 2420.0 | 1908.216 | 1.268 |
| BUICK | 30+ | 94.0 | 68.254 | 1.377 |
| BUICK | 5-9 | 4236.0 | 4034.246 | 1.05 |
| CADIL | 0-4 | 5020.0 | 2169.097 | 2.314 |
| CADIL | 10-14 | 3283.0 | 4022.307 | 0.816 |
| CADIL | 15-19 | 1844.0 | 2322.501 | 0.794 |
| CADIL | 20-29 | 1167.0 | 1280.984 | 0.911 |
| CADIL | 30+ | 107.0 | 78.504 | 1.363 |
| CADIL | 5-9 | 3091.0 | 2225.01 | 1.389 |
| CHEVR | 0-4 | 32169.0 | 26796.154 | 1.201 |
| CHEVR | 10-14 | 121707.0 | 106849.508 | 1.139 |
| CHEVR | 15-19 | 49551.0 | 53129.077 | 0.933 |
| CHEVR | 20-29 | 15037.0 | 16035.56 | 0.938 |
| CHEVR | 30+ | 872.0 | 989.559 | 0.881 |
| CHEVR | 5-9 | 56035.0 | 45371.324 | 1.235 |
| CHRYS | 0-4 | 2265.0 | 3537.542 | 0.64 |
| CHRYS | 10-14 | 40344.0 | 30052.478 | 1.342 |
| CHRYS | 15-19 | 14830.0 | 11610.108 | 1.277 |
| CHRYS | 20-29 | 2092.0 | 1637.161 | 1.278 |
| CHRYS | 30+ | 81.0 | 47.951 | 1.689 |
| CHRYS | 5-9 | 10182.0 | 7969.592 | 1.278 |
| DODGE | 0-4 | 21977.0 | 25698.655 | 0.855 |
| DODGE | 10-14 | 80274.0 | 69713.393 | 1.151 |
| DODGE | 15-19 | 31178.0 | 33832.995 | 0.922 |
| DODGE | 20-29 | 7711.0 | 8449.491 | 0.913 |
| DODGE | 30+ | 319.0 | 229.413 | 1.391 |
| DODGE | 5-9 | 43067.0 | 35803.294 | 1.203 |
| FIAT | 0-4 | 1000.0 | 1811.591 | 0.552 |
| FIAT | 15-19 | -4.0 | 4.269 | -0.937 |
| FIAT | 20-29 | 4.0 | 15.173 | 0.264 |
| FIAT | 30+ | 35.0 | 51.06 | 0.685 |
| FIAT | 5-9 | 597.0 | 364.975 | 1.636 |
| FORD | 0-4 | 87541.0 | 47638.272 | 1.838 |
| FORD | 10-14 | 118896.0 | 109194.315 | 1.089 |
| FORD | 15-19 | 51433.0 | 56875.392 | 0.904 |
| FORD | 20-29 | 14472.0 | 15558.322 | 0.93 |
| FORD | 30+ | 1024.0 | 654.197 | 1.565 |
| FORD | 5-9 | 65465.0 | 49675.68 | 1.318 |
| GMC | 0-4 | 19088.0 | 10056.059 | 1.898 |
