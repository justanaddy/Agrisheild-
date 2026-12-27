// Keep the provider's exact identifier available without crowding small screens.
export default function Source({ source }) {
  const demo = source === "demo-cached";
  return (
    <span className={"source " + (demo ? "demo" : "live")} title={source}>
      {demo ? "Demo data" : "Live data"}
    </span>
  );
}
