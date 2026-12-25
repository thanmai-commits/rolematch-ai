"""Check each runtime layer, including files deleted in a later layer."""

import json
import sys
import tarfile
from pathlib import PurePosixPath

marker = b"ROLEMATCH_FORBIDDEN_BUILD_CANARY"
with tarfile.open(sys.argv[1]) as archive:
    entries = json.load(archive.extractfile("manifest.json"))
    assert len(entries) == 1
    layers = entries[0]["Layers"]
    for name in [entries[0]["Config"], *layers]:
        source = archive.extractfile(name)
        if name not in layers:
            assert marker not in source.read()
            continue
        with tarfile.open(fileobj=source, mode="r|*") as layer:
            for item in layer:
                if not item.isfile():
                    continue
                path = PurePosixPath(item.name)
                if "app" in path.parts:
                    assert path.name not in {".env", "showcase.json"}
                    assert not path.name.endswith((".safetensors", ".sqlite3", ".db"))
                stream = layer.extractfile(item)
                tail = b""
                while block := stream.read(1024 * 1024):
                    if marker in tail + block:
                        raise ValueError("Private test marker in runtime layer")
                    tail = block[-len(marker) :]
    print("Verified runtime layers", len(layers))
