# Phase 2 · local ingestion complete

Start with the [local setup](../README.md). Phase 3 requires new authorization. No personal database was migrated during verification. No hosted deployment or performance evidence yet.

Verified with temporary databases on macOS ARM64. Head 27ff7287846e extends the foundation. Resume Library and Job Inbox now import, review and delete local records. Settings exports JSON and clears local data with confirmation. No changes to AWS or AI provider state. Public demo is still static and has no private client. See [execution evidence](BUILD_LOG.md) and [remaining risks](THREAT_MODEL.md).

Next proposed scope is Phase 3 evaluation and local matching. Preserve the unreviewed and unknown states and never treat a category prediction as proof. No Phase 3 work is authorized.

## Design index

- [Product](PRODUCT_SPEC.md), [architecture and schema](ARCHITECTURE.md), [HTTP contract](API_CONTRACT.md)
- [Security](THREAT_MODEL.md), [costs](COST_MODEL.md), [evaluation](EVALUATION.md), [audit trail](BUILD_LOG.md)

Assume English, single-user local storage and no original file retention. Original uploads must be discarded after processing. Changing retention requires documented approval. Before evaluation recruit a second reviewer if possible. Before release resolve naming collisions. External quotas and legal eligibility remain unresolved and do not block local development. Native ML dependencies, parser hardening on additional platforms, memory under concurrent inference and ranking quality require further testing.

Phase 0 remains complete. [ADR 002](ADR-002.md) selects local first, then an optional static Gen 3 Basic demonstration. The account plan, regional eligibility, log settings and unused allowances have not been verified. These gate hosting only. No repository connection, cloud change or deployment occurred.

## Historical Phase 1 gate

Phase 1 verified on macOS ARM64. Apache-2.0 selected. Local health and database readiness are connected. Remaining pages are placeholders. No ingestion, inference, external providers or cloud operations. See BUILD_LOG.md for checks. Phase 2 should begin with access controls and synthetic ingestion tests only after approval.
