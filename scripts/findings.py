"""Preserve the full scanner output. Never waive a critical or a fixable high."""

import json
from pathlib import Path

report = json.loads(Path(".artifacts/findings.json").read_text())
if not report.get("Results") or not any(
    r.get("Class") == "os-pkgs" for r in report["Results"]
):
    raise SystemExit("No OS scan results")
# Snapshot of outstanding Debian highs. Always print them. Any new affected
# package, version, advisory, critical rating or published fix blocks CI.
known = json.loads(Path(__file__).with_name("debian-high.json").read_text())
blocked = False
for result in report["Results"]:
    if result.get("Secrets"):
        print("Secret scan failed. Do not upload the raw report.")
        blocked = True
    for item in result.get("Vulnerabilities", []):
        print(
            item["Severity"],
            item["VulnerabilityID"],
            item["PkgName"],
            item["InstalledVersion"],
            "fixed in",
            item.get("FixedVersion", "no reported fix"),
        )
        if (
            item["Severity"] == "CRITICAL"
            or item.get("FixedVersion")
            or result.get("Type") != "debian"
            or item["VulnerabilityID"]
            not in known.get(item["PkgName"] + "@" + item["InstalledVersion"], [])
        ):
            blocked = True
        else:
            print(
                "::warning::Unfixed Debian HIGH requires release review",
                item["VulnerabilityID"],
            )
if blocked:
    raise SystemExit("Image security check failed")
