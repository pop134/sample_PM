import { StatCard } from "@/components/ui/StatCard";
import { Badge } from "@/components/ui/Badge";
import { Card } from "@/components/ui/Card";
import { useCurrent } from "@/hooks/useWeather";
import { fmt, shortTime, temperature, windDirection } from "@/lib/format";

/** Current-conditions summary widgets wired to the API (WBS 1.4.3). */
export function CurrentConditions({ locationId }: { locationId: number | null }) {
  const { data, isLoading, isError } = useCurrent(locationId);

  if (locationId == null) {
    return <Card>Select a location to see current conditions.</Card>;
  }
  if (isLoading) {
    return <Card>Loading current conditions…</Card>;
  }
  if (isError || !data) {
    return <Card>Could not load current conditions.</Card>;
  }

  const obs = data.observation;
  if (!obs) {
    return (
      <Card title={data.location_name}>
        No observations yet for this location.
      </Card>
    );
  }

  return (
    <Card
      title={`${data.location_name} — current conditions`}
      action={<Badge tone="neutral">{obs.conditions ?? "—"}</Badge>}
    >
      <p style={{ marginTop: 0, color: "var(--text-muted)", fontSize: "0.8rem" }}>
        Updated {shortTime(obs.observed_at)}
      </p>
      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(150px, 1fr))",
          gap: "var(--space-3)",
        }}
      >
        <StatCard
          label="Temperature"
          icon="🌡️"
          value={temperature(obs.temperature_c)}
          hint={`Feels like ${temperature(obs.feels_like_c)}`}
        />
        <StatCard label="Humidity" icon="💧" value={`${fmt(obs.humidity_pct, 0)}%`} />
        <StatCard
          label="Wind"
          icon="🌬️"
          value={`${fmt(obs.wind_speed_ms)} m/s`}
          hint={windDirection(obs.wind_direction_deg)}
        />
        <StatCard
          label="Pressure"
          icon="📊"
          value={`${fmt(obs.pressure_hpa, 0)} hPa`}
        />
      </div>
    </Card>
  );
}
