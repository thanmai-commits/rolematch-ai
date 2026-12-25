export type Connection = { api: boolean; ready: boolean; version?: string };
export type Profile =
  | { mode: "demo"; Workspace: import("react").ComponentType<{ view: string }> }
  | {
      mode: "local";
      Workspace: import("react").ComponentType<{ view: string }>;
      check: () => Promise<Connection>;
    };
