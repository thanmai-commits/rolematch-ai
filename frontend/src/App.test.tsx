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
    url.endsWith("dashboard")
      ? Response.json({ counts: {}, recent: [] })
      : url.endsWith("versions")
        ? Response.json({ items: [], next_cursor: null })
        : Response.json({
            status: url.endsWith("ready") ? "ready" : "ok",
            version: "0.1.0",
          }),
  );
  vi.stubGlobal("fetch", fetcher);
  await act(async () => root.render(<App profile={profile} />));
  expect(el.querySelectorAll("nav a")).toHaveLength(7);
  expect(el.textContent).toContain("Connected");
  expect(fetcher.mock.calls.map(([url]) => url)).toEqual(
    expect.arrayContaining([
      "/api/v1/health",
      "/api/v1/ready",
      "/api/v1/dashboard",
      "/api/v1/versions",
    ]),
  );
  expect(el.textContent).toContain("Start with your resume");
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

it("keeps session tokens out of URLs and does not replay failed writes", async () => {
  vi.resetModules();
  const { read } = await import("./private");
  const fetcher = vi
    .fn()
    .mockResolvedValueOnce(Response.json({ token: "mock-token" }))
    .mockResolvedValueOnce(new Response(null, { status: 403 }))
    .mockResolvedValueOnce(Response.json({ token: "new-token" }))
    .mockResolvedValueOnce(Response.json({ items: [] }));
  vi.stubGlobal("fetch", fetcher);
  await expect(
    read("jobs/import", [{ title: "Example", description: "Synthetic" }]),
  ).rejects.toThrow(/expired/);
  expect(fetcher).toHaveBeenCalledTimes(2);
  expect(fetcher.mock.calls[1][1].headers.get("X-Session")).toBe("mock-token");
  expect(await read("jobs")).toEqual({ items: [] });
  expect(fetcher.mock.calls.map(([url]) => url)).toEqual([
    "/api/v1/session",
    "/api/v1/jobs/import",
    "/api/v1/session",
    "/api/v1/jobs",
  ]);
});

it("separates partial reports and renders historical evidence as text", async () => {
  const { Report } = await import("./Matches");
  const root = createRoot(el);
  await act(async () =>
    root.render(
      <Report
        value={{
          id: "test",
          title: "SRE",
          historical: true,
          partial: true,
          score: null,
          coverage: 0,
          eligibility: "unknown",
          role_citations: [],
          warnings: [],
          components: { role: null },
          assessments: [
            {
              requirement: "Linux",
              state: "missing",
              kind: "required",
              source_span: "0:5",
              citations: [],
              candidates: [
                {
                  text: "<img>",
                  locator: "line 1",
                  start: 0,
                  end: 5,
                  similarity: 0.2,
                },
              ],
            },
          ],
        }}
      />,
    ),
  );
  expect(el.textContent).toContain("Historical");
  expect(el.textContent).toContain("Partial");
  expect(el.textContent).toContain("<img>");
  expect(el.querySelector("img")).toBeNull();
  await act(() => root.unmount());
});

it("renders source wording and keeps unvalidated edits out of the original", async () => {
  const { plainText } = await import("./Studio");
  const blocks = [
    {
      id: "a",
      section: "skills",
      spans: [{ id: "a", text: "Linux", locator: "line 1", start: 0, end: 5 }],
    },
  ];
  expect(plainText(blocks, {})).toBe("Skills\nLinux");
  expect(plainText(blocks, { a: "Own text" })).toBe("Skills\nOwn text");
  expect(blocks[0].spans[0].text).toBe("Linux");
});

it("rejects missing or invalid static examples before showing scores", async () => {
  const { validSnapshot } = await import("./Showcase");
  const { default: source } = await import("./showcase.json");
  expect(validSnapshot(source)).toBe(true);
  expect(validSnapshot({})).toBe(false);
  const copy = structuredClone(source);
  copy.scenarios[0].rows[0].score = 101;
  expect(validSnapshot(copy)).toBe(false);
  copy.scenarios[0].rows = [];
  expect(validSnapshot(copy)).toBe(false);
});
