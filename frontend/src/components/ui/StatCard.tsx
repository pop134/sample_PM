interface StatCardProps {
  label: string;
  value: string;
  hint?: string;
  icon?: string;
}

/** Single metric tile used in the current-conditions row (WBS 1.4.3). */
export function StatCard({ label, value, hint, icon }: StatCardProps) {
  return (
    <div
      style={{
        background: "var(--surface)",
        border: "1px solid var(--border)",
        borderRadius: "var(--radius)",
        padding: "var(--space-4)",
        display: "flex",
        flexDirection: "column",
        gap: "var(--space-1)",
      }}
    >
      <span
        style={{
          fontSize: "0.8rem",
          color: "var(--text-muted)",
          display: "flex",
          alignItems: "center",
          gap: "var(--space-2)",
        }}
      >
        {icon && <span aria-hidden>{icon}</span>}
        {label}
      </span>
      <strong style={{ fontSize: "1.6rem", fontVariantNumeric: "tabular-nums" }}>
        {value}
      </strong>
      {hint && (
        <span style={{ fontSize: "0.75rem", color: "var(--text-muted)" }}>{hint}</span>
      )}
    </div>
  );
}
