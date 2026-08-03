import { useMemo, useState } from "react";

import type { Location } from "@/api/types";
import { useLocations } from "@/hooks/useWeather";

interface LocationPickerProps {
  selectedIds: number[];
  activeId: number | null;
  onActivate: (id: number) => void;
  onToggle: (id: number) => void;
}

/**
 * Search/autocomplete plus multi-location selection (WBS 1.4.5). Users filter
 * locations by name, pick an active one to focus, and add others to compare.
 */
export function LocationPicker({
  selectedIds,
  activeId,
  onActivate,
  onToggle,
}: LocationPickerProps) {
  const [query, setQuery] = useState("");
  const { data, isLoading } = useLocations();

  const matches = useMemo<Location[]>(() => {
    const items = data?.items ?? [];
    if (!query.trim()) return items;
    const q = query.toLowerCase();
    return items.filter((l) => l.name.toLowerCase().includes(q));
  }, [data, query]);

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "var(--space-3)" }}>
      <input
        type="search"
        value={query}
        placeholder="Search locations…"
        onChange={(e) => setQuery(e.target.value)}
        aria-label="Search locations"
        style={{
          background: "var(--surface-2)",
          color: "var(--text)",
          border: "1px solid var(--border)",
          borderRadius: "var(--radius-sm)",
          padding: "8px 12px",
          fontSize: "0.9rem",
        }}
      />

      {isLoading && <span style={{ color: "var(--text-muted)" }}>Loading…</span>}

      <ul
        style={{
          listStyle: "none",
          margin: 0,
          padding: 0,
          display: "flex",
          flexDirection: "column",
          gap: "var(--space-1)",
          maxHeight: 260,
          overflowY: "auto",
        }}
      >
        {matches.map((loc) => {
          const selected = selectedIds.includes(loc.id);
          const active = loc.id === activeId;
          return (
            <li key={loc.id}>
              <div
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: "var(--space-2)",
                  padding: "6px 8px",
                  borderRadius: "var(--radius-sm)",
                  background: active ? "var(--surface-2)" : "transparent",
                  border: `1px solid ${active ? "var(--accent)" : "transparent"}`,
                }}
              >
                <input
                  type="checkbox"
                  checked={selected}
                  onChange={() => onToggle(loc.id)}
                  aria-label={`Compare ${loc.name}`}
                />
                <button
                  onClick={() => onActivate(loc.id)}
                  style={{
                    flex: 1,
                    textAlign: "left",
                    background: "transparent",
                    border: "none",
                    color: "var(--text)",
                    cursor: "pointer",
                    fontSize: "0.9rem",
                  }}
                >
                  {loc.name}
                  {loc.country && (
                    <span style={{ color: "var(--text-muted)" }}> · {loc.country}</span>
                  )}
                </button>
              </div>
            </li>
          );
        })}
        {!isLoading && matches.length === 0 && (
          <li style={{ color: "var(--text-muted)", padding: "6px 8px" }}>
            No locations match “{query}”.
          </li>
        )}
      </ul>
    </div>
  );
}
