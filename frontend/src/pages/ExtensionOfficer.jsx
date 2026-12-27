import { useLoad, api, latestPrediction } from "../api";
import ExtensionOfficerView from "../components/ExtensionOfficerView";
export default function Officer() {
  const { data, error } = useLoad(async () => {
    const [fields, map] = await Promise.all([
      api("/fields"),
      api("/ndvi/heatmap"),
    ]);
    // Keep fields without predictions in the comparison.
    const results = await Promise.all(
      fields.map((f) => latestPrediction(f.id)),
    );
    return { fields, map, results };
  });
  return data ? (
    <ExtensionOfficerView {...data} />
  ) : (
    <p>{error || "Loading comparison…"}</p>
  );
}
