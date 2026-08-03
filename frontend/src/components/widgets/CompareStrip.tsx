import { Card } from "@/components/ui/Card";
import { StatCard } from "@/components/ui/StatCard";
import { useCurrent } from "@/hooks/useWeather";
import { temperature } from "@/lib/format";

function CompareTile({ locationId }: { locationId: number }) {
  const { data } = useCurrent(locationId);
  const name = data?.location_name ?? `#${locationId}`;
  return (
    <StatCard
      label={name}
      value={temperature(data?.observation?.temperature_c)}
      hint={data?.observation?.conditions ?? undefined}
    />
  );
}

/** Side-by-side current-temperature comparison for saved locations (WBS 1.4.5). */
export function CompareStrip({ locationIds }: { locationIds: number[] }) {
  if (locationIds.length < 2) return null;
  return (
    <Card title="Compare locations">
      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(150px, 1fr))",
          gap: "var(--space-3)",
        }}
      >
        {locationIds.map((id) => (
          <CompareTile key={id} locationId={id} />
        ))}
      </div>
    </Card>
  );
}
