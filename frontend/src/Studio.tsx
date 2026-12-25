import { usePages } from "./usePages";
import { useEffect, useState } from "react";
import { ArrowDown, ArrowUp, Copy, Save, Trash2 } from "lucide-react";
import { read, patch, remove } from "./private";

type Mode = "template" | "ollama" | "gemini";
type Settings = {
  provider: Mode;
  modes: Record<Mode, { available: boolean; model: string }>;
};
type Span = {
  id: string;
  text: string;
  locator: string;
  start: number;
  end: number;
};
type Block = { id: string; section: string; spans: Span[] };
type Match = {
  job_id: string;
  id: string;
  title: string;
  historical: boolean;
  reference_date: string;
  version_id: string;
  revision_id: string;
};
type Context = {
  historical: boolean;
  eligibility: string;
  reviewed: boolean;
  fictional: boolean;
  blocks: (Block & { supports: string[]; related: string[] })[];
  gaps: { requirement: string; state: string; group: string | null }[];
};
type Preview = {
  operations: { id: string }[];
  payload: string;
  payload_hash: string;
  model: string;
};
type Summary = {
  id: string;
  version: number;
  updated_at: string;
  provider: Mode;
  status: string;
};
type Draft = Summary & {
  match_id: string;
  historical: boolean;
  blocks: Block[];
  edits: Record<string, string>;
  operations: { id: string }[];
  model: string;
};
const names = {
  template: "Offline template",
  ollama: "Local Ollama",
  gemini: "Gemini · fictional only",
};
const original = (b: Block) => b.spans.map((s) => s.text).join("\n");
export function plainText(blocks: Block[], edits: Record<string, string>) {
  return blocks
    .map((b, i) => {
      const heading = b.section[0].toUpperCase() + b.section.slice(1);
      return (
        (blocks[i - 1]?.section === b.section
          ? ""
          : (i ? "\n" : "") + heading + "\n") + (edits[b.id] ?? original(b))
      );
    })
    .join("\n");
}
function Citation({ block }: { block: Block }) {
  return (
    <details>
      <summary>Source citations · {block.spans.length}</summary>
      {block.spans.map((s) => (
        <blockquote key={s.id}>
          <small>
            {s.locator} · {s.start}–{s.end} · {s.id}
          </small>
          {s.text}
        </blockquote>
      ))}
    </details>
  );
}

