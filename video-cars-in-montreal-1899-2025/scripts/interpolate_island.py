"""The number shown each year in the video: the island of Montréal's published counts of registered motor
vehicles where one was found, and an interpolation between counts in the other years.

The video is an illustration; an interpolated value is a model, not a count and never a forecast. Nothing is
computed past 2025. The counts are of several kinds and are not one series; they are not joined in the tables.

What it does
  - reads the long record of counts, `derived/tables/history_long_record.csv` of this repository (series
    « island » and « circulation »: 78 year-end counts for the island; series « city »: the City of Montréal's
    counts of 1907-1915);
  - in a year with a count, keeps the count as published;
  - between counts (from 1915 on): a shape-preserving piecewise cubic curve (PCHIP) on the logarithm of the count,
    each count placed at December 31 of its year;
  - 1907-1914: the City's count of the year multiplied by the ratio of the island to the City in 1915;
  - 1899-1906: a straight line on the logarithm from one automobile on November 21, 1899 (a newspaper report, not
    a registration) to the value of 1907.
This form was chosen after two fits of a logistic growth curve had been run and set aside.

What it needs: numpy, pandas, scipy; no external input.
Run:  python scripts/interpolate_island.py [output.csv]
Writes the table year, value, status, kind_of_count (127 rows). Without an argument it writes
<VLR_OUT>/island_values_by_year_1899-2025.csv, to be compared with the copy published in this folder."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.interpolate import PchipInterpolator

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import paths

PUBLISHED = "published count"
MODEL = "interpolated value (a model): "


def build():
    L = pd.read_csv(paths.LONG_RECORD)
    d = L[L.series.isin(["island", "circulation"])].sort_values("year").copy()
    assert len(d) == 78 and d.year.is_unique

    def kind(r):
        if r.series == "island":
            return "registrations by owner's place, 1915–1938" if r.year <= 1938 else (
                "county rows, 1941–1956" if r.year <= 1956 else "by owner's address, 1957–1959")
        return "Régie, vehicles in circulation, 1980–1988" if r.year <= 1988 else "SAAQ, vehicles in circulation, 1998–2025"

    d["kind"] = d.apply(kind, axis=1)
    d["t"] = d.year + 1.0                                    # each count at December 31 of its year
    pch = PchipInterpolator(d.t.values, np.log(d.value.values.astype(float)))

    t0 = 1899 + (pd.Timestamp("1899-11-21").day_of_year - 1) / 365.0     # November 21, 1899: one automobile
    first = d.iloc[0]
    assert first.year == 1915 and first.value == 5109
    city = L[(L.series == "city") & (L.year.between(1907, 1915))].set_index("year").value
    assert list(city.index) == list(range(1907, 1916))
    ratio = first.value / city[1915]                         # the island-to-City ratio of 1915
    kt = np.array([t0] + [y + 1.0 for y in range(1907, 1915)] + [first.t])
    kv = np.array([1.0] + [city[y] * ratio for y in range(1907, 1915)] + [float(first.value)])

    def early(t):   # 1907-1914: the City's count x the 1915 ratio; 1899-1906: a line on the logarithm to it
        return np.exp(np.interp(np.asarray(t, float), kt, np.log(kv)))

    def model(t):
        t = np.asarray(t, float)
        return np.where(t < first.t, early(t), np.exp(pch(np.clip(t, first.t, d.t.max()))))

    counts = d.set_index("year")
    other = L[L.series.isin(["transactions", "fourwheel"])].set_index("year").series
    rows = []
    for y in range(1899, 2026):
        if y in counts.index:
            rows.append((y, int(counts.value[y]), PUBLISHED, counts.kind[y]))
        else:
            v = float(model(y + 1.0))
            st = MODEL + ("straight line on the logarithm from one automobile on November 21, 1899 to the model's value of 1907"
                          if y < 1907 else "the City's count of the year x the island-to-City ratio of 1915" if y < 1915
                          else "interpolation between the neighbouring counts")
            if y in other.index:
                st += "; a figure of another kind is shown beside it and not used"
            rows.append((y, int(round(v)), st, ""))
    V = pd.DataFrame(rows, columns=["year", "value", "status", "kind_of_count"])
    assert (V.status == PUBLISHED).sum() == 78 and len(V) == 127
    m = V.set_index("year").value
    assert all(min(m[y0], m[y1]) <= m[y] <= max(m[y0], m[y1])
               for y0, y1 in zip(d.year[:-1], d.year[1:]) for y in range(y0 + 1, y1)), \
        "an interpolated value lies outside its neighbouring counts"
    return V


def main():
    V = build()
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else paths.out_dir() / "island_values_by_year_1899-2025.csv"
    V.to_csv(out, index=False)
    pub = pd.read_csv(paths.VALUES, keep_default_na=False)
    same = (pub.year.tolist() == V.year.tolist()) and (pub.value.tolist() == V.value.tolist())
    print(f"{len(V)} years written to {out}; {int((V.status == PUBLISHED).sum())} published counts, "
          f"{int((V.status != PUBLISHED).sum())} interpolated values; largest value {int(V.value.max()):,} "
          f"({int(V.year[V.value.idxmax()])}); year and value equal to the published table of this folder: {same}")
    return 0 if same else 1


if __name__ == "__main__":
    sys.exit(main())
