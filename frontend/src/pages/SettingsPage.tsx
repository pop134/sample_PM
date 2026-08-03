import { AppShell } from "@/components/layout/AppShell";
import { LoginPanel } from "@/components/auth/LoginPanel";
import { AlertRulesSection } from "@/components/settings/AlertRulesSection";
import { SavedLocationsSection } from "@/components/settings/SavedLocationsSection";
import { UnitsSection } from "@/components/settings/UnitsSection";
import { useAuth } from "@/context/AuthContext";

/** Settings & alert configuration (WBS 1.6.2). Requires authentication. */
export function SettingsPage() {
  const { isAuthenticated } = useAuth();

  return (
    <AppShell>
      {!isAuthenticated ? (
        <LoginPanel />
      ) : (
        <div
          style={{
            display: "flex",
            flexDirection: "column",
            gap: "var(--space-5)",
            maxWidth: 720,
          }}
        >
          <UnitsSection />
          <SavedLocationsSection />
          <AlertRulesSection />
        </div>
      )}
    </AppShell>
  );
}
