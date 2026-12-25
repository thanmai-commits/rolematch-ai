"""Verify that private-like files never enter the runtime image or its layers."""

import subprocess
import tempfile
from pathlib import Path

with tempfile.TemporaryDirectory(dir=".") as folder:
    for name in (
        ".env",
        "rolematch.sqlite3-wal",
        "personal.pdf",
        "export.json",
        "model.safetensors",
    ):
        (Path(folder) / name).write_text("ROLEMATCH_FORBIDDEN_BUILD_CANARY")
    subprocess.run(["docker", "compose", "build", "app"], check=True)
