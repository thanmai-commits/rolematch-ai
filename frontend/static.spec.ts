import { test, expect } from "@playwright/test";
import { readdirSync, readFileSync, lstatSync } from "node:fs";
import { createHash } from "node:crypto";

const origin = "http://127.0.0.1:4173/";
test("static candidate contains only allowlisted files", () => {
  const paths = readdirSync("dist-demo", { recursive: true, encoding: "utf8" });
  expect(paths).toHaveLength(4);
  for (const file of paths) {
    const path = "dist-demo/" + file;
    expect(lstatSync(path).isSymbolicLink()).toBe(false);
    if (file === "assets") continue;
    expect(file).toMatch(
      /^(index\.html|assets\/index-[a-zA-Z0-9_-]+\.(css|js))$/,
    );
    const body = readFileSync(path, "utf8");
    expect(
      /\/api\/v1|127\.0\.0\.1|localhost|X-Session|rm_session|OLLAMA|GEMINI|localStorage|sessionStorage|SQLite format 3|\.safetensors|-----BEGIN PRIVATE KEY|\/Users\//i.test(
        body,
      ),
    ).toBe(false);
    console.log(
      file,
      Buffer.byteLength(body),
      createHash("sha256").update(body).digest("hex"),
    );
  }
});
test("offline tour, navigation, reloads and storage", async ({ page }) => {
  const unexpected: string[] = [];
  await page.route("**/*", (route) => {
    const url = new URL(route.request().url());
    if (
      route.request().method() === "GET" &&
      url.origin + "/" === origin &&
      (url.pathname === "/" || url.pathname.startsWith("/assets/"))
    )
      return route.continue();
    unexpected.push(url.pathname);
    return route.abort();
  });
  const t = performance.now();
  const response = await page.goto(origin);
  expect(response?.headers()["content-security-policy"]).toContain(
    "frame-ancestors 'none'",
  );
  expect(response?.headers()["x-content-type-options"]).toBe("nosniff");
  await expect(page.locator(".demo-row")).toHaveCount(3);
  const ready = performance.now();
  await page.getByLabel("Fictional resume").selectOption("1");
  await page.getByLabel("Stage").selectOption("Saved");
  await expect(page.locator(".demo-row")).toHaveCount(1);
  await page.locator(".demo-row").press("Enter");
  await expect(page.locator("article")).toContainText("unknown");
  await page.getByText("Role evidence", { exact: true }).press("Enter");
  await expect(
    page.locator("article details[open] blockquote").first(),
  ).toBeVisible();
  await expect(
    page.locator("article .batch > blockquote").first(),
  ).toBeVisible();
  await page.getByText("Open Studio").press("Enter");
  await page.getByText("Inspect source").first().press("Enter");
  await expect(page.locator("details[open] blockquote").first()).toBeVisible();
  await page.getByText("Engineering evidence").press("Enter");
  await expect(
    page.getByRole("link", { name: "Source repository" }),
  ).toHaveAttribute("href", "https://github.com/thanmai-commits/rolematch-ai");
  await expect(
    page.getByRole("link", { name: "Installation guide" }),
  ).toHaveAttribute(
    "href",
    "https://github.com/thanmai-commits/rolematch-ai#local-setup",
  );
  console.log(
    "Automated local ms to dashboard / tour",
    Math.round(ready - t),
    Math.round(performance.now() - t),
  );
  await page.getByText("Restart tour").press("Enter");
  await page.getByLabel("Sort by").selectOption("title");
  await page.getByLabel("Stage").selectOption("");
  await expect(page.locator(".demo-row")).toHaveCount(3);
  for (const width of [375, 768, 1280]) {
    await page.setViewportSize({ width, height: 780 });
    for (const link of await page.locator("nav a").all()) {
      const name = await link.innerText();
      await link.press("Enter");
      await expect(page.locator("h1")).toHaveText(name);
      await page.reload();
      await expect(page.locator("h1")).toHaveText(name);
      await expect(page.locator("header")).toContainText(
        "Synthetic demo — Precomputed results",
      );
      expect(
        await page.evaluate(() => document.documentElement.scrollWidth),
      ).toBeLessThanOrEqual(width);
      await expect(page.locator("input,textarea,form")).toHaveCount(0);
    }
  }
  expect(
    await page.evaluate(() => [
      localStorage.length,
      sessionStorage.length,
      document.cookie,
    ]),
  ).toEqual([0, 0, ""]);
  expect(await page.context().cookies()).toEqual([]);
  expect(unexpected).toEqual([]);
});
test("missing script leaves recovery instructions", async ({ page }) => {
  await page.route("**/assets/*.js", (r) => r.abort());
  await page.goto(origin);
  await expect(page.getByText(/reload this page/i)).toBeVisible();
});
