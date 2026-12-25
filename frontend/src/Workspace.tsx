import { Studio } from "./Studio";
import { Dashboard } from "./Dashboard";
import { Tracker } from "./Tracker";
import { selection } from "./selection";
import { Matches } from "./Matches";
import { useState, useEffect, type FormEvent } from "react";
import {
  read,
  remove,
  download,
  type Page,
  type Detail,
  type Result,
} from "./private";

const sections = [
  "skills",
  "experience",
  "projects",
  "education",
  "certifications",
  "unknown",
];
const kinds = ["required", "preferred", "eligibility", "unknown"];
function Review({
  item,
  open,
  save,
  erase,
}: {
  item: Detail;
  open: (url: string) => void;
  save: (url: string, data: object) => void;
  erase: (url: string) => void;
}) {
  const [changes, setChanges] = useState<Record<string, string>>({});
  const resume = "version_id" in item;
  const id = resume ? item.version_id : item.revision_id;
  const path = resume ? "resumes/" + item.resume_id : "jobs/" + item.job_id;
  const prefix = resume ? "Version" : "Revision";
  const entries = resume
    ? item.evidence.map((x) => ({
        id: x.id,
        text: x.text,
        category: x.section,
        at: x.locator + " · " + x.review_state,
      }))
    : item.requirements.map((x) => ({
        id: x.id,
        text: x.concept,
        category: x.kind,
        at: "Characters " + x.source_span,
      }));
  const current = item.history[0].id === id;
  return (
    <section className="panel block">
      <h2>{resume ? item.label : item.title}</h2>
      <div className="actions related">
        {resume ? (
          <>
            <a href="#jobs">Import jobs</a>
            <a
              href="#matches"
              onClick={() => (selection.version = item.version_id)}
            >
              Match this version
            </a>
          </>
        ) : (
          <>
            <a href={"#matches/job/" + item.job_id}>Match latest revision</a>
            <a href={"#tracker/" + item.job_id}>Shortlist or track</a>
          </>
        )}
      </div>
      {!resume && (
        <p>
          {[item.company, item.location, item.external_id, item.source_url]
            .filter(Boolean)
            .join(" · ")}
        </p>
      )}
      <label>
        {prefix} history
        <select
          value={id}
          onChange={(e) =>
            open(
              resume
                ? "versions/" + e.target.value
                : path + "?revision_id=" + e.target.value,
            )
          }
        >
          {item.history.map((h) => (
            <option key={h.id} value={h.id}>
              {prefix} {h.sequence} · {new Date(h.created_at).toLocaleString()}
            </option>
          ))}
        </select>
      </label>
      <details>
        <summary>Original extracted text</summary>
        <p className="whitespace-pre-wrap">
          {resume ? item.extracted_text : item.description}
        </p>
      </details>
      <h3>{resume ? "Evidence & facts" : "Requirements"}</h3>
      <p>
        {current
          ? "Check each category against the source. Saving creates a new " +
            prefix.toLowerCase() +
            "."
          : "Historical snapshot · read only"}
      </p>
      {!entries.length && <p>No reviewable lines found.</p>}
      {entries.map((entry, i) => (
        <div className="annotation" key={entry.id}>
          <div>
            <small>{entry.at}</small>
            <div className="whitespace-pre-wrap">{entry.text}</div>
          </div>
          <select
            disabled={!current}
            aria-label={(resume ? "Section " : "Classification ") + (i + 1)}
            value={changes[entry.id] ?? entry.category}
            onChange={(e) =>
              setChanges({ ...changes, [entry.id]: e.target.value })
            }
          >
            {(resume ? sections : kinds).map((x) => (
              <option key={x}>{x}</option>
            ))}
          </select>
        </div>
      ))}
      <div className="actions">
        {current && (
          <button
            className="primary"
            disabled={!Object.keys(changes).length}
            onClick={() =>
              save(path + (resume ? "/review" : "/revisions"), {
                changes,
                [resume ? "base_version_id" : "base_revision_id"]: id,
              })
            }
          >
            Save review
          </button>
        )}
        {current && entries.length > 0 && (
          <button
            onClick={() =>
              save(path + (resume ? "/review" : "/revisions"), {
                changes: Object.fromEntries(
                  entries.map((x) => [x.id, changes[x.id] ?? x.category]),
                ),
                [resume ? "base_version_id" : "base_revision_id"]: id,
              })
            }
          >
            {resume ? "Confirm all evidence" : "Confirm all classifications"}
          </button>
        )}
        {resume && (
          <button className="danger" onClick={() => erase("versions/" + id)}>
            Delete version
          </button>
        )}
        <button className="danger" onClick={() => erase(path)}>
          Delete {resume ? "resume" : "job"}
        </button>
      </div>
    </section>
  );
}

