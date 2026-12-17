# Phase 1 · local foundation complete

Start with the [local setup](../README.md). Phase 2 requires new authorization. No personal database was migrated during verification. No hosted deployment or performance evidence yet.

## Design index

- [Product](PRODUCT_SPEC.md), [architecture and schema](ARCHITECTURE.md), [HTTP contract](API_CONTRACT.md)
- [Security](THREAT_MODEL.md), [costs](COST_MODEL.md), [evaluation](EVALUATION.md), [audit trail](BUILD_LOG.md)

Assume English, single-user local storage and no original file retention. Before ingestion decide whether original document fidelity warrants retaining private copies. Before evaluation recruit a second reviewer if possible. Before release resolve naming collisions. External quotas and legal eligibility remain unresolved and do not block local development. Native ML dependencies, parser safety, memory under concurrent inference and ranking quality require testing.

Phase 0 remains complete. [ADR 002](ADR-002.md) selects local first, then an optional static Gen 3 Basic demonstration. The account plan, regional eligibility, log settings and unused allowances have not been verified. These gate hosting only. No repository connection, cloud change or deployment occurred.

Phase 1 verified on macOS ARM64. Apache-2.0 selected. Local health and database readiness are connected. Remaining pages are placeholders. No ingestion, inference, external providers or cloud operations. See BUILD_LOG.md for checks. Phase 2 should begin with access controls and synthetic ingestion tests only after approval.
