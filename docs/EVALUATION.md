# Evaluation protocol

## Scoring hypothesis v1

Normalize each applicable component to [0,1]. Store reviewable source spans and reasons for every decision.

|Weight|Component|Initial rule|
|---|---|---|
|35|Required skills|Fraction of distinct required groups explicitly evidenced after case and curated alias normalization. Any alternative satisfies an OR group.|
|25|Semantic relevance|Mean best cosine per responsibility against experience/project chunks, clipped to [0,1]. Surface nearest text as candidate evidence.|
|20|Experience|Mean of available capped relevant months/minimum months and explicit seniority rubric (meets 1, below 0). Merge overlapping intervals and freeze evaluation date.|
|10|Preferred|Same group coverage for optional skills only.|
|5|Education|Fraction of stated education groups met, honoring explicit alternatives.|
|5|Role|Overlap fraction of normalized target role tags supported by resume roles and projects.|

Score = 100 × sum(weight × value) / sum(included weights). Coverage is included weight / 100. Absent or inapplicable job criteria are excluded. For a known requirement with no resume evidence count zero and label unverified. Ambiguous parsing requires review. Missing model or parse failure blocks full scoring. Zero denominator returns null. Round only for display. Initially separate partial results below 50% coverage and compare like profiles. Test sensitivity to this cutoff. Eligibility (e.g. clearance, work authorization) uses explicit meets, conflicts, unknown or not applicable per clause. Never infer from names or location. Display conflicts independently of ranking.

## Synthetic study before claiming quality

Phase 3 target 12 fictional resumes × 30 jobs across five target families and backend engineering. Include junior/senior contrasts, ambiguous aliases, negation, missing dates, irrelevant keyword lists and eligibility conflicts. Two reviewers if available label relevance 0–3, requirement kind, acceptable evidence spans and missing facts before seeing predictions. Record disagreements, adjudicate and disclose single-reviewer bias. Split by template family into development and frozen holdout with distinct resume and job wording. Include positives and hard negatives per query. Version labels and hashes.

Compare normalized keyword coverage, semantic alone and hybrid on identical pools. Report per-role and macro nDCG@5, Recall@5 (grade ≥2), required/preferred extraction precision, recall and F1, citation support precision and missing-evidence recall. Inspect false positives and report sample counts. Keep simpler baseline if hybrid fails to improve holdout ranking or loses evidence precision. Require every displayed factual claim traceable and zero unsupported generated claims in adversarial fixtures. Test deterministic ties, all-null, duplicate skills and rounding. MiniLM quality on this task is unknown. Try another model only after documenting systematic failures.

## Performance protocol

Record commit, locks, model SHA, OS, chip, RAM, power mode, threads, seed, input sizes and cache state. Separate cold start, parsing by format, embedding by chunk count, uncached pair, cached pair, end-to-end API, optional generation by provider and batch jobs/second. Use synthetic 1/3/10-page documents and 10/100/1,000 jobs. Clear only isolated test caches. Report cold runs separately. For warm tests use 10 warmups then three 60-second samples per level, recording counts, p50/p95/p99, failures, timeouts, CPU and peak memory. Avoid tail claims with sparse samples.

Increase local concurrency 1, 5, 10, 25 then double only with headroom. Stop on memory pressure, sustained errors above 1% or runaway queues. Distinguish active evaluations from queued requests. Sub-500 ms and 1,000+ concurrent evaluations remain unverified targets. No benchmark has run.

## Phase 3 execution

See the [reproducible evaluation report](EVALUATION_REPORT.md). This supersedes the planning statement that no preliminary measurements exist. Full Phase 6 load tests remain outstanding.

Frozen relevance rubric, assessed for technical fit independently of eligibility

|Grade|Guidance|
|---|---|
|0|Unrelated duties and no material supporting evidence.|
|1|Adjacent responsibilities or isolated overlap with major gaps.|
|2|Credible adjacent fit with material supporting evidence and some gaps.|
|3|Directly aligned work and strong support for the main technical needs.|

Aliases and skill boundaries are versioned in backend/rolematch/aliases.json. Distinct skill groups within each kind count once. Explicit OR alternatives share a group. Negations, objectives and ambiguous wording can cause abstention. A known unsupported criterion contributes zero in its applicable dimension. Unknown classifications remain visible. Coverage describes available dimensions, not certainty. Scores below 50% coverage are partial. A zero denominator produces no score.

v1 recognizes limited English formats. A responsibility must have recognizable duty wording. Experience uses only reviewed experience text containing an explicit YYYY-MM to YYYY-MM or present interval and the target skill on the same line. Count inclusive calendar months once across overlaps, with present frozen to December 2026. Generic tenure and explicit seniority criteria have conservative rules. Unknown duration means zero support and an unknown diagnostic. Education is literal degree-level evidence. Eligibility recognizes reviewed explicit sponsorship statements for no-sponsorship clauses. Other conditions such as clearances stay unknown. Do not use these heuristics as credential verification, hiring probabilities or ATS scores.
