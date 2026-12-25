import { useState } from "react";
import snapshot from "./showcase.json";
import { Report } from "./Report";
import { Insights } from "./Insights";
import { ArrowRight } from "lucide-react";

// This guard catches incomplete builds. Full content parity is checked offline.
export function validSnapshot(value: unknown): boolean {
  try {
    const data = value as typeof snapshot;
    return (
      data.schema_version === 1 &&
      data.scenarios.length === 2 &&
      data.scenarios.every(
        (s) =>
          s.rows.length === 3 &&
          s.rows.every(
            (r) =>
              Number.isFinite(r.score) &&
              r.score >= 0 &&
              r.score <= 100 &&
              r.coverage >= 0 &&
              r.coverage <= 1 &&
              r.scoring_profile === data.scoring_profile &&
              r.draft.length > 0 &&
              r.history.length > 0 &&
              r.assessments.length > 0 &&
              r.draft.every((b) =>
                b.spans.every((x) => s.resume.slice(x.start, x.end) === x.text),
              ),
          ),
      )
    );
  } catch {
    return false;
  }
}
const repository = "https://github.com/thanmai-commits/rolematch-ai";
// In-memory navigation only. This module has no transport or storage capability.
let profile = 0;
let job = 0;
export function Showcase({ view }: { view: string }) {
  const [index, setIndex] = useState(profile);
  const [selected, setSelected] = useState(job);
  const [sort, setSort] = useState("score");
  const [filter, setFilter] = useState("");
  if (!validSnapshot(snapshot))
    return (
      <section className="panel" role="alert">
        Example data is incomplete. Reload the verified static build.
      </section>
    );
  const sample = snapshot.scenarios[index];
  const row = sample.rows[selected];
  const rows = sample.rows
    .filter((x) => !filter || x.history.at(-1)?.status === filter)
    .sort((a, b) =>
      sort === "score" ? b.score - a.score : a.title.localeCompare(b.title),
    );
  const missing = new Map<
    string,
    { skill: string; kind: string; count: number }
  >();
  for (const job of rows) {
    const seen = new Set<string>();
    for (const a of job.assessments) {
      if (
        !a.reviewed ||
        !a.group ||
        a.state !== "missing" ||
        !["required", "preferred"].includes(a.kind)
      )
        continue;
      const key = a.kind + " " + a.group;
      if (seen.has(key)) continue;
      seen.add(key);
      missing.set(key, {
        skill: a.group,
        kind: a.kind,
        count: (missing.get(key)?.count ?? 0) + 1,
      });
    }
  }
  return (
    <div className="workspace showcase">
      <div className="panel demo-select">
        <label>
          Fictional resume
          <select
            value={index}
            onChange={(e) => setIndex((profile = Number(e.target.value)))}
          >
            {snapshot.scenarios.map((s, i) => (
              <option key={s.label} value={i}>
                {s.label}
              </option>
            ))}
          </select>
        </label>
        {view === "dashboard" ? (
          <>
            <label>
              Stage
              <select
                value={filter}
                onChange={(e) => setFilter(e.target.value)}
              >
                <option value="">All stages</option>
                {sample.rows.map((x) => (
                  <option key={x.title}>{x.history.at(-1)?.status}</option>
                ))}
              </select>
            </label>
            <label>
              Sort by
              <select value={sort} onChange={(e) => setSort(e.target.value)}>
                <option value="score">Relevance</option>
                <option value="title">Job title</option>
              </select>
            </label>
          </>
        ) : (
          <label>
            Fictional role
            <select
              value={selected}
              onChange={(e) => setSelected((job = Number(e.target.value)))}
            >
              {sample.rows.map((x, i) => (
                <option key={x.title} value={i}>
                  {x.title}
                </option>
              ))}
            </select>
          </label>
        )}
      </div>
      {view === "dashboard" && (
        <>
          <section className="panel">
            <h2>Opportunities</h2>
            <p>
              Switch resumes to see how the ranking changes. Relevance measures
              documented fit and cannot predict hiring.
            </p>
            <div className="actions related">
              <a
                href="#matches"
                onClick={() => {
                  job = sample.rows.indexOf(rows[0]);
                }}
              >
                Explore the top result
              </a>
              <a href="#settings">Engineering evidence</a>
            </div>
            {rows.map((x) => (
              <a
                className="demo-row batch"
                key={x.title}
                href="#matches"
                onClick={() => {
                  job = sample.rows.indexOf(x);
                }}
              >
                <div>
                  <strong>{x.title}</strong>
                  <p>
                    {x.company} · {x.history.at(-1)?.status}
                  </p>
                </div>
                <div>
                  <strong>{x.score.toFixed(1)} / 100</strong>
                  <p>
                    {Math.round(x.coverage * 100)}% coverage · Eligibility{" "}
                    {x.eligibility}
                  </p>
                </div>
                <ArrowRight size={20} />
              </a>
            ))}
          </section>
          <Insights
            gaps={{
              analyzed: rows.length,
              items: [...missing.values()].sort((a, b) => b.count - a.count),
            }}
          />
        </>
      )}
      {view === "resumes" && (
        <section className="panel">
          <h2>{sample.label}</h2>
          <p>Reviewed source text</p>
          <blockquote>{sample.resume}</blockquote>
          <a href="#jobs">Review a job</a>
        </section>
      )}
      {view === "jobs" && (
        <section className="panel">
          <h2>{row.title}</h2>
          <p>{row.company} · Reviewed requirements</p>
          <blockquote>{row.description}</blockquote>
          <a href="#matches">Inspect the match</a>
        </section>
      )}
      {view === "matches" && (
        <>
          <div className="actions related">
            <a href="#jobs">View job</a>
            <a href="#studio">Open Studio</a>
          </div>
          <Report value={row} />
          <p>
            Weights ·{" "}
            {Object.entries(snapshot.weights)
              .map(([k, v]) => k + " " + v + "%")
              .join(" · ")}
            . Only available components contribute.
          </p>
        </>
      )}
      {view === "studio" && (
        <section className="panel">
          <h2>Sample draft · {row.title}</h2>
          <p>
            The offline template kept the original wording. Expand a passage to
            see its source.
          </p>
          <details>
            <summary>Original resume</summary>
            <blockquote>{sample.resume}</blockquote>
          </details>
          <p>
            Missing requirements stay out of the draft. Check the match to see
            which skills need evidence.
          </p>
          {row.draft.map((b) => (
            <div key={b.id} className="batch">
              <strong className="capitalize">{b.section}</strong>
              {b.spans.map((s) => (
                <div key={s.id}>{s.text}</div>
              ))}
              <details>
                <summary>Inspect source</summary>
                {b.spans.map((s) => (
                  <blockquote key={s.id}>
                    {s.locator} · {s.start}–{s.end} · {s.text}
                  </blockquote>
                ))}
                {b.supports.join(" · ")}
              </details>
            </div>
          ))}
          <div className="actions related">
            <a href="#matches">View evidence</a>
            <a href="#tracker">Application history</a>
            <a href="#settings">Engineering evidence</a>
          </div>
        </section>
      )}
      {view === "tracker" && (
        <section className="panel">
          <h2>{row.title}</h2>
          <p>{row.company} · Fictional history</p>
          <ol>
            {row.history.map((h) => (
              <li key={h.status} className="split batch">
                <strong>{h.status}</strong>
                {h.date}
              </li>
            ))}
          </ol>
          <div className="actions related">
            <a href="#studio">View sample draft</a>
            <a href="#dashboard">Compare roles</a>
          </div>
        </section>
      )}
      {view === "settings" && (
        <section className="panel">
          <h2>Read-only showcase</h2>
          <p>
            All examples are fictional. Uploads, live matching, generation and
            storage are disabled. Reload to reset your choices.
          </p>
          <h3>How it works</h3>
          <p>
            The private app uses React, FastAPI and SQLite. MiniLM finds related
            passages locally. Explicit rules check qualifications separately.
            This page shows six saved comparisons from two fictional resumes and
            three jobs.
          </p>
          <p className="mt-3">
            The Phase 5 checkpoint passed 126 backend tests, six component tests
            and seven Chrome checks on Apple Silicon. The ranking labels were
            AI-authored. Human validation is pending.
          </p>
          <div className="actions related">
            <a href={repository} rel="noreferrer">
              Source repository
            </a>
            <a href={repository + "#local-setup"} rel="noreferrer">
              Installation guide
            </a>
            <a
              href={repository + "/blob/main/docs/ARCHITECTURE.md"}
              rel="noreferrer"
            >
              Architecture
            </a>
            <a
              href={repository + "/blob/main/docs/BUILD_LOG.md"}
              rel="noreferrer"
            >
              Test evidence
            </a>
            <a
              href={repository + "/blob/main/docs/EVALUATION.md"}
              rel="noreferrer"
            >
              Evaluation methods
            </a>
            <a href="#dashboard">Restart tour</a>
          </div>
          <h3>Snapshot details</h3>
          <p>
            Schema {snapshot.schema_version} · {snapshot.scoring_profile} ·{" "}
            {snapshot.template} · {row.reference_date}
          </p>
          {[
            ["Engine baseline", snapshot.source_revision],
            ["Generator revision", "5828f2b8792cf22ead280e6703bf353b7f054df1"],
            [snapshot.model, snapshot.model_revision],
            ["Resume SHA-256", sample.fixture_hash],
            ["Role and history SHA-256", row.fixture_hash],
          ].map(([k, v]) => (
            <div key={k} className="batch">
              <strong>{k}</strong>
              <p>{v}</p>
            </div>
          ))}
        </section>
      )}
    </div>
  );
}
