from train import X, y, data, models, joblib, json, root_mean_squared_error
import numpy as np

# In-sample diagnostics include training years and can look overly optimistic.
pred = joblib.load(models / "yield.joblib").predict(X)
meta = json.loads((models / "model_metadata.json").read_text())
risk = lambda values: np.array(["High", "Medium", "Low"])[
    np.digitize(values, meta["thresholds"])
]
print(
    data[["year", "yield"]].assign(
        predicted=pred, actual_risk=risk(y), estimated_risk=risk(pred)
    )
)
print(
    "In-sample RMSE",
    root_mean_squared_error(y, pred),
    "risk agreement",
    np.mean(risk(y) == risk(pred)),
)
print("Held-out RMSE", meta["test_rmse"], "target 0.3 t/ha")
