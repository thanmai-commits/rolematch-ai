#!/bin/sh
# Inspect a local Docker archive without giving the scanner daemon access.
set -eu
: "${1:?Pass a local image tag}"
scanner=aquasec/trivy:0.77.0@sha256:6c905f47039ccead7e05e9c452b9a880e02d5a410d7eb6b70fa71fd9f7f54a36
mkdir -p .artifacts
work=$(mktemp -d "$PWD/.artifacts/scan.XXXXXXXX")
trap 'rm -f "$work/image.tar"; rmdir "$work"' EXIT
docker image save -o "$work/image.tar" "$1"
python3 scripts/layers.py "$work/image.tar"
scan() {
    docker run --rm --cap-drop ALL --security-opt no-new-privileges \
        -v "$work:/scan:ro" "$scanner" image --input /scan/image.tar \
        --skip-version-check --disable-telemetry --no-progress "$@"
}
scan --format cyclonedx --scanners vuln > .artifacts/runtime.cdx.json
scan --format json --scanners vuln,secret --severity HIGH,CRITICAL > .artifacts/findings.json
python3 scripts/findings.py
