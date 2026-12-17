# RoleMatch AI

A local workspace for comparing technical jobs with evidence from a resume. Phase 1 provides a working connection dashboard, seven navigable views, a versioned FastAPI service and a migrated SQLite schema. Uploads, scoring, generation and tracking are future work.

## Local setup

Use Python 3.15, uv, Node 26.15 and npm 11. Tested on Apple Silicon. Start from the repository root in each terminal. Installation needs internet access. Running the installed application needs no cloud credentials, Docker, model downloads or paid services.

### Terminal 1 · API

```sh
cd backend
uv sync --locked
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

SQLite lives in ~/Library/Application Support/RoleMatch on macOS and under XDG_DATA_HOME or ~/.local/share on Linux. To override, export ROLEMATCH_DATA_DIR as an absolute, private directory outside this repository before running both Alembic and the API. See [.env.example](.env.example). The backend reads the process environment only. The file is illustrative. Never expose these development servers to the internet.

## Verify from the repository root

Stop development services before the browser suite. The tests use temporary databases. Chrome must already be installed for Playwright.

```sh
(cd backend && .venv/bin/python -m pytest -q && .venv/bin/ruff check . && .venv/bin/ruff format --check .)
(cd backend && .venv/bin/alembic current && .venv/bin/alembic check)
(cd frontend && npm test && npm run lint && npm run typecheck && npm run build)
(cd frontend && npm run test:e2e)
```

The local production build in frontend/dist expects a same-origin /api/v1 proxy. The separate frontend/dist-demo build uses a static adapter and has no live API or examples yet. Build it with npm run build:demo in frontend. Neither build publishes anything.

## Project guide

Start with [project status](docs/PROJECT_STATUS.md), [product scope](docs/PRODUCT_SPEC.md), [architecture](docs/ARCHITECTURE.md), [deployment decision](docs/ADR-002.md) and [release gates](docs/IMPLEMENTATION_PLAN.md). See [contributing](CONTRIBUTING.md), [security](SECURITY.md), [roadmap](ROADMAP.md) and [changelog](CHANGELOG.md).

Licensed under [Apache-2.0](LICENSE).
