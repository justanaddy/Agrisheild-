from fastapi import APIRouter, Query
from ..services import gee_service as gee

router = APIRouter(prefix="/ndvi")


@router.get("/current")
def current():
    return gee.latest()


@router.get("/timeseries")
def series(weeks: int = Query(12, ge=1, le=52)):
    return gee.series(weeks)


@router.get("/heatmap")
def heatmap():
    return gee.latest(True)
