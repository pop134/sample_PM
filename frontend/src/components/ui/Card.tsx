import type { CSSProperties, ReactNode } from "react";

interface CardProps {
  title?: string;
  action?: ReactNode;
  children: ReactNode;
  style?: CSSProperties;
}

/** Surface container used across the dashboard (WBS 1.4.1). */
export function Card({ title, action, children, style }: CardProps) {
  return (
    <section
      style={{
        background: "var(--surface)",
        border: "1px solid var(--border)",
        borderRadius: "var(--radius)",
        padding: "var(--space-5)",
        ...style,
      }}
    >
      {(title || action) && (
        <header
          style={{
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
            marginBottom: "var(--space-4)",
            gap: "var(--space-3)",
          }}
        >
          {title && (
            <h2 style={{ fontSize: "1rem", color: "var(--text-muted)" }}>{title}</h2>
          )}
          {action}
        </header>
      )}
      {children}
    </section>
  );
}
