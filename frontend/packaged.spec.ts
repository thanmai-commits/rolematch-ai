import { test, expect } from "@playwright/test";

test("disposable packaged workspace uses one local origin", async ({
  page,
}) => {
  test.skip(
    process.env.ROLEMATCH_DISPOSABLE !== "yes",
    "requires an isolated test installation",
  );
  const base = "http://127.0.0.1:8000";
  const unexpected: string[] = [];
  await page.route("**/*", (route) => {
    const url = new URL(route.request().url());
    if (url.origin === base) return route.continue();
    unexpected.push(url.origin);
    return route.abort();
  });
  const response = await page.goto(base);
  expect(response?.headers()["content-security-policy"]).toContain(
    "frame-ancestors 'none'",
  );
  await expect(page.getByText("Connected", { exact: true })).toBeVisible();
  await expect(page.getByText("Ready", { exact: true })).toBeVisible();
  await page.locator("nav").getByText("Resume Library").click();
  await page.getByLabel("Resume file").setInputFiles({
    name: "practice.txt",
    mimeType: "text/plain",
    buffer: Buffer.from("Skills\nFictional browser example"),
  });
  await page.getByRole("button", { name: "Upload resume" }).click();
  await expect(
    page.getByText("Fictional browser example", { exact: true }),
  ).toBeVisible();
  await page.getByRole("button", { name: "Confirm all evidence" }).click();
  await expect(page.getByLabel("Version history")).toContainText("Version 2");
  expect(unexpected).toEqual([]);
});
