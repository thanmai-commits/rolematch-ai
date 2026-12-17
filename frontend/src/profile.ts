export type Connection = { api: boolean; ready: boolean; version?: string };
export type Profile =
  { mode: "demo" } | { mode: "local"; check: () => Promise<Connection> };
