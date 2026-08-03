import { useAuth } from "@/context/AuthContext";

/** Header auth affordance: shows the signed-in user or a sign-in hint. */
export function AuthControls() {
  const { user, isAuthenticated, logout } = useAuth();

  if (!isAuthenticated) {
    return (
      <span style={{ fontSize: "0.8rem", color: "var(--text-muted)" }}>
        Sign in from Settings
      </span>
    );
  }

  return (
    <div style={{ display: "flex", alignItems: "center", gap: "var(--space-2)" }}>
      <span style={{ fontSize: "0.8rem", color: "var(--text-muted)" }}>
        {user?.email}
      </span>
      <button
        onClick={logout}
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
        Sign out
      </button>
    </div>
  );
}
