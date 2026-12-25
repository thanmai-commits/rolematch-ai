export type Gaps = {
  analyzed: number;
  items: { skill: string; kind: string; count: number }[];
};
export function Insights({ gaps }: { gaps: Gaps }) {
  return (
    <section className="panel gaps">
      <h2>Skill gaps</h2>
      <p>
        {gaps.analyzed} active jobs analyzed. Only reviewed skills with clear
        results count. Rejected and withdrawn jobs are excluded.
      </p>
      {gaps.items.length === 0 ? (
        <p className="mt-3">
          {gaps.analyzed
            ? "No missing skills in this group."
            : "Review your resume and job requirements, then run a current match."}
        </p>
      ) : (
        <>
          {gaps.items.map((g) => (
            <div className="frequency" key={g.kind + g.skill}>
              <div>
                <strong>{g.skill}</strong> · {g.kind}
              </div>
              <span>
                {g.count} of {gaps.analyzed} (
                {Math.round((100 * g.count) / gaps.analyzed)}%)
              </span>
              <progress
                aria-label={g.kind + " " + g.skill}
                value={g.count}
                max={gaps.analyzed}
              />
            </div>
          ))}
          <p className="mt-4">
            Start by checking your evidence for{" "}
            <strong>{gaps.items[0].skill}</strong>. If it’s new to you, try a
            small practice project before adding it to your resume.
          </p>
        </>
      )}
    </section>
  );
}
