import { defineConfig } from "vitest/config";
import tailwind from "@tailwindcss/vite";
import { resolve } from "node:path";

export default defineConfig(({ mode }) => {
  const demo = mode === "demo";
  if (!["development", "production", "test", "demo"].includes(mode))
    throw Error("Unknown profile");
  return {
    publicDir: demo ? false : "public",
    plugins: [tailwind()],
    resolve: {
      alias: { "@profile": resolve("src", demo ? "demo.ts" : "local.ts") },
    },
    server: {
      host: "127.0.0.1",
      strictPort: true,
      headers: {
        "Content-Security-Policy":
          "default-src 'self'; style-src 'self' 'unsafe-inline'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'",
        "Referrer-Policy": "no-referrer",
        "X-Content-Type-Options": "nosniff",
      },
      cors: false,
      proxy: demo ? undefined : { "/api/v1": "http://127.0.0.1:8000" },
    },
    preview: {
      proxy: {},
      headers: {
        "X-Content-Type-Options": "nosniff",
        "Referrer-Policy": "no-referrer",
        "Content-Security-Policy":
          "default-src 'self'; connect-src 'none'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'",
      },
    },
    build: { outDir: demo ? "dist-demo" : "dist" },
    test: { environment: "jsdom", include: ["src/**/*.test.tsx"] },
  };
});
