import { defineConfig } from "@playwright/test";
export default defineConfig({
  testMatch: "packaged.spec.ts",
  use: { channel: process.env.GITHUB_ACTIONS ? "chromium" : "chrome" },
});
