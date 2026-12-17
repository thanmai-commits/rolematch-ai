export type Connection = { api: boolean; ready: boolean; version?: string };
export type Profile =
  | { mode: "demo" }
  | {
      mode: "local";
      Workspace: import("react").ComponentType<{ view: string }>;
      check: () => Promise<Connection>;
    };
