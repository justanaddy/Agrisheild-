"""Compare estimators without letting the held-out years influence selection."""

import json
from pathlib import Path
import pandas as pd
import joblib
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import root_mean_squared_error
from sklearn.model_selection import train_test_split, KFold, cross_val_score
from xgboost import XGBRegressor

root = Path(__file__).resolve().parents[1]
models = root / "models"
data = pd.read_csv(root / "data/historical_dataset.csv")
X = data.drop(columns=["year", "yield"])
y = data["yield"]

if __name__ == "__main__":
    train_x, test_x, train_y, test_y = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    candidates = [
        RandomForestRegressor(random_state=42),
        XGBRegressor(random_state=42, n_jobs=1, max_depth=3),
    ]
    folds = KFold(5, shuffle=True, random_state=42)
    # sklearn negates loss so higher scores are better. Restore positive RMSE.
    scores = {
        type(m).__name__: float(
            -cross_val_score(
                m, train_x, train_y, cv=folds, scoring="neg_root_mean_squared_error"
            ).mean()
        )
        for m in candidates
    }
    winner = min(candidates, key=lambda m: scores[type(m).__name__])
    winner.fit(train_x, train_y)
    error = root_mean_squared_error(test_y, winner.predict(test_x))
    # Only after measuring test error can we reuse all years for deployment.
    winner.fit(X, y)
    meta = dict(
        model_name=type(winner).__name__,
        cv_rmse=scores,
        test_rmse=float(error),
        thresholds=y.quantile([0.33, 0.66]).tolist(),
        feature_contributions=dict(
            zip(X.columns, map(float, winner.feature_importances_))
        ),
    )
    models.mkdir(exist_ok=True)
    joblib.dump(winner, models / "yield.joblib")
    (models / "model_metadata.json").write_text(json.dumps(meta, indent=2))
    print(meta)
