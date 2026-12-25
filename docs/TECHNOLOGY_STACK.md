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

## Phase 4 · Provider review · 2026-12-17

Apple M6, macOS 27.3 ARM64, 16 GiB unified memory. CPython 3.15.3, uv 0.13.17, Node 26.15.0 and npm 11.21.3 remain in place. HTTPX 0.29.0 moved from dev to exact runtime dependency for bounded streaming and mock transports. No installed versions changed. No frontend dependency changes. The obsolete suggestion protocol was replaced by the typed selection service in [generation.py](../backend/rolematch/generation.py) and [providers.py](../backend/rolematch/providers.py).

### Ollama · optional, setup pending separate approval

No Ollama executable on PATH or app in /Applications. Checked [stable release v0.40.23](https://github.com/ollama/ollama/releases/tag/v0.40.23), [Mac requirements](https://docs.ollama.com/macos), [structured output](https://docs.ollama.com/capabilities/structured-outputs), [generate](https://docs.ollama.com/api/generate), [local tags](https://docs.ollama.com/api/tags), [cloud control](https://github.com/ollama/ollama/blob/v0.40.23/envconfig/config.go), [status endpoint](https://github.com/ollama/ollama/blob/v0.40.23/server/routes.go) and [status fields](https://github.com/ollama/ollama/blob/v0.40.23/api/types.go). The Mac meets published OS and processor requirements. No actual runtime, quality or speed validation.

[Qwen3 4B](https://ollama.com/library/qwen3:4b) is an instruction-capable Q4_K_M candidate with [Apache-2.0 licensing](https://huggingface.co/Qwen/Qwen3-4B). The [registry manifest](https://registry.ollama.ai/v2/library/qwen3/manifests/4b) hashed to 359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7. Model layer 2,497,280,480 bytes, declared SHA-256 3e4cb14174460404e7a233e531675303b2fbf7749c02f91864fe311ab6344e4f. Only metadata was fetched. Allow at least 5 GB of spare disk for staging and the runtime. Plan for roughly 4–6 GiB available memory for weights, cache and runtime plus the existing app and encoder. These are planning allowances. One psutil reading showed only about 3.5 GiB available, which changes with other apps. Check memory pressure first. Actual combined use remains unmeasured. Phase 3's encoder process peaked at 564.9 MiB in a separate workload.

Only after separate approval for installation and the download, install the reviewed official DMG in Applications. Quit any running Ollama GUI. Use its bundled CLI to avoid a system-wide PATH change. In a dedicated shell run

```sh
export OLLAMA_HOST=127.0.0.1:11434
export OLLAMA_NO_CLOUD=1
export OLLAMA_NUM_PARALLEL=1
export OLLAMA_MAX_LOADED_MODELS=1
/Applications/Ollama.app/Contents/Resources/ollama serve
```

In a second shell verify cloud.disabled is true before the explicit registry download. A pull requires network access. Verify the returned tag digest before testing disconnected inference. Stop if any check fails or the tag has moved.

```sh
export OLLAMA_HOST=127.0.0.1:11434
export OLLAMA_NO_CLOUD=1
curl --noproxy '*' -fsS http://127.0.0.1:11434/api/status
/Applications/Ollama.app/Contents/Resources/ollama pull qwen3:4b
curl --noproxy '*' -fsS http://127.0.0.1:11434/api/tags
```

After approval for a real local test, start the API with ROLEMATCH_OLLAMA=1 in the server shell. Use only fictional data for initial verification. Run matching to load MiniLM, preview a draft in Studio, then choose Local Ollama. While generating, sample the API, daemon and runner RSS and system memory pressure using Activity Monitor. Record the baseline and combined peak, time, draft outcome and whether memory falls after unload. Shared pages can make summed RSS overstate physical usage. The request uses a 4,096-token context, disables thinking and streaming and asks to unload immediately. No application startup, pull, or cloud fallback is performed for the user.

### Gemini · mock transport only

[google-genai 3.11.1](https://pypi.org/project/google-genai/3.11.1/) declares Python ≥3.11 and Pydantic ≥2.12.5 and <3, compatible with installed versions at the metadata level. The SDK adds authentication, retry and other dependencies. For one credential-free operation the direct [Interactions v1 REST contract](https://aistudio.google.com/api-reference/interactions-api/create-interaction?api-version=v1) lets the test compare the exact preview bytes with the outgoing body and bound the raw response before parsing. No SDK install or live behavior claim. The fixed [stable model](https://aistudio.google.com/docs/models/gemini-3.5-flash-lite) supports [structured output](https://aistudio.google.com/docs/structured-output). Request store=false and no tools. Recheck the API contract and account before any future authorized work. See [cost and privacy](COST_MODEL.md).

### Resource settings

ROLEMATCH_LIMITS accepts a JSON object with only the fields below. Omitted fields use defaults. Example for a shorter provider wait in the backend shell

```sh
export ROLEMATCH_LIMITS='{"timeout":10,"tokens":256}'
```

|Key|Default|Range or meaning|
|---|---:|---|
|input_bytes|16384|256–32768 each for approved text and serialized provider body|
|output_bytes|4096|64–8192 for the template operation list and raw model proposal|
|timeout|20|Greater than zero through 25 seconds for provider execution|
|concurrency|1|1–2 active provider requests per process|
|daily|0|0–10 attempted mock external requests per UTC day|
|tokens|512|32–1024 requested output tokens|

At most 24 approved blocks and 64 cited spans per selection. Only short numeric relevance metadata and enum values enter prompts. Provider HTTP responses are capped at 64 KiB. Studio write bodies are limited to 32 KiB. No retries. A token setting cannot guarantee the provider's actual accounting. A higher daily setting cannot activate a real Gemini client.

## Phase 6 lock review

2026-12-24 on native macOS ARM64. Retained Python 3.15.3, uv 0.13.17, Node 26.15.0 and npm 11.21.3. No project dependency changes. Offline uv lock verification resolved 86 entries and uv pip check confirmed 66 compatible installed packages. Experimental uv audit --locked reported no known vulnerabilities or adverse statuses across 85 packages. npm ls --depth=0 passed. npm audit against the [official registry](https://registry.npmjs.org/) reported zero known advisories at all severities. Registry checks include indirect packages in their respective scope. Platform-specific packages may be absent locally. No guarantee of complete advisory coverage. Recheck before release.

All registry wheel entries inspected had hashes. Of 221 non-root npm lock entries, six lack standalone integrity fields and are declared inBundle under the optional Tailwind WASI package. Preserve the integrity-checked parent archive. Inspected installed Python distribution metadata and npm lock license declarations. Common licenses include MIT, Apache-2.0, ISC and BSD variants. Keep upstream notices and review bundled native libraries, SciPy, NumPy, Torch, MPL-2.0 components including certifi and tqdm, and any modified covered files before redistribution. Package metadata alone does not establish legal clearance. [MiniLM model card](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) declares Apache-2.0. The local installer pins 1110a243fdf4706b3f48f1d95db1a4f5529b4d41. Maintain attribution and notices if distributing weights. No weights are in the static build.

The load client uses existing HTTPX and psutil to avoid a new toolchain. The client and API share a machine. Linux wheel execution, clean packaging and CI remain Phase 7.

## Phase 7 compatibility check · 2026-12-25

Apple M6 arm64, macOS 27.3, 16 GiB RAM, about 809 GiB available disk. Started existing Docker Desktop. CLI and server 29.10.1, Compose 5.8.1, Buildx 0.39.0. Linux aarch64 VM reported 12 CPUs and 8,319,172,608 bytes of memory. Git 2.54.0, gh 2.107.0, Python 3.15.3, uv 0.13.17, Node 26.15.0 and npm 11.21.3. Project constraints remain Python >=3.15,<3.16 and Node >=26.15,<27.

Checked both Linux architectures in the [pinned registry manifests](../Dockerfile) with docker buildx imagetools inspect. Checked [Python runner builds](https://github.com/actions/python-versions/blob/main/versions-manifest.json), [uv's explicit index approach](https://docs.astral.sh/uv/guides/integration/pytorch/) and the [CPU wheel index](https://download.pytorch.org/whl/cpu/torch/). Only Linux Torch uses the dedicated index. Locked 2.16.0+cpu cp315 manylinux_2_28 wheels remove the CUDA and Triton dependency chain. macOS stays on PyPI. No Python downgrade or change to the encoder.

Both images installed wheels without compilation, including [NumPy 2.5.5](https://pypi.org/project/numpy/2.5.5/), [scikit-learn 1.10.0](https://pypi.org/project/scikit-learn/1.10.0/), [lxml 6.2.1](https://pypi.org/project/lxml/6.2.1/) and [Sentence Transformers 6.3.0](https://pypi.org/project/sentence-transformers/6.3.0/). Both parsed documents and ran CPU inference. The [Apache-2.0 MiniLM model card](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/tree/1110a243fdf4706b3f48f1d95db1a4f5529b4d41) and license accompany the installed snapshot. Preserve third-party notices during release review. [Playwright CI](https://playwright.dev/docs/ci) installs Chromium matching the locked Playwright version. Local tests used Chrome. Hosted verification remains pending.
