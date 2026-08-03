import { useState } from "react";
import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import type { Metric } from "@/api/types";
import { Card } from "@/components/ui/Card";
import { Select } from "@/components/ui/Select";
import { Skeleton } from "@/components/ui/Skeleton";
import { EmptyState, ErrorState } from "@/components/ui/StateViews";
import { useTrends } from "@/hooks/useWeather";

const METRIC_OPTIONS: { value: Metric; label: string }[] = [
  { value: "temperature", label: "Temperature" },
  { value: "humidity", label: "Humidity" },
  { value: "pressure", label: "Pressure" },
  { value: "wind_speed", label: "Wind speed" },
  { value: "precipitation", label: "Precipitation" },
];

const GRANULARITY_OPTIONS = [
  { value: "hour", label: "Hourly" },
  { value: "day", label: "Daily" },
  { value: "week", label: "Weekly" },
  { value: "month", label: "Monthly" },
];

/**
 * Interactive time-series chart with metric + range selection, tooltips and a
 * rolling-average overlay, driven by the analytics endpoint (WBS 1.4.4).
 */
export function TrendChart({ locationId }: { locationId: number | null }) {
  const [metric, setMetric] = useState<Metric>("temperature");
  const [granularity, setGranularity] = useState("day");
  const { data, isLoading, isError, error, refetch } = useTrends(
    locationId,
    metric,
    granularity,
  );

  const rows =
    data?.points.map((p) => ({
      period: p.period,
      avg: p.avg,
      min: p.min,
      max: p.max,
      rolling: p.rolling_avg,
    })) ?? [];

  return (
    <Card
      title="Trends"
      action={
        <div style={{ display: "flex", gap: "var(--space-2)" }}>
          <Select
            aria-label="Metric"
            value={metric}
            options={METRIC_OPTIONS}
            onChange={(v) => setMetric(v as Metric)}
          />
          <Select
            aria-label="Granularity"
            value={granularity}
            options={GRANULARITY_OPTIONS}
            onChange={setGranularity}
          />
        </div>
      }
    >
      {isLoading && <Skeleton height={320} />}
      {isError && <ErrorState error={error} onRetry={() => refetch()} />}
      {!isLoading && !isError && rows.length === 0 && (
        <EmptyState title="No data for this range yet" hint="Try a different metric or granularity." />
      )}
      {rows.length > 0 && (
        <div style={{ width: "100%", height: 320 }}>
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={rows} margin={{ top: 8, right: 16, bottom: 8, left: -8 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
              <XAxis dataKey="period" stroke="var(--text-muted)" fontSize={12} />
              <YAxis stroke="var(--text-muted)" fontSize={12} />
              <Tooltip
                contentStyle={{
                  background: "var(--surface)",
                  border: "1px solid var(--border)",
                  borderRadius: 8,
                  color: "var(--text)",
                }}
              />
              <Legend />
              <Line
                type="monotone"
                dataKey="avg"
                name="Average"
                stroke="var(--accent)"
                strokeWidth={2}
                dot={false}
              />
              <Line
                type="monotone"
                dataKey="rolling"
                name="Rolling avg"
                stroke="#a855f7"
                strokeWidth={2}
                strokeDasharray="5 4"
                dot={false}
              />
            </LineChart>
          </ResponsiveContainer>
        </div>
      )}
    </Card>
  );
}
