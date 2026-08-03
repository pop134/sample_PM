import { expect, test } from "@playwright/test";

// End-to-end smoke flows (WBS 1.7.2). These exercise the running app: dashboard
// load, navigation to settings, and the location search interaction.

test("dashboard loads with header and navigation", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByText("Weather Dashboard")).toBeVisible();
  await expect(page.getByRole("button", { name: "Dashboard" })).toBeVisible();
  await expect(page.getByRole("button", { name: "Settings" })).toBeVisible();
});

test("can navigate to settings and see the sign-in form", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("button", { name: "Settings" }).click();
  await expect(page.getByText("Sign in")).toBeVisible();
});

test("location search filters the list", async ({ page }) => {
  await page.goto("/");
  const search = page.getByLabel("Search locations");
  await search.fill("Lon");
  await expect(page.getByRole("button", { name: /London/ })).toBeVisible();
});
