from fastapi import APIRouter, Query
from ..services import weather_service as weather

router = APIRouter(prefix="/weather")
router.get("/current")(weather.current)


@router.get("/forecast")
def forecast(days: int = Query(7, ge=1, le=16)):
    return weather.forecast(days)


@router.get("/climate-summary")
def climate(days: int = Query(14, ge=1, le=90)):
    return weather.summary(days)


@router.get("/seasonal-summary")
def season():
    return weather.summary()
