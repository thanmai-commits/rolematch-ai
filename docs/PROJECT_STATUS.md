# Phase 4 · local drafting complete

**Phase 5 entry decision · 2026-12-24.** Phase 4 passed locally. At review, local main and cached origin/main both pointed to a4bc48e. The Phase 4 changes still awaited owner review and a separate approved commit and push. Stop at this checkpoint before any Phase 5 implementation. See the [checkpoint evidence](BUILD_LOG.md#2026-12-24--phase-5-entry-check).

The local gate passed with real MiniLM, deterministic templates and mocked generative providers. See [setup](../README.md), [generation evaluation](GENERATION_EVALUATION.md) and [execution log](BUILD_LOG.md). Head fa964b0605cb extends 17173c4e34f6. Only isolated test databases were migrated. Back up persistent data before intentional migration.

Use current hybrid-v2 reports, reviewed job classifications and individually approved reviewed blocks. Old v1 reports are historical. The original evaluation reproduced byte-for-byte. Human label review and broad ranking validation are outstanding. No Ollama installation, generative model download, real provider inference, personal database migration, cloud change or deployment. Combined Ollama and MiniLM memory remains unmeasured. Gemini is mock-only. Phase 5 needs separate authorization.

## Phase 4 verification · 2026-12-24

The local implementation passed revalidation with 118 backend, six frontend and five Chrome tests. Two new regression cases cover partial support for a compound job requirement in Resume Studio. A separate offline check verified that excluding a previewed item, editing the draft, reopening it in a fresh application instance and deleting it left both source versions unchanged. Phase 5 has not started.

The [Phase 8 public HTTPS showcase](RELEASE_ACCEPTANCE.md) is required for release. The current static shell has no interactive examples or verified public URL. Publication and infrastructure remain unauthorized. Browser-native analysis of personal resumes is a [post-release proposal](PRODUCT_SPEC.md#post-release-proposal).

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
