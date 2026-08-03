// Preferences API functions — all authenticated (WBS 1.6.1 client side).

import { apiGet, request } from "@/api/client";
import type {
  AlertThreshold,
  Comparator,
  Preference,
  SavedLocation,
  TemperatureUnit,
  User,
  WindUnit,
} from "@/api/types";

export function fetchMe(): Promise<User> {
  return apiGet<User>("/auth/me");
}

export function fetchPreferences(): Promise<Preference> {
  return apiGet<Preference>("/preferences");
}

export function updatePreferences(body: {
  temperature_unit?: TemperatureUnit;
  wind_unit?: WindUnit;
}): Promise<Preference> {
  return request<Preference>("/preferences", { method: "PUT", body });
}

export function fetchSavedLocations(): Promise<SavedLocation[]> {
  return apiGet<SavedLocation[]>("/preferences/locations");
}

export function saveLocation(locationId: number): Promise<SavedLocation> {
  return request<SavedLocation>("/preferences/locations", {
    method: "POST",
    body: { location_id: locationId },
  });
}

export function removeSavedLocation(locationId: number): Promise<void> {
  return request<void>(`/preferences/locations/${locationId}`, {
    method: "DELETE",
  });
}

export function fetchThresholds(): Promise<AlertThreshold[]> {
  return apiGet<AlertThreshold[]>("/preferences/alerts");
}

export function createThreshold(body: {
  metric: string;
  comparator: Comparator;
  value: number;
  active?: boolean;
}): Promise<AlertThreshold> {
  return request<AlertThreshold>("/preferences/alerts", { method: "POST", body });
}

export function deleteThreshold(id: number): Promise<void> {
  return request<void>(`/preferences/alerts/${id}`, { method: "DELETE" });
}
