"""Build a candidate dataset from a district crop table and monthly NASA POWER export."""

from pathlib import Path
import pandas as pd


def climate(path):
    # NASA CSV downloads can include descriptive lines before the real header.
    lines = Path(path).read_text(encoding="utf-8-sig").splitlines()
    header = next(i for i, line in enumerate(lines) if line.startswith("PARAMETER,"))
    raw = pd.read_csv(path, skiprows=header, na_values=[-999, -999.0])
    months = ["JUN", "JUL", "AUG", "SEP", "OCT"]
    seasonal = raw[months].mean(axis=1, skipna=False)
    rain = raw.PARAMETER == "PRECTOTCORR_SUM"
    seasonal.loc[rain] = raw.loc[rain, months].sum(axis=1, skipna=False)
    frame = raw.assign(value=seasonal).pivot(
        index="YEAR", columns="PARAMETER", values="value"
    )
    return (
        frame.rename_axis("year")
        .rename(
            columns=dict(
                PRECTOTCORR_SUM="rainfall",
                T2M="temperature",
                RH2M="humidity",
                GWETROOT="soil_moisture",
            )
        )
        .assign(soil_moisture=lambda t: t.soil_moisture * 100)
    )


def build(crops, weather):
    crops = crops[["year", "yield"]].drop_duplicates()
    crops = crops[crops["yield"].between(0, 10, inclusive="left")]
    # A conflicting yield must be resolved by the user before joining by year.
    merged = crops.merge(
        weather, on="year", how="left", validate="one_to_one"
    ).sort_values("year")
    result = merged[
        ["year", "rainfall", "temperature", "humidity", "soil_moisture", "yield"]
    ]
    if result.empty or result.isna().any().any():
        raise ValueError("Check year coverage and missing monthly observations")
    result.to_csv("historical_dataset_real.csv", index=False)


if __name__ == "__main__":
    crops = pd.read_csv("district_crop.csv")
    crops.columns = crops.columns.str.strip().str.lower().str.replace(" ", "_")
    crops = crops.rename(columns={"crop_year": "year"})
    build(
        crops[
            (crops.crop.str.strip().str.lower() == "rice")
            & (crops.season.str.strip().str.lower() == "kharif")
        ],
        climate("nasa_power.csv"),
    )
