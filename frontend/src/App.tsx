import { useEffect, useState } from "react";

interface HealthResponse {
  status: string;
  version: string;
}

/**
 * Scaffolding shell. The full dashboard (layout, widgets, charts) is delivered
 * in WBS 1.4 / 1.5. For now this verifies frontend ↔ backend connectivity.
 */
export default function App() {
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetch("/api/health")
      .then((r) => (r.ok ? r.json() : Promise.reject(r.statusText)))
      .then(setHealth)
      .catch((e) => setError(String(e)));
  }, []);

  return (
    <main style={{ maxWidth: 720, margin: "4rem auto", padding: "0 1.5rem" }}>
      <h1>Weather Tracking &amp; Analysis Dashboard</h1>
      <p>
        Frontend scaffolding is live. The interactive dashboard arrives with WBS
        requirements 1.4 and 1.5.
      </p>
      <section
        style={{
          marginTop: "2rem",
          padding: "1rem 1.25rem",
          borderRadius: 12,
          background: "#1e293b",
        }}
      >
        <h2 style={{ marginTop: 0, fontSize: "1rem" }}>Backend status</h2>
        {health && (
          <p style={{ color: "#4ade80" }}>
            ● API reachable — status <strong>{health.status}</strong>, version{" "}
            {health.version}
          </p>
        )}
        {error && <p style={{ color: "#f87171" }}>● API unreachable: {error}</p>}
        {!health && !error && <p>Checking…</p>}
      </section>
    </main>
  );
}
