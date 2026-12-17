"""Small sequential CPU observations. No personal storage or load generation."""

import asyncio
import hashlib
import json
import platform
import resource
import sys
import tempfile
from pathlib import Path
from statistics import median
from time import perf_counter

import psutil
from httpx import ASGITransport, AsyncClient

from rolematch.config import Settings
from rolematch.db import migrate
from rolematch.main import create_app
from rolematch.model_setup import REVISION
from rolematch.vectors import Encoder, nearest


def sample(values):
    return {"n": len(values), "median_ms": round(1000 * median(values), 3)}


async def observe(path):
    cfg = Settings(data_dir=path)
    migrate(cfg)
    app = create_app(cfg)
    result = {
        "platform": platform.platform(),
        "python": platform.python_version(),
        "revision": REVISION,
        "lock": hashlib.sha256(Path("uv.lock").read_bytes()).hexdigest(),
        "threads": 2,
    }
    async with (
        app.router.lifespan_context(app),
        AsyncClient(
            transport=ASGITransport(app),
            base_url="http://127.0.0.1:5173/api/v1/",
            headers={"Origin": "http://127.0.0.1:5173", "X-RoleMatch": "local"},
        ) as client,
    ):
        client.headers["X-Session"] = (await client.post("session")).json()["token"]
        process = psutil.Process()
        result["rss_before_mib"] = round(process.memory_info().rss / 2**20, 1)
        t = perf_counter()
        model = app.state.matcher.encoder = Encoder()
        result["cold_ms"] = round((perf_counter() - t) * 1000, 2)
        lines = [
            f"Automated Linux infrastructure with Python on AWS for service {n}."
            for n in range(16)
        ]
        times = []
        for _ in range(30):
            t = perf_counter()
            matrix = model.encode(lines)
            times.append(perf_counter() - t)
        result["encode16"] = sample(times[10:])
        times = []
        for _ in range(110):
            t = perf_counter()
            nearest(matrix[0], matrix)
            times.append(perf_counter() - t)
        result["retrieve16"] = sample(times[10:])
        jobs = [
            {
                "title": f"Cloud engineer {i}",
                "description": f"Required: Python\nPreferred: AWS\nYou will maintain fleet {i}.",
            }
            for i in range(10)
        ]
        revisions = (await client.post("jobs/import", json=jobs)).json()["results"]

        async def create(n):
            raw = ("Experience\n" + "\n".join(lines) + f" {n}").encode()
            return (
                await client.post(
                    "resumes", files={"file": ("test.txt", raw, "text/plain")}
                )
            ).json()["version_id"]

        async def run(i, v, status):
            t = perf_counter()
            r = await client.post(
                "matches",
                json={"version_id": v, "revision_id": revisions[i]["revision_id"]},
            )
            assert r.status_code == status, r.status_code
            return perf_counter() - t

        ids = [await create(n) for n in range(11)]
        result["uncached"] = sample([await run(i, ids[i], 201) for i in range(10)])
        result["cached"] = sample([await run(0, ids[0], 200) for _ in range(40)][10:])
        result["batch10_ms"] = round(
            sum([await run(i, ids[-1], 201) for i in range(10)]) * 1000, 2
        )
        result["peak_mib"] = round(
            resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
            / (2**20 if sys.platform == "darwin" else 1024),
            1,
        )
    print(json.dumps(result, indent=2))
    Path("evaluation/observations.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        asyncio.run(observe(Path(folder)))
