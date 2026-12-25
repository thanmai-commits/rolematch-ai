#!/bin/sh
# Negative tests exclusively on new containers with no real data mounts.
set -eu
: "${1:?Expected local private image}"
expect_failure() {
    expected=$1
    shift
    if message=$(docker run --rm --network none --read-only --user 10001:10001 --cap-drop ALL --security-opt no-new-privileges "$@" 2>&1); then
        echo "Unexpected success" >&2
        exit 1
    fi
    printf '%s\n' "$message" | grep -F "$expected"
}
image=$1
expect_failure 'Package operation failed' "$image" init
expect_failure 'Check volume ownership' --tmpfs /state/data:mode=0755 "$image" init
expect_failure 'Missing or incomplete library' "$image" serve
expect_failure 'Package operation failed' "$image" verify
expect_failure 'Package operation failed' --tmpfs /state/data:uid=10001,gid=10001,mode=0700,size=8k "$image" init
expect_failure 'Integrity failure' --tmpfs /state/models:uid=10001,gid=10001,mode=0700,size=1m \
  --entrypoint python "$image" -c '
from rolematch.model_setup import directory
from rolematch.package import main
p=directory()
p.mkdir()
(p/"model.safetensors").write_bytes(b"synthetic-invalid")
main("verify")'