export function Studio({
  target,
  draftId,
}: {
  target?: string;
  draftId?: string;
}) {
  const reports = usePages<Match>();
  const matches = reports.items;
  const [match, setMatch] = useState<Match>();
  const [context, setContext] = useState<Context>();
  const [settings, setSettings] = useState<Settings>();
  const [provider, setProvider] = useState<Mode>("template");
  const [approved, setApproved] = useState<string[]>([]);
  const [preview, setPreview] = useState<Preview>();
  const drafts = usePages<Summary>();
  const saved = drafts.items;
  const [draft, setDraft] = useState<Draft>();
  const [busy, setBusy] = useState(true);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [dirty, setDirty] = useState(false);
  const base = "matches/" + match?.id;
  const selection = { approved_ids: approved, provider };
  const editable = context?.reviewed && !context.historical;
  function proceed() {
    return !dirty || window.confirm("Discard unsaved changes?");
  }
  async function run(action: () => Promise<void>) {
    setBusy(true);
    setError("");
    setMessage("");
    try {
      await action();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Unable to load Studio.");
    } finally {
      setBusy(false);
    }
  }
  function open(d?: Draft) {
    setDraft(d);
    setDirty(false);
  }
  async function refresh(id: string) {
    await drafts.load("drafts?match_id=" + id);
  }
  async function choose(m?: Match) {
    setMatch(m);
    setProvider("template");
    setContext(undefined);
    setApproved([]);
    setPreview(undefined);
    drafts.clear();
    open();
    if (m) {
      const next = await read<Context>("matches/" + m.id + "/studio");
      setContext(next);
      await refresh(m.id);
    }
  }
  function init() {
    void run(async () => {
      const options = await read<Settings>("settings");
      setSettings(options);
      const rows = await reports.load("matches");
      const selected = target
        ? (rows.find((m) => m.id === target) ??
          (await read<Match>("matches/" + target)))
        : (rows.find((m) => !m.historical) ?? rows[0]);
      if (selected) reports.pin(selected);
      await choose(selected);
      if (draftId) {
        const item = await read<Draft>("drafts/" + draftId);
        if (item.match_id !== selected?.id)
          throw Error("This draft belongs to another match.");
        open(item);
      }
      if (options.provider === "ollama" && options.modes.ollama.available)
        setProvider("ollama");
    });
  }
  useEffect(init, []);
  function changeMode(mode: Mode) {
    setPreview(undefined);
    setProvider(mode);
  }
  function create() {
    if (!preview || !match || !proceed()) return;
    void run(async () => {
      const approval =
        provider === "gemini"
          ? (
              await read<{ approval: string }>(base + "/consent", {
                ...selection,
                payload_hash: preview.payload_hash,
                confirm: true,
              })
            ).approval
          : undefined;
      open(await read<Draft>(base + "/drafts", { ...selection, approval }));
      setPreview(undefined);
      setMessage("Draft saved. Review the selected text below.");
      await refresh(match.id);
    });
  }
  function move(i: number, n: number) {
    if (!draft) return;
    const blocks = draft.blocks.slice();
    const [item] = blocks.splice(i, 1);
    blocks.splice(n, 0, item);
    setDraft({ ...draft, blocks });
    setDirty(true);
    setMessage("");
  }
  function edit(b: Block, value: string) {
    if (!draft) return;
    const edits = { ...draft.edits };
    if (value === original(b)) delete edits[b.id];
    else edits[b.id] = value;
    setDraft({ ...draft, edits });
    setDirty(true);
    setMessage("");
  }
  return (
    <div className="workspace studio">
      <div role="status">{busy ? "Loading…" : message}</div>
      {error && (
        <div role="alert">
          {error}
          <div className="actions">
            <button
              onClick={() => {
                if (proceed()) init();
              }}
            >
              Reload Studio
            </button>
            {provider !== "template" && (
              <button
                onClick={() => {
                  changeMode("template");
                  setError("");
                }}
              >
                Use offline template
              </button>
            )}
          </div>
        </div>
      )}
      <fieldset disabled={busy}>
        <section className="panel">
          <h2>Tailor from a saved match</h2>
          {!matches.length && !busy ? (
            <p>
              Run matching in <a href="#matches">Match Details</a> first.
            </p>
          ) : (
            <label>
              Saved match
              <select
                value={match?.id ?? ""}
                onChange={(e) => {
                  const next = matches.find((m) => m.id === e.target.value);
                  if (proceed()) void run(() => choose(next));
                }}
              >
                {matches.map((m) => (
                  <option key={m.id} value={m.id}>
                    {m.historical ? "Historical · " : ""}
                    {m.title} · {m.reference_date} · {m.id.slice(0, 8)}
                  </option>
                ))}
              </select>
            </label>
          )}
          {reports.more && (
            <button
              onClick={() =>
                run(async () => {
                  await reports.load("matches", true);
                })
              }
            >
              Load more matches
            </button>
          )}
          {match && (
            <div className="actions related">
              <a href={"#matches/" + match.id}>View match</a>
              <a href={"#tracker/" + match.job_id}>Track application</a>
            </div>
          )}
          {context && (
            <>
              <small>
                Resume {match?.version_id} · Job {match?.revision_id}
              </small>
              <strong
                className={context.eligibility === "conflict" ? "danger" : ""}
              >
                Eligibility · {context.eligibility}
              </strong>
              {context.historical ? (
                <p className="danger">
                  Historical sources or scoring policy. Run a current match to
                  make changes.
                </p>
              ) : !context.reviewed ? (
                <p>
                  Confirm all classifications in <a href="#jobs">Job Inbox</a>,
                  then run matching again.
                </p>
              ) : null}
              {context.gaps.length > 0 && (
                <div className="batch">
                  <strong>Gaps and open questions</strong>
                  {context.gaps.map((g, i) => (
                    <p key={i}>
                      <b>
                        {g.state === "candidate" ? "Related only" : g.state}
                      </b>{" "}
                      · {g.requirement} {g.group && "(" + g.group + ")"}
                    </p>
                  ))}
                </div>
              )}
            </>
          )}
        </section>
        {saved.length > 0 && (
          <section className="panel">
            <h2>Saved drafts</h2>
            {saved.map((d) => (
              <button
                key={d.id}
                className="entry"
                onClick={() => {
                  if (proceed())
                    void run(async () =>
                      open(await read<Draft>("drafts/" + d.id)),
                    );
                }}
              >
                Open draft · {names[d.provider]} · v{d.version} ·{" "}
                {d.status === "edited" ? "Unvalidated edits" : "Source text"} ·{" "}
                {new Date(d.updated_at).toLocaleString()}
              </button>
            ))}
            {drafts.more && match && (
              <button
                onClick={() =>
                  run(async () => {
                    await drafts.load("drafts?match_id=" + match.id, true);
                  })
                }
              >
                Load more drafts
              </button>
            )}
          </section>
        )}
        {context && editable && (
          <section className="panel">
            <h2>Approve source text</h2>
            <p>
              Check that each passage describes your own work. Copied
              requirements or keywords in a reviewed resume can look like
              evidence. Keep dates and context together.
            </p>
            <p>
              Check each passage you want to use. Only reviewed sections are
              available. Work history stays together. Confirm the wording
              yourself, including credentials.
            </p>
            {!context.blocks.length && (
              <p>
                Review complete sections in{" "}
                <a href="#resumes">Resume Library</a> and run a new match.
              </p>
            )}
            <div className="choices source-list">
              {context.blocks.map((b) => (
                <div className="batch" key={b.id}>
                  <small>{b.section}</small>
                  <label>
                    <input
                      type="checkbox"
                      aria-label={"Approve " + original(b)}
                      checked={approved.includes(b.id)}
                      disabled={
                        approved.length >= 24 && !approved.includes(b.id)
                      }
                      onChange={(e) => {
                        setPreview(undefined);
                        setApproved(
                          e.target.checked
                            ? [...approved, b.id]
                            : approved.filter((id) => id !== b.id),
                        );
                      }}
                    />
                    <span>{original(b)}</span>
                  </label>
                  {b.supports.map((s) => (
                    <p key={s}>Supports · {s}</p>
                  ))}
                  {b.related.map((s) => (
                    <p key={s}>Similarity only · {s}</p>
                  ))}
                  <Citation block={b} />
                </div>
              ))}
            </div>
            <label>
              Generation mode
              <select
                value={provider}
                onChange={(e) => changeMode(e.target.value as Mode)}
              >
                {(["template", "ollama", "gemini"] as const).map((mode) => {
                  const available =
                    settings?.modes[mode].available &&
                    (mode !== "gemini" || context.fictional);
                  return (
                    <option value={mode} key={mode} disabled={!available}>
                      {names[mode]}
                      {available ? "" : " · unavailable"}
                    </option>
                  );
                })}
              </select>
            </label>
            <p>
              {approved.length} of 24 blocks approved ·{" "}
              {provider === "template"
                ? "Works offline without a generative model."
                : "Preview the exact request before creating a draft."}
            </p>
            <button
              className="primary"
              disabled={!approved.length}
              onClick={() =>
                run(async () =>
                  setPreview(await read<Preview>(base + "/preview", selection)),
                )
              }
            >
              Preview selection
            </button>
            {preview && (
              <div className="batch">
                <strong>Suggested template order</strong>
                {preview.operations.map((op, i) => (
                  <p key={op.id}>
                    {i + 1}.{" "}
                    {original(context.blocks.find((b) => b.id === op.id)!)}
                  </p>
                ))}
                {preview.payload && (
                  <>
                    <p>
                      Model {preview.model} may select a subset or change the
                      order. Request SHA-256 {preview.payload_hash}
                    </p>
                    <pre>{preview.payload}</pre>
                  </>
                )}
                <button className="primary" onClick={create}>
                  {provider === "gemini"
                    ? "Approve this request once and create draft"
                    : "Create draft"}
                </button>
              </div>
            )}
          </section>
        )}
        {draft && match && (
          <section className="panel">
            <h2>Selected content · v{draft.version}</h2>
            <p>
              {names[draft.provider]} · {draft.operations.length} original
              selections {dirty ? "· Unsaved changes" : ""}
            </p>
            {draft.historical && (
              <p className="danger">Historical draft · read only</p>
            )}
            {draft.blocks.map((b, i) => (
              <article className="batch" key={b.id}>
                <strong>
                  {i + 1}. {b.section} · original selection{" "}
                  {draft.operations.findIndex((op) => op.id === b.id) + 1}
                </strong>
                <div className="comparison">
                  <div>
                    <small>Original evidence</small>
                    <blockquote>{original(b)}</blockquote>
                    <Citation block={b} />
                  </div>
                  <label>
                    Edit item {i + 1}
                    <textarea
                      rows={Math.min(10, Math.max(3, b.spans.length))}
                      maxLength={6000}
                      readOnly={draft.historical}
                      value={draft.edits[b.id] ?? original(b)}
                      onChange={(e) => edit(b, e.target.value)}
                    />
                    <small className={b.id in draft.edits ? "danger" : ""}>
                      {b.id in draft.edits
                        ? "User edit · unvalidated"
                        : "Exact source text"}
                    </small>
                  </label>
                </div>
                {!draft.historical && (
                  <div className="actions">
                    <button
                      aria-label={"Move item " + (i + 1) + " up"}
                      disabled={!i}
                      onClick={() => move(i, i - 1)}
                    >
                      <ArrowUp size={15} />
                      Up
                    </button>
                    <button
                      aria-label={"Move item " + (i + 1) + " down"}
                      disabled={i === draft.blocks.length - 1}
                      onClick={() => move(i, i + 1)}
                    >
                      <ArrowDown size={15} />
                      Down
                    </button>
                    {b.id in draft.edits && (
                      <button onClick={() => edit(b, original(b))}>
                        Restore source
                      </button>
                    )}
                  </div>
                )}
              </article>
            ))}
            <label>
              Draft text
              <textarea
                readOnly
                rows={8}
                value={plainText(draft.blocks, draft.edits)}
              />
            </label>
            {Object.keys(draft.edits).length > 0 && (
              <p className="danger">
                Includes unvalidated user edits. Saving does not verify them.
              </p>
            )}
            <div className="actions">
              {!draft.historical && (
                <button
                  className="primary"
                  disabled={!dirty}
                  onClick={() =>
                    run(async () => {
                      open(
                        await patch<Draft>("drafts/" + draft.id, {
                          base_version: draft.version,
                          order: draft.blocks.map((b) => b.id),
                          edits: draft.edits,
                        }),
                      );
                      setMessage("Changes saved.");
                      await refresh(match.id);
                    })
                  }
                >
                  <Save size={16} />
                  Save changes
                </button>
              )}
              <button
                onClick={() =>
                  run(async () => {
                    await navigator.clipboard.writeText(
                      plainText(draft.blocks, draft.edits),
                    );
                    setMessage("Draft copied.");
                  })
                }
              >
                <Copy size={16} />
                Copy text
              </button>
              <button
                className="danger"
                onClick={() => {
                  if (window.confirm("Delete this saved draft and its edits?"))
                    void run(async () => {
                      await remove("drafts/" + draft.id);
                      open();
                      setMessage("Draft deleted.");
                      await refresh(match.id);
                    });
                }}
              >
                <Trash2 size={16} />
                Delete draft
              </button>
            </div>
          </section>
        )}
      </fieldset>
    </div>
  );
}
