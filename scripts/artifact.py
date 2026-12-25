"""Build metadata lives beside the upload directory. No publication code."""

import argparse
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
from rolematch.generation import TEMPLATE
from rolematch.model_setup import FILES, REVISION
from rolematch.scoring import PROFILE

DENIED = re.compile(
    rb"/api/v1|127\.0\.0\.1|localhost|X-Session|rm_session|X-RoleMatch|ollama|gemini|localStorage|sessionStorage|SQLite format 3|\.safetensors|-----BEGIN [A-Z ]*PRIVATE KEY|/Users/|sourceMappingURL|Upload resume|Export data|AKIA[A-Z0-9]{16}|gh[pousr]_[a-z0-9]{32,}|google-analytics|googletagmanager",
    re.IGNORECASE,
)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def digest(path):
    return sha(Path(path).read_bytes())


def files(site):
    if site.is_symlink() or not site.is_dir():
        raise ValueError("Invalid site")
    result = {}
    for path in sorted(site.rglob("*")):
        name = path.relative_to(site).as_posix()
        if path.is_symlink():
            raise ValueError("Linked path")
        if name == "assets" and path.is_dir():
            continue
        if not path.is_file() or not re.fullmatch(
            r"index\.html|assets/index-[a-zA-Z0-9_-]+\.(js|css)", name
        ):
            raise ValueError("Unexpected file")
        data = path.read_bytes()
        if DENIED.search(data):
            raise ValueError("Forbidden static content")
        if path.suffix == ".js" and (
            b"Paper Kite Lab" not in data or REVISION.encode() not in data
        ):
            raise ValueError("Missing fictional snapshot")
        result[name] = {"bytes": len(data), "sha256": sha(data)}
    if sorted(Path(k).suffix for k in result) != [".css", ".html", ".js"]:
        raise ValueError("Unexpected asset set")
    html = (site / "index.html").read_text()
    if any("/" + k not in html for k in result if k != "index.html"):
        raise ValueError("Missing asset reference")
    return result


def verify_files(site, expected):
    if files(site) != expected:
        raise ValueError("Artifact checksum mismatch")


def cmd(*args):
    return subprocess.check_output(args, text=True).strip()


def identity():
    snapshot = Path("frontend/src/showcase.json")
    data = json.loads(snapshot.read_text())
    prov = json.loads(Path("backend/study6/provenance.json").read_text())
    if (
        digest(snapshot) != prov["snapshot_sha256"]
        or digest("backend/showcase.py") != prov["generator_sha256"]
        or data["source_revision"] != prov["engine_baseline"]
        or data["model_revision"] != REVISION
        or data["template"] != TEMPLATE
        or data["scoring_profile"] != PROFILE
    ):
        raise ValueError("Snapshot drift")
    bases = re.findall(r"\S+@sha256:[0-9a-f]{64}", Path("Dockerfile").read_text())
    if len(bases) != 3:
        raise ValueError("Unexpected base image references")
    inputs = cmd(
        "git",
        "ls-files",
        "--cached",
        "--others",
        "--exclude-standard",
        "--",
        "frontend",
        "backend/rolematch",
        "backend/showcase.py",
        "backend/uv.lock",
        "backend/pyproject.toml",
        "Dockerfile",
        ".dockerignore",
        "scripts",
        "compose.yaml",
        ".github/workflows",
        "local",
    ).splitlines()
    tree = sha(
        b"".join(
            p.encode() + b"\0" + bytes.fromhex(digest(p)) for p in sorted(set(inputs))
        )
    )
    return {
        "commit": cmd("git", "rev-parse", "HEAD"),
        "inputs_sha256": tree,
        "python_lock": digest("backend/uv.lock"),
        "node_lock": digest("frontend/package-lock.json"),
        "model": data["model"],
        "revision": REVISION,
        "model_manifest_sha256": sha(json.dumps(FILES, sort_keys=True).encode()),
        "profile": PROFILE,
        "template": TEMPLATE,
        "reference": sorted(
            {r["reference_date"] for s in data["scenarios"] for r in s["rows"]}
        ),
        "schema": data["schema_version"],
        "snapshot": prov,
        "private_build_images": bases,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("operation", choices=["stage", "verify"])
    parser.add_argument(
        "directory", type=Path, default=Path(".artifacts/candidate"), nargs="?"
    )
    args = parser.parse_args()
    root = args.directory
    site = root / "site"
    manifest = root / "manifest.json"
    if args.operation == "stage":
        source = Path("frontend/dist-demo")
        approved = files(source)
        dirty = bool(cmd("git", "status", "--porcelain"))
        if dirty and os.environ.get("GITHUB_ACTIONS"):
            raise ValueError("Dirty CI checkout")
        record = {
            "source": identity(),
            "dirty": dirty,
            "files": approved,
            "build": {
                "platform": platform.system(),
                "architecture": platform.machine(),
                "python": platform.python_version(),
                "node": cmd("node", "-v"),
                "npm": cmd("npm", "-v"),
                "uv": cmd("uv", "--version"),
            },
        }
        root.mkdir(parents=True, exist_ok=False)
        shutil.copytree(source, site, symlinks=True)
        manifest.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
    if (
        root.is_symlink()
        or manifest.is_symlink()
        or set(root.iterdir()) != {manifest, site}
    ):
        raise ValueError("Unexpected candidate contents")
    record = json.loads(manifest.read_text())
    if record["source"] != identity():
        raise ValueError("Different source or provenance")
    verify_files(site, record["files"])
    print("Verified manifest SHA256", digest(manifest), "dirty build", record["dirty"])


if __name__ == "__main__":
    main()
