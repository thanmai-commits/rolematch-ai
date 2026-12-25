# Phase 6 · engineering handover

**CONDITIONAL PASS.** Started from a clean [5828f2b](https://github.com/thanmai-commits/rolematch-ai/commit/5828f2b8792cf22ead280e6703bf353b7f054df1). Alembic head fa964b0605cb, unchanged. No new dependency, migration, provider or scoring profile. The owner approved the Git checkpoint and explicitly deferred independent relevance review and student usability testing on 2026-12-25. Independent reviewers and volunteer participants have contributed zero judgments or observations.

## Results and release decision

We found a historical report could open a newer job description. That high-severity defect is corrected. The original job and its report now stay together, with a separate action to compare the latest version. Ambiguous writes are rejected. Database contention returns recovery guidance. The keyboard path, contrast and missing-script fallback were improved. No unresolved critical or high finding was identified within the tested scope.

|Evidence|Result|
|---|---|
|Backend|158 passed with 3 opt-in skips by default. With the installed MiniLM, 161 passed, zero skipped or failed, three existing native deprecation warnings. Original reviewed records remained unchanged in draft tests.|
|Frontend|7 unit, 9 Chrome workflow and 3 additional static-only tests passed, no failures or skips in final runs. Both builds, lint, type and formatting checks passed.|
|Matching|Held nDCG@5 was .97466 keyword, .60972 semantic and .98455 for both hybrids. Synthetic labels only. Coverage can inflate sparse results and three required lines were missed. V1 replay matched byte for byte.|
|Studio|40 of 40 automatic spans matched approved offsets across ten new job-only cases, zero unsupported additions observed. Approved source statements can still be false. Provider transports were mocked.|
|Performance|Apple M6 with 16 GiB. Median API time in-process was 11.435 ms for a small uncached pair with a warm model, 2.413 ms with reusable vectors and .690 ms for a stored report GET. First encoder initialization took 2.30 s. At 25 simultaneous distinct POSTs, one fresh evaluation succeeded and 24 received 429. All burst recovery checks passed.|
|Human work|No independent relevance labels or usability sessions. No owner-run Phase 6 timings. The automated checks cannot establish comprehension, real-world relevance or full accessibility.|

The local engineering checks are complete. **Phase 7 is on hold.** The deferral resolves the checkpoint decision. Phase 7 awaits a separate master prompt. Remaining risks include unencrypted local files, retained exports, incomplete parsing, trusted same-account processes, misleading reviewed claims and continuing native work after timeout. See the register for follow-up actions. No public resume link is available.

## Suggested resume statements

- Built a reproducible evaluation comparing four approaches on 648 AI-labeled fictional pairs, with 216 pairs in held ranking pools. Avoid describing the result as accuracy or independent validation.
- Reduced median historical job lookup from 1,407 to 14.8 ms on a seeded 1,000-job SQLite library on Apple Silicon, measured over 20 warm in-process requests per version.
- Exercised 223,735 successful local HTTP reads across twelve one-minute windows on a 100-job synthetic library with zero observed request errors. These were dashboard, filter, gap and application reads. Do not describe them as model evaluations or public service traffic.

## What to inspect

- [Protocol](PHASE_6_PLAN.md) and [findings register](FINDINGS_REGISTER.md) separate observed problems from scope limits. [Security review](SECURITY_REVIEW.md) covers the trusted local account, worker containment, WAL snapshots, provider mocks and data handling.
- [Strict decoding](../backend/rolematch/json_input.py) rejects duplicate keys and nonstandard constants. [Request guards](../backend/rolematch/security.py) preserve session and size checks. [Storage failures](../backend/rolematch/main.py) now prompt a refresh. [Opportunity projection](../backend/rolematch/workspace.py) and [dashboard navigation](../frontend/src/Dashboard.tsx) distinguish the originally matched job revision from the one available for rematching.
- [Study scripts](../backend/study6/) and [regression tests](../backend/tests/test_phase6.py) use fictional inputs. [Ranking](EVALUATION_V2_REPORT.md) and [performance](PERFORMANCE_REPORT.md) document denominators, comparisons and limits. No changes to the frozen v1 corpus or reports.
- [Usability review](USABILITY_REPORT.md), [static tests](../frontend/static.spec.ts) and [showcase](../frontend/src/Showcase.tsx) cover keyboard navigation, source and setup links, safe fallbacks and the timed route. An actual public HTTPS link remains a [Phase 8 requirement](RELEASE_ACCEPTANCE.md). Verify eligibility, cost and privacy before separately approving AWS Amplify Gen 3 Basic. No AWS changes, paid calls or live external AI. Registry and official reference checks were the only external research. Mandatory service cost remains $0.

## Local review

Use the installed environments. Terminal 1 initializes a temporary library. A new mktemp invocation creates a different library. For restart, keep the terminal open and repeat only the uvicorn line after Control-C.

```sh
cd ~/Developer/OpenSource/rolematch-ai/backend
unset ROLEMATCH_OLLAMA ROLEMATCH_LIMITS
ROLEMATCH_DATA_DIR=$(mktemp -d) && export ROLEMATCH_DATA_DIR
: "${ROLEMATCH_DATA_DIR:?Temporary directory required}"
.venv/bin/alembic upgrade head
.venv/bin/uvicorn rolematch.main:create_app --factory --host 127.0.0.1 --port 8000 --no-access-log --no-proxy-headers
```

Terminal 2

```sh
cd ~/Developer/OpenSource/rolematch-ai/frontend
npm run dev
```

Open [the local UI](http://127.0.0.1:5173). Use the [owner checklist](WORKFLOW.md#owner-acceptance-checklist) with disposable data.

- [ ] Confirm the keyboard skip action reaches the page heading. Review TXT evidence and three jobs including the one-line partial example in the worksheet.
- [ ] Compare the current results, eligibility and partial view. Trace a citation. Filter and verify the gap denominator changes.
- [ ] Review a new classification after matching. Open the historical row and confirm it shows the old revision. Rematch latest and confirm the new classification.
- [ ] Save a template draft, edit one item, check the unvalidated label, reopen the draft and compare the original.
- [ ] Record a manual submission, correct its status and restart. Export outside the repository. Delete a test version and confirm retained application history. Delete its job and verify removal.
- [ ] Stop both servers. Follow the [separate static preview](../README.md#static-preview) and time the recruiter route. Record any help needed separately from automated timings.

## Reproduce the checks

Stop local development servers first. Keep model weights and data outside the checkout. The first study command verifies v1 in a temporary directory and compares existing v2 output in memory. The performance commands replace only their own synthetic measurement files. To preserve the recorded evidence use a disposable copy of the source and existing isolated environment, or save the three JSON files separately before rerunning. Run benchmarks separately from tests on an idle machine.

```sh
cd ~/Developer/OpenSource/rolematch-ai/backend
unset ROLEMATCH_OLLAMA ROLEMATCH_LIMITS
uv lock --check --offline
uv pip check
uv audit --locked
.venv/bin/ruff check .
.venv/bin/ruff format --check .
(ROLEMATCH_DATA_DIR=$(mktemp -d) && export ROLEMATCH_DATA_DIR && .venv/bin/alembic upgrade head && .venv/bin/alembic check)
ROLEMATCH_REAL_MODEL=1 .venv/bin/python -m pytest -q
shasum -a 256 -c evaluation/v1.sha256
.venv/bin/python -m study6.evaluate
.venv/bin/python -m study6.probes
.venv/bin/python -m study6.history
.venv/bin/python -m study6.load
```

The history command repeats the capacity section and saves only the historical recheck. Reruns use the current source, so expect the optimized query in both diagnostic files. The [performance report](PERFORMANCE_REPORT.md) identifies the earlier application states. The last command runs for approximately 12 minutes and can occupy most cores. Use only when the computer is available. Registry audits require a network connection. Local evaluation uses the installed weights.

```sh
cd ~/Developer/OpenSource/rolematch-ai/frontend
npm ls --depth=0
npm audit --ignore-scripts
npm test
npm run lint
npm run typecheck
node_modules/.bin/prettier --check src/*.ts src/*.tsx src/style.css *.ts index.html
npm run build
npm run build:demo
node_modules/.bin/playwright test --config static.config.ts
ROLEMATCH_REAL_MODEL=1 npm run test:e2e
```

## Recovery

1. For 403 reconnect and inspect current state. Never replay consent automatically. For 409 reload the latest draft, version or timeline before reapplying an edit.
2. For 429 or timeout allow outstanding work to finish and look for the saved result. One native thread can keep working after a client has stopped waiting. The next request can reuse a completed report.
3. For 503 check readiness, available storage, the private folder and any second writer. Stop duplicate services. Never delete journal files to resolve contention. Protect an offline backup before any repair. With a pending checkpoint close active downloads and verify a fresh export.
4. For a model error, check the configured cache location and verify local integrity with `.venv/bin/python -c 'from rolematch.model_setup import directory, verify; verify(directory())'` from backend. Preserve failing files for diagnosis. Do not accept substitute scores. Recheck a known-good model on a disposable database to separate weight damage from invalid vectors. No automated cache purge is provided.
5. For missing static assets or invalid examples, stop preview, rerun the snapshot parity check and rebuild the static profile. Keep publication blocked on unexplained drift. A browser reload cannot fix an incomplete build.

## Ten interview questions

1. **Why is this a local security model?** The owner controls the OS account. Loopback, session pairing and origin checks protect against unwanted browser requests. A hostile local process is outside that model.
2. **Why reject repeated JSON keys?** Different consumers can choose different values. Rejecting ambiguous objects before validation keeps the user’s selection and persisted operation consistent.
3. **Why keep two revision IDs?** A report must lead to the source it scored. Only an explicit rematch should use the newer requirements.
4. **What does a successful delete mean in WAL mode?** New readers see the committed deletion. An existing reader can finish an older snapshot, defer truncation and retain an exported copy.
5. **How is automatic drafting constrained?** The planner accepts bounded selections of approved IDs. The renderer recovers source text and offsets locally. A user’s own edits remain unvalidated.
6. **Why freeze labels first?** It limits feedback from observed predictions. Common authorship still biases the study, so independent blind labels are needed.
7. **Why use nDCG and recall together?** nDCG rewards placing strongly graded jobs early. Recall measures how many of the relevant opportunities appear in five slots.
8. **What does vector reuse save?** A new pairing can reuse encoded source chunks and still run retrieval, assessment and persistence. A report hit can skip that whole computation.
9. **Why distinguish 429 from a successful evaluation?** A rejection protects capacity but produces no new match. Identical waiters can also share one evaluation. Counting either as fresh work inflates throughput.
10. **How does the public example stay separate?** A dedicated static entry imports precomputed snapshots. Tests inspect emitted files and browser requests with the API stopped. Release identity and hosting checks are separate from engine provenance.

Proposed commit message after approval — `test: validate local security, ranking, capacity and showcase isolation and fix historical navigation`.
