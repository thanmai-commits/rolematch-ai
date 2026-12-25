import { defineConfig } from "@playwright/test";
export default defineConfig({
  testMatch: "foundation.spec.ts",
  use: { channel: process.env.GITHUB_ACTIONS ? "chromium" : "chrome" },
  webServer: [
    {
      command:
        "cd ../backend && ROLEMATCH_DATA_DIR=$(mktemp -d) && export ROLEMATCH_DATA_DIR && .venv/bin/alembic upgrade head && exec .venv/bin/uvicorn rolematch.main:create_app --factory --host 127.0.0.1 --no-access-log --no-proxy-headers",
      url: "http://127.0.0.1:8000/api/v1/ready",
    },
    { command: "npm run dev", url: "http://127.0.0.1:5173" },
    {
      command:
        "node_modules/.bin/vite preview --mode demo --host 127.0.0.1 --strictPort",
      url: "http://127.0.0.1:4173",
    },
  ],
});
