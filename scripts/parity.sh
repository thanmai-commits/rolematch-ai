#!/bin/sh
# Only synthetic inputs. No snapshot generator or demo data in the image.
set -eu
docker run --rm --network none --read-only --user 10001:10001 --cap-drop ALL \
  --security-opt no-new-privileges --tmpfs /tmp:rw,noexec,size=128m \
  -v "$2:/state/models:ro" \
  -v "$PWD/backend/showcase.py:/app/backend/showcase.py:ro" \
  -v "$PWD/backend/snapshot_check.py:/app/backend/snapshot_check.py:ro" \
  -v "$PWD/frontend/src/showcase.json:/app/expected.json:ro" \
  --entrypoint python "$1" -m snapshot_check /app/expected.json
