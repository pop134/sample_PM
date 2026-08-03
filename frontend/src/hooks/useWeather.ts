// React Query hooks with per-query caching and auto-refresh (WBS 1.5.2, 1.5.4).

import { useQuery, useQueryClient } from "@tanstack/react-query";

import { queryKeys } from "@/api/queryKeys";
import type { Metric } from "@/api/types";
import {
  fetchAlerts,
  fetchCurrent,
  fetchForecast,
  fetchLocations,
  fetchTrends,
} from "@/api/weather";

// How often live widgets refetch in the background.
export const LIVE_REFRESH_MS = 60_000;

export function useLocations(q?: string) {
  return useQuery({
    queryKey: queryKeys.locations(q),
    queryFn: () => fetchLocations(q),
    staleTime: 5 * 60_000, // locations change rarely
  });
}

export function useCurrent(locationId: number | null) {
  return useQuery({
    queryKey: queryKeys.current(locationId),
    queryFn: () => fetchCurrent(locationId as number),
    enabled: locationId != null,
    // Auto-refresh current conditions without a full page reload (1.5.4).
    refetchInterval: LIVE_REFRESH_MS,
    staleTime: 30_000,
  });
}

export function useForecast(locationId: number | null) {
  return useQuery({
    queryKey: queryKeys.forecast(locationId),
    queryFn: () => fetchForecast(locationId as number),
    enabled: locationId != null,
    staleTime: 10 * 60_000,
  });
}

export function useTrends(
  locationId: number | null,
  metric: Metric,
  granularity = "day",
) {
  return useQuery({
    queryKey: queryKeys.trends(locationId, metric, granularity),
    queryFn: () => fetchTrends(locationId as number, metric, granularity),
    enabled: locationId != null,
    staleTime: 5 * 60_000,
  });
}

export function useAlerts(locationId: number | null) {
  return useQuery({
    queryKey: queryKeys.alerts(locationId),
    queryFn: () => fetchAlerts(locationId as number),
    enabled: locationId != null,
    refetchInterval: LIVE_REFRESH_MS, // surface new alerts as they land (1.5.4)
  });
}

/** Invalidate every query scoped to a location (used on manual refresh). */
export function useRefreshLocation() {
  const qc = useQueryClient();
  return (locationId: number | null) => {
    qc.invalidateQueries({ queryKey: queryKeys.current(locationId) });
    qc.invalidateQueries({ queryKey: queryKeys.forecast(locationId) });
    qc.invalidateQueries({ queryKey: queryKeys.alerts(locationId) });
    qc.invalidateQueries({ queryKey: ["trends", locationId] });
  };
}
