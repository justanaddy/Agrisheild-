import json, logging, joblib
import pandas as pd
from ..config import root

model = None
meta = {}


def load():
    global model, meta
    folder = root / "backend/models"
    try:
        meta = json.loads((folder / "model_metadata.json").read_text())
        model = joblib.load(folder / "yield.joblib")
    except Exception:
        model = None
        logging.exception("Unable to load model")


def estimate(features):
    # Match training column order even when overrides arrive in a different order.
    frame = pd.DataFrame([features], columns=model.feature_names_in_)
    value = float(model.predict(frame)[0])
    low, high = meta["thresholds"]
    # Compare before rounding. Scores are fixed labels, not probabilities.
    level, score = (
        ("High", 0.85)
        if value < low
        else ("Medium", 0.5) if value < high else ("Low", 0.2)
    )
    return dict(
        predicted_yield=round(value, 3),
        risk_level=level,
        risk_score=score,
        model_name=meta["model_name"],
    )
