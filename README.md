# RoleMatch AI

A local workspace for comparing technical jobs with evidence from a resume. Compare roles for a specific resume, inspect citations and missing skills, prepare an evidence-backed draft and track manual applications. No paid account or generative model is required. Start with the [student walkthrough](docs/WORKFLOW.md).

## Public demo and private use

**No public demo URL has been verified yet.** The [Phase 8 release checklist](docs/RELEASE_ACCEPTANCE.md) requires a public HTTPS showcase anyone can explore without installing software. Recruiters and students will be able to compare fictional examples and trace scores and draft choices back to their sources. The local static preview includes two fictional resumes, three roles and six precomputed matches across all seven views. AWS Amplify Gen 3 Basic remains conditional on eligibility, cost controls and separate publication approval. The website must work with the owner’s Mac offline.

To work with your own resume, run the private application on your own computer. Keep the servers on loopback. Share the source and setup instructions with friends, and keep documents, exports and databases private.

## Local setup

### Docker quick start

Use Git and a local Docker Engine 28+ with modern Compose. The [installation and recovery guide](docs/INSTALL.md) covers tested platforms, storage, backups and troubleshooting. Use a checkout containing Phase 7. Existing contributors can skip cloning.

```sh
git clone https://github.com/thanmai-commits/rolematch-ai.git
cd rolematch-ai
./local setup
./local start
```

