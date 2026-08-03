import type { ReactNode } from "react";

import { ApiError } from "@/api/client";

/** Empty-state messaging for widgets with no data (WBS 1.5.3). */
export function EmptyState({
  icon = "📭",
  title,
  hint,
}: {
  icon?: string;
  title: string;
  hint?: string;
}) {
  return (
    <div
      style={{
        textAlign: "center",
        padding: "var(--space-5)",
        color: "var(--text-muted)",
      }}
    >
      <div style={{ fontSize: "2rem" }} aria-hidden>
        {icon}
      </div>
      <p style={{ margin: "var(--space-2) 0 0", fontWeight: 600 }}>{title}</p>
      {hint && <p style={{ margin: "var(--space-1) 0 0", fontSize: "0.85rem" }}>{hint}</p>}
    </div>
  );
}

/** Retry-able error UI (WBS 1.5.3). */
export function ErrorState({
  error,
  onRetry,
}: {
  error: unknown;
  onRetry?: () => void;
}) {
  const message =
    error instanceof ApiError
      ? error.message
      : "Something went wrong loading this data.";
  return (
    <div
      style={{
        textAlign: "center",
        padding: "var(--space-5)",
        color: "var(--critical)",
      }}
    >
      <div style={{ fontSize: "1.6rem" }} aria-hidden>
        ⚠️
      </div>
      <p style={{ margin: "var(--space-2) 0" }}>{message}</p>
      {onRetry && (
        <button
          onClick={onRetry}
          style={{
            background: "var(--surface-2)",
            color: "var(--text)",
            border: "1px solid var(--border)",
            borderRadius: "var(--radius-sm)",
            padding: "6px 14px",
            cursor: "pointer",
          }}
        >
          Retry
        </button>
      )}
    </div>
  );
}

/**
 * Query-state switch: renders loading / error / empty / content consistently.
 */
export function QueryBoundary<T>({
  isLoading,
  isError,
  error,
  data,
  onRetry,
  loading,
  empty,
  isEmpty,
  children,
}: {
  isLoading: boolean;
  isError: boolean;
  error: unknown;
  data: T | undefined;
  onRetry?: () => void;
  loading: ReactNode;
  empty?: ReactNode;
  isEmpty?: (data: T) => boolean;
  children: (data: T) => ReactNode;
}) {
  if (isLoading) return <>{loading}</>;
  if (isError || data === undefined)
    return <ErrorState error={error} onRetry={onRetry} />;
  if (empty && isEmpty && isEmpty(data)) return <>{empty}</>;
  return <>{children(data)}</>;
}
