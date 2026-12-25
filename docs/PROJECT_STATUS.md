# Phase 7 · conditional pass

**2026-12-25 · Gate A complete locally.** Started clean at [2af1d1a](https://github.com/thanmai-commits/rolematch-ai/commit/2af1d1aaed34589aff9fbb717e7b562616ae2903), verified against GitHub main. The [private package](INSTALL.md) passed real offline and persistence checks on Docker Desktop Linux ARM64 and emulated AMD64. The opt-in backend suite passed 166 tests. See the [handover](PHASE_7.md) for browser evidence, the synthetic artifact, security findings and approval steps.

**Awaiting approval to commit and push.** Gate B requires the exact pushed revision on hosted Linux AMD64. No hosted result, release or public URL yet. The image has 16 open Debian HIGH advisories with no reported fixes. Review before release. Independent human studies remain explicitly deferred. No Phase 8 work authorized.

## Historical Phase 6 · conditional pass

**2026-12-25.** Local engineering validation passed on top of the approved [Phase 5 checkpoint](https://github.com/thanmai-commits/rolematch-ai/commit/5828f2b8792cf22ead280e6703bf353b7f054df1). The owner approved the Phase 6 Git checkpoint and explicitly deferred independent relevance review and student usability testing. Neither study has taken place. The deferral satisfies the decision required at this gate. The approved checkpoint was pushed as 2af1d1a. No release is authorized.

Start with the [handover and commands](PHASE_6.md), [findings](FINDINGS_REGISTER.md) and [build evidence](BUILD_LOG.md). The real-model suite passed 161 backend tests. All seven unit tests, nine Chrome workflow tests and three isolated static checks passed. The historical report now opens the correct revision. On 1,000 seeded jobs, historical p50 fell from 1,406.793 to 14.789 ms. The [synthetic study](EVALUATION_V2_REPORT.md) found equal held ranking metrics for both hybrids. Keep the keyword comparator. No scoring, schema, weight, dependency or approved snapshot change.

No public HTTPS URL has been verified. The [Phase 8 gate](RELEASE_ACCEPTANCE.md) still requires separate approval, cost and privacy verification and an independent check with the owner’s Mac offline. AWS Amplify Gen 3 Basic remains the only planned hosting option.

## Historical Phase 5 · local workspace complete

**2026-12-24 · Phase 5 checkpoint approved.** Phase 4 passed and was committed and pushed with approval. Local HEAD and GitHub main were verified at [d0a8bdd](https://github.com/thanmai-commits/rolematch-ai/commit/d0a8bddb598fa5534c31aa23a80518b2e4b4b64d). The owner approved committing and pushing Phase 5 to main. Phase 5 was subsequently pushed and verified at 5828f2b. No deployment is authorized.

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
