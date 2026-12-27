import { ArrowRight } from "lucide-react";
export default function RiskCard({ result: r, busy, run }) {
  return (
    <section className="risk">
      <h2>
        <img src="/rice.jpg" width="56" height="56" alt="" />
        Yield prediction
      </h2>
      {r ? (
        <>
          <div className="between">
            <b>
              {r.predicted_yield.toFixed(3)} <em>t/ha</em>
            </b>
            <span className={r.risk_level}>
              {r.risk_level} risk · {r.risk_score}
            </span>
          </div>
          <p>Saved {r.created_at} UTC</p>
          {/* Only the assigned category is highlighted. Scores are not percentages. */}
          <div className="risk-scale" aria-label="Yield risk">
            {["Low", "Medium", "High"].map((level) => (
              <span
                key={level}
                aria-current={level === r.risk_level}
                className={level === r.risk_level ? level : ""}
              >
                {level}
              </span>
            ))}
          </div>
          <details>
            <summary>Inputs and model weights</summary>
            {/* These importances describe the model across all fields. */}
            {Object.entries(r.feature_contributions).map(([key, w]) => (
              <p key={key}>
                {key.replace("_", " ")} · {r[key]} {r.input_sources?.[key]} ·{" "}
                {(100 * w).toFixed(1)}% weight
              </p>
            ))}
            <p>{r.model_name} · Global weights · NDVI excluded</p>
          </details>
        </>
      ) : (
        <>
          <h3>Estimate your rice yield</h3>
          <p>
            Run your first estimate to see rice yield and risk using seasonal
            weather and soil moisture.
          </p>
        </>
      )}
      <button className="primary" disabled={busy} onClick={run}>
        {busy ? "Working…" : r ? "Re-run Prediction" : "Run Prediction"}
        <ArrowRight />
      </button>
    </section>
  );
}
