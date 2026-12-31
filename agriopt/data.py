"""Build and validate the cotton plot table from the Maricopa GeoJSON trials."""
import json
import sys
from pathlib import Path
import pandas as pd

STAGE1 = {2016: (246, 317, 388, 460), 2017: (260, 330, 401, 472), 2018: (259, 326, 392, 458)}
STAGE2 = {2016: (292, 389, 487, 584), 2017: (272, 363, 453, 544), 2018: (247, 323, 398, 474)}
COMMON = {2016: 480, 2017: 400, 2018: 349}
RATES = (60, 80, 100, 120)
CSV = Path(__file__).resolve().parents[1] / "data" / "plots.csv"

def value(v):
    return float(v[-1]["value"] if isinstance(v, list) else v)

def build(raw_root):
    rows = []
    for year in STAGE1:
        path = Path(raw_root) / "geojson" / f"{year}_F013B4_CO_ITR" / f"{year}_F013B4_CO_ITR_Plot.geojson"
        for f in json.loads(path.read_text())["features"]:
            p = f["properties"]
            r1, r2 = (int(x) for x in str(p["trt_label"]).split("-"))
            rows.append(dict(year=year, plot=p["plt_label"], r1=r1, r2=r2, lint=value(p["WFWAH"]),
                             w1=STAGE1[year][RATES.index(r1)], w2=STAGE2[year][RATES.index(r2)],
                             irrigation_total=sum(a["value"] for a in p["IRVAL"])))
    return pd.DataFrame(rows)

def check(df):
    """Fail loudly if the files disagree with the published design."""
    if len(df) != 192 or not (df.groupby(["year", "r1", "r2"]).size() == 4).all():
        raise ValueError("Expected 3 years x 16 treatments x 4 replicates.")
    expected = df.year.map(COMMON) + df.w1 + df.w2
    if (expected - df.irrigation_total).abs().max() > 5:
        raise ValueError("Plot irrigation totals disagree with Table 1.")
    if df.lint.isna().any() or (df.lint <= 0).any():
        raise ValueError("Invalid yields.")
    return df

def load():
    return check(pd.read_csv(CSV))

if __name__ == "__main__":
    check(build(sys.argv[1])).to_csv(CSV, index=False)
