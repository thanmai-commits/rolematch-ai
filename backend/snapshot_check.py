"""Read-only comparison for Linux CPU and Apple Silicon."""

import json
import sys
from pathlib import Path

import showcase


def compare(actual, expected):
    if sys.platform != "linux":
        assert actual == expected
        return
    # CPU float32 kernels can round differently across architectures. Never
    # tolerate a change in order, IDs, decisions, coverage or rendered text.
    maxima = {"similarity": 0.0, "semantic": 0.0, "score": 0.0}

    def check(a, b, key=""):
        if isinstance(b, dict):
            assert a.keys() == b.keys()
            for name in b:
                check(a[name], b[name], name)
        elif isinstance(b, list):
            for left, right in zip(a, b, strict=True):
                check(left, right)
        elif key in maxima and isinstance(b, float):
            delta = abs(a - b)
            assert delta <= (0.001 if key == "score" else 0.00001), (key, delta)
            maxima[key] = max(maxima[key], delta)
        else:
            assert a == b

    check(actual, expected)
    for a, b in zip(actual["scenarios"], expected["scenarios"], strict=True):

        def ranking(s):
            return [r["id"] for r in sorted(s["rows"], key=lambda r: -r["score"])]

        assert ranking(a) == ranking(b)
    print("Linux snapshot maximum absolute differences", maxima)


if __name__ == "__main__":
    compare(showcase.build(), json.loads(Path(sys.argv[1]).read_text()))
