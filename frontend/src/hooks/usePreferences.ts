// React Query hooks for preferences, saved locations and thresholds (WBS 1.6.2).

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import {
  createThreshold,
  deleteThreshold,
  fetchPreferences,
  fetchSavedLocations,
  fetchThresholds,
  removeSavedLocation,
  saveLocation,
  updatePreferences,
} from "@/api/preferences";
import { useAuth } from "@/context/AuthContext";

export function usePreferences() {
  const { isAuthenticated } = useAuth();
  return useQuery({
    queryKey: ["preferences"],
    queryFn: fetchPreferences,
    enabled: isAuthenticated,
  });
}

export function useUpdatePreferences() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: updatePreferences,
    onSuccess: () => qc.invalidateQueries({ queryKey: ["preferences"] }),
  });
}

export function useSavedLocations() {
  const { isAuthenticated } = useAuth();
  return useQuery({
    queryKey: ["saved-locations"],
    queryFn: fetchSavedLocations,
    enabled: isAuthenticated,
  });
}

export function useSaveLocation() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (locationId: number) => saveLocation(locationId),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["saved-locations"] }),
  });
}

export function useRemoveSavedLocation() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (locationId: number) => removeSavedLocation(locationId),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["saved-locations"] }),
  });
}

export function useThresholds() {
  const { isAuthenticated } = useAuth();
  return useQuery({
    queryKey: ["thresholds"],
    queryFn: fetchThresholds,
    enabled: isAuthenticated,
  });
}

export function useCreateThreshold() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: createThreshold,
    onSuccess: () => qc.invalidateQueries({ queryKey: ["thresholds"] }),
  });
}

export function useDeleteThreshold() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: number) => deleteThreshold(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["thresholds"] }),
  });
}
