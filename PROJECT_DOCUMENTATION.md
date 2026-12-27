# AgriShield project guide

AgriShield demonstrates rice yield estimation and crop risk monitoring for a field in Belagavi, Karnataka. The farmer dashboard combines weather, vegetation observations, a yield estimate and alerts. The extension officer view compares the latest saved results across registered fields.

**Scope:** The model has 18 annual observations. All automatic inputs use one configured location, even for newly registered fields. Treat results as demonstration outputs. The risk score is a fixed label mapping and has no calibrated probability interpretation.

[Setup](#local-setup) · [Architecture](#architecture) · [Inputs](#data-and-units) · [Model](#training-and-evaluation) · [API](#http-api) · [Configuration](#configuration) · [Verification](#verification-and-troubleshooting)

## Local setup

Start in the directory containing [README.md](README.md), [backend](backend/) and [frontend](frontend/). The commands below use Windows PowerShell. Python 3.11 and Node.js 20 with npm are suggested local versions. Python syntax requires 3.10 or newer. Use the pinned dependencies for compatibility with the saved model.

### Terminal 1 — API

~~~powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
Set-Location backend
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
~~~

Open [API status](http://localhost:8000/) and [interactive API documentation](http://localhost:8000/docs). Check that `model_loaded` is true. The repository includes both model files. Training is optional for the first run. Only load trusted joblib artifacts.

### Terminal 2 — browser interface

~~~powershell
Set-Location frontend
npm ci
npm run dev
~~~

Open [the dashboard](http://localhost:5173) or the URL printed by Vite. Select **Run Prediction**. Reload to see the saved result and switch to the extension officer tab to compare fields. Stop each server with Ctrl+C.

For a production bundle run `npm run build` in `frontend`. The output goes to `dist/`. Use `npm run preview` for a local preview. A deployed web server must forward `/api/*` to FastAPI and strip `/api`. The development proxy in [vite.config.js](frontend/vite.config.js) does this on port 5173.

## Architecture

~~~mermaid
flowchart LR
  UI[React dashboard] -->|/api| Proxy[Vite development proxy]
  Proxy --> API[FastAPI]
  API --> DB[(SQLite)]
  API --> Weather[Open-Meteo]
  API --> NDVI[Earth Engine or demo NDVI]
  API --> ML[Yield estimator]
  ML --> Risk[Risk category and score]
  Risk --> Alerts[Alert rules]
  Weather --> Alerts
  Alerts --> DB
~~~

### Backend lifecycle

1. [main.py](backend/app/main.py) creates the FastAPI application, registers five routers and enables permissive CORS.
2. [database.py](backend/app/database.py) creates missing tables. [seed_data.py](backend/app/core/seed_data.py) looks up the configured field by name and creates it if absent. Defaults are Demo Farmer, Rice/Paddy, 1 hectare, 15.8497° N and 74.4977° E. Changing coordinates alone leaves the existing database row unchanged.
3. The server attempts Earth Engine initialization and loads the estimator and JSON metadata into memory. Restart after changing configuration or replacing the model.
4. [predict.py](backend/app/routers/predict.py) validates the field, fills omitted inputs, estimates yield, assigns risk, reads NDVI and commits a prediction. It then requests a seven-day forecast, evaluates the alert rules and commits any alert separately. A failure after the first commit can leave a saved prediction even if the client receives an error.

### Frontend responsibilities

All paths below are under [frontend/src](frontend/src/).

| File | Responsibility |
| --- | --- |
| main.jsx, App.jsx, index.css | Mount React, switch between views and apply shared styles |
| api.js | Send fetch requests through /api, parse JSON and raise errors for unsuccessful responses |
| pages/FarmerDashboard.jsx | Select the first field returned by the API |
| components/Dashboard.jsx | Load NDVI, weather and alerts in parallel, retrieve the latest prediction, run new predictions and refresh alerts |
| components/WeatherPanel.jsx | Show weather and forecast information |
| components/FieldMap.jsx | Load Leaflet 1.9.4 from cdnjs, show OpenStreetMap tiles and overlay NDVI tiles when available |
| components/NdviChart.jsx | Plot vegetation history with Recharts |
| components/RiskCard.jsx | Display results and provide Run Prediction and Re-run Prediction controls |
| components/AlertBanner.jsx | Present alerts and acknowledgement controls |
| pages/ExtensionOfficer.jsx, components/ExtensionOfficerView.jsx | Load fields, shared heatmap information and the latest prediction for each field |

The tabs share one application. There is no login or server-side role enforcement. The dashboard sends only the field ID for inference. Use the API to supply manual values.

## Data and units

### Weather and soil

[weather_service.py](backend/app/services/weather_service.py) requests Open-Meteo forecast and archive data. Weather responses identify live data as `open-meteo-live` and fallback data as `demo-cached`. Inspect each source separately. A successful HTTP response can contain demonstration values.

| Input | Unit | Automatic value |
| --- | --- | --- |
| rainfall | mm | Total precipitation for the last completed June 1 through October 31 season |
| temperature | °C | Average over that season |
| humidity | % | Average relative humidity over that season |
| soil_moisture | Training-scale % | Current shallow soil reading rescaled to the historical range |

The seasonal calculation switches to the current year's season on November 1. For example, a prediction in August 2026 uses June–October 2025 climate and current soil moisture. The dashboard's 14-day summary is separate. This mixture of time periods limits interpretation as a current-season forecast.

Open-Meteo reports volumetric moisture for the top 0–7 cm. The service clamps it to 0.05–0.45 m³/m³, computes `78 + (clamped - 0.05) / 0.40 * 13.4` and rounds to one decimal. The fallback is 84.2. This approximation differs from the historical seasonal root-zone wetness measure. Manual overrides bypass rescaling, so supply a value on the training scale.

### Vegetation and maps

[gee_service.py](backend/app/services/gee_service.py) uses the Sentinel-2 surface reflectance collection `COPERNICUS/S2_SR_HARMONIZED`. Its rectangle extends 0.0045° in each direction from the configured center. This roughly 1 km² region is much larger than the seeded one-hectare field.

- NDVI is the normalized difference vegetation index, calculated as `(B8 - B4) / (B8 + B4)` using near-infrared and red reflectance.
- The current reading searches 30, 90 and then 180 days for scenes with less than 40% cloud cover, preferring the clearest scene within a successful window. Check the acquisition date. The window length gives the search range, not the age of the image.
- The time series can expand beyond the requested window. Live observations use `sentinel-2-live`. Demo readings use `demo-cached`. The heatmap can return a null tile URL.
- NDVI is displayed and stored alongside predictions. It does not enter the four-feature estimator.

To enable live imagery, use an Earth Engine-enabled project, run `.\.venv\Scripts\earthengine.exe authenticate` from `backend`, set `GEE_PROJECT_ID` and `GEE_ENABLED=true` in the root .env and restart. Verify the source at [current NDVI](http://localhost:8000/ndvi/current). The root endpoint reports the configured flag even when initialization fails.

## Training and evaluation

### Dataset preparation

[historical_dataset.csv](backend/data/historical_dataset.csv) contains 18 annual rows from 1997 through 2014. The columns are year, rainfall, temperature, humidity, soil_moisture and yield. Year identifies observations. The prediction target is rice yield in tonnes per hectare.

From `backend`, run the following only when rebuilding the data or model. The builder overwrites its candidate CSV. Training overwrites both saved model artifacts.

~~~powershell
Push-Location data
..\.venv\Scripts\python.exe build_real_dataset.py
Pop-Location
~~~

[build_real_dataset.py](backend/data/build_real_dataset.py) reads the district crop CSV and NASA POWER CSV from its working directory. It selects Kharif rice, filters yield values below 10 to address mixed units, removes duplicate year/yield pairs and joins by year. It sums June–October PRECTOTCORR_SUM, averages T2M and RH2M and multiplies average GWETROOT by 100. Verify units, missing values, year coverage and any conflicting yields before adopting the result.

The builder writes `historical_dataset_real.csv`. Compare it with the active CSV and back up the original before replacing it. [fetch_real_historical.py](backend/data/fetch_real_historical.py) is an alternative helper requiring a separate `belagavi_yield_rainfall.csv` input absent from this checkout. It targets the same candidate filename.

### Model selection

~~~powershell
.\.venv\Scripts\python.exe ml\train.py
.\.venv\Scripts\python.exe ml\evaluate.py
~~~

[train.py](backend/ml/train.py) uses an 80/20 random split with seed 42, giving 14 training and four test rows here. It compares random forest and XGBoost regressors using shuffled five-fold cross-validation on the training subset. It selects the lower mean root mean squared error (RMSE), scores the held-out rows and refits the winner on all rows.

| Saved result | Value from [model_metadata.json](backend/models/model_metadata.json) |
| --- | --- |
| Estimator | RandomForestRegressor |
| Cross-validation RMSE | 0.567 t/ha |
| Held-out RMSE | 0.532 t/ha |
| Global feature importance | Rainfall 40.2%, soil moisture 27.1%, humidity 22.7%, temperature 10.0% |

[evaluate.py](backend/ml/evaluate.py) runs the refitted estimator on the full CSV and prints RMSE, risk agreement and yearly comparisons. These are in-sample diagnostics. The held-out RMSE exceeds the script's stated target of 0.3 t/ha. The small random split provides limited evidence about future seasons. Use later years as an independent validation set before relying on forecasts.

### Risk and alerts

[ml_service.py](backend/app/services/ml_service.py) applies the 33rd and 66th percentiles of observed yield to the unrounded prediction. The response rounds yield to three decimals. Retraining can change the cutoffs.

| Predicted yield in t/ha | Risk | Score |
| --- | --- | --- |
| Below 1.44166 | High | 0.85 |
| 1.44166 to below 1.83396 | Medium | 0.50 |
| At least 1.83396 | Low | 0.20 |

`feature_contributions` contains global model importances. Every prediction uses the same weights. History responses attach the currently loaded metadata, so retraining can change the weights displayed for older records.

[alert_service.py](backend/app/services/alert_service.py) creates an alert when the score meets or exceeds the configured threshold (default 0.6), or when risk is Medium or High and any of the first five forecast entries exceeds 40 mm of rain. The score rule takes precedence. High risk crossing the threshold produces high severity. Other triggered cases produce medium severity.

Alerts run on prediction requests. Repeated requests can create duplicates. There is no scheduled monitoring or guaranteed warning period. The service logs intended push and SMS channels. The dashboard reads stored alerts. External SMS delivery remains a placeholder even with a key configured.

## HTTP API

Use `http://localhost:8000` directly or `/api` through Vite. See [schemas.py](backend/app/schemas.py) and [OpenAPI JSON](http://localhost:8000/openapi.json) for field types and validation.

| Method and path | Parameters and result |
| --- | --- |
| GET / | App, configured field, GEE flag, model status and docs path |
| GET /health | Process status and model_loaded |
| GET /fields | List registered fields |
| POST /fields | Require name, latitude and longitude. Optional owner_name, crop and area_hectares. Returns 201 |
| GET /fields/{field_id} | Retrieve one field |
| DELETE /fields/{field_id} | Delete field and related predictions and alerts. Returns 204 |
| GET /ndvi/current | NDVI, date, source and lookback_days |
| GET /ndvi/timeseries | weeks defaults to 12. Returns dated NDVI observations |
| GET /ndvi/heatmap | tile_url, field_center and available |
| GET /weather/current | Temperature, humidity, rainfall, wind in km/h, weather code, time and source |
| GET /weather/forecast | days defaults to 7. Daily temperature extremes, mean humidity and rainfall |
| GET /weather/climate-summary | days defaults to 14. Recent rainfall total and average temperature and humidity |
| GET /weather/seasonal-summary | Completed season climate, duration, label and source |
| POST /predict | Require field_id. Optionally override any of the four numeric features |
| GET /predict/latest/{field_id} | Most recent stored prediction, or 404 when empty |
| GET /predict/history/{field_id} | Most recent limit records, returned oldest first. Default 30 |
| GET /alerts/{field_id} | limit defaults to 50 and unacknowledged_only defaults to false |
| POST /alerts/{alert_id}/acknowledge | Set acknowledged to 1 and return the alert |

### Example request

This PowerShell example creates a prediction and may create an alert. It uses the first historical row's features. Omit the four numeric overrides to use automatic inputs. Even fully overridden requests still fetch NDVI and the forecast.

~~~powershell
$base = 'http://localhost:8000'
$fields = Invoke-RestMethod "$base/fields"
$fieldId = $fields[0].id
$body = @{
    field_id = $fieldId
    rainfall = 1570.1
    temperature = 23.5
    humidity = 86.9
    soil_moisture = 82.4
} | ConvertTo-Json
Invoke-RestMethod "$base/predict" -Method Post -ContentType 'application/json' -Body $body
Invoke-RestMethod "$base/predict/latest/$fieldId"
Invoke-RestMethod "$base/alerts/${fieldId}?unacknowledged_only=true"
~~~

POST returns predicted_yield, risk_level, risk_score, feature_contributions, model_name, input_features and a nullable alert. Saved responses expose individual inputs, NDVI, ID and creation time. Retrieve alert IDs through the alerts endpoint.

## Storage

[models_db.py](backend/app/models_db.py) defines three tables with integer primary keys and UTC creation timestamps.

| Table | Stored data |
| --- | --- |
| fields | Name, optional owner, crop, latitude, longitude and area in hectares |
| risk_predictions | Field foreign key, four inputs, NDVI, predicted yield, risk level, score and model name |
| alerts | Field foreign key, severity, risk level, score, message, comma-separated channels and integer acknowledgement flag |

Each field owns many predictions and alerts. Alerts have no direct prediction foreign key. Input source labels and model versions are absent from stored records. Back up the database before deleting fields or changing schemas. Startup creates missing tables without migrating existing columns.

## Configuration

[config.py](backend/app/config.py) resolves [the environment template](.env.example) settings from the root `.env` file or process environment. The SQLite path is relative to the server working directory.

| Setting | Default or behavior |
| --- | --- |
| APP_NAME, DEBUG | AgriShield and true. The app uses APP_NAME for its title. Use Uvicorn flags for reload |
| DATABASE_URL | sqlite:///./agrishield.db, normally backend/agrishield.db |
| FIELD_NAME | Belagavi Demo Field |
| FIELD_CENTER_LAT, FIELD_CENTER_LON | 15.8497 and 74.4977 |
| GEE_ENABLED, GEE_PROJECT_ID | false and the example project ID. Supply your own authorized project for live access |
| WEATHER_PROVIDER, WEATHER_BASE_URL | open-meteo and https://api.open-meteo.com/v1. The archive URL is separately hardcoded. Changing the provider label does not implement another provider |
| ALERT_RISK_THRESHOLD | 0.6 on the fixed score scale |
| SMS_PROVIDER_API_KEY, SMS_PROVIDER_FROM_NUMBER | Empty by default. Provider implementation required |
| MODEL_PATH, HISTORICAL_DATA_PATH | Declared settings. The current service and training scripts resolve their own paths under backend/models and backend/data |

## Verification and troubleshooting

No automated test suite is included. Use these manual checks after setup or a model change.

1. Check [health](http://localhost:8000/health) for both `status: ok` and `model_loaded: true`. A missing pickle can leave the server running with prediction requests returning 503. Restore the matching model and metadata pair or retrain and restart.
2. Check [fields](http://localhost:8000/fields) for the seeded row. If history appears empty after a restart, verify the server working directory and SQLite path.
3. Compare [seasonal climate](http://localhost:8000/weather/seasonal-summary) with the automatic prediction's input_features. Inspect source labels for fallback data. Check server logs for provider errors.
4. Run the example request and compare its yield and score with the latest saved record. A missing field gives 404. A missing required field_id gives 422.
5. If an alert exists, acknowledge it in the dashboard and check that it disappears from the unacknowledged query. A low-risk result can legitimately produce no alerts.
6. If the UI cannot reach the server, check port 8000 and the Vite proxy. If the map alone fails, check access to cdnjs and OpenStreetMap separately from Earth Engine availability.

Before a public deployment, add authentication and field-level authorization, restrict CORS, validate input ranges and query limits, and plan schema migrations. For actual multi-field use, pass each field's geometry through the weather and imagery services, record data provenance, validate the model locally and implement delivery tracking for notifications.
