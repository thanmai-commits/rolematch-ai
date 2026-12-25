# Phase 5 handover · 2026-12-24

**Phase 4 passed and is on GitHub.** The approved checkpoint is [d0a8bddb598fa5534c31aa23a80518b2e4b4b64d](https://github.com/thanmai-commits/rolematch-ai/commit/d0a8bddb598fa5534c31aa23a80518b2e4b4b64d). Remote main and local HEAD matched before Phase 5 began. The same-day gate covered 118 backend tests, six frontend tests, five Chrome tests and a separate offline draft check. Template drafting kept evidence intact. Optional providers stayed disabled by default. Provider privacy, failures and consent were tested with mocks.

**Phase 5 passed local engineering acceptance.** The owner approved the Git checkpoint. Phase 6 awaits a separate master prompt. No independent participant testing or hosted evaluation took place. Checkpoint message `feat: connect job ranking, skill gaps and manual tracking across the local workspace`.

## What changed

A resume version, a listing revision and a saved match now carry the user from review to drafting and tracking. Changing evidence no longer leaves a superseded result in the current dashboard ranking. Reviewing a listing creates a revision without increasing the import count. The owner can decide whether to apply after checking both the evidence and any eligibility warnings.

|Area|Implementation and decisions|
|---|---|
|Dashboard|[Dashboard.tsx](../frontend/src/Dashboard.tsx) uses real counts and activity, a version selector, paginated comparisons, filters and a deliberate single-job rematch. Current means latest inputs, current UTC month and matching configuration. Partial and historical reports have separate views.|
|Skill gaps|[workspace.py](../backend/rolematch/workspace.py) queries existing SQLite JSON. [Insights.tsx](../frontend/src/Insights.tsx) shows counts, denominators and percentages. A job contributes at most once per skill and category. Only reviewed, explicit skill judgments count. Closed rejections and withdrawals are excluded.|
|Tracker|[tracker.py](../backend/rolematch/tracker.py) and [Tracker.tsx](../frontend/src/Tracker.tsx) connect jobs, drafts and reports. Save, apply, interview or record an outcome manually. Correct mistakes with another timestamped event. A version can be linked when recording Applied. No application is sent.|
|Daily workflow|[Workspace.tsx](../frontend/src/Workspace.tsx), [Matches.tsx](../frontend/src/Matches.tsx) and [Studio.tsx](../frontend/src/Studio.tsx) use direct record links and bounded pages. Selections stay in memory. Settings retains confirmed deletion and private export.|
|Demo|[showcase.py](../backend/showcase.py) generates six matches and template examples from fixed inputs with the pinned local model. [Showcase.tsx](../frontend/src/Showcase.tsx) reads the versioned snapshot. Every route identifies precomputed synthetic results. Visitors can switch profiles, sort, filter and inspect evidence without importing files.|

The new private API consists of GET /dashboard, /versions, /opportunities, /gaps and /applications plus POST /applications/{job_id}/events, all under /api/v1. Match responses include job_id. See [schemas and error handling](API_CONTRACT.md#phase-5-private-endpoints). SQLite remains at fa964b0605cb. Existing foreign keys, unique constraints and event IDs support the workflow. No dependencies, applied migrations, frozen evaluation data, scoring rules or generation policies changed.

## Start the local review

Use two idle terminals with the existing installation. The following commands create an isolated practice database and leave any personal database alone. Terminal 1 must stay open to reuse this temporary folder.

**Terminal 1**

```sh
cd ~/Developer/OpenSource/rolematch-ai/backend
unset ROLEMATCH_OLLAMA ROLEMATCH_LIMITS
export ROLEMATCH_DATA_DIR="$(mktemp -d)"
: "${ROLEMATCH_DATA_DIR:?Temporary directory required}"
.venv/bin/alembic upgrade head
.venv/bin/uvicorn rolematch.main:create_app --factory --host 127.0.0.1 --port 8000 --no-access-log --no-proxy-headers
```

**Terminal 2**

```sh
cd ~/Developer/OpenSource/rolematch-ai/frontend
npm run dev
```

Visit [Dashboard](http://127.0.0.1:5173). Follow the [owner checklist](WORKFLOW.md#owner-acceptance-checklist) through import, review, ranking, drafting, manual tracking, restart, export and scoped deletion. For restart, stop the API with Control-C and repeat only its uvicorn line in the same shell. See the [student guide](WORKFLOW.md) for one-time installation, persistent storage and a prepared feedback sheet. Optional third terminal for a [static preview](../README.md#static-preview).

## Evidence and limitations

- Real-model pytest passed 126 tests with three native deprecation warnings. The default run passed 123 and skipped the three opt-in tests. Vitest passed six and Chrome passed seven. Ruff, dependency checks, migration consistency, ESLint, type checking, Prettier and both builds passed. See [execution log](BUILD_LOG.md) for warnings and scope.
- [Workspace tests](../backend/tests/test_workspace.py) cover competing writes, replay, deletion, historical and partial separation, eligibility, filtering and denominators. [Offline tests](../backend/tests/test_offline_journey.py) reproduced the checked-in snapshot and reopened the same temporary database in a second Python process with socket connections blocked. [Browser tests](../frontend/foundation.spec.ts) exercised three jobs, recovery, keyboard controls, narrow screens and demo isolation.
- Trusted single-user installation only. Data and exports remain unencrypted. A timestamp records when a status was entered. Only the current submitted resume association is kept. The newest related draft may differ from the document submitted externally. Eligibility can remain unknown. The system cannot verify credentials or predict hiring. Large-library performance, formal accessibility review, adversarial testing, independent evaluation and usability research are outstanding. The tested platform was macOS ARM64 and Chrome. Packaging and Linux CI remain Phase 7 work.
- GitHub was used for the approved checkpoint. Inference used installed MiniLM weights locally. No external generation, provider enrollment, new downloads of weights, hosting, billing or infrastructure changes. No paid service calls or mandatory recurring service fees were introduced. Project service cost for this work was $0.
- The [Phase 8 objective](RELEASE_ACCEPTANCE.md) is a verified public HTTPS link recruiters can open from the owner’s resume without installation or dependence on the owner’s Mac. The static preview is local only. AWS Amplify Gen 3 Basic still requires eligibility and cost verification, artifact review and explicit publication approval.

## Five interview questions

1. **How do you keep a retry from creating two applications?** SQLite enforces one row per job. A request UUID identifies the event. Inside a serialized transaction the server compares the previous event, returns an equivalent current replay or rejects a conflicting request with 409.
2. **Why separate partial reports?** The rubric normalizes over available components. A score based on a small portion of the rubric could otherwise outrank a much better documented fit. Coverage below 50% is shown separately.
3. **How do you count a repeated skill?** Select one current report per job for one resume version. Keep only reviewed skill assessments with supported or missing outcomes. Deduplicate within job and category before counting missing groups. Divide by all analyzed active jobs matching the filters.
4. **Why preserve the application when deleting a resume?** The application belongs to a job. A nullable foreign key clears the submitted version while dependent evidence, reports and drafts are removed. The job’s timeline survives. Deleting the job removes its timeline.
5. **How can recruiters inspect results without a public inference service?** Generate reviewed fictional examples offline with the locked engine. Bundle the results and citations through a separate entry point. Verify parity, block unexpected browser requests in tests and scan the compiled files before release.
