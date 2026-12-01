import { test, expect, type Page } from "@playwright/test";

/**
 * Sneak-peek (preview) build only: E2E_PREVIEW=1, run against the built static export served with the production
 * headers (prod repo CI), so the Content-Security-Policy is enforced. Any CSP violation or console error fails.
 *
 * E2E_CHALLENGES=1: the build has the challenges on (NEXT_PUBLIC_CHALLENGES=on + the prod Supabase env). Supabase and
 * GitHub avatars are mocked here, after the browser's CSP check, so a missing connect-src/img-src still fails.
 */
test.skip(!process.env.E2E_PREVIEW, "preview build only");

const CHALLENGES = !!process.env.E2E_CHALLENGES;
const SUPABASE_RE = /^https:\/\/[a-z0-9]+\.supabase\.co\//;
const AVATAR_RE = /^https:\/\/avatars\.githubusercontent\.com\//;
const MOCKED_HOSTS = CHALLENGES ? [/\.supabase\.co$/, /^avatars\.githubusercontent\.com$/] : [];
const ROWS = [
  { github_username: "alice", avatar_url: "https://avatars.githubusercontent.com/u/1?v=4", score: 42, achieved_at: "2026-12-01T10:00:00Z" },
  { github_username: "bob", avatar_url: null, score: 17, achieved_at: "2026-12-01T11:00:00Z" },
];
// 1x1 transparent PNG
const PNG = Buffer.from("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII=", "base64");

/** Answer Supabase reads with two leaderboard rows and GitHub avatars with a pixel, never the real services. */
async function mockServices(page: Page) {
  await page.route(SUPABASE_RE, (route) =>
    route.fulfill({
      status: 200,
      contentType: "application/json",
      headers: {
        "content-range": `0-${ROWS.length - 1}/${ROWS.length}`,
        "access-control-allow-origin": "*",
        "access-control-expose-headers": "content-range",
      },
      body: JSON.stringify(ROWS),
    }),
  );
  await page.route(AVATAR_RE, (route) => route.fulfill({ status: 200, contentType: "image/png", body: PNG }));
}

const APP_PAGES = ["/en/", "/en/practice-tests/", "/en/practice-tests/az-104", "/en/questions/az-104"];

function collectProblems(page: Page): string[] {
  const problems: string[] = [];
  page.on("console", (msg) => {
    if (msg.type() === "error") problems.push(`console: ${msg.text()}`);
  });
  page.on("pageerror", (err) => problems.push(`pageerror: ${err.message}`));
  page.on("request", (req) => {
    const url = new URL(req.url());
    const local = ["localhost", "127.0.0.1"].includes(url.hostname) || url.protocol === "data:";
    if (!local && !MOCKED_HOSTS.some((re) => re.test(url.hostname))) {
      problems.push(`third-party request: ${req.url()}`);
    }
  });
  return problems;
}

for (const path of APP_PAGES) {
  test(`${path}: banner, ${CHALLENGES ? "challenges" : "no challenges"}, no CSP violations`, async ({ page }) => {
    const problems = collectProblems(page);
    await mockServices(page);
    await page.goto(path);
    await page.waitForLoadState("networkidle");
    await expect(page.getByTestId("sneak-peek-banner")).toBeVisible();
    if (CHALLENGES) await expect(page.getByRole("link", { name: /challenge/i }).first()).toBeVisible();
    else await expect(page.getByRole("link", { name: /challenge/i })).toHaveCount(0);
    // Links to contributing go to the public repo only (never the private dev repo).
    const hrefs = await page.locator('a[href*="github.com"]').evaluateAll((els) => els.map((e) => e.getAttribute("href") ?? ""));
    expect(hrefs.filter((h) => h.includes("getazcertified-dev"))).toEqual([]);
    expect(problems).toEqual([]);
  });
}

test("AZ-104 practice test runs to a score", async ({ page }) => {
  const problems = collectProblems(page);
  await page.goto("/en/practice-tests/az-104?questions=3");
  const group = () =>
    page.getByRole("radiogroup", { name: /answer options/i }).or(
      page.getByRole("group", { name: /answer options/i }),
    ).first();
  await group().waitFor({ timeout: 15_000 });

  for (let i = 0; i < 3; i++) {
    const checkboxes = group().getByRole("checkbox");
    await expect(checkboxes.or(group().getByRole("radio")).first()).toBeVisible();
    if ((await checkboxes.count()) > 0) await checkboxes.first().click(); // lint-ok: count (answers are visible)
    else await group().getByRole("radio").first().click();
    if (i < 2) {
      await page.getByRole("button", { name: "Next question", exact: true }).click();
      await expect(page.getByText(new RegExp(`question ${i + 2} of 3`, "i"))).toBeVisible();
    }
  }
  await page.getByRole("button", { name: /submit exam/i }).first().click();
  const dialog = page.getByRole("dialog");
  await dialog.getByRole("button", { name: /submit exam/i }).click();
  await expect(page.getByText(/\d+ of 3 correct/i)).toBeVisible();
  expect(problems).toEqual([]);
});

