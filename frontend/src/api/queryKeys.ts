// Centralised React Query key factory (WBS 1.5.2).
// Using one factory keeps cache keys consistent and makes invalidation precise.

import type { Metric } from "@/api/types";

export const queryKeys = {
  locations: (q?: string) => ["locations", q ?? ""] as const,
  current: (locationId: number | null) => ["current", locationId] as const,
  forecast: (locationId: number | null) => ["forecast", locationId] as const,
  trends: (locationId: number | null, metric: Metric, granularity: string) =>
    ["trends", locationId, metric, granularity] as const,
  alerts: (locationId: number | null) => ["alerts", locationId] as const,
};
