import { useState, useEffect } from "react";
import { read } from "./private";
export const stages = [
  "saved",
  "applied",
  "interviewing",
  "offer",
  "rejected",
  "withdrawn",
];
export const label = (s: string) => s[0].toUpperCase() + s.slice(1);
export type PageOf<T> = { items: T[]; next_cursor: number | null };
export type Version = {
  id: string;
  label: string;
  sequence: number;
  latest_id: string;
};
export function versionName(v: Version) {
  return (
    v.label +
    " · v" +
    v.sequence +
    (v.latest_id !== v.id ? " · historical" : "") +
    " · " +
    v.id.slice(0, 6)
  );
}
export function StatusOptions() {
  return stages.map((s) => (
    <option key={s} value={s}>
      {label(s)}
    </option>
  ));
}
export function record(
  job: string,
  status: string,
  last: string | null,
  version_id?: string | null,
) {
  return read("applications/" + job + "/events", {
    request_id: crypto.randomUUID(),
    previous_event_id: last,
    status,
    version_id,
  });
}
type Entry = {
  job_id: string;
  title: string;
  company: string | null;
  status: string | null;
  version_id: string | null;
  submitted_label: string | null;
  match_id: string | null;
  draft_id: string | null;
  draft_match_id: string | null;
  history: { id: string; status: string; occurred_at: string }[];
  history_cursor: number | null;
};
function Links({ row }: { row: Entry }) {
  return (
    <div className="actions related">
      <a href={"#jobs/" + row.job_id}>View job</a>
      {row.match_id ? (
        <a href={"#matches/" + row.match_id}>View match</a>
      ) : (
        <a href={"#matches/job/" + row.job_id}>Match job</a>
      )}
      {row.draft_id ? (
        <a href={"#studio/" + row.draft_match_id + "/" + row.draft_id}>
          Open draft
        </a>
      ) : (
        row.match_id && <a href={"#studio/" + row.match_id}>Open Studio</a>
      )}
    </div>
  );
}
export function Tracker({ job }: { job?: string }) {
  const [data, setData] = useState<PageOf<Entry>>();
  const [versions, setVersions] = useState<PageOf<Version>>();
  const [next, setNext] = useState("saved");
  const [filter, setFilter] = useState("");
  const [cursor, setCursor] = useState(0);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  async function run(fn: () => Promise<void>) {
    setBusy(true);
    setError("");
    setMessage("");
    try {
      await fn();
    } catch (e) {
      setError(
        (e instanceof Error ? e.message : "Unable to update.") +
          " Refresh to check the latest history before retrying.",
      );
    } finally {
      setBusy(false);
    }
  }
  async function load(status = filter, offset = cursor) {
    const result = await read<PageOf<Entry>>(
      "applications?cursor=" +
        offset +
        (job ? "&job_id=" + job : "") +
        (status ? "&status=" + status : ""),
    );
    setData(result);
    setCursor(offset);
    setFilter(status);
    if (job) {
      const item = result.items[0];
      if (!item) throw Error("This job is no longer available.");
      setNext(item.status ? "" : "saved");
      setVersions(await read<PageOf<Version>>("versions"));
    }
  }
  useEffect(() => {
    void run(() => load());
  }, []);
  return (
    <div className="workspace">
      {job && <a href="#tracker">All applications</a>}
      <p className="my-4">
        Record changes after you apply yourself. Nothing is submitted or sent
        from here.
      </p>
      {busy && <div role="status">Loading…</div>}
      {message && <div role="status">{message}</div>}
      {error && (
        <div role="alert">
          {error}
          <button onClick={() => run(() => load())}>Refresh tracker</button>
        </div>
      )}
      <fieldset disabled={busy || !!error}>
        {!job && (
          <label className="mb-4">
            Application status
            <select
              value={filter}
              onChange={(e) => run(() => load(e.target.value, 0))}
            >
              <option value="">All statuses</option>
              <StatusOptions />
            </select>
          </label>
        )}
        {data && !data.items.length && (
          <section className="panel">
            <h2>No applications here yet</h2>
            <a href="#jobs">Open a job to shortlist it</a>
          </section>
        )}
        {data?.items.map((row) => (
          <section key={row.job_id} className="panel">
            <div className="split">
              <h2>{row.title}</h2>
              <span className="pill good">
                {row.status ? label(row.status) : "Untracked"}
              </span>
            </div>
            <p>
              {row.company && row.company + " · "}
              {row.history[0] &&
                "Updated " +
                  new Date(row.history[0].occurred_at).toLocaleString()}
            </p>
            {row.version_id && (
              <a href={"#resumes/" + row.version_id}>
                Submitted · {row.submitted_label}
              </a>
            )}
            <Links row={row} />
            {!job ? (
              <a
                className="primary inline-block"
                href={"#tracker/" + row.job_id}
              >
                Update and view history
              </a>
            ) : (
              <>
                <form
                  className="batch"
                  key={row.history[0]?.id}
                  onSubmit={(e) => {
                    e.preventDefault();
                    const version = new FormData(e.currentTarget)
                      .get("version")
                      ?.toString();
                    void run(async () => {
                      await record(
                        row.job_id,
                        next,
                        row.history[0]?.id ?? null,
                        next === "applied" ? version || null : undefined,
                      );
                      await load();
                      setMessage("Status recorded locally.");
                    });
                  }}
                >
                  <label>
                    New status
                    <select
                      value={next}
                      onChange={(e) => setNext(e.target.value)}
                    >
                      <option value="" disabled>
                        Choose a status
                      </option>
                      <StatusOptions />
                    </select>
                  </label>
                  {next === "applied" && (
                    <>
                      <label>
                        Submitted version
                        <select
                          name="version"
                          defaultValue={row.version_id ?? ""}
                        >
                          <option value="">No version linked</option>
                          {row.version_id &&
                            !versions?.items.some(
                              (v) => v.id === row.version_id,
                            ) && (
                              <option value={row.version_id}>
                                {row.submitted_label}
                              </option>
                            )}
                          {versions?.items.map((v) => (
                            <option key={v.id} value={v.id}>
                              {versionName(v)}
                            </option>
                          ))}
                        </select>
                      </label>
                      {versions?.next_cursor && (
                        <button
                          type="button"
                          onClick={() =>
                            run(async () => {
                              const more = await read<PageOf<Version>>(
                                "versions?cursor=" + versions.next_cursor,
                              );
                              setVersions({
                                ...more,
                                items: [...versions.items, ...more.items],
                              });
                            })
                          }
                        >
                          Load more versions
                        </button>
                      )}
                    </>
                  )}
                  <button
                    disabled={
                      !next || (next === row.status && next !== "applied")
                    }
                    className="primary"
                  >
                    {next === "saved" ? "Shortlist" : "Record status"}
                  </button>
                </form>
                <h3>Status history</h3>
                <p>
                  Newest first. Correct a mistake by recording another status.
                  Earlier entries stay visible.
                </p>
                <ol>
                  {row.history.map((e) => (
                    <li key={e.id} className="split batch">
                      <strong>{label(e.status)}</strong>
                      <time dateTime={e.occurred_at}>
                        {new Date(e.occurred_at).toLocaleString()}
                      </time>
                    </li>
                  ))}
                </ol>
                {row.history_cursor && (
                  <button
                    onClick={() =>
                      run(async () => {
                        const older = (
                          await read<PageOf<Entry>>(
                            "applications?job_id=" +
                              job +
                              "&history_cursor=" +
                              row.history_cursor,
                          )
                        ).items[0];
                        if (
                          !older ||
                          older.history.some((h) =>
                            row.history.some((x) => x.id === h.id),
                          )
                        )
                          throw Error("History changed.");
                        setData({
                          items: [
                            {
                              ...row,
                              history: row.history.concat(older.history),
                              history_cursor: older.history_cursor,
                            },
                          ],
                          next_cursor: null,
                        });
                      })
                    }
                  >
                    Older entries
                  </button>
                )}
              </>
            )}
          </section>
        ))}
        <div className="actions">
          {cursor > 0 && (
            <button onClick={() => run(() => load(filter, cursor - 10))}>
              Previous
            </button>
          )}
          {data?.next_cursor && (
            <button onClick={() => run(() => load(filter, data.next_cursor!))}>
              Next
            </button>
          )}
        </div>
      </fieldset>
    </div>
  );
}
