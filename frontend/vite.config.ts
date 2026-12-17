import { defineConfig } from "vitest/config";
import tailwind from "@tailwindcss/vite";
import { resolve } from "node:path";

export default defineConfig(({ mode }) => {
  const demo = mode === "demo";
  if (!["development", "production", "test", "demo"].includes(mode))
    throw Error("Unknown profile");
  return {
    plugins: [tailwind()],
    resolve: {
      alias: { "@profile": resolve("src", demo ? "demo.ts" : "local.ts") },
    },
    server: {
      host: "127.0.0.1",
      strictPort: true,
      cors: false,
      proxy: demo ? undefined : { "/api/v1": "http://127.0.0.1:8000" },
    },
    build: { outDir: demo ? "dist-demo" : "dist" },
    test: { environment: "jsdom", include: ["src/**/*.test.tsx"] },
  };
});
