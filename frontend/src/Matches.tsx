import { useEffect, useState } from "react";
import { read, type Page, type Detail } from "./private";

type Citation = {
  reviewed?: boolean | null;
  text: string;
  locator: string;
  start: number;
  end: number;
  similarity?: number | null;
};
type Summary = {
  id: string;
  title: string;
  score: number | null;
  partial: boolean;
  historical: boolean;
  scoring_profile?: string;
  reference_date?: string;
  coverage: number;
  eligibility: string;
};
type Result = Summary & {
  warnings: string[];
  components: Record<string, number | null>;
  role_citations: Citation[];
  assessments: {
    kind: string;
    requirement: string;
    group?: string;
    state: string;
    source_span: string;
    citations: Citation[];
    candidates: Citation[];
    reviewed?: boolean;
  }[];
};
const score = (s: number | null) =>
  s === null ? "Unscored" : s.toFixed(1) + " / 100";
function Quotes({ items }: { items: Citation[] }) {
  return (
    <>
      {items.map((c, i) => (
        <blockquote key={i}>
          <small>
            {c.locator} · {c.start}–{c.end}
            {c.reviewed === false
              ? " · automatically extracted"
              : c.reviewed
                ? " · reviewed"
                : ""}
            {c.similarity != null && " · cosine " + c.similarity.toFixed(3)}
          </small>
          {c.text}
        </blockquote>
      ))}
    </>
  );
}
export function Report({ value: m }: { value: Result }) {
  return (
    <article className="panel inspection">
      <small>
        {m.historical ? "Historical" : "Current"} ·{" "}
        {m.partial ? "Partial · excluded from ranking" : "Comparable"}
      </small>
      <h2>{m.title}</h2>
      <small>
        {m.scoring_profile} · Experience through {m.reference_date}
      </small>
      <div className="flex flex-wrap gap-4 items-center">
        <strong>Relevance · {score(m.score)}</strong>
        <span>Coverage · {Math.round(m.coverage * 100)}%</span>
        <strong className={m.eligibility === "conflict" ? "danger" : ""}>
          Eligibility · {m.eligibility}
        </strong>
      </div>
      <div className="metrics">
        {Object.entries(m.components).map(([name, value]) => (
          <div key={name}>
            <small>{name}</small>
            <strong>
              {value === null ? "N/A" : (100 * value).toFixed(1) + "%"}
            </strong>
          </div>
        ))}
      </div>
      {m.warnings.map((w) => (
        <p key={w}>{w}</p>
      ))}
      {m.role_citations.length > 0 && (
        <details>
          <summary>Role evidence</summary>
          <Quotes items={m.role_citations} />
        </details>
      )}
      {m.assessments.map((a, i) => (
        <section key={i} className="batch">
          <small>
            {a.kind} · job characters {a.source_span}
            {a.reviewed === false ? " · unreviewed" : ""}
          </small>
          <strong>{a.requirement}</strong>
          <div>
            {a.group}{" "}
            <span className={"pill " + (a.state === "supported" ? "good" : "")}>
              {a.state}
            </span>
          </div>
          <Quotes items={a.citations} />
          {a.candidates.length > 0 && (
            <details>
              <summary>Related passages · similarity only</summary>
              <Quotes items={a.candidates} />
            </details>
          )}
        </section>
      ))}
    </article>
  );
}

