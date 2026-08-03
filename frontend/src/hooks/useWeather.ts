// React Query hooks. WBS 1.5 tunes caching/invalidation and adds auto-refresh.

import { useQuery } from "@tanstack/react-query";

import {
  fetchAlerts,
  fetchCurrent,
  fetchForecast,
  fetchLocations,
  fetchTrends,
} from "@/api/weather";
import type { Metric } from "@/api/types";

export function useLocations(q?: string) {
  return useQuery({
    queryKey: ["locations", q ?? ""],
    queryFn: () => fetchLocations(q),
  });
}

export function useCurrent(locationId: number | null) {
  return useQuery({
    queryKey: ["current", locationId],
    queryFn: () => fetchCurrent(locationId as number),
    enabled: locationId != null,
  });
}

export function useForecast(locationId: number | null) {
  return useQuery({
    queryKey: ["forecast", locationId],
    queryFn: () => fetchForecast(locationId as number),
    enabled: locationId != null,
  });
}

export function useTrends(
  locationId: number | null,
  metric: Metric,
  granularity = "day",
) {
  return useQuery({
    queryKey: ["trends", locationId, metric, granularity],
    queryFn: () => fetchTrends(locationId as number, metric, granularity),
    enabled: locationId != null,
  });
}

export function useAlerts(locationId: number | null) {
  return useQuery({
    queryKey: ["alerts", locationId],
    queryFn: () => fetchAlerts(locationId as number),
    enabled: locationId != null,
  });
}
