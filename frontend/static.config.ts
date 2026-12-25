import { defineConfig } from "@playwright/test";
export default defineConfig({
  testMatch: "static.spec.ts",
  use: { channel: process.env.GITHUB_ACTIONS ? "chromium" : "chrome" },
  webServer: {
    command:
      "node_modules/.bin/vite preview --mode demo --host 127.0.0.1 --strictPort",
    url: "http://127.0.0.1:4173",
  },
});
