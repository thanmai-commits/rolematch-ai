import { useEffect, useState } from "react";
import { Bookmark, ArrowUpRight } from "lucide-react";
import { read } from "./private";
import { selection } from "./selection";
import { Insights, type Gaps } from "./Insights";
import {
  StatusOptions,
  record,
  label,
  versionName,
  type PageOf,
  type Version,
} from "./Tracker";

type Stats = {
  counts: Record<string, number>;
  recent: { action: string; label: string; at: string }[];
};
type Role = {
  job_id: string;
  match_id: string | null;
  revision_id: string;
  latest_revision_id: string;
  title: string;
  location: string | null;
  company: string | null;
  imported_at: string;
  status: string | null;
  eligibility: string | null;
  coverage: number | null;
  score: number | null;
  missing: number;
  partial: boolean | null;
  reference_date: string | null;
  scoring_profile: string | null;
};
type Results = PageOf<Role> & { reference_date: string; latest_id: string };
const metrics = {
  imported: "Imports",
  jobs: "Unique jobs",
  versions: "Versions",
  matches: "Matches",
  drafts: "Drafts",
  submitted: "Ever applied",
  saved: "Shortlisted",
  applied: "Applied",
  interviewing: "Interviewing",
  offer: "Offers",
  rejected: "Rejected",
  withdrawn: "Withdrawn",
};
const filters = [
  "company",
  "location",
  "missing",
  "min_score",
  "min_coverage",
  "since",
  "eligibility",
  "status",
];
function Filters({ apply }: { apply: (s: string) => void }) {
  const current = new URLSearchParams(selection.filters);
  const value = (key: string) => current.get(key) ?? "";
  return (
    <form
      className="filters"
      onSubmit={(e) => {
        e.preventDefault();
        const query = new URLSearchParams();
        for (const [k, v] of new FormData(e.currentTarget))
          if (String(v).trim()) query.set(k, String(v).trim());
        apply(query.toString());
      }}
    >
      <div className="filter-grid">
        <label>
          Job title
          <input
            name="title"
            maxLength={150}
            defaultValue={value("title")}
            placeholder="Search by title"
          />
        </label>
        <label>
          Results
          <select name="scope" defaultValue={value("scope")}>
            <option value="">Current ranking</option>
            <option value="partial">Partial results</option>
            <option value="historical">Historical results</option>
            <option value="unmatched">Needs matching</option>
          </select>
        </label>
        <label>
          Sort by
          <select name="sort" defaultValue={value("sort")}>
            {[
              "score",
              "coverage",
              "newest",
              "oldest",
              "title",
              "company",
              "location",
              "eligibility",
              "missing",
              "status",
            ].map((x) => (
              <option key={x} value={x}>
                {label(x)}
              </option>
            ))}
          </select>
        </label>
      </div>
      <details open={filters.some((x) => current.has(x))}>
        <summary>More filters</summary>
        <div className="filter-grid">
          {["company", "location", "missing"].map((x) => (
            <label key={x}>
              {x === "missing" ? "Missing requirement" : label(x)}
              <input name={x} defaultValue={value(x)} maxLength={150} />
            </label>
          ))}
          <label>
            Application status
            <select name="status" defaultValue={value("status")}>
              <option value="">Any status</option>
              <option value="untracked">Untracked</option>
              <StatusOptions />
            </select>
          </label>
          <label>
            Eligibility
            <select name="eligibility" defaultValue={value("eligibility")}>
              <option value="">Any eligibility</option>
              {["unknown", "conflict", "meets", "not applicable"].map((x) => (
                <option value={x} key={x}>
                  {label(x)}
                </option>
              ))}
            </select>
          </label>
          <label>
            Imported since
            <input type="date" name="since" defaultValue={value("since")} />
          </label>
          <label>
            Minimum score
            <input
              name="min_score"
              type="number"
              min={0}
              max={100}
              defaultValue={value("min_score")}
            />
          </label>
          <label>
            Minimum coverage (%)
            <input
              name="min_coverage"
              type="number"
              min={0}
              max={100}
              defaultValue={value("min_coverage")}
            />
          </label>
        </div>
      </details>
      <div className="actions">
        <button className="primary">Apply filters</button>
        <button type="button" onClick={() => apply("")}>
          Clear filters
        </button>
      </div>
    </form>
  );
}
export function Dashboard() {
  const [stats, setStats] = useState<Stats>();
  const [versions, setVersions] = useState<PageOf<Version>>();
  const [roles, setRoles] = useState<Results>();
  const [gaps, setGaps] = useState<Gaps>();
  const [busy, setBusy] = useState("");
  const [error, setError] = useState("");
  const [revision, setRevision] = useState(0);
  const scope =
    new URLSearchParams(selection.filters).get("scope") || "current";
  async function run(
    action: () => Promise<void>,
    status = "Loading dashboard…",
  ) {
    setBusy(status);
    setError("");
    try {
      await action();
    } catch (e) {
      setError(
        (e instanceof Error ? e.message : "Unable to load results.") +
          " Check the local connection and refresh before making changes.",
      );
    } finally {
      setBusy("");
    }
  }
  async function compare(
    id = selection.version,
    query = selection.filters,
    cursor = selection.offset,
  ) {
    const params = new URLSearchParams(query);
    params.set("version_id", id);
    const list = await read<Results>(
      "opportunities?" + params + "&cursor=" + cursor,
    );
    const analysis = await read<Gaps>("gaps?" + params);
    selection.version = id;
    selection.filters = query;
    selection.offset = cursor;
    setRoles(list);
    setGaps(analysis);
  }
  async function init() {
    const overview = await read<Stats>("dashboard");
    const page = await read<PageOf<Version>>("versions");
    setStats(overview);
    setVersions(page);
    if (page.items.length) {
      const id = selection.version || page.items[0].id;
      if (!page.items.some((v) => v.id === id)) {
        const saved = await read<{
          label: string;
          sequence: number;
          history: { id: string }[];
        }>("versions/" + id);
        setVersions({
          ...page,
          items: [
            {
              id,
              label: saved.label,
              sequence: saved.sequence,
              latest_id: saved.history[0].id,
            },
            ...page.items,
          ],
        });
      }
      await compare(id);
    } else {
      setRoles(undefined);
      setGaps(undefined);
    }
  }
  useEffect(() => {
    void run(init);
  }, []);
  function apply(query: string) {
    void run(async () => {
      await compare(selection.version, query, 0);
      setRevision((x) => x + 1);
    });
  }
  const older = roles && roles.latest_id !== selection.version;
  return (
    <div className="workspace dashboard">
      {busy && <div role="status">{busy}</div>}
      {error && (
        <div role="alert">
          {error}
          <button
            onClick={() => {
              selection.version = "";
              selection.offset = 0;
              void run(init);
            }}
          >
            Retry dashboard
          </button>
        </div>
      )}
      {stats && (
        <fieldset disabled={!!busy || !!error}>
          {!stats.counts.versions && (
            <section className="hero mb-5">
              <div>
                <h2>Start with your resume</h2>
                <p>
                  Upload a text resume and check the extracted evidence. Then
                  import a listing to compare your skills.
                </p>
                <div className="actions related">
                  <a href="#resumes">
                    Add resume <ArrowUpRight size={16} />
                  </a>
                  <a href="#jobs">Import jobs</a>
                </div>
              </div>
            </section>
          )}
          <dl className="ledger panel">
            {Object.entries(metrics).map(([key, name]) => (
              <div key={key}>
                <dt>{name}</dt>
                <dd>{stats.counts[key]}</dd>
              </div>
            ))}
          </dl>
          <section className="panel">
            <div className="split">
              <h2>Opportunities</h2>
              <a href="#matches">Run matching</a>
            </div>
            {!stats.counts.jobs && (
              <p>
                <a href="#jobs">Import a job</a> to start comparing.
              </p>
            )}
            {versions?.items.length && roles ? (
              <>
                <label>
                  Comparison version
                  <select
                    value={selection.version}
                    onChange={(e) => {
                      const v = versions.items.find(
                        (v) => v.id === e.target.value,
                      )!;
                      void run(async () => {
                        await compare(
                          v.id,
                          v.id === v.latest_id ? "" : "scope=historical",
                          0,
                        );
                        setRevision((x) => x + 1);
                      });
                    }}
                  >
                    {versions.items.map((v) => (
                      <option value={v.id} key={v.id}>
                        {versionName(v)}
                      </option>
                    ))}
                  </select>
                </label>
                {versions.next_cursor && (
                  <button
                    onClick={() =>
                      run(async () => {
                        const more = await read<PageOf<Version>>(
                          "versions?cursor=" + versions.next_cursor,
                        );
                        setVersions({
                          ...more,
                          items: [
                            ...versions.items,
                            ...more.items.filter(
                              (x) => !versions.items.some((y) => y.id === x.id),
                            ),
                          ],
                        });
                      })
                    }
                  >
                    More versions
                  </button>
                )}
                <small>
                  Current ranking uses hybrid-v2 through {roles.reference_date}.
                  Relevance cannot establish eligibility or predict hiring.
                </small>
                {older && (
                  <p>
                    This is a historical version. Choose the latest version for
                    current comparisons and skill gaps.
                  </p>
                )}
                <Filters key={revision} apply={apply} />
                {scope === "historical" && (
                  <p>
                    Historical reports are grouped by completeness and shown
                    without a score ranking. Rematching uses the latest resume
                    and job.
                  </p>
                )}
                {!roles.items.length && (
                  <div className="batch">
                    <h3>No results in this view</h3>
                    <p>
                      Try other filters, check partial results or choose Needs
                      matching to run a comparison.
                    </p>
                  </div>
                )}
                {roles.items.map((r) => (
                  <article
                    key={r.match_id ?? r.job_id}
                    className="batch opportunity"
                  >
                    <div className="split">
                      <div>
                        <a href={"#jobs/" + r.job_id + "/" + r.revision_id}>
                          {r.title}
                        </a>
                        <p>
                          {[
                            r.company,
                            r.location,
                            "Imported " + r.imported_at.slice(0, 10) + " UTC",
                          ]
                            .filter(Boolean)
                            .join(" · ")}
                        </p>
                      </div>
                      <span className="pill good">
                        {r.status ? label(r.status) : "Untracked"}
                      </span>
                    </div>
                    {r.match_id && (
                      <>
                        <div className="facts">
                          <strong>
                            {r.score == null
                              ? "Unscored"
                              : r.score.toFixed(1) + " / 100"}
                          </strong>
                          <span>
                            {Math.round(100 * (r.coverage ?? 0))}% coverage
                          </span>
                          <span
                            className={
                              r.eligibility === "conflict" ? "danger" : ""
                            }
                          >
                            Eligibility · {r.eligibility}
                          </span>
                          <span>{r.missing} missing</span>
                        </div>
                        {(r.partial || scope === "historical") && (
                          <small>
                            {scope === "historical" ? "Historical · " : ""}
                            {r.partial ? "Partial · " : ""}
                            {r.scoring_profile} · {r.reference_date}
                          </small>
                        )}
                      </>
                    )}
                    <div className="actions related">
                      {r.match_id && (
                        <a href={"#matches/" + r.match_id}>View match</a>
                      )}
                      {!r.status && (
                        <button
                          onClick={() =>
                            run(async () => {
                              await record(r.job_id, "saved", null);
                              await init();
                            })
                          }
                        >
                          <Bookmark size={15} />
                          Shortlist
                        </button>
                      )}
                      {r.match_id && scope !== "historical" && (
                        <a href={"#studio/" + r.match_id}>Open Studio</a>
                      )}
                      <a href={"#tracker/" + r.job_id}>Track application</a>
                      {(scope === "historical" || !r.match_id) && (
                        <button
                          onClick={() =>
                            run(async () => {
                              const m = await read<{ id: string }>("matches", {
                                version_id: roles.latest_id,
                                revision_id: r.latest_revision_id,
                              });
                              selection.version = roles.latest_id;
                              selection.filters = "";
                              selection.offset = 0;
                              location.hash = "matches/" + m.id;
                            }, "Matching the latest versions…")
                          }
                        >
                          {r.match_id ? "Rematch latest" : "Match now"}
                        </button>
                      )}
                    </div>
                  </article>
                ))}
                <div className="actions">
                  {selection.offset > 0 && (
                    <button
                      onClick={() =>
                        run(() =>
                          compare(
                            selection.version,
                            selection.filters,
                            selection.offset - 10,
                          ),
                        )
                      }
                    >
                      Previous
                    </button>
                  )}
                  {roles.next_cursor && (
                    <button
                      onClick={() =>
                        run(() =>
                          compare(
                            selection.version,
                            selection.filters,
                            roles.next_cursor!,
                          ),
                        )
                      }
                    >
                      Next
                    </button>
                  )}
                </div>
              </>
            ) : null}
          </section>
          <div className="bottom-grid">
            {gaps && !older && ["current", "partial"].includes(scope) && (
              <Insights gaps={gaps} />
            )}
            <section className="panel">
              <h2>Recent activity</h2>
              {stats.recent.length ? (
                stats.recent.map((r, i) => (
                  <div className="batch" key={i}>
                    <strong>{r.label}</strong> · {label(r.action)}
                    <small>{new Date(r.at).toLocaleString()}</small>
                  </div>
                ))
              ) : (
                <p>
                  Your imports, matches and application changes will appear
                  here.
                </p>
              )}
            </section>
          </div>
        </fieldset>
      )}
    </div>
  );
}
