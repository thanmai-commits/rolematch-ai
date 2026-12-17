"""Explicit network-only installer. No Hub clients or credentials at inference."""

import hashlib
import os
import shutil
import tempfile
from pathlib import Path
from urllib.request import urlopen

from .config import ROOT

MODEL = "sentence-transformers/all-MiniLM-L6-v2"
REVISION = "1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
# Hub metadata at this commit: LFS SHA256 for weights, Git blob IDs otherwise.
FILES = {
    "model.safetensors": "53aa51172d142c89d9012cce15ae4d6cc0ca6895895114379cacb4fab128d9db",
    "1_Pooling/config.json": "d1514c3162bbe87b343f565fadc62e6c06f04f03",
    "README.md": "44af2e3b0fa3a0b6239e48422972bf755f28fde0",
    "config.json": "72b987fd805cfa2b58c4c8c952b274a11bfd5a00",
    "config_sentence_transformers.json": "fd1b291129c607e5d49799f87cb219b27f98acdf",
    "modules.json": "952a9b81c0bfd99800fabf352f69c7ccd46c5e43",
    "sentence_bert_config.json": "59d594003bf59880a884c574bf88ef7555bb0202",
    "special_tokens_map.json": "e7b0375001f109a6b8873d756ad4f7bbb15fbaa5",
    "tokenizer.json": "cb202bfe2e3c98645018a6d12f182a434c9d3e02",
    "tokenizer_config.json": "c79f2b6a0cea6f4b564fed1938984bace9d30ff0",
    "vocab.txt": "fb140275c155a9c7c5a3b3e0e77a9e839594a938",
}


def directory():
    root = Path(
        os.environ.get("ROLEMATCH_MODEL_HOME", Path.home() / ".cache" / "rolematch")
    ).resolve()
    if root.is_relative_to(ROOT):
        raise ValueError("Store model outside checkout")
    return root / REVISION


def verify(folder):
    for filename, expected in FILES.items():
        path = folder / filename
        if (
            path.is_symlink()
            or not path.is_file()
            or not path.resolve().is_relative_to(folder)
        ):
            raise ValueError("Run python -m rolematch.model_setup")
        with path.open("rb") as f:
            if len(expected) == 64:
                actual = hashlib.file_digest(f, "sha256").hexdigest()
            else:
                data = f.read()
                actual = hashlib.sha1(
                    f"blob {len(data)}\0".encode() + data, usedforsecurity=False
                ).hexdigest()
        if actual != expected:
            raise ValueError(f"Integrity failure: {filename}")


def setup():
    target = directory()
    if not target.exists():
        target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
            staging = Path(tmp) / "snapshot"
            for name in FILES:
                path = staging / name
                path.parent.mkdir(parents=True, exist_ok=True)
                with (
                    urlopen(
                        f"https://huggingface.co/{MODEL}/resolve/{REVISION}/{name}",
                        timeout=90,
                    ) as r,
                    path.open("xb") as out,
                ):
                    shutil.copyfileobj(r, out)
            shutil.copy(ROOT / "LICENSE", staging / "LICENSE")
            verify(staging)
            staging.rename(target)
    verify(target)
    print("Verified", MODEL, REVISION)


if __name__ == "__main__":
    setup()
