import { expect, it, vi, afterEach } from "vitest";
import { act } from "react";
import { createRoot } from "react-dom/client";
import { App } from "./App";
import { profile } from "./local";
import { profile as demo } from "./demo";

Object.assign(globalThis, { IS_REACT_ACT_ENVIRONMENT: true });
const el = document.createElement("div");
afterEach(() => vi.unstubAllGlobals());
it("renders the workspace, checks both endpoints and shows readiness", async () => {
  const root = createRoot(el);
  const fetcher = vi.fn(async (url: string) =>
    Response.json({
      status: url.endsWith("ready") ? "ready" : "ok",
      version: "0.1.0",
    }),
  );
  vi.stubGlobal("fetch", fetcher);
  await act(async () => root.render(<App profile={profile} />));
  expect(el.querySelectorAll("nav a")).toHaveLength(7);
  expect(el.textContent).toContain("Connected");
  expect(fetcher.mock.calls.map(([url]) => url)).toEqual([
    "/api/v1/health",
    "/api/v1/ready",
  ]);
  await act(() => root.unmount());
});
it("shows loading then reports failure", async () => {
  const root = createRoot(el);
  const pending = Promise.withResolvers<Response>();
  vi.stubGlobal("fetch", () => pending.promise);
  await act(async () => root.render(<App profile={profile} />));
  expect(el.textContent).toContain("Checking");
  await act(async () => pending.reject());
  expect(el.textContent).toContain("Unavailable");
  await act(() => root.unmount());
});
it("isolates demo", async () => {
  const root = createRoot(el);
  const spy = vi.fn();
  vi.stubGlobal("fetch", spy);
  await act(async () => root.render(<App profile={demo} />));
  expect(spy).not.toHaveBeenCalled();
  expect(el.textContent).toContain("Synthetic demo");
  await act(() => root.unmount());
});
