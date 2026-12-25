"""Stream only regular files from the verified public model manifest to a test volume."""

import sys
import tarfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
from rolematch.model_setup import FILES, REVISION, directory, verify

path = directory()
verify(path)
with tarfile.open(fileobj=sys.stdout.buffer, mode="w|", dereference=True) as out:
    for name in FILES:
        out.add(path / name, arcname=REVISION + "/" + name, recursive=False)
    out.add(
        Path(__file__).resolve().parents[1] / "LICENSE", arcname=REVISION + "/LICENSE"
    )
