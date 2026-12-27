import {
  CloudSun,
  CloudRain,
  Wind,
  Droplets,
  CloudDrizzle,
  Sun,
} from "lucide-react";
import Source from "./Source";
export default function WeatherPanel({ current: c, forecast, summary: s }) {
  // Use one scale across the week so bar lengths can be compared directly.
  const peakRain = Math.max(1, ...forecast.map((day) => day.rainfall));
  return (
    <section className="weather">
      <h2>
        <CloudSun />
        Weather overview
        <Source source={c.source} />
      </h2>
      <div className="now">
        <b>
          {c.temperature}°<small>C</small>
        </b>
        {[
          [Droplets, "Humidity", c.humidity + "%"],
          [CloudRain, "Rainfall", c.rainfall + " mm"],
          [Wind, "Wind", c.wind_speed + " km/h"],
        ].map(([Icon, label, value]) => (
          <div key={label}>
            <small>
              <Icon />
              {label}
            </small>
            <strong>{value}</strong>
          </div>
        ))}
      </div>
      <div className="sub">
        7-day forecast
        <Source source={forecast[0].source} />
      </div>
      <div className="days">
        {forecast.map((d, i) => {
          // The forecast supplies rainfall totals, so choose icons by rain intensity.
          const Icon =
            d.rainfall > 10 ? CloudRain : d.rainfall > 0 ? CloudDrizzle : Sun;
          return (
            <div key={d.date} title={"Mean humidity " + d.humidity + "%"}>
              {i === 0
                ? "Today"
                : new Date(d.date + "T12:00").toLocaleDateString("en", {
                    weekday: "short",
                  })}
              <Icon className={d.rainfall ? "rain" : "sun"} />
              <strong>
                {Math.round(d.temp_max)}° <em>{Math.round(d.temp_min)}°</em>
              </strong>
              <small>{d.rainfall} mm</small>
              <span className="rain-track" aria-hidden="true">
                <i style={{ width: (100 * d.rainfall) / peakRain + "%" }} />
              </span>
            </div>
          );
        })}
      </div>
      <details>
        <summary>{s.label} · Climate summary</summary>
        <p>
          {s.rainfall} mm total rain · {s.temperature}°C average · {s.humidity}%
          humidity · {s.source}
        </p>
      </details>
    </section>
  );
}
