# Phase 3 · offline matching complete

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

Phase 0 remains complete. [ADR 002](ADR-002.md) selects local first, then an optional static Gen 3 Basic demonstration. The account plan, regional eligibility, log settings and unused allowances have not been verified. These gate hosting only. No repository connection, cloud change or deployment occurred.

## Historical Phase 1 gate

Phase 1 verified on macOS ARM64. Apache-2.0 selected. Local health and database readiness are connected. Remaining pages are placeholders. No ingestion, inference, external providers or cloud operations. See BUILD_LOG.md for checks. Phase 2 should begin with access controls and synthetic ingestion tests only after approval.
