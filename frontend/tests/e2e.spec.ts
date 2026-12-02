import { expect, test } from "@playwright/test";

test("login page renders sign-in controls", async ({ page }) => {
  await page.goto("/login");
  await expect(page.getByRole("heading", { name: /Sign in to AI-FORGE/i })).toBeVisible();
  await expect(page.getByRole("button", { name: /Sign In/i })).toBeVisible();
});

test("register page renders organization onboarding form", async ({ page }) => {
  await page.goto("/register");
  await expect(page.getByRole("heading", { name: /Create AI-FORGE Organization/i })).toBeVisible();
});
