import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { Card } from "@/components/ui/Card";
import { useForecast } from "@/hooks/useWeather";
import { shortTime } from "@/lib/format";

/** Upcoming precipitation forecast as a bar chart (WBS 1.4.4). */
export function ForecastChart({ locationId }: { locationId: number | null }) {
  const { data, isLoading, isError } = useForecast(locationId);

  const rows =
    data?.slice(0, 24).map((f) => ({
      time: shortTime(f.target_time),
      precipitation: f.precipitation_mm ?? 0,
    })) ?? [];

  return (
    <Card title="Forecast — precipitation (next 24h)">
      {isLoading && <p style={{ color: "var(--text-muted)" }}>Loading forecast…</p>}
      {isError && <p style={{ color: "var(--critical)" }}>Failed to load forecast.</p>}
      {!isLoading && !isError && rows.length === 0 && (
        <p style={{ color: "var(--text-muted)" }}>No forecast available yet.</p>
      )}
      {rows.length > 0 && (
        <div style={{ width: "100%", height: 260 }}>
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={rows} margin={{ top: 8, right: 16, bottom: 8, left: -8 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
              <XAxis dataKey="time" stroke="var(--text-muted)" fontSize={11} />
              <YAxis stroke="var(--text-muted)" fontSize={12} />
              <Tooltip
                contentStyle={{
                  background: "var(--surface)",
                  border: "1px solid var(--border)",
                  borderRadius: 8,
                  color: "var(--text)",
                }}
              />
              <Bar
                dataKey="precipitation"
                name="Precip (mm)"
                fill="var(--accent)"
                radius={[4, 4, 0, 0]}
              />
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}
    </Card>
  );
}
