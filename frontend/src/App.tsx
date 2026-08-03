import { QueryClient, QueryClientProvider } from "@tanstack/react-query";

import { ApiError } from "@/api/client";
import { AuthProvider } from "@/context/AuthContext";
import { ViewProvider, useView } from "@/context/ViewContext";
import { DashboardPage } from "@/pages/DashboardPage";
import { SettingsPage } from "@/pages/SettingsPage";
import { ThemeProvider } from "@/theme/ThemeProvider";

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 60_000,
      refetchOnWindowFocus: false,
      // Don't retry auth/not-found errors; retry transient failures once.
      retry: (failureCount, error) => {
        if (error instanceof ApiError && (error.isAuth || error.isNotFound)) {
          return false;
        }
        return failureCount < 1;
      },
    },
  },
});

function CurrentView() {
  const { view } = useView();
  return view === "settings" ? <SettingsPage /> : <DashboardPage />;
}

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <ThemeProvider>
        <AuthProvider>
          <ViewProvider>
            <CurrentView />
          </ViewProvider>
        </AuthProvider>
      </ThemeProvider>
    </QueryClientProvider>
  );
}
