from fastapi import APIRouter, HTTPException, Query
from ..services import (
    weather_service as weather,
    gee_service as gee,
    alert_service,
    ml_service as ml,
)
from ..database import insert, query
from ..schemas import PredictionInput
from .fields import field

router = APIRouter(prefix="/predict")


@router.post("")
def predict(body: PredictionInput):
    field(body.field_id)
    if ml.model is None:
        raise HTTPException(503, "Model unavailable")
    features = body.model_dump(exclude={"field_id"}, exclude_none=True)
    sources = {key: "manual" for key in features}
    # Check membership instead of truthiness because zero rainfall is valid.
    for_climate = {"rainfall", "temperature", "humidity"} - features.keys()
    if for_climate:
        season = weather.summary()
        for key in for_climate:
            features[key] = season[key]
            sources[key] = season["source"]
    if "soil_moisture" not in features:
        features["soil_moisture"], sources["soil_moisture"] = weather.soil()
    result = ml.estimate(features)
    # Save NDVI for context. Only the four weather and soil inputs enter the model.
    reading = gee.latest()
    record = dict(field_id=body.field_id, **features, **result, ndvi=reading["ndvi"])
    prediction_id = insert("risk_predictions", record)
    # Alert delivery is independent. A forecast failure cannot undo a saved yield.
    forecast = weather.forecast()
    alert = alert_service.evaluate(
        body.field_id, result["risk_level"], result["risk_score"], forecast
    )
    if alert:
        insert("alerts", alert)
    return dict(
        **saved(prediction_id),
        input_features=features,
        input_sources=sources,
        ndvi_source=reading["source"],
        forecast_source=forecast[0]["source"],
        alert=alert
    )


def enrich(row):
    return dict(row, feature_contributions=ml.meta.get("feature_contributions", {}))


def saved(prediction_id):
    return enrich(query("SELECT * FROM risk_predictions WHERE id=?", prediction_id)[0])


@router.get("/history/{field_id}")
def history(field_id: int, limit: int = Query(30, ge=1, le=500)):
    field(field_id)
    rows = query(
        "SELECT * FROM risk_predictions WHERE field_id=? ORDER BY id DESC LIMIT ?",
        field_id,
        limit,
    )
    return [enrich(row) for row in reversed(rows)]


@router.get("/latest/{field_id}")
def latest(field_id: int):
    rows = history(field_id, 1)
    if not rows:
        raise HTTPException(404, "No saved prediction")
    return rows[0]
