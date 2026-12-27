import { useEffect, useRef, useState } from "react";
import { MapPinned } from "lucide-react";
let leaflet;
function loadMap() {
  // Reuse the same CDN download across tab switches.
  return (leaflet ??= new Promise((resolve, reject) => {
    const root = "https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet";
    const css = document.createElement("link");
    css.rel = "stylesheet";
    css.href = root + ".css";
    document.head.append(css);
    const script = document.createElement("script");
    script.src = root + ".js";
    script.onload = () => resolve(window.L);
    script.onerror = reject;
    document.head.append(script);
  }));
}
export default function FieldMap({ map }) {
  const node = useRef(),
    [failed, set] = useState(false);
  useEffect(() => {
    let instance,
      active = true;
    loadMap()
      .then((L) => {
        if (!active) return;
        instance = L.map(node.current).setView(map.field_center, 15);
        L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
          attribution:
            '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
        }).addTo(instance);
        if (map.tile_url)
          L.tileLayer(map.tile_url, { opacity: 0.75 }).addTo(instance);
        L.circleMarker(map.field_center, {
          radius: 8,
          color: "white",
          fillColor: "#087849",
          fillOpacity: 1,
        }).addTo(instance);
      })
      .catch(() => set(true));
    return () => {
      active = false;
      instance?.remove();
    };
  }, [map]);
  return (
    <section>
      <h2>
        <MapPinned />
        Field location
      </h2>
      <div className="map" ref={node}>
        {failed ? "Map unavailable" : ""}
      </div>
      <em>
        {map.field_center.join(", ")} ·{" "}
        {map.available ? "NDVI overlay" : "Satellite overlay unavailable"}
      </em>
    </section>
  );
}
