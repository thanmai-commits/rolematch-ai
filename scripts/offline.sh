#!/bin/sh
# No network device other than loopback. The model is public and read-only.
set -eu
: "${1:?Expected local image}" "${2:?Expected verified model volume}"
name="rm7offline-$(uuidgen 2>/dev/null | tr A-Z a-z)-$$"
docker volume inspect "$2" >/dev/null
id=$(docker run --name "$name" --detach --network none --read-only --init \
    --user 10001:10001 --security-opt no-new-privileges --cap-drop ALL \
    --memory 3g --cpus 3 --pids-limit 128 \
    --tmpfs /tmp:rw,nosuid,noexec,nodev,size=128m \
    --tmpfs /state/data:rw,nosuid,noexec,nodev,size=96m,uid=10001,gid=10001,mode=0700 \
    -v "$2:/state/models:ro" --entrypoint sh "$1" \
    -c 'python -m rolematch.package init && exec python -m rolematch.package serve')
trap 'docker rm -f "$id" >/dev/null' EXIT
docker exec -i -e ROLEMATCH_DISPOSABLE=yes "$id" python - offline < scripts/journey.py
docker stop -t 25 "$id" >/dev/null
code=$(docker inspect "$id" --format '{{.State.ExitCode}}')
echo "Offline shutdown exit $code"
case "$code" in 0|143) ;; *) exit 1 ;; esac
