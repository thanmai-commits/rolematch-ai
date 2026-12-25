FROM --platform=$BUILDPLATFORM node:26.15.0-trixie-slim@sha256:d1bc497dd8ceb2b022365a924f667bca16d1cfe64079911ede70f426a8346818 AS web
WORKDIR /ui
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --ignore-scripts --no-audit --no-fund
COPY frontend/index.html frontend/vite.config.ts ./
COPY frontend/src/ ./src/
RUN --network=none node_modules/.bin/vite build

FROM ghcr.io/astral-sh/uv:0.13.17@sha256:8378047194bd6f361220fb1a9af9cebb3f348ae967f2c7d5997d47fc3dd64fe9 AS uv
FROM python:3.15.3-slim-trixie@sha256:0f67aa500f18586fe4e9bb124c4431661e28e5254fddab76027fc8b8fc751b8a AS python
WORKDIR /app/backend

FROM python AS dependencies
COPY --from=uv /uv /usr/local/bin/uv
COPY backend/pyproject.toml backend/uv.lock ./
ENV UV_PYTHON_DOWNLOADS=never UV_HTTP_TIMEOUT=120
RUN uv sync --locked --no-dev --no-build --no-install-project --no-cache && uv pip check

FROM python AS runtime
ENV PATH="/app/backend/.venv/bin:$PATH" HOME=/tmp PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 \
    ROLEMATCH_DATA_DIR=/state/data ROLEMATCH_MODEL_HOME=/state/models \
    HF_HUB_OFFLINE=1 HF_HUB_DISABLE_TELEMETRY=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2
# The base pip vendors old build tools. No package installer at runtime.
RUN /usr/local/bin/python -m pip uninstall --yes pip && \
    /usr/local/bin/python -c "import ensurepip, pathlib, shutil; shutil.rmtree(pathlib.Path(ensurepip.__file__).parent)"
RUN install -d -m 0700 -o 10001 -g 10001 /state/data /state/models
COPY --from=dependencies /app/backend/.venv ./.venv
COPY --from=web /ui/dist /app/web
COPY LICENSE /app/LICENSE
COPY backend/alembic.ini ./
COPY backend/migrations/ ./migrations/
COPY backend/rolematch/ ./rolematch/
USER 10001:10001
ENTRYPOINT ["python", "-m", "rolematch.package"]
CMD ["serve"]
