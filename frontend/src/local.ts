import { Workspace } from "./Workspace";
import type { Profile } from "./profile";
async function probe(path: "health" | "ready") {
  try {
    const res = await fetch("/api/v1/" + path, {
      signal: AbortSignal.timeout(4000),
      cache: "no-store",
    });
    if (!res.ok) return;
    const data: unknown = await res.json();
    if (
      data &&
      typeof data === "object" &&
      "status" in data &&
      data.status === (path === "health" ? "ok" : "ready") &&
      "version" in data &&
      typeof data.version === "string"
    )
      return data.version;
  } catch {
    return;
  }
}
export const profile: Profile = {
  mode: "local",
  Workspace,
  async check() {
    const [version, ready] = await Promise.all([
      probe("health"),
      probe("ready"),
    ]);
    return {
      api: Boolean(version),
      ready: Boolean(version && ready === version),
      version,
    };
  },
};
