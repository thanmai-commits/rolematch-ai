# Phase 7 · private packaging and release engineering

**2026-12-25 · CONDITIONAL PASS.** Gate A passed locally. Gate B awaits approval to commit and push, followed by a successful GitHub run on that exact revision. No hosted result, image publication, release, deployment or public HTTPS URL. Review the outstanding Debian advisories before release.

## Starting point

The clean local main branch and GitHub main both identified the approved [Phase 6 commit](https://github.com/thanmai-commits/rolematch-ai/commit/2af1d1aaed34589aff9fbb717e7b562616ae2903), `2af1d1aaed34589aff9fbb717e7b562616ae2903`. No duplicate checkpoint. [Phase 6](PHASE_6.md) was a conditional pass with 161 real-model backend, seven unit, nine private Chrome and three static Chrome passes. The owner explicitly deferred independent judgments and participant testing. Both still have zero observations.

The high historical source mismatch, ambiguous JSON and locked-writer handling were corrected in Phase 6. No unresolved critical security, factual integrity or disclosure finding was identified. [Residual concerns](FINDINGS_REGISTER.md) include incomplete scanned PDFs, copied statements, ambiguous qualifications, plaintext data and persistent exports. The [648-pair synthetic study](EVALUATION_V2_REPORT.md) used 216 held pairs. Both hybrids scored 0.98455 nDCG@5. Production remains hybrid-v2. No claim of independent validation or improvement over hybrid-v1.

Reused [Apple Silicon measurements](PERFORMANCE_REPORT.md) including 223,735 successful reads and historical median latency of 1,406.793 ms before and 14.789 ms after the fix on 1,000 seeded jobs. Both Linux SQLite query plans materialized historical_runs in an isolated empty-schema check with a simulated selected version. No performance extrapolation or repeated load study.

## Running the package

The [diagram](ARCHITECTURE.md#private-docker-runtime--phase-7) shows how one FastAPI server serves a compiled private interface and API at [127.0.0.1:8000](http://127.0.0.1:8000). One terminal suffices. See [installation, updates and recovery](INSTALL.md). Until the approved push use this checkout. For a new installation after the push run

```sh
git clone https://github.com/thanmai-commits/rolematch-ai.git
cd rolematch-ai
./local setup
./local verify
./local start
./local status
```

Use `./local stop` and `./local start` for daily use. Setup builds the image and runs the explicit model installer against a separate named volume. It verifies the approved MiniLM files, downloading only when absent. Ordinary startup never downloads them. Directory permissions, DB compatibility and writability are checked before serving. A missing model prevents fresh inference. Stored reports can still be read. Health checks need neither an encoder pass nor a provider.

Setup initializes only an empty library. Current Alembic head is `fa964b0605cb`. No migration was added. Stop the app and use `./local backup` for a private, integrity-checked [SQLite backup](https://www.sqlite.org/backup.html) including committed WAL state. Only after reviewing and backing up an older schema, run `docker compose run --rm -T app upgrade`. Never force a downgrade. No automated restore or secure erasure.

## Package and platform evidence

[Dockerfile](../Dockerfile) and [.dockerignore](../.dockerignore) restrict inputs to the private application. Node compiles the UI without network after npm ci. uv installs locked production wheels separately. The final image has no Node toolchain, uv, pip installer, model weights or user database. Verified Linux ARM64 and AMD64 manifest entries for these inputs.

```text
node:26.15.0-trixie-slim@sha256:d1bc497dd8ceb2b022365a924f667bca16d1cfe64079911ede70f426a8346818
ghcr.io/astral-sh/uv:0.13.17@sha256:8378047194bd6f361220fb1a9af9cebb3f348ae967f2c7d5997d47fc3dd64fe9
python:3.15.3-slim-trixie@sha256:0f67aa500f18586fe4e9bb124c4431661e28e5254fddab76027fc8b8fc751b8a
```

|Platform|Observed result|
|---|---|
|macOS 27.3, Apple M6|Native development workflow and local Chrome passed. [Tool versions and compatibility](TECHNOLOGY_STACK.md#phase-7-compatibility-check--2026-12-25).|
|Linux ARM64, native ISA in Docker Desktop VM|Private image 1,619,323,962 bytes. Packaged browser, HTTP, persistent storage, offline CPU and parity passed.|
|Linux AMD64, emulated on that Mac|Private image 1,793,057,329 bytes. Same journey passed. No performance comparison.|
|Native hosted Linux AMD64|Pending Gate B. Windows, other Docker configurations and a fresh friend's computer remain unverified.|

Both private builds used Python 3.15.3, SQLite 3.46.1 and Torch 2.16.0+cpu. The Linux-only explicit index in [pyproject.toml](../backend/pyproject.toml) and [uv.lock](../backend/uv.lock) avoids NVIDIA and Triton dependencies. Installation from the same inputs and functional equivalence were tested. Platform wheels, build metadata, timestamps and image labels can change layer digests. No bit-identical container claim.

[Compose](../compose.yaml) separates the writable library and read-only model. The setup helper alone writes the model. [Package entry point](../backend/rolematch/package.py) adds CSP and a storage lock. Verified UID 10001, no effective capabilities, no-new-privileges and read-only mounts. The normal bridge permits egress. No public host port or proxy trust. Hostile Host, spoofed forwarding, foreign origins including the demo port, and unauthorized reads returned 403. Existing origin and session controls remain intact.

## Verification results

|Check|Local result|
|---|---|
|Backend|163 passed and three opt-in skips in 11.72 s. Real model enabled, 166 passed with zero skips in 17.82 s. Three existing native Py_tp_repr deprecation warnings.|
|Storage|Five new package tests include repeat initialization, exclusive use, stale refusal, upgrade from 17173c4e34f6, interrupted migration, backup and routes. Alembic fresh upgrade and schema check passed.|
|Quality|uv lock check, pip consistency, Ruff lint and format, ESLint, TypeScript, Prettier, npm dependency check and both production builds passed. Existing Lucide directive and terminal color warnings.|
|UI|Seven Vitest passes. Nine real-model Chrome workflows in 15.3 s, three static-only tests in 2.6 s with the API stopped. One additional packaged Chrome test per architecture verified origin, upload and review through the published port.|
|Docker|Compose validation passed. Both architectures completed [fictional HTTP tests](../scripts/journey.py) and [network-disabled tests](../scripts/offline.sh). ARM64 also ran [six fault cases](../scripts/failures.sh). No personal library used.|
|Integrity|29 frozen file checks passed. No change to the original studies, generator, snapshot, scoring, weights or migrations. Artifact negative test passed. Workflow lint passed with actionlint 1.7.12.|

[Smoke script](../scripts/smoke.sh) tested a new random project. An initial setup downloaded the pinned public snapshot in a disposable ARM64 project. Subsequent local tests imported only verified public files and license into new volumes. Hosted runs use explicit fresh setup. Real parser children processed fictional TXT, DOCX and PDF. Verified WAL and foreign keys, reviewed versions and three jobs, real scores, opportunities, skill gaps, dashboard, draft preview and save, original immutability and three tracker events. Restart, database backup with a saved draft, container recreation and a differently labeled image retained the library and cache. Export excluded vectors. Removing the version removed derived records and retained independent history. Deleting the job cleared its history.

Repeated core HTTP operations over internal loopback with Docker network disabled and a disposable memory-backed library. Shutdown returned 143 after SIGTERM within the 25-second allowance. In-flight native cancellation and real power loss remain unverified. A separate occupied-port check stopped before building. With external networking disabled for a scratch dependency build, uv failed after three retries and stopped the build. See the [build log](BUILD_LOG.md) for recovery evidence. Temporary projects were removed and local ports checked. Images and shared build caches were retained.

[Snapshot comparison](../backend/snapshot_check.py) keeps macOS exact. Linux CPU float32 variation has predeclared absolute limits below visible precision. Identifiers, decisions, coverage, ordering, rankings and text must match exactly. All passed.

|Field|Limit|ARM64 maximum|Emulated AMD64 maximum|
|---|---:|---:|---:|
|Similarity|1e-5|1.78814e-7|2.53320e-7|
|Semantic|1e-5|1.19209e-7|2.38419e-7|
|Score on 100-point scale|1e-3|3.97364e-6|7.94729e-6|

## Image security

On 2026-12-25 the experimental uv audit found no reported vulnerabilities in 69 checked packages. npm audit reported zero. [Trivy 0.77.0](../scripts/scan.sh) scanned local image archives using a downloaded schema 2 advisory database, without mounting the Docker socket. The initial AMD64 scan included a fixable HIGH, CVE-2025-47273, in setuptools 70.3.0 bundled with base pip (fixed in 78.1.1). Removed the unnecessary global pip and ensurepip from the runtime filesystem. This does not erase inherited layer bytes.

Each final filesystem reported **0 critical, 53 HIGH package observations across 16 distinct Debian advisories and no secret hits at the configured severities**. No fixed version was reported for these HIGHs. Both scans inspected 13 layers independently for synthetic markers. CycloneDX 1.7 inventories each list 163 components and 132 vulnerability records across severities. See ignored local files `.artifacts/runtime.cdx.json` (final ARM64) and `.artifacts/amd64.cdx.json`. Scanner coverage, third-party metadata and severity ratings vary. The image inventory does not enumerate every source component in a bundled JS asset. Review both locks and the model license separately.

|Affected packages|Installed version|Open HIGH identifiers|
|---|---|---|
|bsdutils|1:2.41.5-0+deb13u1|CVE-2026-76642, CVE-2026-78408, CVE-2026-78409, CVE-2026-78410|
|dpkg|1.22.22|CVE-2026-91094|
|libacl1|2.3.2-2+b1|CVE-2026-54369|
|libblkid1, liblastlog2-2, libmount1, libsmartcols1, libuuid1, mount, util-linux|2.41.5-0+deb13u1|CVE-2026-76642, CVE-2026-78408, CVE-2026-78409, CVE-2026-78410|
|libc-bin, libc6|2.41-12+deb13u6|CVE-2026-146838|
|libncursesw6, libtinfo6, ncurses-base, ncurses-bin|6.5+20250216-2|CVE-2025-69720|
|libsqlite3-0|3.46.1-7+deb13u2|CVE-2026-119373, CVE-2026-119374, CVE-2026-119379, CVE-2026-119586, CVE-2026-154739, CVE-2026-154740|
|libsystemd0, libudev1|257.13-1~deb13u1|CVE-2026-16742|
|login|1:4.16.0-2+really2.41.5-0+deb13u1|CVE-2026-76642, CVE-2026-78408, CVE-2026-78409, CVE-2026-78410|
|perl-base|5.40.1-6+deb13u1|CVE-2026-9538|

[Scanner policy](../scripts/findings.py) prints every HIGH and warns on the [exact outstanding Debian entries](../scripts/debian-high.json). It blocks criticals, new findings or versions, a reported fix, non-Debian HIGHs, detected secrets and missing OS results. Synthetic negatives confirmed blocking for a critical, new HIGH, available fix, secret and empty report. No release waiver. The app does not run privileged administration tasks or accept arbitrary SQL or database imports. SQLite and libc remain active dependencies. Recheck upstream fixes, rebuild, rescan and review actual exposure before release.

## Static candidate

The [artifact tool](../scripts/artifact.py) staged exactly three files totaling 286,679 bytes under `.artifacts/candidate/site/`. Two local static builds matched byte for byte. Static route and network checks used no private API. The allowlist and content checks rejected a source map, symlink, HTML tampering and a private endpoint in scratch copies.

|Path|SHA-256|
|---|---|
|assets/index-6bfQ9q1N.js|cb42f8248f6579b5c3a6083ccffca73a3ea0fa6b4d0e83ea88cbc3f495dad71c|
|assets/index-B7GNO2mP.css|dae480f1561363d3b464fd14e1d01fafff5e74b4358f068c15abd32af2a3c104|
|index.html|f0802c1c478d2d2f4b37cf20d4b8f8e1c2c20e644210a94b4b58228ed135b913|

Local manifest SHA-256 `0b090c833c78e97e64a99e09b3da75d43332914b1745abd37986b7521c00f7d9`. This uncommitted rehearsal records dirty=true, starting HEAD 2af1d1a and relevant input digest `8c4cd3ec571bd08d76309fd8f68dfbd5d9a6cb878aa7c805d8b1b80d1bf4044c`. The adjacent manifest also records both lock digests, tool versions, private build bases, model manifest hash, MiniLM revision `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`, hybrid-v2, 2026-12, blocks-v1 and schema 1. [Snapshot provenance](../backend/study6/provenance.json) identifies engine d0a8bdd and generator 5828f2b. Release identity is unset. No local archive was created. The clean CI source SHA and its own manifest digest must be recorded separately.

From the repository root on the corresponding revision, verify the existing local candidate with `backend/.venv/bin/python scripts/artifact.py verify`. For a new rehearsal choose an unused output folder.

```sh
(cd frontend && npm run build:demo)
backend/.venv/bin/python -m unittest discover -s scripts -p test_artifact.py
backend/.venv/bin/python scripts/artifact.py stage .artifacts/recheck
backend/.venv/bin/python scripts/artifact.py verify .artifacts/recheck
```

Only site contents may be considered for future upload. Verify the manifest digest against trusted build logs because changing both a file and its manifest could otherwise defeat a checksum comparison.

## Hosted verification after separate approval

[Workflow](../.github/workflows/ci.yml) runs on PRs and main pushes. Two standard Ubuntu 24.04 jobs use contents read, checkout without persisted credentials, [full action SHAs](https://docs.github.com/en/actions/reference/security/secure-use), cancellation and no cross-run caches. Actual durations remain unmeasured. [Storage and costs](COST_MODEL.md) require measurement after the first authorized run.

- **regression** has 30 minutes for locked installs, audits, lint and formatting, migrations, frozen integrity, explicit public model setup, CPU and snapshot tests, both web builds, static isolation and private Playwright. JUnit must show all three opt-in cases and no skips. Only a main push retains the synthetic candidate and manifest for three days.
- **package** has 35 minutes to confirm x86_64 Docker, build, test with Chromium and disposable data, check persistence and network-disabled inference, scan and generate an SBOM. Raw reports, weights, private archives and databases are excluded from uploads. A successful artifact upload alone does not establish package success.

Proposed single Git commit message

```text
build: package the private app and verify Linux and static artifacts in CI
```

After approval and push, run from a clean checkout of that commit with authenticated GitHub CLI. Compare remote HEAD and select only the push run for that SHA. If the run has yet to appear, repeat the lookup. Use a new download directory each time.

```sh
(
  set -eu
  sha=$(git rev-parse HEAD)
  test -z "$(git status --porcelain)"
  test "$(git ls-remote origin refs/heads/main | cut -f1)" = "$sha"
  gh run list --workflow ci.yml --commit "$sha" --event push --branch main \
    --json databaseId,headSha,status,conclusion,url
  run=$(gh run list --workflow ci.yml --commit "$sha" --event push --branch main \
    --limit 1 --json databaseId --jq '.[0].databaseId // empty')
  test -n "$run"
  test "$(gh run view "$run" --json headSha --jq .headSha)" = "$sha"
  gh run watch "$run" --exit-status || gh run view "$run" --log-failed
  gh run view "$run" --json headSha,conclusion,jobs,url
  gh run view "$run" --log
  test "$(gh run view "$run" --json conclusion --jq .conclusion)" = success
  mkdir -p .artifacts
  folder=$(mktemp -d ".artifacts/hosted-$sha.XXXXXXXX")
  gh run download "$run" -n "synthetic-$sha" -D "$folder"
  backend/.venv/bin/python scripts/artifact.py verify "$folder"
  backend/.venv/bin/python -c 'import json,sys; assert json.load(open(sys.argv[1]))["dirty"] is False' "$folder/manifest.json"
  cat "$folder/manifest.json"
)
```

Match the printed digest to the staging log. Review both jobs and all required steps for failures, skips or cancellations. Require native x86_64, CPU Torch, verified revision, real-model tests, exact factual parity, browser counts, persistence, offline journey, scan warnings and cleanup. Record run URL, SHA, duration and storage. Investigate differences against local asset digests. If any required evidence is missing, hold the gate, fix the specific issue and seek approval for a new checkpoint.

Phase 8 requires completed Gate B, separate owner authorization and the [release checklist](RELEASE_ACCEPTANCE.md). Address outstanding findings, fresh installation, license, privacy, cost and AWS Amplify Gen 3 Basic eligibility before requesting explicit publication approval. GitHub Pages remains an unselected fallback. Verify public HTTPS independently with the Mac offline only after authorized publication.

## Owner acceptance checklist

- [ ] In a fresh terminal at the repository root use a unique practice project. Keep that terminal for every command below.

```sh
export COMPOSE_PROJECT_NAME="practice-$(uuidgen | tr A-Z a-z)"
echo "$COMPOSE_PROJECT_NAME"
./local setup
./local verify
./local start
docker compose port app 8000
curl -fsS http://127.0.0.1:8000/api/v1/ready
```

- [ ] Record the printed project name for later use. Check that the port reads 127.0.0.1:8000. Open the app, disconnect external networking and follow the [fictional student tasks](WORKFLOW.md#owner-acceptance-checklist) through matching, saving a draft and recording history. Use port 8000 throughout.
- [ ] Run `./local stop`, `./local backup` and `./local start`. Refresh. Confirm the version, report, draft and timeline. Verify the model again. Keep all backups and exports private.
- [ ] Export and remove only practice records. Verify independent job history survives version deletion. Run `./local stop`. Stopping retains both volumes.
- [ ] Review the three static files, digest and Debian findings. Owner completion of this checklist and independent human studies have not been claimed.

## Interview questions

1. **Why one process?** A single worker preserves session state, admission limits and SQLite coordination for one trusted user.
2. **Why build in stages?** The final image uses compiled assets and production wheels. Node and build tools stay in intermediate stages.
3. **Why use two storage volumes?** The model can be replaced separately while the private library persists. The app can only read the weights.
4. **Why publish to loopback?** The server must accept Docker forwarding inside its namespace. The host mapping limits access to local clients. Host and Origin checks still defend against browser requests from other sites.
5. **Why separate liveness and readiness?** A running process may have an incompatible database. A missing model affects new matches independently of stored results.
6. **How do you avoid losing WAL commits?** Stop writers, lock the directory, use SQLite's backup API and check the resulting database.
7. **How was offline inference verified?** Run the actual image with only loopback, load a verified model and exercise new matching through HTTP against a fresh library.
8. **Why allow numerical differences?** Float32 kernels round differently. Bound only three numeric fields and require exact evidence, ranking and decisions.
9. **How do you handle unpatched advisories?** Keep each affected version visible, fail on new or fixable findings and require release review of residual exposure.
10. **Why separate CI from deployment?** CI can establish the bytes tested at a revision. Publication additionally requires authorization, privacy review, cost verification and a recovery plan.

## Resume wording supported by local results

- Packaged a React and FastAPI application for Linux ARM64 and emulated AMD64 with persistent SQLite storage, verified CPU inference and network-disabled end-to-end tests.
- Built a two-job GitHub Actions workflow with pinned actions, regression checks, CycloneDX generation and SHA-256 verification of a three-file synthetic showcase. Hosted execution pending.

Local verification contacted public documentation, GitHub for read-only checks, package and image registries, the public model host and advisory services. No private documents were needed. No hosted job triggered, external AI generation, cloud provisioning, registry push, billing change or paid resource purchase. No known new service fees. Account charges were not audited.
