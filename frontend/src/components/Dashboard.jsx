import { api, latestPrediction, useLoad } from "../api";
import { useState, lazy, Suspense } from "react";
import { MapPin, Sprout, Maximize2 } from "lucide-react";
import RiskCard from "./RiskCard";
import WeatherPanel from "./WeatherPanel";
import AlertBanner from "./AlertBanner";
import FieldMap from "./FieldMap";
// Load the chart library only when the farmer opens the dashboard.
const NdviChart = lazy(() => import("./NdviChart"));

export default function Dashboard({ field }) {
  const [busy, setBusy] = useState(false),
    [message, setMessage] = useState(""),
    [result, setResult] = useState(),
    [alerts, setAlerts] = useState();
  const list = () => api("/alerts/" + field.id + "?unacknowledged_only=true");
  // Independent reads start together so provider latency overlaps.
  const { data, error } = useLoad(() =>
    Promise.all([
      latestPrediction(field.id),
      list(),
      api("/weather/current"),
      api("/weather/forecast"),
      api("/weather/climate-summary"),
      api("/ndvi/current"),
      api("/ndvi/timeseries"),
      api("/ndvi/heatmap"),
    ]),
  );
  const [latest, pending, current, forecast, summary, vegetation, series, map] =
    data ?? [];
  async function act(alertId) {
    setBusy(true);
    setMessage("");
    try {
      if (alertId) await api("/alerts/" + alertId + "/acknowledge", {});
      else setResult(await api("/predict", { field_id: field.id }));
      setAlerts(await list());
    } catch (e) {
      setMessage(e.message);
    } finally {
      setBusy(false);
    }
  }
  return (
    <>
      <div className="hero">
        <small>FIELD OVERVIEW</small>
        <h1>{field.name}</h1>
        <div className="row">
          <span>
            <MapPin />
            Belagavi, Karnataka
          </span>
          <span>
            <Sprout />
            {field.crop}
          </span>
          <span>
            <Maximize2 />
            {field.area_hectares} ha
          </span>
        </div>
      </div>
      {message && <p role="alert">{message}</p>}
      {!data ? (
        <p role="status">
          {error || "Loading weather and field observations…"}
        </p>
      ) : (
        <>
          <AlertBanner alerts={alerts ?? pending} act={act} busy={busy} />
          <div className="grid">
            <WeatherPanel
              current={current}
              forecast={forecast}
              summary={summary}
            />
            <RiskCard result={result ?? latest} busy={busy} run={() => act()} />
            <Suspense fallback={<p>Loading chart…</p>}>
              <NdviChart current={vegetation} series={series} />
            </Suspense>
            <FieldMap map={map} />
          </div>
        </>
      )}
    </>
  );
}
