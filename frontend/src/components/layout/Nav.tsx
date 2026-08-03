import { useView, type View } from "@/context/ViewContext";

const TABS: { view: View; label: string }[] = [
  { view: "dashboard", label: "Dashboard" },
  { view: "settings", label: "Settings" },
];

export function Nav() {
  const { view, setView } = useView();
  return (
    <nav style={{ display: "flex", gap: "var(--space-1)" }}>
      {TABS.map((tab) => {
        const active = tab.view === view;
        return (
          <button
            key={tab.view}
            onClick={() => setView(tab.view)}
            aria-current={active ? "page" : undefined}
            style={{
              background: active ? "var(--surface-2)" : "transparent",
              color: active ? "var(--text)" : "var(--text-muted)",
              border: `1px solid ${active ? "var(--border)" : "transparent"}`,
              borderRadius: "var(--radius-sm)",
              padding: "6px 12px",
              cursor: "pointer",
              fontSize: "0.9rem",
              fontWeight: active ? 600 : 400,
            }}
          >
            {tab.label}
          </button>
        );
      })}
    </nav>
  );
}
