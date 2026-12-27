"""Alternative for a local year,yield,rainfall file with seasonal totals in mm."""

import httpx
import pandas as pd
from build_real_dataset import build

if __name__ == "__main__":
    crops = pd.read_csv("belagavi_yield_rainfall.csv")
    response = httpx.get(
        "https://power.larc.nasa.gov/api/temporal/monthly/point",
        params=dict(
            parameters="T2M,RH2M,GWETROOT",
            community="AG",
            longitude=74.4977,
            latitude=15.8497,
            start=crops.year.min(),
            end=crops.year.max(),
            format="JSON",
        ),
        timeout=60,
    )
    response.raise_for_status()
    monthly = pd.DataFrame(response.json()["properties"]["parameter"]).replace(
        -999, float("nan")
    )
    # POWER's month 13 is an annual aggregate. Only use June through October.
    monthly = monthly[monthly.index.str[-2:].isin(["06", "07", "08", "09", "10"])]
    groups = monthly.groupby(monthly.index.str[:4].astype(int))
    weather = (
        groups.mean()
        .where(groups.count() == 5)
        .rename(
            columns=dict(T2M="temperature", RH2M="humidity", GWETROOT="soil_moisture")
        )
    )
    weather.soil_moisture *= 100
    build(crops, crops[["year", "rainfall"]].drop_duplicates().join(weather, on="year"))