test("question browser lists the AZ-104 questions", async ({ page }) => {
  const problems = collectProblems(page);
  await page.goto("/en/questions/az-104");
  await expect(page.getByText(/\d{2,} questions/i).first()).toBeVisible();
  expect(problems).toEqual([]);
});

test("report link opens the public repo's issue form with the question filled in", async ({ page }) => {
  await page.goto("/en/questions/az-104");
  const report = page.getByRole("link", { name: /report/i }).first();
  await expect(report).toBeVisible({ timeout: 15_000 });
  const url = new URL((await report.getAttribute("href")) ?? "");
  expect(url.origin + url.pathname).toBe("https://github.com/Toonssen/getazcertified/issues/new");
  expect(url.searchParams.get("template")).toBe("question-problem.yml");
  expect(url.searchParams.get("question-id")).toBe("az-104-001");
  expect(url.searchParams.get("question-file")).toBe(
    "https://github.com/Toonssen/getazcertified/blob/main/questions/en/az-104/question-001.md",
  );
});

test("contributors are credited with avatars served from the site itself", async ({ page }) => {
  await page.goto("/en/");
  await expect(page.getByRole("heading", { name: /thanks to our/i })).toBeVisible({ timeout: 15_000 });
  const avatars = page.locator('a[href^="https://github.com/"] img');
  await expect(avatars.first()).toBeVisible();
  const srcs = await avatars.evaluateAll((els) => els.map((e) => new URL((e as HTMLImageElement).src).origin));
  expect(new Set(srcs)).toEqual(new Set([new URL(page.url()).origin]));
});

test("improve link opens the web editor for the question in the public repo", async ({ page }) => {
  await page.goto("/en/questions/az-104");
  const improve = page.getByTestId("improve-link");
  await expect(improve).toBeVisible({ timeout: 15_000 });
  await expect(improve).toHaveAttribute(
    "href",
    "https://github.com/Toonssen/getazcertified/edit/main/questions/en/az-104/question-001.md",
  );
});

test("contribute card points at CONTRIBUTING in the public repo", async ({ page }) => {
  await page.goto("/en/practice-tests/az-104?questions=3");
  // base-ui renders the Button as <a role="button">, so find the anchor itself.
  const link = page.locator('a[href="https://github.com/Toonssen/getazcertified/blob/main/CONTRIBUTING.md"]');
  await expect(link.first()).toBeVisible({ timeout: 15_000 });
  await expect(link.first()).toContainText(/contribute/i);
});

test("challenges are not part of the sneak peek", async ({ page }) => {
  test.skip(CHALLENGES, "challenges are on in this build");
  const res = await page.goto("/en/challenges/");
  expect(res?.status()).toBe(404);
});

// Titles avoid the words the config's grepInvert drops in preview runs (challenge hub, leaderboard).
test.describe("challenges on", () => {
  test.skip(!CHALLENGES, "challenges are off in this build");

  test("games page shows both games and the top scores with GitHub avatars, no CSP violations", async ({ page }) => {
    const problems = collectProblems(page);
    await mockServices(page);
    await page.goto("/en/challenges/");
    await expect(page.getByText(/gauntlet/i).first()).toBeVisible();
    await expect(page.getByText(/time trial/i).first()).toBeVisible();
    await expect(page.getByText("alice").first()).toBeVisible({ timeout: 15_000 });
    const avatar = page.locator('img[src^="https://avatars.githubusercontent.com/"]').first();
    await expect(avatar).toBeVisible();
    await expect.poll(() => avatar.evaluate((img) => (img as HTMLImageElement).naturalWidth)).toBeGreaterThan(0);
    await page.waitForLoadState("networkidle");
    expect(problems).toEqual([]);
  });

  test("full scores page renders under the CSP", async ({ page }) => {
    const problems = collectProblems(page);
    await mockServices(page);
    await page.goto("/en/challenges/leaderboard/");
    await expect(page.getByText("alice").first()).toBeVisible({ timeout: 15_000 });
    await page.waitForLoadState("networkidle");
    expect(problems).toEqual([]);
  });

  test("a Gauntlet round starts under the CSP", async ({ page }) => {
    const problems = collectProblems(page);
    await mockServices(page);
    await page.goto("/en/challenges/gauntlet/");
    await expect(page.getByRole("radiogroup").or(page.getByRole("group")).first()).toBeVisible({ timeout: 15_000 });
    expect(problems).toEqual([]);
  });

  test("sign in with GitHub is offered, with the privacy page one click away", async ({ page }) => {
    await page.goto("/en/");
    await expect(page.getByRole("button", { name: "Sign in" }).first()).toBeVisible({ timeout: 15_000 });
    await expect(page.locator("footer").getByRole("link", { name: "Privacy" })).toHaveAttribute("href", /\/en\/privacy\/?$/);
  });
});
