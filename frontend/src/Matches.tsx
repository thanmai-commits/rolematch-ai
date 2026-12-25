import { useEffect, useState } from "react";
import { read, type Page, type Detail } from "./private";

import { Report, score, type Result, type Summary } from "./Report";
export { Report } from "./Report";
import { selection } from "./selection";
import { usePages } from "./usePages";
export function Matches({ target, job }: { target?: string; job?: string }) {
  const [month, setMonth] = useState(new Date().toISOString().slice(0, 7));
  const resumes = usePages<Page["items"][number]>();
  const inbox = usePages<Page["items"][number]>();
  const profiles = resumes.items;
  const jobs = inbox.items;
  const [version, setVersion] = useState("");
  const [resume, setResume] = useState<Detail>();
  const [selected, setSelected] = useState<string[]>([]);
  const [reports, setReports] = useState<Result[]>([]);
  const history = usePages<Summary>();
  const saved = history.items;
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
    history.clear();
    setVersion(id);
    if (selection.version !== id) {
      selection.offset = 0;
      selection.filters = "";
    }
    selection.version = id;
    if (id) {
      const detail = await read<Detail>("versions/" + id);
      setResume(detail);
      if ("resume_id" in detail)
        resumes.pin({
          id: detail.resume_id,
          label: detail.label,
          current_id: detail.history[0].id,
          sequence: detail.history[0].sequence,
        });
      await refresh(id);
    }
  }
  async function refresh(id: string) {
    await history.load("matches?version_id=" + id);
  }
  function init() {
    void run(async () => {
      const rows = await resumes.load("resumes");
      await inbox.load("jobs");
      if (job) {
        const detail = await read<Detail>("jobs/" + job);
        if ("job_id" in detail) {
          inbox.pin({
            id: job,
            label: detail.title,
            current_id: detail.revision_id,
            sequence: detail.sequence,
            company: detail.company,
          });
          setSelected([detail.revision_id]);
        }
      } else setSelected([]);
      const report = target
        ? await read<Result>("matches/" + target)
        : undefined;
      await loadVersion(
        report?.version_id || selection.version || rows[0]?.current_id || "",
      );
      if (report) setReports([report]);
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
              {resumes.more && (
                <button
                  onClick={() =>
                    run(async () => {
                      await resumes.load("resumes", true);
                    })
                  }
                >
                  Load more resumes
                </button>
              )}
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
              {inbox.more && (
                <button
                  onClick={() =>
                    run(async () => {
                      await inbox.load("jobs", true);
                    })
                  }
                >
                  Load more jobs
                </button>
              )}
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
          <div key={m.id}>
            <div className="actions related">
              <a href="#dashboard">Compare roles</a>
              <a href={"#jobs/" + m.job_id + "/" + m.revision_id}>Review job</a>
              <a href={"#tracker/" + m.job_id}>Shortlist or track</a>
              <a href={"#studio/" + m.id}>Open Studio</a>
            </div>
            <Report value={m} />
          </div>
        ))}
        {saved.length > 0 && (
          <section className="panel">
            <h2>Saved for this version</h2>
            {["Current ranking", "Partial results", "Historical results"].map(
              (group, index) => {
                const list = saved.filter(
                  (m) =>
                    (m.historical ||
                    m.reference_date !== new Date().toISOString().slice(0, 7)
                      ? 2
                      : m.partial
                        ? 1
                        : 0) === index,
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
            {history.more && (
              <button
                onClick={() =>
                  run(async () => {
                    await history.load("matches?version_id=" + version, true);
                  })
                }
              >
                Load more reports
              </button>
            )}
          </section>
        )}
      </fieldset>
    </div>
  );
}