async function library(path: string) {
  const rows: Page["items"] = [];
  let cursor: number | null = 0;
  while (cursor !== null) {
    const page: Page = await read(path + "?limit=100&cursor=" + cursor);
    rows.push(...page.items);
    cursor = page.next_cursor;
  }
  return rows;
}
export function Matches() {
  const [month, setMonth] = useState(new Date().toISOString().slice(0, 7));
  const [profiles, setProfiles] = useState<Page["items"]>([]);
  const [jobs, setJobs] = useState<Page["items"]>([]);
  const [version, setVersion] = useState("");
  const [resume, setResume] = useState<Detail>();
  const [selected, setSelected] = useState<string[]>([]);
  const [reports, setReports] = useState<Result[]>([]);
  const [saved, setSaved] = useState<Summary[]>([]);
  const [busy, setBusy] = useState("");
  const [error, setError] = useState("");
  async function run(fn: () => Promise<void>) {
    setBusy("Loading…");
    setError("");
    try {
      await fn();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Unavailable. Retry shortly.");
    } finally {
      setBusy("");
    }
  }
  async function loadVersion(id: string) {
    setReports([]);
    setSaved([]);
    setVersion(id);
    if (id) {
      setResume(await read<Detail>("versions/" + id));
      await refresh(id);
    }
  }
  async function refresh(id: string) {
    const result = await read<{ items: Summary[] }>(
      "matches?limit=100&version_id=" + id,
    );
    setSaved(result.items);
  }
  function init() {
    void run(async () => {
      const rows = await library("resumes");
      setProfiles(rows);
      setJobs(await library("jobs"));
      setSelected([]);
      await loadVersion(rows[0]?.current_id ?? "");
    });
  }
  useEffect(init, []);
  function match() {
    void run(async () => {
      setReports([]);
      for (const [i, job] of selected.entries()) {
        setBusy("Matching " + (i + 1) + " of " + selected.length + "…");
        const item = await read<Result>("matches", {
          version_id: version,
          revision_id: job,
          scoring_profile: "hybrid-v2",
          reference_date: month,
        });
        setReports((previous) => [...previous, item]);
      }
      await refresh(version);
    });
  }
  return (
    <div className="workspace">
      <p>
        Relevance measures documented fit. It cannot predict hiring outcomes.
        Review requirements and evidence before relying on scores.
      </p>
      <div role="status">{busy}</div>
      {error && (
        <div role="alert">
          {error}
          <button onClick={init}>Reconnect</button>
        </div>
      )}
      <fieldset disabled={!!busy}>
        <section className="panel mt-4">
          <h2>Compare local records</h2>
          {!profiles.length ? (
            <p>Add a resume in Resume Library first.</p>
          ) : (
            <>
              <label>
                Resume
                <select
                  value={
                    resume && "resume_id" in resume ? resume.resume_id : ""
                  }
                  onChange={(e) => {
                    const id = profiles.find(
                      (p) => p.id === e.target.value,
                    )!.current_id;
                    void run(() => loadVersion(id));
                  }}
                >
                  {profiles.map((p) => (
                    <option key={p.id} value={p.id}>
                      {p.label}
                    </option>
                  ))}
                </select>
              </label>
              <label>
                Resume version
                <select
                  value={version}
                  onChange={(e) => void run(() => loadVersion(e.target.value))}
                >
                  {resume?.history.map((h) => (
                    <option key={h.id} value={h.id}>
                      Version {h.sequence}
                    </option>
                  ))}
                </select>
              </label>
              {resume && "evidence" in resume && (
                <small>
                  {
                    resume.evidence.filter((s) => s.review_state === "reviewed")
                      .length
                  }{" "}
                  of {resume.evidence.length} evidence spans reviewed
                </small>
              )}
              <label>
                Experience through
                <input
                  type="month"
                  min="1900-01"
                  max={new Date().toISOString().slice(0, 7)}
                  value={month}
                  onChange={(e) => setMonth(e.target.value)}
                />
              </label>
              <h3>Jobs · select up to 5</h3>
              {!jobs.length && <p>Import a listing in Job Inbox first.</p>}
              <div className="choices">
                {jobs.map((j) => (
                  <label key={j.id}>
                    <input
                      type="checkbox"
                      checked={selected.includes(j.current_id)}
                      disabled={
                        selected.length >= 5 && !selected.includes(j.current_id)
                      }
                      onChange={(e) =>
                        setSelected(
                          e.target.checked
                            ? [...selected, j.current_id]
                            : selected.filter((id) => id !== j.current_id),
                        )
                      }
                    />
                    {j.label} · {j.company ?? "Unknown company"} · v{j.sequence}
                  </label>
                ))}
              </div>
              <button
                className="primary"
                disabled={!version || !selected.length || !month}
                onClick={match}
              >
                Run matching
              </button>
            </>
          )}
        </section>
        {reports.map((m) => (
          <Report key={m.id} value={m} />
        ))}
        {saved.length > 0 && (
          <section className="panel">
            <h2>Saved for this version</h2>
            {["Current ranking", "Partial results", "Historical results"].map(
              (group, index) => {
                const list = saved.filter(
                  (m) => (m.historical ? 2 : m.partial ? 1 : 0) === index,
                );
                return list.length ? (
                  <div key={group}>
                    <h3>{group}</h3>
                    {list.map((m) => (
                      <button
                        key={m.id}
                        className="entry"
                        onClick={() =>
                          run(async () =>
                            setReports([await read<Result>("matches/" + m.id)]),
                          )
                        }
                      >
                        Open saved · {m.title} · {m.scoring_profile} ·{" "}
                        {m.reference_date} · {score(m.score)} · Eligibility{" "}
                        {m.eligibility}
                      </button>
                    ))}
                  </div>
                ) : null;
              },
            )}
          </section>
        )}
      </fieldset>
    </div>
  );
}
