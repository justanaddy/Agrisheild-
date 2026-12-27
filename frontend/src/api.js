import { useEffect, useState } from "react";
export async function api(path, body) {
  const response = await fetch(
    "/api" + path,
    body
      ? {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(body),
        }
      : {},
  );
  if (!response.ok)
    throw Error(
      "Request failed for " +
        path +
        " (" +
        response.status +
        "). Check the API on port 8000.",
    );
  return response.json();
}

export async function latestPrediction(fieldId) {
  // History returns [] for a new field. A missing field still raises an error.
  const [latest] = await api("/predict/history/" + fieldId + "?limit=1");
  return latest ?? null;
}

export function useLoad(load) {
  const [state, set] = useState({});
  useEffect(() => {
    let active = true;
    load()
      .then((data) => active && set({ data }))
      .catch((e) => active && set({ error: e.message }));
    // Ignore late results if the user already switched views.
    return () => {
      active = false;
    };
  }, []);
  return state;
}
