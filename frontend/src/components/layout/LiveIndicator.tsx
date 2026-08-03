import { useRefreshLocation } from "@/hooks/useWeather";

/**
 * Shows the auto-refresh status and offers a manual refresh (WBS 1.5.4).
 */
export function LiveIndicator({
  locationId,
  isFetching,
}: {
  locationId: number | null;
  isFetching: boolean;
}) {
  const refresh = useRefreshLocation();
  return (
    <div style={{ display: "flex", alignItems: "center", gap: "var(--space-2)" }}>
      <span
        aria-hidden
        style={{
          width: 8,
          height: 8,
          borderRadius: 999,
          background: "var(--success)",
          animation: isFetching ? "pulse-dot 1s ease infinite" : "none",
        }}
      />
      <span style={{ fontSize: "0.8rem", color: "var(--text-muted)" }}>
        {isFetching ? "Updating…" : "Live"}
      </span>
      <button
        onClick={() => refresh(locationId)}
        aria-label="Refresh now"
        style={{
          background: "var(--surface-2)",
          color: "var(--text)",
          border: "1px solid var(--border)",
          borderRadius: "var(--radius-sm)",
          padding: "4px 10px",
          cursor: "pointer",
          fontSize: "0.8rem",
        }}
      >
        ↻
      </button>
    </div>
  );
}
