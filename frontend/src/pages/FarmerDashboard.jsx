import { api, useLoad } from "../api";
import Dashboard from "../components/Dashboard";
export default function Farmer() {
  const { data, error } = useLoad(() => api("/fields"));
  if (!data) return <p>{error || "Loading fields…"}</p>;
  return data.length ? (
    <Dashboard field={data[0]} />
  ) : (
    <p>Register a field in the API to begin.</p>
  );
}
