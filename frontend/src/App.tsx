import { useState, useEffect } from "react";
import {
  Layers,
  LayoutGrid,
  Files,
  Inbox,
  ScanSearch,
  PenLine,
  Columns3,
  Settings,
  ArrowUpRight,
  ShieldCheck,
  RefreshCw,
  Server,
  Database,
  Monitor,
  ChevronRight,
} from "lucide-react";
import type { Profile, Connection } from "./profile";

const pages = [
  ["dashboard", "Dashboard", LayoutGrid, "Your job search workspace"],
  [
    "resumes",
    "Resume Library",
    Files,
    "This demo cannot upload or access private resumes.",
  ],
  [
    "jobs",
    "Job Inbox",
    Inbox,
    "This demo cannot import or access private job listings.",
  ],
  [
    "matches",
    "Match Details",
    ScanSearch,
    "Live matching is available in the local app only.",
  ],
  [
    "studio",
    "Resume Studio",
    PenLine,
    "Open the local app to select evidence and save drafts.",
  ],
  [
    "tracker",
    "Application Tracker",
    Columns3,
    "Track applications and status changes in Phase 5.",
  ],
  ["settings", "Settings", Settings, "Local configuration"],
] as const;

function StatusPanel({ profile }: { profile: Profile }) {
  const [result, setResult] = useState<Connection>();
  const [attempt, setAttempt] = useState(0);
  useEffect(() => {
    let active = true;
    if (profile.mode === "local")
      void profile.check().then((x) => {
        if (active) setResult(x);
      });
    return () => {
      active = false;
    };
  }, [attempt, profile]);
  if (profile.mode === "demo")
    return (
      <section className="panel">
        Synthetic demo · Precomputed results are planned for Phase 8. Private
        services are disabled.
      </section>
    );
  return (
    <>
      <div className="flex items-center justify-between">
        <h2>System status</h2>
        <button
          disabled={!result}
          onClick={() => {
            setResult(undefined);
            setAttempt((n) => n + 1);
          }}
        >
          <RefreshCw size={15} className={!result ? "animate-spin" : ""} />
          Check again
        </button>
      </div>
      <section className="panel" aria-live="polite">
        {(
          [
            [Server, "Backend API", result?.api, "Connected"],
            [Database, "Database readiness", result?.ready, "Ready"],
          ] as const
        ).map(([Icon, label, ok, success]) => (
          <div key={label} className="line">
            <Icon size={19} />
            <strong>{label}</strong>
            <span
              className={
                "pill " + (ok === undefined ? "" : ok ? "good" : "bad")
              }
            >
              {ok === undefined ? "Checking…" : ok ? success : "Unavailable"}
            </span>
          </div>
        ))}
        {result && !result.ready && (
          <p className="p-4">
            {result.api
              ? "Check your database migrations and retry."
              : "Start the local API and check again."}
          </p>
        )}
      </section>
      {result?.version && <small>API v{result.version}</small>}
    </>
  );
}

export function App({ profile }: { profile: Profile }) {
  const [hash, setHash] = useState(location.hash);
  useEffect(() => {
    const update = () => setHash(location.hash);
    window.addEventListener("hashchange", update);
    return () => window.removeEventListener("hashchange", update);
  }, []);
  const [id, title, Icon, description] =
    pages.find(([key]) => hash === "#" + key) ?? pages[0];
  const home = id === "dashboard",
    local = profile.mode === "local";
  return (
    <div className="shell">
      <aside>
        <div className="brand">
          <Layers size={30} />
          RoleMatch <span>AI</span>
        </div>
        <nav aria-label="Workspace">
          {pages.map(([key, name, Symbol]) => (
            <a
              key={key}
              href={"#" + key}
              aria-current={key === id ? "page" : undefined}
            >
              <Symbol size={18} />
              {name}
            </a>
          ))}
        </nav>
        <footer>
          <ShieldCheck size={18} />
          {local ? "Private workspace" : "Synthetic demo"}
        </footer>
      </aside>
      <div className="min-w-0">
        <header>
          <span>Workspace</span>
          <ChevronRight size={14} />
          {title}
          <b>
            <Monitor size={16} />
            {local ? "Local mode" : "Synthetic demo"}
          </b>
        </header>
        <main>
          <h1>{title}</h1>
          {home ? (
            <>
              <section className="hero">
                <div>
                  <span className="tag">PHASE 04</span>
                  <h2>{local ? "Your local workspace" : "Synthetic demo"}</h2>
                  <p>
                    {local
                      ? "Upload a resume or save a job description to review the extracted evidence."
                      : "This preview is isolated from the local app. Sample results are not available yet."}
                  </p>
                </div>
                <svg viewBox="0 0 240 160" width="240" aria-hidden="true">
                  <circle cx="121" cy="80" r="77" fill="#c2e9de" />
                  <g transform="translate(52 20) rotate(-12 48 58)">
                    <rect width="90" height="116" rx="10" fill="#22837b" />
                    <path
                      d="M16 25h42M16 40h58M16 55h58"
                      stroke="#99d7c5"
                      strokeWidth="5"
                    />
                  </g>
                  <g transform="translate(94 15) rotate(9 48 60)">
                    <rect
                      width="98"
                      height="125"
                      rx="10"
                      fill="white"
                      stroke="#205651"
                      strokeWidth="2"
                    />
                    <circle cx="25" cy="28" r="11" fill="#eba545" />
                    <path
                      d="M44 24h34M44 33h21M16 54h65M16 67h45M16 80h60M16 93h50"
                      stroke="#8cb4ad"
                      strokeWidth="5"
                      strokeLinecap="round"
                    />
                  </g>
                  <circle cx="180" cy="116" r="24" fill="#143e40" />
                  <path
                    d="M169 116l8 8 14-16"
                    fill="none"
                    stroke="white"
                    strokeWidth="4"
                  />
                </svg>
              </section>
              <h2>Workspace</h2>
              <div className="grid sm:grid-cols-2 gap-4">
                {pages.slice(1, 3).map(([key, name, Symbol]) => (
                  <a key={key} className="card" href={"#" + key}>
                    <Symbol />
                    <strong>{name}</strong>
                    <ArrowUpRight size={18} />
                  </a>
                ))}
              </div>
            </>
          ) : profile.mode === "local" &&
            ["resumes", "jobs", "settings", "matches", "studio"].includes(
              id,
            ) ? (
            <profile.Workspace key={id} view={id} />
          ) : id !== "settings" ? (
            <section className="panel p-8">
              <Icon className="mb-4" />
              <h2>
                {!local && ["resumes", "jobs", "studio"].includes(id)
                  ? "Available in the local app only"
                  : "Coming soon"}
              </h2>
              <p>{description}</p>
            </section>
          ) : (
            <p className="mb-6">External AI providers are disabled.</p>
          )}
          {(home || id === "settings") && <StatusPanel profile={profile} />}
        </main>
      </div>
    </div>
  );
}
