import { Badge } from "@/components/ui/Badge";
import { Card } from "@/components/ui/Card";
import { StatCard } from "@/components/ui/StatCard";
import { SkeletonRows } from "@/components/ui/Skeleton";
import { EmptyState, ErrorState } from "@/components/ui/StateViews";
import { useCurrent } from "@/hooks/useWeather";
import { fmt, shortTime, temperature, windDirection } from "@/lib/format";

/** Current-conditions widgets wired to the API with full state handling (1.4.3 / 1.5.3). */
export function CurrentConditions({ locationId }: { locationId: number | null }) {
  const { data, isLoading, isError, error, refetch } = useCurrent(locationId);

  if (locationId == null) {
    return (
      <Card>
        <EmptyState icon="📍" title="No location selected" hint="Pick a location to begin." />
      </Card>
    );
  }
  if (isLoading) {
    return (
      <Card title="Current conditions">
        <SkeletonRows rows={2} />
      </Card>
    );
  }
  if (isError || !data) {
    return (
      <Card title="Current conditions">
        <ErrorState error={error} onRetry={() => refetch()} />
      </Card>
    );
  }

  const obs = data.observation;
  if (!obs) {
    return (
      <Card title={data.location_name}>
        <EmptyState title="No observations yet" hint="Data appears after the next ingestion cycle." />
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
        <StatCard label="Pressure" icon="📊" value={`${fmt(obs.pressure_hpa, 0)} hPa`} />
      </div>
    </Card>
  );
}
