import { useState, useEffect, useRef } from "react";
import {
  Layers,
  LayoutGrid,
  Files,
  Inbox,
  ScanSearch,
  PenLine,
  Columns3,
  Settings,
  ShieldCheck,
  RefreshCw,
  Server,
  Database,
  Monitor,
  ChevronRight,
} from "lucide-react";
import type { Profile, Connection } from "./profile";

const pages = [
  [
    "dashboard",
    "Dashboard",
    LayoutGrid,
    "Compare roles and decide where to spend your time.",
  ],
  [
    "resumes",
    "Resume Library",
    Files,
    "Check each excerpt against the source before matching.",
  ],
  [
    "jobs",
    "Job Inbox",
    Inbox,
    "Review the skills and qualifications each role asks for.",
  ],
  [
    "matches",
    "Match Details",
    ScanSearch,
    "Trace each result to the evidence behind it.",
  ],
  [
    "studio",
    "Resume Studio",
    PenLine,
    "Choose supported claims for a tailored draft.",
  ],
  [
    "tracker",
    "Application Tracker",
    Columns3,
    "Follow each application from shortlist to outcome.",
  ],
  ["settings", "Settings", Settings, "Review privacy and workspace settings."],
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
  const previous = useRef(location.hash);
  const [hash, setHash] = useState(location.hash);
  useEffect(() => {
    const update = () => setHash(location.hash);
    window.addEventListener("hashchange", update);
    return () => window.removeEventListener("hashchange", update);
  }, []);
  const [id, title, , description] =
    pages.find(([key]) => hash.split("/")[0] === "#" + key) ?? pages[0];
  const home = id === "dashboard",
    local = profile.mode === "local";
  useEffect(() => {
    document.title = title + " · RoleMatch AI";
    if (previous.current !== hash)
      document.querySelector("h1")?.focus({ preventScroll: true });
    previous.current = hash;
    function revealPage() {
      const current = document.querySelector<HTMLElement>("nav [aria-current]");
      const nav = current?.parentElement;
      if (nav && nav.scrollWidth > nav.clientWidth)
        nav.scrollLeft =
          current.offsetLeft - (nav.clientWidth - current.offsetWidth) / 2;
    }
    revealPage();
    window.addEventListener("resize", revealPage);
    if (document.scrollingElement) document.scrollingElement.scrollTop = 0;
    return () => window.removeEventListener("resize", revealPage);
  }, [hash, title]);
  return (
    <div className="shell">
      <button
        className="skip"
        onClick={() => document.querySelector("h1")?.focus()}
      >
        Skip to workspace
      </button>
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
            {local ? "Local mode" : "Synthetic demo — Precomputed results"}
          </b>
        </header>
        <main>
          <h1 tabIndex={-1}>{title}</h1>
          <p className="subtitle">{description}</p>
          <profile.Workspace key={hash} view={id} />
          {local && (home || id === "settings") && (
            <StatusPanel profile={profile} />
          )}
        </main>
      </div>
    </div>
  );
}
