# Phase gates

Each phase needs authorization. Begin with failing acceptance cases. Close with repeatable checks, documented limitations, status and build log. A failed gate requires correction or an explicit scope decision.

|Phase|Deliverable|Exit evidence|
|---|---|---|
|0|Planning and compatibility review|Documents present, links checked, assumptions and deferred checks listed.|
|1|Recheck metadata, resolve isolated locks, create backend and frontend, typed local settings, health route, initial SQLite migration and UI shell.|Clean install from locks, migrate fresh database and restart, test allowed and rejected origins, pytest/HTTPX, Ruff, Vitest, ESLint, typecheck and production build.|
|2|Versioned ingestion, review, export and deletion.|Synthetic PDF/DOCX/TXT, paste/CSV/JSON round trips, corrupt and oversized rejection, duplicate replay and cascade tests.|
|3|Pinned encoder, evidence cache, scoring and labeled baseline.|Offline replay, invalidation, deterministic score tests and comparative report per EVALUATION.md.|
|4|Local templates and optional retrieval-based providers.|Disabled mode makes zero calls. Mock consent, injection, invalid claims, timeouts and 429. Live external tests separately approved.|
|5|Dashboard, application tracking and career analytics across seven responsive views.|Verify status history, comparable rankings and distinct-job gap counts. Playwright covers offline journey, keyboard navigation, narrow viewport and failure recovery.|
|6|Security review, held-out evaluation, usability and load tests.|Reproduce results, record failures and fix critical findings. Review score interpretation with users.|
|7|Docker packaging and least-privilege Linux CI configuration.|Rebuild from pins, test loopback and persistent volumes, scan artifacts. Require hosted AMD64 checks on the approved push.|
|8|Public release and synthetic AWS Amplify showcase.|Pass the [release checklist](RELEASE_ACCEPTANCE.md), including a fresh-machine walkthrough, license and privacy review, explicit publication approval, public HTTPS URL and independent checks with the owner's Mac offline.|

## Phase 0.5 amendment · Release separation

- Phase 0.5 covers documentation and public research only. Phase 1 remains local. No AWS variables, account login or SDK required for startup, tests or builds.
- Phases 2–4 keep synthetic fixtures separate from user storage and record reproducible evidence snapshots. Phase 5 separates the local client from a read-only demo adapter. Phase 6 tests profile isolation and excludes snapshot rendering from inference benchmarks.
- Phase 7 plans GitHub Actions on pull requests and main, standard Linux runners, minimal read permissions, immutable action references and no deploy credentials. Run locked installs, backend tests, lint, type checks, both builds, fixture parity, artifact scans and browser isolation tests. No Amplify builds on development pushes or automatic preview branches.
- Phase 8 selects a reviewed passing commit and records the static artifact digest. Verify Gen 3 Basic, region, remaining shared allowances, logging exposure, no backend and zero paid integrations. Obtain explicit approval for provisioning and publication. Verify digest, then upload only the staged prebuilt directory. Smoke-test deep links, labels, citations and network requests with the Mac offline. Record usage. On failure halt rollout and seek approval to restore the previous verified artifact. If delivery is paused, wait for reset. No upgrade.

## Phase 1 gate · 2026-12-17

Local foundation verified on macOS ARM64. See BUILD_LOG.md for evidence. Linux CI remains future work. Before Phase 2 data endpoints add session and origin tests, then synthetic parser failure cases, import validation, duplicate and version review, export and deletion tests. No Phase 2 implementation authorized.

## Phase 2 gate · 2026-12-17

Session checks preceded ingestion. Completed local resume versions, job imports, review, scoped deletion, export and isolated browser workflows. Synthetic generation remains entirely in memory. The owner approved discarding original uploads. Recheck boundary tests before any changes to the parser or deployment profile.

Phase 3 awaits separate approval. Start with synthetic labels, keyword baseline and evidence checks before comparing pinned local embeddings and the proposed hybrid score. Test offline caching, invalidation on edits and deletions, coverage and eligibility. No model download in Phase 2.

## Phase 3 gate · 2026-12-17

Passed local execution and provisional synthetic evaluation. Baseline and holdout results, failure cases and reproduction steps are in EVALUATION_REPORT.md. Human review is outstanding. Keep v1 immutable. Linux execution, resource limits under sustained concurrency and real document quality require future work.

Phase 4 requires explicit authorization. Start with approved evidence only, deterministic draft operations, rejection of unsupported facts and privacy tests. Optional providers remain disabled. No deployment or paid requests authorized.

## Phase 4 gate · 2026-12-17

Implemented offline selection, conservative hybrid-v2 support, private draft storage, consent, mock provider evaluation and local Resume Studio. See [generation evidence](GENERATION_EVALUATION.md). Ollama installation, model download, coexistence measurement and actual provider testing remain unapproved. Gemini has no live transport. Keep v1 frozen.

The owner approved the Phase 4 Git checkpoint and authorized Phase 5 after remote verification.

## Phase 5 gate · 2026-12-24

Local acceptance passed for seven connected sections, comparable ranking, filtered reviewed skill counts, manual tracking and the read-only synthetic adapter. See [handover](PHASE_5.md) and [execution evidence](BUILD_LOG.md). Retain the Phase 4 schema and frozen evaluation. The owner approved the Phase 5 Git checkpoint. Phase 6 requires separate authorization for adversarial review, fresh labels, load testing and the [participant checklist](WORKFLOW.md#feedback-sheet-for-phase-6). Phase 7 should simplify local startup and verify locked packaging, data volumes and Linux CI.

## Release objective · 2026-12-24

Phase 8 has two checkpoints. First, verify the private installation, static candidate, cost and privacy checks and obtain explicit owner approval before provisioning or publishing. Second, verify the deployed HTTPS site and record the URL, test evidence and limitations. A passing CI run, source repository or local preview alone leaves the release gate open. No later phase is authorized by this planning update.

## Phase 6 validation · 2026-12-24

Owner authorization covers only the [frozen plan](PHASE_6_PLAN.md), local checks and targeted fixes. See [handover](PHASE_6.md) and [findings](FINDINGS_REGISTER.md). Independent judgments and volunteer observations are pending. Require completion or an explicit owner decision to defer them before Phase 7. Packaging, CI, cloud resources and release work remain outside this gate.

**2026-12-25 · CONDITIONAL PASS.** Local security, evaluation, performance, recovery, usability and isolation checks completed. The high-severity historical source mismatch is fixed. See [measured results](PHASE_6.md#results-and-release-decision). The owner approved the Phase 6 Git checkpoint and explicitly deferred both independent human studies. The Phase 6 checkpoint is 2af1d1a.

## Phase 7 · 2026-12-25

[Gate A](PHASE_7.md) passed locally. Keep the production engine, migrations and evaluation records intact. Stop for explicit Git approval. Gate B requires both hosted jobs on the exact approved commit, logs showing CPU inference and browser execution, review of all scanner warnings and verification of the downloaded synthetic manifest. If a job fails, correct the specific failure and obtain approval for a new checkpoint. Only a separately authorized Phase 8 may review hosting and request publication.
