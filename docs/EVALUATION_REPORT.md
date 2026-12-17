# Phase 3 evaluation · synthetic v1

**Decision.** Use hybrid-v1 as the local exploration default. Retain the keyword comparator. Its holdout nDCG is only 0.018 below hybrid. Do not claim general superiority. Semantic retrieval is useful for finding related passages but poor at establishing explicit qualifications.

## Protocol

The [frozen corpus](../backend/evaluation/corpus-v1.json) contains 12 fictional two-line profiles, 30 postings and 360 graded pairs. An AI assistant authored all labels, role tags, qualification groups and acceptable evidence lines. No independent human reviewed them. The profiles simulate reviewed experience for the date and eligibility rules. The labels are judgments of technical relevance, independent of eligibility.

Each split has six distinct profiles and fifteen jobs, with one profile per role. Development uses narrative resumes and Responsibilities/Required/Preferred postings. Holdout uses different resume wording and You will/Must have/Preferred skill postings. Required terms overlap by design. Both partitions are small, English, stylized and share the same author and taxonomy. Grades and family membership were frozen before predictions. The unweighted keyword run preceded hybrid scoring. No parameter tuning on holdout. This holdout is now observed. Use new hidden examples for future tuning cycles.

Every method scored all 360 pairs in [raw results](../backend/evaluation/results-v1.json). The two within-family pools contribute 90 ranked pairs each. The remaining 180 mix development and holdout sources and are recorded separately at pair level, never used to tune or calculate within-split results. All methods see identical pools and ties break by fixture order. No partial results occurred within those pools.

Keyword scores the share of distinct required and preferred skill groups supported, with equal weight. Semantic scores best clipped cosine for the responsibility against work evidence. Hybrid uses the original six weights and renormalizes applicable dimensions. For each resume, order its 15 jobs and compare the first five. nDCG uses gain 2^grade − 1 and log2(rank + 1) discount. Recall uses grade ≥2. Aggregate ranking is the mean of six queries.

## Ranking

Each cell shows nDCG@5 / Recall@5. One query per role per split. Rounding is for display only.

|Split and resume family|Keyword|Semantic|Hybrid|
|---|---:|---:|---:|
|Dev · Cloud|.949 / 1|.975 / 1|1 / 1|
|Dev · Backend|.965 / 1|.996 / 1|.996 / 1|
|Dev · DevOps|.927 / .667|.480 / .667|.990 / 1|
|Dev · SRE|.990 / 1|.649 / .667|1 / 1|
|Dev · Platform|1 / 1|.581 / .600|1 / 1|
|Dev · Infrastructure|.990 / 1|.793 / .667|1 / 1|
|**Dev mean**|**.970 / .944**|**.746 / .767**|**.998 / 1**|
|Holdout · Cloud|.831 / .667|.810 / .667|.940 / 1|
|Holdout · Backend|.821 / .500|.356 / .500|.821 / .500|
|Holdout · DevOps|.994 / 1|.819 / .500|1 / 1|
|Holdout · SRE|1 / 1|.753 / .600|1 / 1|
|Holdout · Platform|.995 / 1|.344 / .500|.995 / 1|
|Holdout · Infrastructure|.977 / 1|.320 / .250|.969 / 1|
|**Holdout mean**|**.936 / .861**|**.567 / .503**|**.954 / .917**|

## Extraction and evidence

Required and preferred extraction is a shared upstream operation. Evaluate exact posting lines against frozen kinds once per job. A required years clause counts toward required extraction. The citation check uses the two labeled skill groups per pair, with explicitly acceptable resume-line IDs. Keyword and hybrid share this proof rule. Semantic-only makes no supported/missing claims, so proof precision and missing recall are undefined for that baseline. For comparison we measure how often its top related candidate actually points to a labeled supporting line, including cases with no acceptable support.

|Split|Required P/R/F1|Preferred P/R/F1|Proof precision|Missing recall|Top candidate support|
|---|---|---|---|---|---|
|Dev|1/1/1 (16)|1/1/1 (15)|38/38|142/142|36/180|
|Holdout|1/1/1 (16)|1/1/1 (15)|49/49|131/131|36/180|