export function Workspace({ view }: { view: string }) {
  const [first, second] = location.hash
    .split("/")
    .slice(1)
    .map((x) =>
      /^[a-f0-9]{8}(-[a-f0-9]{4}){3}-[a-f0-9]{12}$/.test(x) ? x : undefined,
    );
  if (view === "dashboard") return <Dashboard />;
  if (view === "tracker") return <Tracker job={first} />;
  if (view === "studio") return <Studio target={first} draftId={second} />;
  if (view === "matches") return <Matches target={first} job={second} />;
  return <Library view={view} target={first} revision={second} />;
}
function Library({
  view,
  target,
  revision,
}: {
  view: string;
  target?: string;
  revision?: string;
}) {
  const [page, setPage] = useState<Page>();
  const [offset, setOffset] = useState(0);
  const [item, setItem] = useState<Detail>();
  const [results, setResults] = useState<Result[]>([]);
  const [busy, setBusy] = useState("");
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const resumes = view === "resumes";
  async function run(status: string, action: () => Promise<void>) {
    setMessage("");
    setError("");
    setBusy(status);
    try {
      await action();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Check the API and retry.");
    } finally {
      setBusy("");
    }
  }
  async function load(cursor = 0) {
    const data = await read<Page>(view + "?cursor=" + cursor);
    setPage(data);
    setOffset(cursor);
  }
  useEffect(() => {
    if (view !== "settings")
      void run("Loading…", async () => {
        await load();
        if (target)
          setItem(
            await read<Detail>(
              (resumes ? "versions/" : "jobs/") +
                target +
                (!resumes && revision ? "?revision_id=" + revision : ""),
            ),
          );
      });
  }, [view]);
  function open(path: string) {
    void run("Loading…", async () => setItem(await read<Detail>(path)));
  }
  function save(path: string, body: object) {
    void run(
      body instanceof FormData ? "Uploading and parsing…" : "Saving…",
      async () => {
        const data = await read<Detail>(path, body);
        setItem(data);
        if ("version_id" in data) {
          selection.version = data.version_id;
          selection.offset = 0;
        }
        await load();
        setMessage("Saved locally.");
      },
    );
  }
  function erase(path: string) {
    const scope =
      path === "data"
        ? "all resumes, jobs and history"
        : path.startsWith("versions/")
          ? "this version and its evidence (last version also removes the resume)"
          : path.startsWith("jobs/")
            ? "this job and its application history"
            : "this resume and all versions";
    if (!confirm("Permanently delete " + scope + "? This cannot be undone."))
      return;
    void run("Deleting…", async () => {
      await remove(path);
      selection.version = "";
      selection.filters = "";
      selection.offset = 0;
      setItem(undefined);
      setResults([]);
      if (path !== "data") await load();
      setMessage(path === "data" ? "All data deleted." : "Deleted.");
    });
  }
  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const data = new FormData(event.currentTarget);
    const file = data.get("file");
    if (file instanceof File) {
      const extensions = resumes ? /\.(docx|txt|pdf)$/i : /\.(json|csv)$/i;
      if (
        !extensions.test(file.name) ||
        file.size > (resumes ? 5 : 2) * 1024 ** 2
      ) {
        setMessage("");
        setError("Check file type and size.");
        return;
      }
    }
    if (resumes) {
      const target = data.get("target");
      data.delete("target");
      save(target ? "resumes/" + target + "/versions" : "resumes", data);
    } else {
      setResults([]);
      void run("Importing…", async () => {
        const batch = await read<{ results: Result[] }>(
          "jobs/import",
          file ? data : [Object.fromEntries(data)],
        );
        setResults(batch.results);
        setItem(undefined);
        await load();
      });
    }
  }
  return (
    <div className="workspace">
      <div role="status">{busy || message}</div>
      {error && (
        <div role="alert">
          {error}
          <button
            onClick={() =>
              run("Refreshing…", async () => {
                setItem(undefined);
                if (view !== "settings") await load();
              })
            }
          >
            Refresh
          </button>
        </div>
      )}
      <fieldset disabled={!!busy}>
        {view === "settings" ? (
          <section className="panel block">
            <h2>Private data</h2>
            <p>
              Exports contain all extracted text and history. Keep the
              downloaded JSON outside the project.
            </p>
            <div className="actions">
              <button
                className="primary"
                onClick={() => run("Exporting…", download)}
              >
                Export data
              </button>
              <button className="danger" onClick={() => erase("data")}>
                Delete all data
              </button>
            </div>
          </section>
        ) : (
          <>
            {item && (
              <Review
                key={"version_id" in item ? item.version_id : item.revision_id}
                item={item}
                open={open}
                save={save}
                erase={erase}
              />
            )}
            {resumes ? (
              <form className="panel block" onSubmit={submit}>
                <h2>Add a resume</h2>
                <p>
                  Text PDF, DOCX or UTF-8 TXT · 5 MiB maximum. Only extracted
                  data is kept.
                </p>
                <label>
                  Save to
                  <select name="target">
                    <option value="">New resume</option>
                    {page?.items.map((x) => (
                      <option key={x.id} value={x.id}>
                        New version · {x.label}
                      </option>
                    ))}
                  </select>
                </label>
                <label>
                  New resume label
                  <input name="label" maxLength={120} placeholder="My resume" />
                </label>
                <label>
                  Resume file
                  <input
                    required
                    type="file"
                    accept=".pdf,.docx,.txt"
                    name="file"
                  />
                </label>
                <button className="primary">Upload resume</button>
              </form>
            ) : (
              <section className="panel block">
                <h2>Add jobs</h2>
                <form onSubmit={submit} className="grid sm:grid-cols-2 gap-x-4">
                  <label>
                    Job title
                    <input name="title" required maxLength={300} />
                  </label>
                  <label>
                    Company
                    <input name="company" />
                  </label>
                  <label className="sm:col-span-2">
                    Description
                    <textarea
                      name="description"
                      required
                      rows={4}
                      maxLength={50000}
                    />
                  </label>
                  <details className="sm:col-span-2">
                    <summary>Location and source</summary>
                    <label>
                      Location
                      <input name="location" />
                    </label>
                    <label>
                      Source URL
                      <input name="source_url" type="url" />
                    </label>
                    <label>
                      External ID
                      <input name="external_id" />
                    </label>
                  </details>
                  <button className="primary">Import job</button>
                </form>
                <form className="batch" onSubmit={submit}>
                  <p>
                    CSV or JSON array · title and description required · 100
                    jobs or 2 MiB maximum
                  </p>
                  <label>
                    Batch file
                    <input
                      name="file"
                      type="file"
                      required
                      accept=".csv,.json"
                    />
                  </label>
                  <button>Import batch</button>
                </form>
                {results.length > 0 && (
                  <div role="status">
                    <h3>Import results · {results.length}</h3>
                    {results.map((x) => (
                      <div key={x.index}>
                        {x.index + 1} · {x.status} {x.error}
                        {x.job_id && (
                          <button onClick={() => open("jobs/" + x.job_id)}>
                            Review saved listing
                          </button>
                        )}
                      </div>
                    ))}
                  </div>
                )}
              </section>
            )}
            <section className="panel block">
              <h2>{resumes ? "Saved resumes" : "Saved jobs"}</h2>
              {page && !page.items.length && (
                <p>No saved {resumes ? "resumes" : "jobs"} yet.</p>
              )}
              {page?.items.map((x) => (
                <button
                  className="entry"
                  key={x.id}
                  onClick={() =>
                    open(resumes ? "versions/" + x.current_id : "jobs/" + x.id)
                  }
                >
                  {x.label} {x.company} <span>v{x.sequence} →</span>
                </button>
              ))}
              <div className="actions">
                {offset > 0 && (
                  <button
                    onClick={() => run("Loading…", () => load(offset - 25))}
                  >
                    Previous
                  </button>
                )}
                {page?.next_cursor && (
                  <button
                    onClick={() =>
                      run("Loading…", () => load(page.next_cursor!))
                    }
                  >
                    Next
                  </button>
                )}
              </div>
            </section>
          </>
        )}
      </fieldset>
    </div>
  );
}
