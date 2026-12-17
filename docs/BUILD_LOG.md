# Build log

## 2026-12-17 · Phase 0

Initial git status -sb reported unborn main and no files. No remotes listed. Read global instructions. Checked sw_vers, uname, sysctl, df, tool versions, uv --no-cache python list --only-installed and Python sqlite3 runtime. Public registry and release lookups, model card, name queries and vendor terms summarized in TECHNOLOGY_STACK.md, ARCHITECTURE.md and COST_MODEL.md. Added planning documents only. No installation, account quota access, application tests, benchmark, deployment or Git publication.
Verification passed for 12 nonempty Markdown files and all relative Markdown links. git status --short -uall listed only the 12 planned files.

## 2026-12-17 · Phase 0.5

Reviewed global and project instructions and Phase 0 documents. Git main remained unborn with 12 untracked planning files and no remote. Compared AWS Gen 3 pricing, plan and backend guides with legacy Hosting. Verified local AWS CLI 2.43.7 help for prebuilt deployment. Zero configured profiles, no configured default region or AWS environment variables detected. No authenticated AWS request made. Selected ADR 002. No application code, installation, connection, account changes, deployment or commits.
Passed checks for 13 nonempty Markdown files, balanced code fences, local Markdown links, three delivery scenarios and hosted build arithmetic. Git inventory contained only the planned documents. No runtime or live billing tests.

## 2026-12-17 · Phase 1

Reviewed both instruction levels, ADR 001, ADR 002 and planning records. No local blocker. Gen 3 Basic eligibility remains a future hosting gate. Unborn main, no remote. Selected Apache-2.0 per owner. Exact versions in TECHNOLOGY_STACK.md and locks.

Backend directory
- uv sync --python /opt/homebrew/bin/python3 and uv sync --locked --reinstall installed 27 packages. uv pip check passed. uv audit --locked reported no known vulnerabilities or adverse project statuses in 28 packages. uv labeled its audit subcommand experimental. This was an informational check only.
- With ROLEMATCH_DATA_DIR set to a temporary directory, .venv/bin/alembic revision --autogenerate -m foundation, .venv/bin/alembic upgrade head, .venv/bin/alembic current and .venv/bin/alembic check reached aba80706e3fe with no pending operations. pytest additionally exercised repeated upgrades, downgrade to base, re-upgrade, schema comparison, foreign keys, uniqueness, score constraints, cascading deletion and nullable submitted version.
- Initial API test failed collection before implementation. Switched from deprecated TestClient adapter to HTTPX ASGI transport. HTTPX client INFO logs included a synthetic query marker, so capture server logs separately. Never put secrets in URLs. .venv/bin/python -m pytest -q passed 5 tests. .venv/bin/ruff check . and .venv/bin/ruff format --check . passed.

Frontend directory
- npm rejected the TypeScript 7 peer conflict. Resolved to 6.0.3 without force. npm ci --ignore-scripts installed 179 packages and reported zero known vulnerabilities. First UI test failed before App existed. Fixed an incompatible optional proxy type exposed by tsc.
- npm test passed 3 Vitest cases. npm run lint, npm run typecheck and npm run build passed. npm run test:e2e built dist-demo and passed 2 Chrome tests in 3.0s using isolated SQLite, Uvicorn and Vite. Verified local connectivity, foreign-origin 403, seven routes at 375px and static-only demo requests. Vite warned about Lucide use-client directives in both client-only bundles. Test subprocesses warned about conflicting terminal color variables.
- No cloud operations, credentials, personal fixtures, model downloads, commits or publication. Linux verification, private endpoints, performance measurements and deployment remain outside this gate.

## 2026-12-17 · Phase 2

Inspected clean main at a198ef5, global and repository instructions and Phase 0–1 decisions. No user changes or running services on development ports. Local architecture and static ADR 002 preserved. No cloud access, AI requests, model downloads, Git publication or personal database operations.

Backend commands from backend/
- Queried official PyPI metadata and filenames for the five additions in TECHNOLOGY_STACK.md. uv add --no-build pypdf==7.4.1 python-docx==1.2.0 lxml==6.2.1 python-multipart==0.0.36 psutil==7.2.2 installed five wheels. uv sync --locked --no-build checked 32 installed packages. uv pip check passed. uv audit --locked reported no known vulnerabilities or adverse statuses in 33 packages. This uv audit command is labeled experimental.
- Negative access test initially received 404 instead of 403. It passed after adding session and origin middleware. New ingestion tests initially failed against missing routes and worker. Fixed FormData cleanup, typed history access and an ambiguous heading rule caught by tests. Cancellation test records the launched worker directly after sandbox restrictions prevented machine-wide process enumeration.
- With ROLEMATCH_DATA_DIR set via mktemp -d, used .venv/bin/alembic upgrade aba80706e3fe, .venv/bin/alembic upgrade head, .venv/bin/alembic current and .venv/bin/alembic check. Head 27ff7287846e matched metadata. Repeated downgrade aba80706e3fe and upgrade head followed by check with no pending operations. Verified directory 0700 and file 0600. Foundation revision unchanged.
- .venv/bin/python -m pytest -q passed 38 cases in 3.03 s. .venv/bin/ruff check . and .venv/bin/ruff format --check . passed for 24 Python files. Includes real synthetic multipart formats, hostile archives, limits, worker termination, protected reads and writes, expiry, stale reviews, database rollback, simultaneous replay and retained history. Memory rejection uses a deliberately lowered monitor threshold.
- .venv/bin/python -m pytest -q -s -k observation on macOS 27.3 Apple M6 ARM64 16 GiB, CPython 3.15.3. Five sequential fresh subprocess parses per format of the same 35-line fictional text. Median TXT 23.3 ms (2,425 bytes), PDF 63.2 ms (3,286 bytes), DOCX 56.6 ms (36,792 bytes). Includes child launch and IPC, excludes fixture construction, HTTP and writes. One in-process HTTPX request creating 100 three-line listings took 40.1 ms. Immediate duplicate replay took 10.6 ms. Synthetic observations only, no concurrency or latency guarantee.

