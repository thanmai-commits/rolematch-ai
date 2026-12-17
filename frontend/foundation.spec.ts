import { test, expect } from "@playwright/test";
test("proxy connects to the migrated database", async ({ page, request }) => {
  await page.goto("http://127.0.0.1:5173");
  await expect(page.getByText("Connected", { exact: true })).toBeVisible();
  await expect(page.getByText("Ready", { exact: true })).toBeVisible();
  const rejected = await request.get(
    "http://127.0.0.1:8000/api/v1/health?token=TEST_ONLY",
    { headers: { Origin: "https://example.invalid" } },
  );
  expect(rejected.status()).toBe(403);
  await page.setViewportSize({ width: 375, height: 780 });
  for (const link of await page.locator("nav a").all()) {
    await link.click();
    await expect(page.locator("h1")).toHaveText(await link.innerText());
    expect(
      await page.evaluate(() => document.documentElement.scrollWidth),
    ).toBeLessThanOrEqual(375);
  }
});
test("demo only requests static assets", async ({ page }) => {
  const unexpected: string[] = [];
  await page.route("**/*", (route) => {
    const url = new URL(route.request().url());
    if (
      url.origin === "http://127.0.0.1:4173" &&
      (url.pathname === "/" || url.pathname.startsWith("/assets/"))
    )
      return route.continue();
    unexpected.push(url.pathname);
    return route.abort();
  });
  await page.goto("http://127.0.0.1:4173");
  await expect(page.locator("header")).toContainText("Synthetic demo");
  await expect(page.getByText("Check again")).toHaveCount(0);
  expect(unexpected).toEqual([]);
});