All per-role P/R/F1, proof precision and missing recall were 1 on the measured subsets. Counts below use posting family for extraction and resume family for citations. The JSON report contains the complete rates including per-role top-candidate results.

|Family|Dev required / preferred|Dev supported / missing|Holdout required / preferred|Holdout supported / missing|
|---|---|---|---|---|
|Cloud|4 / 3|6 / 24|3 / 2|8 / 22|
|Backend|3 / 3|5 / 25|2 / 2|5 / 25|
|DevOps|3 / 3|6 / 24|2 / 2|8 / 22|
|SRE|2 / 2|7 / 23|3 / 3|8 / 22|
|Platform|2 / 2|7 / 23|3 / 3|9 / 21|
|Infrastructure|2 / 2|7 / 23|3 / 3|11 / 19|

**Failure analysis.** Zero-based holdout profile 6 entered the hybrid top five for job 22, an observability role graded zero, at 25.59/100. Its Linux overlap does not establish Grafana or Prometheus. Profile 7 ranked job 28 at 53.59 despite grade 1. A Python alternative did not establish platform experience. Infrastructure nDCG decreased versus keywords and backend recall remained 0.5. A top-five slot is not a recommendation threshold. Very high extraction rates reflect explicit templates. This evaluation does not measure OCR, parsing real layouts, unstructured skill recall, date accuracy, eligibility accuracy or human agreement.

## Reproduction and review

From backend after explicit model setup, run the following. The report and observation commands overwrite only the corresponding generated result files.

```sh
shasum -a 256 -c evaluation/v1.sha256
.venv/bin/python -m evaluation.run --keyword
.venv/bin/python -m evaluation.run
.venv/bin/python -m evaluation.observe
.venv/bin/python -m evaluation.review > /tmp/rolematch-review.csv
```

[Baseline](../backend/evaluation/keyword-v1.json) and [performance observations](../backend/evaluation/observations.json) are retained separately. Two full evaluations on this Mac produced the same result file SHA-256, 5f4142370f3f6d3a01a82b8ad76c54c85b8826686c87f9abe44d42200b83873a. Small numerical differences across CPU libraries are possible.

Give each reviewer a separate blank worksheet, never the predictions. Use the rubric in [EVALUATION.md](EVALUATION.md). Independently record a grade, one classification per posting line, exact supporting resume line numbers or missing, and rationale. Preserve both originals privately. Compare disagreements by pair ID before adjudication. Publish counts, agreement and changes only after actual review. Keep v1 frozen and write separate v2 labels.

## Preliminary performance

Apple M6, 12 logical CPUs, 16 GiB, macOS 27.3 ARM64, Python 3.15.3, Torch 2.16.0 CPU with two intra-op threads. Source baseline 93f6bd0 plus uncommitted Phase 3 changes. Model 1110a243fdf4706b3f48f1d95db1a4f5529b4d41. uv.lock SHA-256 819a685b8788a34556f355323b795c9778d79dfd6b33336e55c9a378ec3abcfe. Fixed generated inputs, no randomized sampling. Power mode and filesystem cache state uncontrolled. Separate process per observation run, no parallel traffic.

|Operation|Sample and result|
|---|---|
|First encoder initialization including imports and verification|1,520.4 ms on final run, 2,519.2 ms on earlier run|
|16 short passages, CPU encoding|10 warmups, 20 samples, median 6.791 ms|
|One exact query over 16 resident vectors|10 warmups, 100 samples, median 0.004 ms|
|Warm model and new owner pairs, no persisted vector hits|10 samples, median 12.717 ms|
|Existing report via identical POST|10 warmups, 30 samples, median 0.798 ms|
|Ten sequential new reports with one new shared resume and ten previously embedded jobs|36.24 ms total in one batch|
|Process memory|100.8 MiB RSS before model construction, 564.9 MiB process peak|

Match timings include in-process HTTPX, session validation, service and temporary SQLite access, excluding network transport and ingestion. Each synthetic pair uses 16 short evidence lines, one responsibility and two skills. No observed request failures in these samples. No sustained load, tail percentiles, production latency or concurrent evaluation claims. Full load protocol is Phase 6.
