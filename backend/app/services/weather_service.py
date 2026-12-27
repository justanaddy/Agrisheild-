"""Each provider request has its own fallback so one failure cannot mask another."""

import logging
from datetime import datetime, date, timedelta, timezone
from statistics import mean
import httpx
from ..config import center, settings

live = "open-meteo-live"
demo = "demo-cached"
base = settings["WEATHER_BASE_URL"] + "/forecast"
archive = "https://archive-api.open-meteo.com/v1/archive"


def today():
    return datetime.now(timezone(timedelta(hours=5, minutes=30))).date()


def fetch(url=base, **params):
    r = httpx.get(
        url,
        params=dict(
            latitude=center[0], longitude=center[1], timezone="Asia/Kolkata", **params
        ),
        timeout=4,
    )
    r.raise_for_status()
    return r.json()


def scale(value):
    # Approximate the historical root-zone scale from shallow volumetric moisture.
    return round(78 + (min(0.45, max(0.05, value)) - 0.05) / 0.40 * 13.4, 1)


def current():
    try:
        d = fetch(
            current="temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m,weather_code"
        )["current"]
        return dict(
            time=d["time"],
            temperature=float(d["temperature_2m"]),
            humidity=float(d["relative_humidity_2m"]),
            rainfall=float(d["precipitation"]),
            wind_speed=float(d["wind_speed_10m"]),
            weather_code=int(d["weather_code"]),
            source=live,
        )
    except Exception as e:
        logging.warning("Current weather: %s", e)
        return dict(
            time=str(today()),
            temperature=26,
            humidity=78,
            rainfall=2,
            wind_speed=12,
            weather_code=61,
            source=demo,
        )


def soil():
    try:
        return (
            scale(
                fetch(current="soil_moisture_0_to_7cm", models="ecmwf_ifs025")[
                    "current"
                ]["soil_moisture_0_to_7cm"]
            ),
            live,
        )
    except Exception as e:
        logging.warning("Soil: %s", e)
        return 84.2, demo


def forecast(days=7):
    try:
        d = fetch(
            forecast_days=days,
            daily="temperature_2m_max,temperature_2m_min,precipitation_sum",
            hourly="relative_humidity_2m",
        )
        daily = d["daily"]
        return [
            dict(
                date=t,
                temp_max=float(daily["temperature_2m_max"][i]),
                temp_min=float(daily["temperature_2m_min"][i]),
                humidity=round(
                    mean(d["hourly"]["relative_humidity_2m"][24 * i : 24 * i + 24])
                ),
                rainfall=float(daily["precipitation_sum"][i]),
                source=live,
            )
            for i, t in enumerate(daily["time"])
        ]
    except Exception as e:
        logging.warning("Forecast: %s", e)
        return [
            dict(
                date=str(today() + timedelta(days=i)),
                temp_max=29 + i % 3,
                temp_min=20 + i % 2,
                humidity=80 - i,
                rainfall=[6, 12, 43, 8, 0, 3, 1][i % 7],
                source=demo,
            )
            for i in range(days)
        ]


def summary(days=None):
    now = today()
    if days:
        start, end = now - timedelta(days=days), now - timedelta(days=1)
        label = f"Last {days} days"
        fallback = [56, 25, 80]
    else:
        # October 31 must finish before this year's season becomes eligible.
        year = now.year - int(now.month < 11)
        start, end = date(year, 6, 1), date(year, 10, 31)
        label = f"Jun - Oct {year}"
        fallback = [1460, 23.9, 86]
    try:
        d = fetch(
            base if days else archive,
            start_date=str(start),
            end_date=str(end),
            hourly="temperature_2m,relative_humidity_2m,precipitation",
        )["hourly"]
        values = [
            sum(d["precipitation"]),
            mean(d["temperature_2m"]),
            mean(d["relative_humidity_2m"]),
        ]
        source = live
    except Exception as e:
        logging.warning("Climate: %s", e)
        values, source = fallback, demo
    return dict(
        label=label,
        days=(end - start).days + 1,
        source=source,
        **dict(
            zip(["rainfall", "temperature", "humidity"], [round(v, 1) for v in values])
        ),
    )
