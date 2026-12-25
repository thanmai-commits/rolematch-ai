#!/bin/sh
# Uses exclusively a new random project. Never accepts a user project or data path.
set -eu
cd "$(dirname "$0")/.."
export COMPOSE_FILE="$PWD/compose.yaml"
export COMPOSE_PROJECT_NAME="rm7-$(python3 -c 'import uuid;print(uuid.uuid4().hex)')"
export ROLEMATCH_DISPOSABLE=yes
image="$COMPOSE_PROJECT_NAME-private:local"
work=$(mktemp -d)
cleanup() {
    result=$?
    trap - EXIT
    docker compose --profile setup down --timeout 25 --volumes
    rm -f "$work/library.sqlite3" "$work/public.tar"
    rmdir "$work"
    exit "$result"
}
trap cleanup EXIT
python3 -c 'import socket; socket.socket().bind(("127.0.0.1",8000))' || { echo "Port 8000 is busy. Stop only your test server."; exit 1; }
python3 scripts/canary.py
if [ "${GITHUB_ACTIONS:-}" != true ]; then
    # Local smoke copies only the verified public manifest. Hosted CI tests a fresh install.
    python3 scripts/cache.py > "$work/public.tar"
    docker compose run --rm -T --entrypoint tar model -x -C /state/models -f - < "$work/public.tar"
    rm -f "$work/public.tar"
fi
./local setup
./local verify
./local start
curl --fail --silent --show-error --max-time 10 http://127.0.0.1:8000/api/v1/ready
test "$(docker compose port app 8000)" = "127.0.0.1:8000"
docker compose exec -T app python -c '
import os, platform, torch
from pathlib import Path
status = dict(s.split(":",1) for s in Path("/proc/self/status").read_text().splitlines())
assert int(status["CapEff"],16)==0 and int(status["NoNewPrivs"])==1 and os.getuid()==10001
assert os.statvfs("/").f_flag & os.ST_RDONLY and os.statvfs("/state/models").f_flag & os.ST_RDONLY
assert torch.version.cuda is None
print(platform.machine(), torch.__version__)'
(cd frontend && node_modules/.bin/playwright test --config packaged.config.ts)
journey() {
    docker compose exec -T -e ROLEMATCH_DISPOSABLE=yes app python - "$1" < scripts/journey.py
}
journey create
docker compose restart -t 25 app
journey check
./local stop
docker compose run --rm -T app backup > "$work/library.sqlite3"
python3 -c 'import sqlite3,sys; c=sqlite3.connect(sys.argv[1]); assert c.execute("PRAGMA integrity_check").fetchone()==("ok",) and c.execute("SELECT count(*) FROM draft").fetchone()==(1,)' "$work/library.sqlite3"
docker compose rm -f app
# Change only an image label to test replacement without changing the schema.
before=$(docker image inspect "$image" --format '{{.Id}}')
docker build --label "org.opencontainers.image.revision=$(git rev-parse HEAD)" -t "$image" .
test "$before" != "$(docker image inspect "$image" --format '{{.Id}}')"
docker image inspect "$image" --format '{{.Architecture}} {{.Size}} {{.Id}}'
docker compose up -d --wait --wait-timeout 75 app
./local verify
journey delete
./local stop
sh scripts/offline.sh "$image" "${COMPOSE_PROJECT_NAME}_model"
sh scripts/parity.sh "$image" "${COMPOSE_PROJECT_NAME}_model"
sh scripts/failures.sh "$image"
sh scripts/scan.sh "$image"
echo "Package verification complete"
