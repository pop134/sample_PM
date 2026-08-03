// Typed API functions for weather resources.

import { apiGet } from "@/api/client";
import type {
  AlertEvent,
  CurrentConditions,
  Forecast,
  Location,
  Metric,
  Observation,
  Page,
  TrendResponse,
} from "@/api/types";

export function fetchLocations(q?: string): Promise<Page<Location>> {
  return apiGet<Page<Location>>("/locations", { q, size: 200 });
}

export function fetchCurrent(locationId: number): Promise<CurrentConditions> {
  return apiGet<CurrentConditions>("/weather/current", {
    location_id: locationId,
  });
}

export function fetchHistory(
  locationId: number,
  size = 200,
): Promise<Page<Observation>> {
  return apiGet<Page<Observation>>("/weather/history", {
    location_id: locationId,
    size,
  });
}

export function fetchForecast(locationId: number): Promise<Forecast[]> {
  return apiGet<Forecast[]>("/weather/forecast", { location_id: locationId });
}

export function fetchTrends(
  locationId: number,
  metric: Metric,
  granularity = "day",
): Promise<TrendResponse> {
  return apiGet<TrendResponse>("/analytics/trends", {
    location_id: locationId,
    metric,
    granularity,
  });
}

export function fetchAlerts(locationId: number): Promise<Page<AlertEvent>> {
  return apiGet<Page<AlertEvent>>("/analytics/alerts", {
    location_id: locationId,
  });
}
