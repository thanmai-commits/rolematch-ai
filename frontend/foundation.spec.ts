import { test, expect, type Page } from "@playwright/test";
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
  for (const name of [
    "Resume Library",
    "Job Inbox",
    "Settings",
    "Match Details",
    "Resume Studio",
  ]) {
    await page.locator("nav").getByRole("link", { name }).click();
    await expect(page.locator("input[type=file]")).toHaveCount(0);
    await expect(page.getByRole("button", { name: "Export data" })).toHaveCount(
      0,
    );
  }
  expect(unexpected).toEqual([]);
});

test("private ingestion and review", async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 780 });
  await page.goto("http://127.0.0.1:5173/#resumes");
  await page.getByLabel("Resume file").setInputFiles({
    name: "fake.txt",
    mimeType: "text/plain",
    buffer: Buffer.from("Skills\nLinux\nProjects\nSynthetic project"),
  });
  await page.getByRole("button", { name: "Upload resume" }).click();
  await expect(page.getByText("Linux", { exact: true })).toBeVisible();
  await page.getByLabel("Section 1").selectOption("experience");
  await page.getByRole("button", { name: "Save review" }).click();
  await expect(page.getByLabel("Version history")).toContainText("Version 2");
  await page.getByRole("link", { name: "Job Inbox" }).click();
  await page.getByLabel("Job title").fill("Example SRE");
  await page
    .getByLabel("Description")
    .fill("Required: Linux\nPreferred: <script>alert(1)</script>");
  await page.getByRole("button", { name: "Import job", exact: true }).click();
  await expect(page.getByText(/1 · created/)).toBeVisible();
  await page.getByRole("button", { name: "Import job", exact: true }).click();
  await expect(page.getByText(/1 · duplicate/)).toBeVisible();
  await page.getByRole("button", { name: /Example SRE/ }).click();
  await expect(
    page.locator(".annotation").getByText(/Preferred: <script>/),
  ).toBeVisible();
  await page.getByLabel("Classification 1").selectOption("preferred");
  await page.getByRole("button", { name: "Save review" }).click();
  await expect(page.getByLabel("Revision history")).toContainText("Revision 2");
  expect(
    await page.evaluate(() => document.documentElement.scrollWidth),
  ).toBeLessThanOrEqual(375);
  await page.getByLabel("Batch file").setInputFiles({
    name: "sample.csv",
    mimeType: "text/csv",
    buffer: Buffer.from("title,description\nInfra,Cloud"),
  });
  await page.getByRole("button", { name: "Import batch" }).click();
  await expect(page.getByText(/1 · created/)).toBeVisible();
  await page.getByRole("link", { name: "Settings" }).click();
  const download = page.waitForEvent("download");
  await page.getByRole("button", { name: "Export data" }).click();
  expect((await download).suggestedFilename()).toContain("private");
  page.once("dialog", (dialog) => dialog.accept());
  await page.getByRole("button", { name: "Delete all data" }).click();
  await expect(page.getByText("All data deleted.")).toBeVisible();
});

async function createMatch(page: Page, title: string) {
  test.skip(
    process.env.ROLEMATCH_REAL_MODEL !== "1",
    "requires installed offline encoder",
  );
  await page.goto("http://127.0.0.1:5173/#resumes");
  await page.getByLabel("Resume file").setInputFiles({
    name: "fixture.txt",
    mimeType: "text/plain",
    buffer: Buffer.from(
      "Skills\nLinux, Python\nExperience\nMaintained Linux servers with Python.\nI require sponsorship.",
    ),
  });
  await page.getByRole("button", { name: "Upload resume" }).click();
  await page.getByRole("button", { name: "Confirm all evidence" }).click();
  await expect(page.getByLabel("Version history")).toContainText("Version 2");
  await page.locator("nav").getByText("Job Inbox").click();
  await page.getByLabel("Job title").fill(title);
  await page
    .getByLabel("Description")
    .fill(
      "Required: Linux\nPreferred: Terraform\nYou will operate servers.\nEligibility: No sponsorship available",
    );
  await page.getByRole("button", { name: "Import job", exact: true }).click();
  await expect(page.getByText(/1 · created/)).toBeVisible();
  await page.getByRole("button", { name: new RegExp(title) }).click();
  await page
    .getByRole("button", { name: "Confirm all classifications" })
    .click();
  await expect(page.getByLabel("Revision history")).toContainText("Revision 2");
  await page.locator("nav").getByText("Match Details").click();
  await page.getByLabel(title).check();
  await page.getByRole("button", { name: "Run matching" }).click();
  await expect(page.getByText("Eligibility · conflict")).toBeVisible({
    timeout: 25000,
  });
}
test("local matching and saved report", async ({ page }) => {
  await createMatch(page, "Test reliability");
  await expect(
    page.locator("article .batch > blockquote").first(),
  ).toContainText("Linux");
  const duties = page
    .locator("article .batch")
    .filter({ hasText: "You will operate servers" });
  await duties.locator("summary").click();
  await expect(page.getByText("missing", { exact: true })).toBeVisible();
  await expect(duties.getByText(/Maintained Linux/).first()).toBeVisible();
  await page.reload();
  await expect(
    page.getByText("Test reliability", { exact: false }).last(),
  ).toBeVisible();
  await page
    .getByRole("button", { name: /Open saved/ })
    .first()
    .click();
  await expect(page.getByText("Eligibility · conflict")).toBeVisible();
});

test("Studio approves, previews, edits, reopens and deletes a local draft", async ({
  page,
}) => {
  test.skip(
    process.env.ROLEMATCH_REAL_MODEL !== "1",
    "requires installed offline encoder",
  );
  await page.setViewportSize({ width: 375, height: 780 });
  await createMatch(page, "Studio reliability");
  await page.locator("nav").getByText("Resume Studio").click();
  const picker = page.getByLabel("Saved match");
  await expect(picker).toContainText("Studio reliability");
  const value = await picker
    .locator("option")
    .filter({ hasText: "Studio reliability" })
    .first()
    .getAttribute("value");
  await picker.selectOption(value!);

  await expect(page.getByText("Eligibility · conflict")).toBeVisible();
  await expect(
    page
      .getByText(/Required|Preferred/)
      .filter({ hasText: "Terraform" })
      .first(),
  ).toBeVisible();
  await page.getByRole("checkbox", { name: /Approve Linux/ }).check();
  await page.getByRole("checkbox", { name: /Approve Python/ }).check();
  await page.getByRole("button", { name: "Preview selection" }).click();
  await page.getByRole("button", { name: "Create draft" }).click();
  await expect(page.getByLabel("Draft text")).toHaveValue(
    "Skills\nLinux\nPython",
  );
  await page.getByRole("button", { name: "Move item 2 up" }).click();
  await page.getByLabel("Edit item 1").fill("Python (own edit)");
  await expect(page.getByText("User edit · unvalidated").first()).toBeVisible();
  await page.getByRole("button", { name: "Save changes" }).click();
  await expect(page.getByText("Changes saved.")).toBeVisible();
  await page.reload();
  await picker.selectOption(value!);
  await page
    .getByRole("button", { name: /Open draft/ })
    .first()
    .click();
  await expect(page.getByLabel("Draft text")).toHaveValue(
    "Skills\nPython (own edit)\nLinux",
  );
  expect(
    await page.evaluate(() => document.documentElement.scrollWidth),
  ).toBeLessThanOrEqual(375);
  page.once("dialog", (dialog) => dialog.accept());
  await page.getByRole("button", { name: "Delete draft" }).click();
  await expect(page.getByText("Draft deleted.")).toBeVisible();
});
