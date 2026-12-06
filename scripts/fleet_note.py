"""Stage 14: a note on the fleet registered in the town of Mont-Royal in 2021 and 2022 (section 4.2 of the note).

The island's count rises in 2021 and falls in 2023 in part because of a fleet of recent commercial automobiles and
light trucks registered in the town of Mont-Royal (municipality 66072). In the files released for 2023 and 2024 a
group of rows of about the same size carries no Québec region and the postal area B3J, which is in Halifax, Nova
Scotia. This script counts both groups by model year so that the two profiles can be set side by side. The files
carry no owner: nothing here identifies a vehicle or an owner, and a resemblance of profiles is not an
identification. The open data of 2022 carry no postal area, so no row of 2022 can be placed that way.

Reads the yearly Parquet files (scripts/paths.py). Writes derived/tables/mont_royal_fleet_note.csv.
Run:  ~/.venvs/omd/bin/python scripts/fleet_note.py
"""
import duckdb
import pandas as pd

import paths

MONT_ROYAL, FSA = "66072", "B3J"
con = duckdb.connect()
q = lambda sql: con.execute(sql).fetchall()
rows = []


def add(year, group, quantity, value):
    rows.append(dict(file_year=year, group=group, quantity=quantity, vehicles=int(value)))


for y in (2020, 2021, 2022):
    f = paths.parquet(y)
    add(y, "town of Mont-Royal", "all vehicles", q(f"select count(*) from '{f}' where muni_code = '{MONT_ROYAL}'")[0][0])
    add(y, "town of Mont-Royal", "commercial automobiles and light trucks (class CAU)",
        q(f"select count(*) from '{f}' where muni_code = '{MONT_ROYAL}' and vclass = 'CAU'")[0][0])
for my, n in q(f"select model_year, count(*) from '{paths.parquet(2022)}' where muni_code = '{MONT_ROYAL}' and vclass = 'CAU' "
               "and model_year between 2020 and 2022 group by 1 order by 1"):
    add(2022, "town of Mont-Royal", f"commercial automobiles and light trucks, model year {my}", n)
for y in (2022, 2023, 2024):
    add(y, "rows with no Québec region", "all vehicles", q(f"select count(*) from '{paths.parquet(y)}' where region_code is null")[0][0])
for y in (2023, 2024):
    f = paths.parquet(y)
    add(y, f"rows with no Québec region, postal area {FSA}", "all vehicles",
        q(f"select count(*) from '{f}' where region_code is null and fsa = '{FSA}'")[0][0])
for my, n in q(f"select model_year, count(*) from '{paths.parquet(2023)}' where region_code is null and fsa = '{FSA}' "
               "and model_year between 2020 and 2023 group by 1 order by 1"):
    add(2023, f"rows with no Québec region, postal area {FSA}", f"all vehicles, model year {my}", n)

d = pd.DataFrame(rows)
v = pd.read_csv(paths.TABLES / "vehicles_by_municipality.csv", dtype={"muni_code": str})
own = v[v.muni_code == MONT_ROYAL].set_index("year").n
chk = d[(d.group == "town of Mont-Royal") & (d.quantity == "all vehicles")].set_index("file_year").vehicles
assert (chk == own.loc[chk.index]).all(), "the town's totals differ from vehicles_by_municipality.csv"
d.to_csv(paths.TABLES / "mont_royal_fleet_note.csv", index=False)
print(d.to_string(index=False))
