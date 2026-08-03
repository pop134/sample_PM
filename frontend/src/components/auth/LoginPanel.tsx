import { useState, type FormEvent } from "react";

import { ApiError } from "@/api/client";
import { Card } from "@/components/ui/Card";
import { useAuth } from "@/context/AuthContext";

/** Sign-in / register form gating the settings screens (WBS 1.6.2). */
export function LoginPanel() {
  const { login, register } = useAuth();
  const [mode, setMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const submit = async (e: FormEvent) => {
    e.preventDefault();
    setError(null);
    setBusy(true);
    try {
      if (mode === "login") await login(email, password);
      else await register(email, password);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Authentication failed");
    } finally {
      setBusy(false);
    }
  };

  const inputStyle = {
    background: "var(--surface-2)",
    color: "var(--text)",
    border: "1px solid var(--border)",
    borderRadius: "var(--radius-sm)",
    padding: "8px 12px",
    fontSize: "0.9rem",
  };

  return (
    <div style={{ maxWidth: 400, margin: "0 auto" }}>
      <Card title={mode === "login" ? "Sign in" : "Create account"}>
        <form onSubmit={submit} style={{ display: "flex", flexDirection: "column", gap: "var(--space-3)" }}>
          <input
            type="email"
            required
            placeholder="Email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            style={inputStyle}
          />
          <input
            type="password"
            required
            minLength={8}
            placeholder="Password (min 8 chars)"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            style={inputStyle}
          />
          {error && <p style={{ color: "var(--critical)", margin: 0 }}>{error}</p>}
          <button
            type="submit"
            disabled={busy}
            style={{
              background: "var(--accent)",
              color: "var(--accent-contrast)",
              border: "none",
              borderRadius: "var(--radius-sm)",
              padding: "9px 12px",
              cursor: busy ? "default" : "pointer",
              fontWeight: 600,
            }}
          >
            {busy ? "Please wait…" : mode === "login" ? "Sign in" : "Register"}
          </button>
        </form>
        <button
          onClick={() => {
            setMode(mode === "login" ? "register" : "login");
            setError(null);
          }}
          style={{
            marginTop: "var(--space-3)",
            background: "transparent",
            border: "none",
            color: "var(--accent)",
            cursor: "pointer",
            fontSize: "0.85rem",
          }}
        >
          {mode === "login"
            ? "Need an account? Register"
            : "Already have an account? Sign in"}
        </button>
      </Card>
    </div>
  );
}
