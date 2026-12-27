import {
  AreaChart,
  Area,
  ResponsiveContainer,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from "recharts";
import { Leaf } from "lucide-react";
import Source from "./Source";
const dateLabel = (value) =>
  new Date(value + "T12:00").toLocaleDateString("en-GB", {
    day: "numeric",
    month: "short",
  });
export default function NdviChart({ current: c, series }) {
  return (
    <section>
      <h2>
        <Leaf />
        Vegetation health
        <Source source={c.source} />
      </h2>
      <b>
        {c.ndvi.toFixed(2)} <em>NDVI · {dateLabel(c.date)}</em>
      </b>
      <ResponsiveContainer height={180} width="100%">
        <AreaChart data={series} margin={{ top: 14, right: 24 }}>
          <defs>
            <linearGradient id="growth" x2="0" y2="1">
              <stop stopColor="#39ac77" stopOpacity=".36" />
              <stop offset="1" stopColor="#39ac77" stopOpacity=".02" />
            </linearGradient>
          </defs>
          <CartesianGrid
            vertical={false}
            strokeDasharray="4 5"
            stroke="#dae6df"
          />
          <XAxis
            dataKey="date"
            axisLine={false}
            tickLine={false}
            tickFormatter={dateLabel}
            minTickGap={24}
          />
          <YAxis
            axisLine={false}
            tickLine={false}
            width={38}
            domain={["auto", "auto"]}
            tickFormatter={(v) => v.toFixed(2)}
          />
          <Tooltip />
          <Area
            type="monotone"
            name="NDVI"
            dataKey="ndvi"
            stroke="#16865a"
            strokeWidth={3}
            dot={{ r: 3, fill: "white" }}
            fill="url(#growth)"
          />
        </AreaChart>
      </ResponsiveContainer>
      <em>Vegetation history · {series[0]?.source}</em>
    </section>
  );
}
