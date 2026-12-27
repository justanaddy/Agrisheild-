import logging
from datetime import timedelta
from ..config import center, enabled, settings
from .weather_service import today

region = None


def initialize():
    global region, ee
    if enabled:
        try:
            import ee

            ee.Initialize(project=settings["GEE_PROJECT_ID"])
            lat, lon = center
            region = ee.Geometry.Rectangle(
                [lon - 0.0045, lat - 0.0045, lon + 0.0045, lat + 0.0045]
            )
        except Exception:
            logging.exception("Satellite initialization failed")


def scenes(days):
    end = today() + timedelta(days=1)
    return (
        ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
        .filterBounds(region)
        .filterDate(str(end - timedelta(days=days)), str(end))
        .filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", 40))
        .sort("CLOUDY_PIXEL_PERCENTAGE")
    )


def index(image):
    # Sentinel-2 B8 measures near-infrared and B4 measures red reflectance.
    return image.normalizedDifference(["B8", "B4"]).rename("ndvi").clip(region)


def observation(image):
    value = index(image).reduceRegion(ee.Reducer.mean(), region, 10).get("ndvi")
    return ee.Dictionary({"date": image.date().format("YYYY-MM-dd"), "ndvi": value})


def series(weeks=12):
    if region is not None:
        try:
            for days in sorted(set([weeks * 7, max(180, weeks * 7)])):
                rows = (
                    scenes(days)
                    .toList(100)
                    .map(lambda img: observation(ee.Image(img)))
                    .getInfo()
                )
                valid = [
                    dict(r, source="sentinel-2-live")
                    for r in rows
                    if r.get("ndvi") is not None
                ]
                if valid:
                    return sorted(valid, key=lambda r: r["date"])
        except Exception:
            logging.exception("Satellite history unavailable")
    values = [0.34, 0.39, 0.42, 0.41, 0.49, 0.55, 0.53, 0.6, 0.65, 0.63, 0.71, 0.73]
    return [
        dict(
            date=str(today() - timedelta(weeks=i)),
            ndvi=values[-1 - i % 12],
            source="demo-cached",
        )
        for i in reversed(range(weeks))
    ]


def latest(tiles=False):
    if region is not None:
        try:
            for days in (30, 90, 180):
                collection = scenes(days)
                if not collection.size().getInfo():
                    continue
                image = collection.first()
                if tiles:
                    url = (
                        index(image)
                        .getMapId(
                            dict(min=0, max=1, palette=["cb713c", "ffdf72", "178347"])
                        )["tile_fetcher"]
                        .url_format
                    )
                    return dict(tile_url=url, field_center=center, available=True)
                row = observation(image).getInfo()
                if row.get("ndvi") is not None:
                    return dict(row, source="sentinel-2-live", lookback_days=days)
        except Exception:
            logging.exception("Satellite reading unavailable")
    if tiles:
        return dict(tile_url=None, field_center=center, available=False)
    return dict(ndvi=0.73, date=str(today()), source="demo-cached", lookback_days=30)
