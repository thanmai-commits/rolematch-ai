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
