import { test, expect } from "@playwright/test";

test("landing page loads", async ({ page }) => {
  await page.goto("/en/");
  await expect(page.locator("main")).toBeVisible();
  await expect(page.locator("h1")).toBeVisible();
  await expect(page.getByRole("link", { name: /practice test/i })).toBeVisible();
});

test("practice tests list loads", async ({ page }) => {
  await page.goto("/en/practice-tests/");
  await expect(page.locator("main")).toBeVisible();
  await expect(page.locator("h2")).toBeVisible();
  await expect(page.locator("h3").first()).toBeVisible();
});

test("individual practice test loads", async ({ page }) => {
  await page.goto("/en/practice-tests/az-104");
  await expect(page.locator("main")).toBeVisible();
  await expect(
    page.getByRole("radiogroup").or(page.getByRole("group")),
  ).toBeVisible();
});

test("challenge hub loads", async ({ page }) => {
  await page.goto("/en/challenges/");
  await expect(page.locator("main")).toBeVisible();
  await expect(page.getByText(/gauntlet/i).first()).toBeVisible();
  await expect(page.getByText(/time trial/i).first()).toBeVisible();
});

test("leaderboard page loads", async ({ page }) => {
  await page.goto("/en/challenges/leaderboard/");
  await expect(page.locator("main")).toBeVisible();
  await expect(page.getByRole("heading", { name: /leaderboard/i })).toBeVisible();
});

test("footer links to the public repo and credits ghcertified", async ({ page }) => {
  await page.goto("/en/");
  const footer = page.locator("footer");
  await expect(footer.getByRole("link", { name: "Star on GitHub" })).toHaveAttribute(
    "href",
    "https://github.com/Toonssen/getazcertified",
  );
  await expect(footer.getByRole("link", { name: "ghcertified" })).toBeVisible();
});

test("content policy is linked from the footer and gives the private report address", async ({ page }) => {
  await page.goto("/en/");
  await page.locator("footer").getByRole("link", { name: "Content policy" }).click();
  await expect(page).toHaveURL(/\/en\/content-policy\/?$/);
  await expect(page.getByRole("heading", { level: 1, name: "Content policy" })).toBeVisible();
  await expect(page.getByRole("heading", { name: "Report a question" })).toBeVisible();
  await expect(page.getByRole("link", { name: "hello@getazcertified.com" })).toHaveAttribute(
    "href",
    "mailto:hello@getazcertified.com",
  );
});

test("privacy page is linked from the footer and names the contact", async ({ page }) => {
  await page.goto("/en/");
  await page.locator("footer").getByRole("link", { name: "Privacy" }).click();
  await expect(page).toHaveURL(/\/en\/privacy\/?$/);
  await expect(page.getByRole("heading", { level: 1, name: "Privacy" })).toBeVisible();
  await expect(page.getByRole("heading", { name: "Deleting your data" })).toBeVisible();
  await expect(page.getByRole("link", { name: "hello@getazcertified.com" })).toHaveAttribute(
    "href",
    "mailto:hello@getazcertified.com",
  );
});
