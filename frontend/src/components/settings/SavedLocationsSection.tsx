import { Badge } from "@/components/ui/Badge";
import { Card } from "@/components/ui/Card";
import { Select } from "@/components/ui/Select";
import { EmptyState } from "@/components/ui/StateViews";
import { useLocations } from "@/hooks/useWeather";
import {
  useRemoveSavedLocation,
  useSaveLocation,
  useSavedLocations,
} from "@/hooks/usePreferences";
import { useState } from "react";

/** Manage saved locations (WBS 1.6.2). */
export function SavedLocationsSection() {
  const { data: saved } = useSavedLocations();
  const { data: locations } = useLocations();
  const save = useSaveLocation();
  const remove = useRemoveSavedLocation();
  const [toAdd, setToAdd] = useState<string>("");

  const savedIds = new Set((saved ?? []).map((s) => s.location.id));
  const available = (locations?.items ?? []).filter((l) => !savedIds.has(l.id));

  return (
    <Card title="Saved locations">
      <div style={{ display: "flex", gap: "var(--space-2)", marginBottom: "var(--space-4)" }}>
        <Select
          aria-label="Location to save"
          value={toAdd}
          options={[
            { value: "", label: "Choose a location…" },
            ...available.map((l) => ({ value: String(l.id), label: l.name })),
          ]}
          onChange={setToAdd}
        />
        <button
          disabled={!toAdd || save.isPending}
          onClick={() => {
            save.mutate(Number(toAdd));
            setToAdd("");
          }}
          style={{
            background: "var(--accent)",
            color: "var(--accent-contrast)",
            border: "none",
            borderRadius: "var(--radius-sm)",
            padding: "6px 14px",
            cursor: toAdd ? "pointer" : "default",
          }}
        >
          Add
        </button>
      </div>

      {saved && saved.length === 0 && (
        <EmptyState icon="⭐" title="No saved locations yet" hint="Add one above." />
      )}

      <ul style={{ listStyle: "none", margin: 0, padding: 0, display: "flex", flexDirection: "column", gap: "var(--space-2)" }}>
        {(saved ?? []).map((s) => (
          <li
            key={s.id}
            style={{
              display: "flex",
              alignItems: "center",
              justifyContent: "space-between",
              padding: "8px 10px",
              border: "1px solid var(--border)",
              borderRadius: "var(--radius-sm)",
            }}
          >
            <span>
              {s.location.name}{" "}
              {s.location.country && <Badge>{s.location.country}</Badge>}
            </span>
            <button
              onClick={() => remove.mutate(s.location.id)}
              aria-label={`Remove ${s.location.name}`}
              style={{
                background: "transparent",
                color: "var(--critical)",
                border: "1px solid var(--border)",
                borderRadius: "var(--radius-sm)",
                padding: "4px 10px",
                cursor: "pointer",
              }}
            >
              Remove
            </button>
          </li>
        ))}
      </ul>
    </Card>
  );
}
