# Phase 5 · local workspace complete

**2026-12-24 · Phase 5 checkpoint approved.** Phase 4 passed and was committed and pushed with approval. Local HEAD and GitHub main were verified at [d0a8bdd](https://github.com/thanmai-commits/rolematch-ai/commit/d0a8bddb598fa5534c31aa23a80518b2e4b4b64d). The owner approved committing and pushing Phase 5 to main. Await the Phase 6 master prompt. No deployment is authorized.

The seven sections now support a private workflow from evidence review through manual application tracking. Try the [student walkthrough](WORKFLOW.md), read the [handover](PHASE_5.md) and see [test evidence](BUILD_LOG.md). The opt-in suite passed 126 backend, six frontend and seven Chrome tests. No change to dependencies, migrations or frozen evaluation. Alembic head remains fa964b0605cb. No personal database migration or provider activation.

The fictional showcase works locally. There is no verified public URL. The [Phase 8 release](RELEASE_ACCEPTANCE.md) requires a public HTTPS demo accessible from a resume with the owner’s Mac offline. AWS Amplify Gen 3 Basic remains conditional on eligibility, verified cost controls and explicit approval. Browser-native processing of visitors’ own resumes remains a [later proposal](PRODUCT_SPEC.md#post-release-proposal).

## Historical Phase 4 verification · 2026-12-24

The local gate passed with 118 backend, six frontend and five Chrome checks. Compound requirement citations were corrected. An offline check verified exclusion before approval, user edits, persistence in a fresh application and original immutability. See [generation evaluation](GENERATION_EVALUATION.md). Ollama and Gemini were tested with mocks. Human label review, combined model memory measurement and broad ranking validation remain outstanding.

## Historical Phase 3 gate

Start with the [local setup](../README.md). Phase 4 requires separate authorization. No personal database was migrated. No hosted deployment.

On 2026-12-17 the project owner completed the manual walkthrough and reproduced the evaluation. The owner’s real-model runs passed all 58 backend tests and all four browser tests. See the [acceptance record](BUILD_LOG.md). Independent review of the synthetic relevance labels remains open.

Head 17173c4e34f6 adds the local cache and reports. The optional setup command is required for new matches. The local-only Match Details view handles reviewed snapshots, comparisons and saved results. Read the [synthetic evaluation](EVALUATION_REPORT.md) before citing results. No human labels or load guarantees. The static demo remains isolated.

## Historical Phase 2 gate

Verified with temporary databases on macOS ARM64. Head 27ff7287846e extends the foundation. Resume Library and Job Inbox now import, review and delete local records. Settings exports JSON and clears local data with confirmation. No changes to AWS or AI provider state. Public demo is still static and has no private client. See [execution evidence](BUILD_LOG.md) and [remaining risks](THREAT_MODEL.md).

The Phase 2 gate required preserving unknowns and distinguishing related passages from evidence.

## Design index

- [Product](PRODUCT_SPEC.md), [architecture and schema](ARCHITECTURE.md), [HTTP contract](API_CONTRACT.md)
- [Security](THREAT_MODEL.md), [costs](COST_MODEL.md), [evaluation](EVALUATION.md), [audit trail](BUILD_LOG.md)

Assume English, single-user local storage and no original file retention. Original uploads must be discarded after processing. Changing retention requires documented approval. Before evaluation recruit a second reviewer if possible. Before release resolve naming collisions. External quotas and legal eligibility remain unresolved and do not block local development. Native ML dependencies, parser hardening on additional platforms, memory under concurrent inference and ranking quality require further testing.

Phase 0 remains complete. [ADR 002](ADR-002.md) selects local first, then a static Gen 3 Basic demonstration required for final release. The account plan, regional eligibility, log settings and unused allowances have not been verified. These gate hosting only. No repository connection, cloud change or deployment occurred.

## Historical Phase 1 gate

Phase 1 verified on macOS ARM64. Apache-2.0 selected. Local health and database readiness are connected. Remaining pages are placeholders. No ingestion, inference, external providers or cloud operations. See BUILD_LOG.md for checks. Phase 2 should begin with access controls and synthetic ingestion tests only after approval.
