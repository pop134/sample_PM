import { useEffect, useState } from "react";

import { AppShell } from "@/components/layout/AppShell";
import { LiveIndicator } from "@/components/layout/LiveIndicator";
import { Card } from "@/components/ui/Card";
import { CompareStrip } from "@/components/widgets/CompareStrip";
import { CurrentConditions } from "@/components/widgets/CurrentConditions";
import { ForecastChart } from "@/components/charts/ForecastChart";
import { LocationPicker } from "@/components/location/LocationPicker";
import { TrendChart } from "@/components/charts/TrendChart";
import { useCurrent, useLocations } from "@/hooks/useWeather";

/** The main dashboard page — composes widgets, charts and location selection. */
export function DashboardPage() {
  const { data: locations } = useLocations();
  const [activeId, setActiveId] = useState<number | null>(null);
  const [selectedIds, setSelectedIds] = useState<number[]>([]);
  const { isFetching } = useCurrent(activeId);

  // Default the active location to the first available one.
  useEffect(() => {
    if (activeId == null && locations && locations.items.length > 0) {
      setActiveId(locations.items[0].id);
      setSelectedIds([locations.items[0].id]);
    }
  }, [locations, activeId]);

  const toggle = (id: number) =>
    setSelectedIds((ids) =>
      ids.includes(id) ? ids.filter((x) => x !== id) : [...ids, id],
    );

  return (
    <AppShell
      toolbar={<LiveIndicator locationId={activeId} isFetching={isFetching} />}
    >
      <div className="dashboard-grid">
        <aside className="dashboard-sidebar">
          <Card title="Locations">
            <LocationPicker
              selectedIds={selectedIds}
              activeId={activeId}
              onActivate={setActiveId}
              onToggle={toggle}
            />
          </Card>
        </aside>

        <div className="dashboard-main">
          <CurrentConditions locationId={activeId} />
          <CompareStrip locationIds={selectedIds} />
          <div className="chart-row">
            <TrendChart locationId={activeId} />
            <ForecastChart locationId={activeId} />
          </div>
        </div>
      </div>
    </AppShell>
  );
}