Frontend commands from frontend/
- npm ci --ignore-scripts installed 179 packages and reported zero known vulnerabilities. npm test passed 4 cases. npm run lint, npm run typecheck and npm run build passed. npm run test:e2e built the static demo and passed 3 Chrome checks in 3.8 s. Two earlier locator issues were fixed by targeting visible annotations and navigation specifically. Tests cover real proxy, mobile navigation, upload, review, CSV, paste, duplicate, export, confirmed clear and static requests. Vite still warns about Lucide client directives.
- Linux execution, large real-world document fidelity, adversarial penetration testing and formal load benchmarks were not performed. Automated verification used synthetic inputs and temporary storage.
- git diff --check, local documentation links, common credential pattern scan and Git ignore spot checks passed. No changes to the foundation migration. React's own form runtime contains FormData in both bundles. The targeted check found private API, upload and session markers in local JS only. No listeners remained on 5173, 8000 or 4173.

## 2026-12-17 · Phase 3

Initial clean main at 93f6bd0. Reviewed prior decisions, implementation and security controls. All database work used isolated temporary directories. No hosted inference, private documents, AWS resources, deployments, commits or pushes.

Backend commands from backend/
- Verified release and license metadata and pinned Hugging Face snapshot metadata before installation. uv add --no-build sentence-transformers==6.3.0 torch==2.16.0 transformers==5.27.1 numpy==2.5.5 scikit-learn==1.10.0 safetensors==0.8.0 installed 34 new packages. uv sync --locked --no-build and uv pip check passed for 66 installed packages. uv audit --locked reported no known vulnerabilities or adverse statuses in 85 packages (informational, uv labels audit experimental). Actual imports and CPU tensor operation succeeded. Linux filenames inspected, runtime untested.
- .venv/bin/python -m rolematch.model_setup verified 11 files. Restricted native execution failed with Xbyak error 11. Native host execution succeeded with offline mode. Output shape (1,384), two special tokens. No change to system Python.
- Deadline regression already returned 504. Unexpected-error category test failed initially. Added safe categories and timeout fallback, replaced private multipart buffer access with public callbacks. Negative tests preceded scoring, matching routes and frontend reporting. A test caught unrelated dated work counting toward unknown technology tenure. Restricted generic dates to explicit generic tenure and verified unchanged evaluation output.
- .venv/bin/python -m evaluation.freeze > evaluation/corpus-v1.json followed by shasum -a 256 evaluation/corpus-v1.json > evaluation/v1.sha256 before predictions. SHA-256 3f4566f595fbf882ab3b17af2c4cae2abd31beef9078029064840df171ba8195. .venv/bin/python -m evaluation.run --keyword > evaluation/keyword-v1.json before hybrid execution. .venv/bin/python -m evaluation.run twice yielded identical results. .venv/bin/python -m evaluation.observe measured sequential synthetic samples. See EVALUATION_REPORT.md. .venv/bin/python -m evaluation.review emitted 360 blind rows with empty judgment fields. No independent reviewer.
- With ROLEMATCH_DATA_DIR=$(mktemp -d) exported, .venv/bin/alembic upgrade 27ff7287846e then upgrade head, current and check reached 17173c4e34f6. Downgrade 27ff7287846e and re-upgrade head followed by check passed. Existing revisions unchanged.
- .venv/bin/python -m pytest -q passed 57 with one opt-in skip. ROLEMATCH_REAL_MODEL=1 .venv/bin/python -m pytest -q passed 58 with no skips in 5.96 seconds. Three native binding deprecation warnings for duplicate Py_tp_repr slots. Includes network-denied real inference, overlapping dates, stale results, invalid vectors, cache identity, deletion during work, cancellation and capacity. .venv/bin/ruff check . and .venv/bin/ruff format --check . passed.

Frontend commands from frontend/
- npm ci --ignore-scripts installed 179 packages and reported zero known vulnerabilities. npm test passed five cases. npm run lint, npm run typecheck and npm run build passed. ROLEMATCH_REAL_MODEL=1 npm run test:e2e built the static demo and passed four Chrome tests in 6.6 seconds including a real CPU match, conflict, persisted report and private-network interception on demo pages. Existing Lucide client-directive warnings remain. No frontend dependency changes.

### 2026-12-17 · Phase 3 owner verification

The project owner reported completing the manual acceptance walkthrough and reproducing the evaluation locally.

- In `backend/`, `ROLEMATCH_REAL_MODEL=1 .venv/bin/python -m pytest -q` passed 58 tests in 5.73 seconds with three warnings.
- In `frontend/`, `ROLEMATCH_REAL_MODEL=1 npm run test:e2e` passed four tests.

The local corpus passed `shasum -a 256 -c evaluation/v1.sha256` from `backend/`. The results file matched the original run’s SHA-256 digest `5f4142370f3f6d3a01a82b8ad76c54c85b8826686c87f9abe44d42200b83873a`. Independent human review of the relevance labels remains outstanding.
