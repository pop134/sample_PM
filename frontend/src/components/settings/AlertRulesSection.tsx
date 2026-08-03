import { useState } from "react";

import type { Comparator, Metric } from "@/api/types";
import { Badge } from "@/components/ui/Badge";
import { Card } from "@/components/ui/Card";
import { Select } from "@/components/ui/Select";
import { EmptyState } from "@/components/ui/StateViews";
import {
  useCreateThreshold,
  useDeleteThreshold,
  useThresholds,
} from "@/hooks/usePreferences";

const METRIC_OPTIONS: { value: Metric; label: string }[] = [
  { value: "temperature", label: "Temperature (°C)" },
  { value: "humidity", label: "Humidity (%)" },
  { value: "pressure", label: "Pressure (hPa)" },
  { value: "wind_speed", label: "Wind speed (m/s)" },
  { value: "precipitation", label: "Precipitation (mm)" },
];

const COMPARATOR_OPTIONS = [
  { value: "gt", label: "greater than" },
  { value: "lt", label: "less than" },
];

/** Configure alert rules / thresholds (WBS 1.6.2). */
export function AlertRulesSection() {
  const { data: thresholds } = useThresholds();
  const create = useCreateThreshold();
  const remove = useDeleteThreshold();

  const [metric, setMetric] = useState<Metric>("temperature");
  const [comparator, setComparator] = useState<Comparator>("gt");
  const [value, setValue] = useState("35");

  return (
    <Card title="Alert rules">
      <div
        style={{
          display: "flex",
          flexWrap: "wrap",
          alignItems: "center",
          gap: "var(--space-2)",
          marginBottom: "var(--space-4)",
        }}
      >
        <span style={{ color: "var(--text-muted)" }}>Alert when</span>
        <Select
          aria-label="Metric"
          value={metric}
          options={METRIC_OPTIONS}
          onChange={(v) => setMetric(v as Metric)}
        />
        <Select
          aria-label="Comparator"
          value={comparator}
          options={COMPARATOR_OPTIONS}
          onChange={(v) => setComparator(v as Comparator)}
        />
        <input
          type="number"
          value={value}
          onChange={(e) => setValue(e.target.value)}
          aria-label="Threshold value"
          style={{
            width: 90,
            background: "var(--surface-2)",
            color: "var(--text)",
            border: "1px solid var(--border)",
            borderRadius: "var(--radius-sm)",
            padding: "6px 10px",
          }}
        />
        <button
          disabled={create.isPending || value === ""}
          onClick={() =>
            create.mutate({ metric, comparator, value: Number(value) })
          }
          style={{
            background: "var(--accent)",
            color: "var(--accent-contrast)",
            border: "none",
            borderRadius: "var(--radius-sm)",
            padding: "6px 14px",
            cursor: "pointer",
          }}
        >
          Add rule
        </button>
      </div>

      {create.isError && (
        <p style={{ color: "var(--critical)" }}>Could not create the rule.</p>
      )}

      {thresholds && thresholds.length === 0 && (
        <EmptyState icon="🔔" title="No alert rules yet" hint="Create one above." />
      )}

      <ul style={{ listStyle: "none", margin: 0, padding: 0, display: "flex", flexDirection: "column", gap: "var(--space-2)" }}>
        {(thresholds ?? []).map((t) => (
          <li
            key={t.id}
            style={{
              display: "flex",
              alignItems: "center",
              justifyContent: "space-between",
              padding: "8px 10px",
              border: "1px solid var(--border)",
              borderRadius: "var(--radius-sm)",
            }}
          >
            <span style={{ display: "flex", alignItems: "center", gap: "var(--space-2)" }}>
              <Badge tone={t.active ? "success" : "neutral"}>
                {t.active ? "active" : "off"}
              </Badge>
              {t.metric} {t.comparator === "gt" ? ">" : "<"} {t.value}
            </span>
            <button
              onClick={() => remove.mutate(t.id)}
              aria-label="Delete rule"
              style={{
                background: "transparent",
                color: "var(--critical)",
                border: "1px solid var(--border)",
                borderRadius: "var(--radius-sm)",
                padding: "4px 10px",
                cursor: "pointer",
              }}
            >
              Delete
            </button>
          </li>
        ))}
      </ul>
    </Card>
  );
}
