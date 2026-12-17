# Compatibility audit · 2026-12-17

macOS 27.3 build 26C62, Darwin arm64, Apple M6, 12 logical CPUs, 16 GiB RAM, about 816 GiB free. Git 2.54.0, gh 2.107.0, Homebrew uv 0.13.17 and Python 3.15.3, system Python 3.9.6, Node 26.15.0 and npm 11.21.3. SQLite CLI 3.54.0 differs from Python's linked 3.55.0. Docker CLI 29.10.1 and Compose 5.8.1 present, daemon untested. No terraform, ollama, k6 or ruff on PATH.

Reuse [Python 3.15.3](https://www.python.org/downloads/) in a project virtual environment, [Node 26.15.0 LTS](https://nodejs.org/dist/index.json) and Python's [SQLite 3.55.0](https://sqlite.org/download.html). System Python falls below FastAPI's 3.11 floor. No runtime replacement indicated.

## Stable versions for lock evaluation

Stable channel observations from [PyPI JSON](https://pypi.org/pypi/fastapi/json) (substitute distribution name) and [npm latest](https://registry.npmjs.org/vite/latest). These are metadata checks, not a tested lock.

|Phase|Packages and versions|Decision|
|---|---|---|
|1|uv 0.13.17, FastAPI 0.168.2, Pydantic 2.14.4|Lock environment and validate HTTP inputs. FastAPI requires Pydantic ≥2.9, future Google SDK requires ≥2.12.5 and <3.|
|1|SQLAlchemy 2.1.10, Alembic 1.20.1|Synchronous transactions and repeatable schema migrations.|
|1|pytest 9.2.0, HTTPX 0.29.0, Ruff 0.17.7|Unit tests, in-process API tests and Python formatting/lint. Smoke-test framework client compatibility.|
|1|React 19.3.1, TypeScript 7.0.2, Vite 8.4.4|Typed interactive UI and development build. Check React plugin and TS lint peers before locking.|
|1–5|ESLint 10.17.0, Vitest 5.1.2, Playwright 1.66.0|Static checks, component tests and browser journeys. Node meets all reported engines. Vitest accepts Vite 8.|
|2|pypdf 7.4.1, python-docx 1.2.0|Text and paragraph extraction after validation. TXT uses standard library.|
|3|sentence-transformers 6.3.0, torch 2.16.0, NumPy 2.5.5, scikit-learn 1.10.0|Local encoder, runtime, vector math and evaluation metrics. Encoder requires torch ≥2.2, transformers ≥5,<6 and NumPy ≥1.24. sklearn requires NumPy ≥1.26.3. Torch, NumPy, sklearn and SQLAlchemy list cp315 macOS arm64 wheels.|
|4|google-genai 3.11.1, [Ollama 0.40.23](https://github.com/ollama/ollama/releases/latest)|Optional SDK and local inference service. Test memory alongside encoder before choosing local weights.|
|5|Tailwind CSS 4.3.5, shadcn CLI 4.24.1|Responsive styles and selectively copied components. Review generated source, licenses and keyboard behavior.|

Phase 6 prefers [k6 2.4.0](https://github.com/grafana/k6/releases/latest) for independent HTTP load and thresholds. Phase 7 can reuse [Compose 5.8.1](https://github.com/docker/compose/releases/latest) for repeatable packaging. [Moby engine tag 29.10.2](https://github.com/moby/moby/releases/latest) does not establish installed server version. GitHub Actions is hosted, pin [checkout 7.0.1](https://github.com/actions/checkout/releases/latest) and other actions by reviewed full SHA. Defer [Terraform 1.17.3](https://github.com/hashicorp/terraform/releases/latest) until approved infrastructure warrants reproducible provisioning.

Recheck stable metadata and advisories at each phase. Resolve only that phase's dependencies, inspect native transitive wheels on macOS ARM64 and Linux x86_64, verify clean uv sync --locked and npm ci, imports, builds and tests. If blocked, test supported Python 3.14.11 in isolation and record the specific incompatibility.

## Identity

[GitHub name search](https://github.com/search?q=rolematch-ai+in%3Aname&type=repositories) returned 16 matches including codewithdhanus/RoleMatch-AI. Public API lookup of thanmai-commits/rolematch-ai returned 404. Both rolematch-ai and rolematch returned 404 on [PyPI](https://pypi.org/pypi/rolematch-ai/json) and [npm latest](https://registry.npmjs.org/rolematch-ai/latest). No visible release does not guarantee registration rights or exclude private repositories. Keep provisional slug, private frontend and Python import rolematch. Decide distinctive public branding and check trademarks before release.

## Phase 0.5 · Optional distribution target

No changes to Python, SQLite, model, evaluation, React or Vite selections. Use a static Vite build with bundled JSON and no AWS SDK. The [Gen 3 comparison](https://docs.aws.amazon.com/amplify/latest/userguide/amplify-gen3-vs-amplify-hosting.html) documents Node 24 hosted builds. Prebuilding keeps our reviewed Node 26 toolchain. AWS CLI 2.43.7 arm64 already exposes amplifygen3 and deploy --prebuilt. No installation required for planning. Use neither legacy hosting commands nor Gen 2 backend scaffolding.

[AWS app creation guidance](https://docs.aws.amazon.com/amplify/latest/userguide/deploy-your-app-app.html) uses US East (Ohio), our candidate. [Published SSR regions](https://docs.aws.amazon.com/amplify/latest/userguide/ssr-supported-features.html) include N. Virginia, Ohio, Oregon, Mumbai, Sydney, Tokyo, Ireland, London and Stockholm. That list describes server rendering specifically. Static CDN reach does not prove backend availability. A complete independent static/backend regional matrix and this account's eligibility remain unconfirmed. Verify Gen 3 static availability in Ohio and plan status before provisioning. Recheck backend regional support only if proposed later.

Future-only [managed backend](https://docs.aws.amazon.com/amplify/latest/userguide/backend-how-it-works.html) offers per-branch PostgreSQL 17, SQL migrations, generated HTTP data access, database functions and authenticated sessions. [Authentication options](https://docs.aws.amazon.com/amplify/latest/userguide/backend-auth.html) include email/password and social sign-in. Application sign-in is distinct from hosting access controls. No current need for either.

## Phase 1 resolved versions · 2026-12-17

macOS 27.3 ARM64, Python 3.15.3, uv 0.13.17, Node 26.15.0, npm 11.21.3. See backend/uv.lock and frontend/package-lock.json for all exact resolutions.

- FastAPI 0.168.2, Pydantic 2.14.4, Uvicorn 0.58.0 (loopback ASGI server), SQLAlchemy 2.1.10, Alembic 1.20.1, SQLite 3.55.0. pytest 9.2.0, HTTPX 0.29.0 and Ruff 0.17.7. Direct HTTPX ASGI transport avoids the deprecated Starlette HTTPX TestClient adapter.
- React and React DOM 19.3.1, Vite 8.4.4, TypeScript 6.0.3. npm rejected TypeScript 7.0.2 because typescript-eslint 8.76.0 requires TypeScript below 6.1. Keep the compatible 6.0 line until lint peers permit an upgrade. React 19.3.4, React DOM 19.3.0 and Node 26.6.12 type declarations support static checking.
- Tailwind and its Vite plugin 4.3.5, Lucide React 1.94.0 for consistent navigation symbols. Use native controls for this shell. Defer shadcn component generation to Phase 5 as planned.
- ESLint 10.17.0, Prettier 3.10.3 for deterministic source formatting, Vitest 5.1.2 with jsdom 31.3.0 for DOM tests. Playwright Test 1.66.0 uses installed Chrome for actual network and viewport checks.

## Phase 2 parser compatibility · 2026-12-17

Remain on Python 3.15.3. The frontend lock is unchanged and TypeScript stays at 6.0.3 for the documented lint peer constraint. Resolved Phase 1 versions supersede the original planning table. No ML or provider packages added.

|Dependency|Purpose and compatibility evidence|
|---|---|
|[pypdf 7.4.1](https://pypi.org/project/pypdf/7.4.1/)|Strict PDF reader and synthetic test writer. Universal wheel.|
|[python-docx 1.2.0](https://pypi.org/project/python-docx/1.2.0/)|DOCX paragraphs and in-memory synthetic documents. Universal wheel.|
|[lxml 6.2.1](https://pypi.org/project/lxml/6.2.1/)|Native python-docx dependency used directly for preflight XML checks. CPython 3.15 macOS universal2 and Linux x86_64 manylinux 2.26/2.28 and musllinux wheels listed.|
|[python-multipart 0.0.36](https://pypi.org/project/python-multipart/0.0.36/)|Starlette bounded form parsing. Universal wheel.|
|[psutil 7.2.2](https://pypi.org/project/psutil/7.2.2/)|Parent monitors worker memory. CPython stable ABI wheels for macOS ARM64 and manylinux x86_64.|

PyPI JSON metadata reported no known vulnerabilities for these releases. Verified native imports and parser execution on Apple Silicon. Linux wheel metadata verified, Linux runtime still untested. No fallback interpreter needed. Check Starlette multipart callbacks when upgrading. TXT, CSV, hashing and isolated subprocess plumbing use the Python standard library.

## Phase 3 · Resolved local inference stack · 2026-12-17

Retained CPython 3.15.3 with uv 0.13.17, macOS 27.3 ARM64. Official [PyPI JSON](https://pypi.org/pypi/sentence-transformers/json) release metadata, wheel filenames and installed distributions were checked. backend/uv.lock contains exact artifacts and hashes.

|Package|Version|Use and licensing notes|
|---|---|---|
|sentence-transformers|6.3.0|Sentence encoder, Apache-2.0|
|torch|2.16.0|CPU tensor runtime, mixed permissive and bundled notices including BSD, Apache and LLVM exception|
|transformers|5.27.1|MiniLM loading, Apache-2.0|
|numpy|2.5.5|Exact normalized dot products, BSD and bundled notices|
|scikit-learn|1.10.0|Evaluation stack compatibility and import check, BSD-3-Clause. Ranking metrics use explicit gain and tie rules in evaluation/run.py.|
|safetensors|0.8.0|Weight loading without pickle, Apache-2.0|

Transitive versions include SciPy 1.18.1, tokenizers 0.23.3, kernels 0.19.3, huggingface-hub 2.8.0 and hf-xet 1.8.2. Reviewed license metadata includes SciPy's redistribution terms and Apache classifiers for Hub and tokenizer tooling. Preserve upstream license files and bundled notices in any future distribution. No redistribution here. Native wheels exist for Apple Silicon and Linux x86_64 including CPython 3.15, stable ABI and universal2 builds. Torch's standard Linux resolution also includes Linux-specific accelerator libraries despite CPU execution. Linux install size and runtime require CI validation. No interpreter fallback needed on this Mac.

[Official model snapshot](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/tree/1110a243fdf4706b3f48f1d95db1a4f5529b4d41) is Apache-2.0. The verified snapshot includes the model card, tokenizer, pooling and configuration files and 90,868,376-byte safetensors weights. Weight SHA-256 is 53aa51172d142c89d9012cce15ae4d6cc0ca6895895114379cacb4fab128d9db. Small file checks use official Git blob IDs. Store the Apache license alongside the original model card. No repository scripts or pickle weights are downloaded. Cache lives under ~/.cache/rolematch outside tracked paths.
