import type { ReactNode } from "react";

type Tone = "neutral" | "success" | "warning" | "critical";

const toneColor: Record<Tone, string> = {
  neutral: "var(--text-muted)",
  success: "var(--success)",
  warning: "var(--warning)",
  critical: "var(--critical)",
};

export function Badge({
  children,
  tone = "neutral",
}: {
  children: ReactNode;
  tone?: Tone;
}) {
  return (
    <span
      style={{
        display: "inline-flex",
        alignItems: "center",
        padding: "2px 10px",
        borderRadius: 999,
        fontSize: "0.75rem",
        fontWeight: 600,
        color: toneColor[tone],
        border: `1px solid ${toneColor[tone]}`,
      }}
    >
      {children}
    </span>
  );
}
