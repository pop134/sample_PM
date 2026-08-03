import type { ReactNode } from "react";

import { AuthControls } from "@/components/auth/AuthControls";
import { Nav } from "@/components/layout/Nav";
import { ThemeToggle } from "@/components/layout/ThemeToggle";

interface AppShellProps {
  toolbar?: ReactNode;
  children: ReactNode;
}

/** Application shell: header, navigation and the responsive content region (WBS 1.4.2). */
export function AppShell({ toolbar, children }: AppShellProps) {
  return (
    <div style={{ minHeight: "100%", display: "flex", flexDirection: "column" }}>
      <header
        style={{
          position: "sticky",
          top: 0,
          zIndex: 10,
          display: "flex",
          alignItems: "center",
          gap: "var(--space-4)",
          flexWrap: "wrap",
          padding: "var(--space-4) var(--space-5)",
          background: "var(--surface)",
          borderBottom: "1px solid var(--border)",
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: "var(--space-2)" }}>
          <span aria-hidden style={{ fontSize: "1.4rem" }}>
            🌦️
          </span>
          <strong style={{ fontSize: "1.05rem" }}>Weather Dashboard</strong>
        </div>
        <Nav />
        <div
          style={{
            marginLeft: "auto",
            display: "flex",
            alignItems: "center",
            gap: "var(--space-3)",
            flexWrap: "wrap",
          }}
        >
          {toolbar}
          <AuthControls />
          <ThemeToggle />
        </div>
      </header>

      <main
        style={{
          flex: 1,
          width: "100%",
          maxWidth: 1200,
          margin: "0 auto",
          padding: "var(--space-5)",
        }}
      >
        {children}
      </main>
    </div>
  );
}
