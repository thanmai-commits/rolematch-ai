type Citation = {
  reviewed?: boolean | null;
  text: string;
  locator: string;
  start: number;
  end: number;
  similarity?: number | null;
};
export type Summary = {
  id: string;
  job_id?: string;
  version_id?: string;
  revision_id?: string;
  title: string;
  score: number | null;
  partial: boolean;
  historical: boolean;
  scoring_profile?: string;
  reference_date?: string;
  coverage: number;
  eligibility: string;
};
export type Result = Summary & {
  warnings: string[];
  components: Record<string, number | null>;
  role_citations: Citation[];
  assessments: {
    kind: string;
    requirement: string;
    group?: string | null;
    state: string;
    source_span: string;
    citations: Citation[];
    candidates: Citation[];
    reviewed?: boolean;
  }[];
};
export const score = (s: number | null) =>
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
        {m.historical
          ? "Historical"
          : !m.job_id
            ? "Snapshot"
            : m.reference_date !== new Date().toISOString().slice(0, 7)
              ? "Historical month"
              : "Current"}{" "}
        · {m.partial ? "Partial · excluded from ranking" : "Comparable"}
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
