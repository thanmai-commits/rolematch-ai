# Hybrid-v2 · synthetic evaluation, study 6

**No evidence of a ranking win over hybrid-v1.** Both hybrids returned 23 of 24 relevant roles in 60 held top-five slots. The simple keyword method tied their precision and recall and led on development nDCG. Retain the baseline. The production rationale for v2 is stricter evidence handling, explicit dates and explanations. None of these measurements predict hiring or ATS outcomes.

## Design and provenance

The [protocol](PHASE_6_PLAN.md), [corpus, labels and code digests](../backend/study6/freeze.json) preceded scoring. Eighteen fictional profiles and 36 short job descriptions across six equally represented disciplines make 648 graded and scored pairs. Separate profiles and postings form six development pools of 18 and twelve held pools of 18. The other 324 cross-split pairs are excluded from estimates. Each split contains 24 pairs graded at least 2. Repeated skills, sentence patterns and a common taxonomy limit generalization. The same AI assistant contributed examples, judgments and implementation. The split is internal. There were zero human reviewers and zero human judgments. Disagreement, agreement and adjudication are unavailable. Give two reviewers separate copies of the [36-pair worksheet](../backend/study6/blind.md) before sharing any outputs. Follow [these instructions](WORKFLOW.md#blank-phase-6-observation-worksheet).

Grades are 0 unrelated, 1 isolated overlap, 2 credible fit with gaps and 3 strong. Eligibility is separate. Each method ranks the same 18 jobs per query. Descending scores, nulls last, then ascending job index. No empty ideals or relevant sets. nDCG uses gain 2^grade − 1 and discount 1/log2(rank + 1). Recall and precision use grade ≥2, with five slots even if few jobs qualify. Averages weight profiles equally. The family is the query's field. Per-family held samples contain only two profiles each.

- Keyword uses the frozen unweighted lexical group hit fraction. Legacy lexical rules can credit unreviewed terms. Semantic uses the strongest nonnegative retrieved duty cosine per recognized duty, averaged across duties. Similarity does not prove a qualification. A missing duty score puts 18/108 development and 60/216 held pairs at the bottom for that method.
- Both hybrids use the same CPU MiniLM vectors, role-sentence-v1, December 2026 and job lines classified by the existing parser. The historical call defaults to that month. Production passes it explicitly and applies review, context and qualification checks. Weights are required 35, semantic 25, experience 20, preferred 10, education 5 and role 5. Unavailable components drop out of the denominator. See [raw configuration and predictions](../backend/study6/results.json). Nineteen held scores changed between profiles without changing aggregate ranking metrics.
- The original 12 × 30 [v1 study](EVALUATION_REPORT.md) remains separate. Its checksum passed and its temporary replay was byte-identical. Its original held nDCG@5 was 0.936 keyword, 0.567 semantic and 0.954 hybrid-v1. No historical artifacts were overwritten.

## Ranking

Each cell gives **nDCG / recall / precision**, all at five.

|Split and family|Keyword|Semantic|Hybrid-v1|Hybrid-v2|
|---|---|---|---|---|
|dev · macro|0.9632 / 0.9306 / 0.7333|0.4967 / 0.4722 / 0.3667|0.9501 / 0.8194 / 0.6333|0.9554 / 0.8194 / 0.6333|
|dev · Backend|1.0000 / 1.0000 / 0.4000|0.3468 / 0.5000 / 0.2000|0.9696 / 1.0000 / 0.4000|0.9696 / 1.0000 / 0.4000|
|dev · Cloud|1.0000 / 0.8333 / 1.0000|0.2878 / 0.3333 / 0.4000|0.9349 / 0.6667 / 0.8000|0.9349 / 0.6667 / 0.8000|
|dev · DevOps|0.9359 / 1.0000 / 0.8000|0.7035 / 0.7500 / 0.6000|0.9517 / 1.0000 / 0.8000|0.9833 / 1.0000 / 0.8000|
|dev · Infrastructure|1.0000 / 1.0000 / 0.8000|0.2722 / 0.2500 / 0.2000|0.9481 / 0.7500 / 0.6000|0.9481 / 0.7500 / 0.6000|
|dev · Platform|0.8951 / 1.0000 / 0.8000|0.8988 / 0.7500 / 0.6000|0.9481 / 0.7500 / 0.6000|0.9481 / 0.7500 / 0.6000|
|dev · Reliability|0.9481 / 0.7500 / 0.6000|0.4711 / 0.2500 / 0.2000|0.9481 / 0.7500 / 0.6000|0.9481 / 0.7500 / 0.6000|
|held · macro|0.9747 / 0.9722 / 0.3833|0.6097 / 0.6528 / 0.2500|0.9846 / 0.9722 / 0.3833|0.9846 / 0.9722 / 0.3833|
|held · Backend|1.0000 / 1.0000 / 0.4000|0.5688 / 0.7500 / 0.3000|0.9872 / 1.0000 / 0.4000|0.9872 / 1.0000 / 0.4000|
|held · Cloud|1.0000 / 1.0000 / 0.4000|0.3197 / 0.2500 / 0.1000|0.9872 / 1.0000 / 0.4000|0.9872 / 1.0000 / 0.4000|
|held · DevOps|0.9614 / 1.0000 / 0.4000|0.7049 / 0.5000 / 0.2000|1.0000 / 1.0000 / 0.4000|1.0000 / 1.0000 / 0.4000|
|held · Infrastructure|0.9662 / 1.0000 / 0.5000|0.7917 / 0.8333 / 0.4000|0.9980 / 1.0000 / 0.5000|0.9980 / 1.0000 / 0.5000|
|held · Platform|0.9784 / 1.0000 / 0.3000|0.5923 / 0.7500 / 0.2000|1.0000 / 1.0000 / 0.3000|1.0000 / 1.0000 / 0.3000|
|held · Reliability|0.9420 / 0.8333 / 0.3000|0.6809 / 0.8333 / 0.3000|0.9350 / 0.8333 / 0.3000|0.9350 / 0.8333 / 0.3000|

## Extraction, evidence and abstention

One observation per job line for the frozen kind metric. Counts are true positive / predicted / labeled. Each split has 18 jobs.

|Kind|Development counts|Precision / recall / F1|Held counts|Precision / recall / F1|
|---|---|---|---|---|
|Required|21 / 21 / 21|1 / 1 / 1|23 / 23 / 26|1 / .885 / .939|
|Preferred|19 / 19 / 19|1 / 1 / 1|20 / 20 / 20|1 / 1 / 1|

Post-hoc exact skill group check on the explicitly annotated technical groups only, with AND split and OR treated as one set. Required 25/25/25 development, 30/30/30 held. Preferred 18/18/18 on both. Precision, recall and F1 all 1 in that restricted slice. Three extra “Minimum qualification: Linux” lines (jobs 19, 23, 30) have kind labels and were missed. They lack separate group tags. Counting them as additional required groups in a sensitivity check gives 30/30/33, precision 1, recall .909, F1 .952. Never infer perfect qualification extraction from the narrow slice.

- Correct cited reviewed line IDs divided by all cited IDs for supported tagged skill groups were 64/64 development and 105/105 held. Missing-evidence recall against tagged groups with no acceptable reviewed line was 194/194 and 471/471. This excludes role inference, duration, generic certification, degree, similarity candidates and untagged lines. Evidence labels reflect the author's narrow reading of these short fixtures.
- An initial evaluator interpreted the slash in CI/CD as OR, yielding 104/104 citations and 460/472 missing on held. A failing regression prompted a literal taxonomy check and a full replay. [Original counters and digest](../backend/study6/metric_correction.json) retained. All 648 prediction rows, grades, coverage, eligibility and rankings compared equal. No scoring or label changes.
- Unresolved assessments were 36/390 (9.2%) development and 170/936 (18.2%) held, including 98 unknown and 72 ambiguous held. No unverified states. Coverage in development was 50% ×18, 70% ×6, 75% ×72, 90% ×6, 95% ×6. Held was 50% ×48, 70% ×12, 75% ×120, 80% ×12, 95% ×24. No hybrid abstentions or pairs below 50%. This study poorly tests the lower tail. Separate workflow cases exercise partial results.
- Eligibility matched the specified labels for 2 conflicts, 4 meets and 12 unknown development and 12 conflicts, 9 meets and 39 unknown held. The remaining 90 and 156 had no condition. Most explicit cases used short sponsorship declarations. Unknown clearance or citizenship needs human checking.

## Error review and sensitivity

Use zero-based profile/job indices from the raw file.

- Profile 13 missed job 27 (grade 2, 40.34). Linux matched, Grafana and preferred Python did not. Job 32 (grade 1) ranked second at 70 with Go alone, 50% coverage and an explicit sponsorship conflict. Strong overlap on a sparse denominator can displace broader fit. Profile 7 even scored 100 for job 19 with only 50% coverage and ambiguous lines.
- Profile 17 ranked job 18 fourth despite grade 0. Azure satisfied one alternative, Python was missing and unreviewed Terraform did not count. V1 scored 46.39 and v2 33.05. Profile 10 had a .411 duty similarity to job 18 despite grade 0. A related project or role name is insufficient proof. No human reviewer has checked inferred role evidence.
- “Learning Jenkins and Helm” in profile 10 and absent dates in profile 15 illustrate why positive-looking tokens cannot establish qualification or tenure. Reviewed statements may be copied. Repeated text cannot establish extra years. Tests separately exercise overlapping months, negation, certificate and degree ambiguity, distinct-job gap counts and historical source identity. The held examples cannot quantify all such risks.
- Development-only cutoff simulation kept 18/18 jobs per query at 40% and 50%, nDCG .95536, recall .81944 and precision .63333. At 60% it kept 15/18 and fell to .86206, .77778 and .60000 with the original ideal and denominator. Shifting ten weight points from semantic to required left all three aggregate metrics unchanged. No holdout tuning. Keep the existing policy pending independent labels.

Reproduce from backend with the installed snapshot using `.venv/bin/python -m study6.evaluate`. See [full verification](PHASE_6.md#reproduce-the-checks). No network inference or production data is needed.