Visit [the private app](http://127.0.0.1:8000). Setup explicitly downloads and verifies the pinned public model if missing. Daily use needs only `./local start` and `./local stop`. Stopping keeps both Docker volumes. Do not run the native servers at the same time. See [Phase 7 validation](docs/PHASE_7.md) for outstanding Debian advisories and the hosted CI gate.

### Native development

Use Python 3.15, uv, Node 26.15 and npm 11. Tested on Apple Silicon. Start from the repository root in each terminal. Installation needs internet access. Ordinary startup needs no model download, Docker, account or paid service. New semantic matches require the explicit one-time setup below.

### One-time model setup

From the project root, in a separate terminal or subshell, run

```sh
(cd backend && uv sync --locked --no-build && .venv/bin/python -m rolematch.model_setup)
```

Downloads the pinned MiniLM snapshot including approximately 91 MB of safetensors weights into ~/.cache/rolematch. Existing files are verified locally. Set ROLEMATCH_MODEL_HOME to a private absolute cache directory outside the checkout in both setup and server terminals to override. A failed checksum stops loading. Preserve the failed directory for investigation and use a fresh cache location to retry. No automatic downloads during startup, tests or scoring.

### Terminal 1 · API

```sh
cd backend
uv sync --locked --no-build
ROLEMATCH_DATA_DIR=$(mktemp -d) && export ROLEMATCH_DATA_DIR
: "${ROLEMATCH_DATA_DIR:?Temporary directory required}"
.venv/bin/alembic upgrade head
.venv/bin/uvicorn rolematch.main:create_app --factory --host 127.0.0.1 --port 8000 --no-access-log --no-proxy-headers
```

### Terminal 2 · UI

```sh
cd frontend
npm ci --ignore-scripts
npm run dev
```

Open [the dashboard](http://127.0.0.1:5173). Expect Connected and Ready. Try the [health endpoint](http://127.0.0.1:8000/api/v1/health), [readiness endpoint](http://127.0.0.1:8000/api/v1/ready) and [OpenAPI JSON](http://127.0.0.1:8000/openapi.json). Use 127.0.0.1 exactly. A 503 on readiness indicates an unavailable database or missing migration. Stop the API, check the data directory and rerun the upgrade before restarting. Press Control-C in each terminal to stop.

The commands above create an isolated verification directory. Reuse the same shell and directory for restarts. Temporary data may disappear on reboot or OS cleanup. For intentional persistent use, open a fresh terminal, back up any existing database with the app stopped, omit the temporary override and run the migration and server commands again. By default SQLite lives in ~/Library/Application Support/RoleMatch on macOS and under XDG_DATA_HOME or ~/.local/share on Linux. To override, export ROLEMATCH_DATA_DIR as an absolute, private directory outside this repository before running both Alembic and the API. See [.env.example](.env.example). The backend reads the process environment only. The file is illustrative. Never expose these development servers to the internet.

## Try it with fictional data

1. In another shell create a sample with `sample=$(mktemp -d) && printf 'Skills\nLinux, SQL\nProjects\nExample lab\n' > "$sample/example.txt" && echo "$sample"`. Open Resume Library, choose the TXT file, upload, change a category and save. Check both versions. To append a different document choose the existing resume under Save to.
2. In Job Inbox paste title “Example SRE” and description “Required: Linux”. Import twice to see created then duplicate. Add an external ID and use changed text for a separate example. Reuse that ID with new content to create a revision. Check the original text before changing a classification.
3. Batch files use UTF-8 CSV with header or a JSON array of objects. Required fields are title and description. Optional fields are company, location, source_url and external_id. See the [contract](docs/API_CONTRACT.md) for limits and conflict handling.
4. In Settings export the test library. Review the JSON outside the checkout. Use confirmed deletion on the isolated sample only. Downloads survive deletion.

Example CSV

```csv
title,description,company,external_id
Example SRE,Required: Linux,Fictional Labs,job-1
Platform Engineer,Preferred: SQL,Fictional Labs,job-2
```

The app discards original uploads after extraction. Text, evidence, facts and metadata are private but unencrypted. The session protects browser requests on a trusted machine. Keep other local software trusted and never expose either server. Use the Chrome tests for verification with no personal data.

## Try a match

Upload a TXT with an Experience heading and a second line reading “2021-01 to 2024-12 Maintained Linux servers with Python.” Check the extraction and click Confirm all evidence. In Job Inbox paste the following lines under a fictional SRE title.

```text
Required: Linux
Preferred: Terraform
You will maintain production servers.
Required: 5 years of experience with Python
Eligibility: No sponsorship available
```

Review the listing and choose Confirm all classifications. In Match Details choose the reviewed version and a job, then Run matching. Inspect coverage, citations and the experience shortfall. Eligibility should remain unknown. Repeat for the cached report. Review a new revision and reopen the old match to see Historical. Use Settings export to inspect reports without raw vectors. The [evaluation report](docs/EVALUATION_REPORT.md) describes the provisional evidence and limits.

## Try Resume Studio

For an existing installation, stop the API and back up persistent data before migrating. Use the temporary database instructions above for verification. With working dependencies and verified MiniLM already present, skip installation commands. Existing v1 reports stay readable. Run matching again to create a current hybrid-v2 report. The reference month defaults to UTC now. Reviewed categories do not establish independent credential verification.

1. Use a fictional resume with a Skills heading and Linux, Python on the following line. Include an Experience heading followed by an invented employer and a work bullet. Review every line and confirm the evidence. Confirm all job classifications and run a new match.
2. In Resume Studio choose the saved match. Inspect gaps, eligibility and related passages. For a line requiring Linux and Terraform, a Linux citation supports only the Linux criterion. Check the specific blocks you approve. Skills are individual. Work experience stays together in source order.
3. Choose Offline template and Preview selection. To reject an item, uncheck it and preview again. Previewing saves nothing. Choose Create draft to accept the remaining selection. Inspect the original citations beside each selection. Move an item, edit its text, save changes and reopen the draft. Edits stay unvalidated. Copy text copies the displayed draft including any edits.
4. Append a source revision to see historical status. Removing a source also removes its drafts. Test deletion only with disposable data.

See [generation evaluation](docs/GENERATION_EVALUATION.md), [optional setup](docs/TECHNOLOGY_STACK.md) and [privacy boundaries](docs/THREAT_MODEL.md). Ollama is disabled unless explicitly configured. Gemini uses mocks only. Do not add keys.

## Verify from the repository root

Stop development services before the browser suite. The tests use temporary databases. Chrome must already be installed for Playwright.

```sh
(cd backend && .venv/bin/python -m pytest -q && .venv/bin/ruff check . && .venv/bin/ruff format --check .)
(cd backend && ROLEMATCH_DATA_DIR=$(mktemp -d) && export ROLEMATCH_DATA_DIR && .venv/bin/alembic upgrade head && .venv/bin/alembic current && .venv/bin/alembic check)
(cd frontend && npm test && npm run lint && npm run typecheck && npm run build)
(cd frontend && npm run test:e2e)
```

Ordinary unit tests skip the real-model check. With the approved snapshot already installed, run the opt-in suites below. Native CPU execution requires a host that allows Torch's native libraries.

```sh
(cd backend && ROLEMATCH_REAL_MODEL=1 .venv/bin/python -m pytest -q)
(cd frontend && ROLEMATCH_REAL_MODEL=1 npm run test:e2e)
```

The local production build in frontend/dist expects a same-origin /api/v1 proxy. The separate frontend/dist-demo build reads only the bundled fictional examples. Preview locally with the commands below. Neither build publishes anything.

## Track and compare

Choose a comparison version on Dashboard. Start with Current ranking, then check Partial results and Needs matching. Open a job to review it, shortlist it or open Studio from a result. After applying yourself, use Track application to record Applied and the version you submitted. Record later changes in Application Tracker. Use Settings to export or delete data. See [how counts work](docs/PRODUCT_SPEC.md#phase-5-workspace).

## Static preview

Run from the repository root. This needs only the installed frontend dependencies.

```sh
(cd frontend && npm run build:demo && node_modules/.bin/vite preview --mode demo --host 127.0.0.1 --strictPort)
```

Open [the read-only showcase](http://127.0.0.1:4173). Only the private app uses port 5173. Reproduce the [fictional snapshot](backend/showcase.py) with `(cd backend && .venv/bin/python showcase.py)` using the verified weights. This explicitly rewrites frontend/src/showcase.json. Use the opt-in test suite instead for a read-only comparison.

## Phase 6 validation

Read the [engineering handover](docs/PHASE_6.md), [security scope](docs/SECURITY_REVIEW.md), [ranking study](docs/EVALUATION_V2_REPORT.md), [performance measurements](docs/PERFORMANCE_REPORT.md) and [participant plan](docs/USABILITY_REPORT.md). The evaluation uses fictional data and AI-authored labels. The owner deferred independent human judgments and student usability sessions. Neither study has been conducted. Keep match relevance, eligibility and coverage separate. Treat approved text as a source to verify.

With all private services stopped, independently test only the static preview using installed dependencies and Chrome.

```sh
(cd frontend && npm run build:demo && node_modules/.bin/playwright test --config static.config.ts)
```

## Project guide

Start with [project status](docs/PROJECT_STATUS.md), [product scope](docs/PRODUCT_SPEC.md), [architecture](docs/ARCHITECTURE.md), [deployment decision](docs/ADR-002.md) and [release gates](docs/IMPLEMENTATION_PLAN.md). See [contributing](CONTRIBUTING.md), [security](SECURITY.md), [roadmap](ROADMAP.md) and [changelog](CHANGELOG.md).

Licensed under [Apache-2.0](LICENSE).
