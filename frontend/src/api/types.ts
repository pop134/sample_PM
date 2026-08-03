// API response types mirroring the backend Pydantic schemas.
// WBS 1.5 formalises these against the exported OpenAPI contract.

export interface Location {
  id: number;
  name: string;
  latitude: number;
  longitude: number;
  country: string | null;
  timezone: string | null;
  created_at: string;
}

export interface Observation {
  id: number;
  location_id: number;
  observed_at: string;
  source: string;
  temperature_c: number | null;
  feels_like_c: number | null;
  humidity_pct: number | null;
  pressure_hpa: number | null;
  wind_speed_ms: number | null;
  wind_direction_deg: number | null;
  precipitation_mm: number | null;
  cloud_cover_pct: number | null;
  conditions: string | null;
}

export interface CurrentConditions {
  location_id: number;
  location_name: string;
  observation: Observation | null;
}

export interface Forecast {
  id: number;
  location_id: number;
  issued_at: string;
  target_time: string;
  source: string;
  temperature_c: number | null;
  humidity_pct: number | null;
  pressure_hpa: number | null;
  wind_speed_ms: number | null;
  precipitation_mm: number | null;
  conditions: string | null;
}

export interface TrendPoint {
  period: string;
  start: string;
  count: number;
  avg: number | null;
  min: number | null;
  max: number | null;
  rolling_avg: number | null;
}

export interface TrendResponse {
  location_id: number;
  metric: string;
  granularity: string;
  points: TrendPoint[];
}

export interface AlertEvent {
  id: number;
  location_id: number;
  metric: string;
  kind: string;
  severity: string;
  value: number;
  threshold: number | null;
  z_score: number | null;
  message: string;
  observed_at: string;
  created_at: string;
}

export interface Page<T> {
  items: T[];
  total: number;
  page: number;
  size: number;
  pages: number;
}

export type Metric =
  | "temperature"
  | "humidity"
  | "pressure"
  | "wind_speed"
  | "precipitation";
