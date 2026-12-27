import FieldMap from "./FieldMap";
export default function ExtensionOfficerView({ fields, map, results }) {
  return (
    <>
      <div className="hero">
        <small>EXTENSION OFFICER</small>
        <h1>Field comparison</h1>
        {results.filter(Boolean).length} of {fields.length} fields with saved
        predictions
      </div>
      <section>
        <h2>Latest predictions</h2>
        <div style={{ overflowX: "auto" }}>
          <table>
            <thead>
              <tr>
                {[
                  "Field",
                  "Owner",
                  "Crop",
                  "Area (ha)",
                  "Yield (t/ha)",
                  "Risk",
                  "Saved (UTC)",
                ].map((label) => (
                  <th key={label}>{label}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {fields.map((f, i) => {
                const r = results[i];
                return (
                  <tr key={f.id}>
                    <td>{f.name}</td>
                    <td>{f.owner_name || "—"}</td>
                    <td>{f.crop}</td>
                    <td>{f.area_hectares}</td>
                    <td>{r?.predicted_yield ?? "—"}</td>
                    <td>
                      <span className={r?.risk_level}>
                        {r?.risk_level || "Pending"}
                      </span>
                    </td>
                    <td>{r?.created_at || "—"}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </section>
      <p>Shared observation area for all fields</p>
      <FieldMap map={map} />
    </>
  );
}
