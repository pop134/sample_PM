import type { CSSProperties } from "react";

/** Shimmering placeholder shown while data loads (WBS 1.5.3). */
export function Skeleton({
  height = 16,
  width = "100%",
  style,
}: {
  height?: number | string;
  width?: number | string;
  style?: CSSProperties;
}) {
  return (
    <div
      aria-hidden
      style={{
        height,
        width,
        borderRadius: "var(--radius-sm)",
        background:
          "linear-gradient(90deg, var(--surface-2) 25%, var(--border) 37%, var(--surface-2) 63%)",
        backgroundSize: "400% 100%",
        animation: "skeleton-shimmer 1.4s ease infinite",
        ...style,
      }}
    />
  );
}

export function SkeletonRows({ rows = 3 }: { rows?: number }) {
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "var(--space-3)" }}>
      {Array.from({ length: rows }).map((_, i) => (
        <Skeleton key={i} height={20} width={`${90 - i * 10}%`} />
      ))}
    </div>
  );
}
