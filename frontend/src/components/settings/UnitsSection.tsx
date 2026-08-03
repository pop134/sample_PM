import type { TemperatureUnit, WindUnit } from "@/api/types";
import { Card } from "@/components/ui/Card";
import { Select } from "@/components/ui/Select";
import { SkeletonRows } from "@/components/ui/Skeleton";
import { usePreferences, useUpdatePreferences } from "@/hooks/usePreferences";

const TEMP_OPTIONS = [
  { value: "c", label: "Celsius (°C)" },
  { value: "f", label: "Fahrenheit (°F)" },
];

const WIND_OPTIONS = [
  { value: "ms", label: "m/s" },
  { value: "kmh", label: "km/h" },
  { value: "mph", label: "mph" },
];

/** Preferred-units section (WBS 1.6.2). */
export function UnitsSection() {
  const { data, isLoading } = usePreferences();
  const update = useUpdatePreferences();

  return (
    <Card title="Preferred units">
      {isLoading || !data ? (
        <SkeletonRows rows={2} />
      ) : (
        <div style={{ display: "flex", flexWrap: "wrap", gap: "var(--space-5)" }}>
          <label style={{ display: "flex", flexDirection: "column", gap: "var(--space-1)" }}>
            <span style={{ fontSize: "0.8rem", color: "var(--text-muted)" }}>Temperature</span>
            <Select
              aria-label="Temperature unit"
              value={data.temperature_unit}
              options={TEMP_OPTIONS}
              onChange={(v) => update.mutate({ temperature_unit: v as TemperatureUnit })}
            />
          </label>
          <label style={{ display: "flex", flexDirection: "column", gap: "var(--space-1)" }}>
            <span style={{ fontSize: "0.8rem", color: "var(--text-muted)" }}>Wind speed</span>
            <Select
              aria-label="Wind unit"
              value={data.wind_unit}
              options={WIND_OPTIONS}
              onChange={(v) => update.mutate({ wind_unit: v as WindUnit })}
            />
          </label>
        </div>
      )}
      {update.isError && (
        <p style={{ color: "var(--critical)" }}>Could not save preference.</p>
      )}
    </Card>
  );
}
