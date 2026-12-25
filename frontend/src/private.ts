type HistoryEntry = { id: string; sequence: number; created_at: string };
export type Page = {
  items: {
    id: string;
    label: string;
    company?: string;
    current_id: string;
    sequence: number;
  }[];
  next_cursor: number | null;
};
export type Detail = { history: HistoryEntry[]; sequence: number } & (
  | {
      label: string;
      resume_id: string;
      version_id: string;
      extracted_text: string;
      evidence: {
        id: string;
        text: string;
        section: string;
        locator: string;
        review_state: string;
      }[];
    }
  | {
      title: string;
      job_id: string;
      revision_id: string;
      company?: string;
      location?: string;
      source_url?: string;
      external_id?: string;
      description: string;
      requirements: {
        id: string;
        kind: string;
        concept: string;
        source_span: string;
      }[];
    }
);
export type Result = {
  index: number;
  status: string;
  job_id?: string;
  error?: string;
};

let session: Promise<string> | undefined;
async function start(): Promise<string> {
  const response = await fetch("/api/v1/session", {
    method: "POST",
    headers: { "X-RoleMatch": "local" },
    signal: AbortSignal.timeout(5000),
  });
  if (!response.ok) throw Error("Unable to establish local session.");
  return (await response.json()).token;
}
async function request(path: string, method: string, body?: FormData | object) {
  const headers = new Headers();
  try {
    session ??= start();
    headers.set("X-Session", await session);
  } catch {
    session = undefined;
    throw Error("Check the local API and retry.");
  }
  if (method === "DELETE") headers.set("X-Confirm", path);
  const form = body instanceof FormData;
  if (body && !form) headers.set("Content-Type", "application/json");
  const response = await fetch("/api/v1/" + path, {
    method,
    headers,
    body: form ? body : JSON.stringify(body),
    signal: AbortSignal.timeout(30000),
    cache: "no-store",
  });
  if (!response.ok) {
    if (response.status === 403) {
      session = undefined;
      throw Error(
        "Session or approval expired or denied. Reconnect and preview again.",
      );
    }
    const error = await response.json().catch(() => null);
    throw Error(error?.message ?? "Check the local API and retry.");
  }
  return response;
}
export async function read<T>(
  path: string,
  body?: FormData | object,
): Promise<T> {
  return (await request(path, body ? "POST" : "GET", body)).json();
}
export async function patch<T>(path: string, body: object): Promise<T> {
  return (await request(path, "PATCH", body)).json();
}
export async function remove(path: string) {
  await request(path, "DELETE");
}
export async function download() {
  const blob = await (await request("export", "GET")).blob();
  const link = document.createElement("a");
  link.href = URL.createObjectURL(blob);
  link.download = "rolematch-private.json";
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 10000);
}
