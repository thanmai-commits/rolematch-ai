"""Frozen labels. From backend run python -m evaluation.run [--keyword]."""

import hashlib
import json
import math
import sys
from pathlib import Path

from rolematch.jobs import requirements
from rolematch.scoring import lexical

ROOT = Path(__file__).parent


def corpus():
    data = (ROOT / "corpus-v1.json").read_bytes()
    if hashlib.sha256(data).hexdigest() != (ROOT / "v1.sha256").read_text().split()[0]:
        raise ValueError("Changed frozen fixture")
    return json.loads(data)


def pair(i, p, j, job):
    evidence = [
        dict(
            id=f"p{i}-{n}",
            section="experience",
            review_state="reviewed",
            text=t,
            locator=f"line {n + 1}",
            start=0,
            end=len(t),
        )
        for n, t in enumerate(p["lines"])
    ]
    reqs = requirements("\n".join(job["lines"]))
    for n, r in enumerate(reqs):
        r["id"] = f"j{j}-{n}"
    return evidence, reqs


def ranking(grades, scores):
    order = sorted(range(len(scores)), key=lambda n: (-scores[n], n))[:5]

    def dcg(values):
        return sum((2**v - 1) / math.log2(k + 2) for k, v in enumerate(values[:5]))

    top = [grades[n] for n in order]
    return [
        dcg(top) / dcg(sorted(grades, reverse=True)),
        sum(v >= 2 for v in top) / sum(v >= 2 for v in grades),
    ]


def pools(d):
    for side in ("dev", "holdout"):
        yield (
            side,
            [(i, p) for i, p in enumerate(d["profiles"]) if p["split"] == side],
            [(j, q) for j, q in enumerate(d["jobs"]) if q["split"] == side],
        )


def keyword(evidence, reqs):
    hits = lexical(evidence, reqs)
    return sum(bool(h[2]) for h in hits) / len(hits) if hits else 0


def baseline():
    results = {}
    for side, profiles, jobs in pools(corpus()):
        results[side] = {}
        for i, p in profiles:
            scores = [keyword(*pair(i, p, j, q)) for j, q in jobs]
            results[side][p["role"]] = ranking(
                [q["grades"][i] for j, q in jobs], scores
            )
    return results


if __name__ == "__main__":
    if "--keyword" in sys.argv:
        print(json.dumps(baseline(), indent=2))
    else:
        from .report import run

        run()
