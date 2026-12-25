"""Bounded synthetic loopback load. Own a fresh socket and disposable DB."""

import asyncio
import hashlib
import json
import math
import os
import platform
import socket
import sqlite3
import subprocess
import sys
import tempfile
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
from time import perf_counter as now
from uuid import UUID

import httpx
import psutil

from rolematch import schema as s
from rolematch.config import Settings
from rolematch.db import database, migrate
from rolematch.matches import Pair, identity
from rolematch.model_setup import MODEL, REVISION
from rolematch.storage import add

ROOT = Path(__file__).resolve().parent
SAMPLE = ROOT.parents[1] / "frontend/src/showcase.json"
ORIGIN = "http://127.0.0.1:5173"
HEADERS = {"Origin": ORIGIN, "Host": "127.0.0.1", "X-RoleMatch": "local"}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def save(name, data):
    (ROOT / (name + ".json")).write_text(
        json.dumps(data, indent=1, sort_keys=True, allow_nan=False) + "\n"
    )


def metadata():
    def cmd(*args):
        return subprocess.check_output(args, text=True).strip()

    return dict(
        git=cmd("git", "rev-parse", "HEAD"),
        dirty=bool(cmd("git", "status", "--porcelain")),
        os=platform.platform(),
        python=platform.python_version(),
        node=cmd("node", "-v"),
        sqlite=sqlite3.sqlite_version,
        cores=os.cpu_count(),
        ram=psutil.virtual_memory().total,
        load=os.getloadavg(),
        model=MODEL,
        revision=REVISION,
        threads=2,
        seed=6,
        hashes={
            p.name: sha(p)
            for p in [
                Path("uv.lock"),
                Path("../frontend/package-lock.json"),
                SAMPLE,
                Path(__file__),
                Path("../docs/PHASE_6_PLAN.md"),
                *Path("rolematch").glob("*.py"),
            ]
        },
    )


def metrics(values):
    a = sorted(values)
    return dict(
        n=len(a),
        **{
            f"p{p}_ms": round(a[math.ceil(len(a) * p / 100) - 1] * 1000, 3)
            for p in (50, 95, 99)
            if a and (p != 99 or len(a) >= 100)
        },
    )


def seed(folder, n):
    cfg = Settings(data_dir=folder)
    migrate(cfg)
    engine = database(cfg)
    examples = json.loads(SAMPLE.read_text())["scenarios"][0]["rows"]
    with engine.begin() as c:
        parent = add(c, s.resume, label="Fixture")
        for i in (1, 2):
            v = add(
                c,
                s.version,
                id=UUID(int=i),
                resume_id=parent,
                sequence=i,
                content_hash="fixture",
                parser_version="2",
            )
        for i in range(n):
            j = add(c, s.job, id=UUID(int=i + 10))
            ex = examples[i % 3]
            for seq in (1, 2):
                title = f"Lab {i} v{seq}"
                r = add(
                    c,
                    s.revision,
                    job_id=j,
                    title=title,
                    company="Fiction",
                    description=ex["description"],
                    digest=str(seq),
                )
                add(
                    c,
                    s.source,
                    job_id=j,
                    sequence=seq,
                    revision_id=r,
                    content_hash=str(seq),
                )
                pair = Pair(version_id=v, revision_id=r)
                key = add(
                    c,
                    s.match_run,
                    resume_version_id=v,
                    job_revision_id=r,
                    config_hash=identity(pair),
                    score=ex["score"],
                )
                payload = {
                    k: ex[k]
                    for k in [
                        "score",
                        "eligibility",
                        "coverage",
                        "partial",
                        "components",
                        "assessments",
                        "role_citations",
                        "warnings",
                    ]
                }
                payload.update(
                    pair.model_dump(mode="json"),
                    title=title,
                    model=MODEL,
                    model_revision=REVISION,
                    config_hash=identity(pair),
                    chunk_policy="role-sentence-v1",
                )
                add(c, s.report, run_id=key, payload=payload)
            app = add(c, s.application, job_id=j)
            for k in range(1 + i % 3):
                add(
                    c,
                    s.event,
                    application_id=app,
                    status=["saved", "applied", "interviewing"][k],
                    occurred_at=datetime(2026, 1, 1) + timedelta(seconds=i * 3 + k),
                )
    engine.dispose()
    return f"?version_id={v}"


def routes(query):
    return [
        "dashboard",
        "opportunities" + query + "&company=Fiction&min_score=20",
        "gaps" + query,
        "applications",
    ]


async def window(client, process, urls, level, seconds):
    started = now()
    process.cpu_percent()
    times = []
    codes = Counter()
    peak = 0
    completed = 0

    async def user(i):
        nonlocal completed
        while now() - started < seconds:
            t = now()
            try:
                r = await client.get(urls[i % len(urls)])
                codes[str(r.status_code)] += 1
                if r.status_code == 200:
                    times.append(now() - t)
            except httpx.TimeoutException:
                codes["timeout"] += 1
            except httpx.HTTPError:
                codes["transport"] += 1
            i += 1
            completed += 1
            if (
                completed >= 100
                and completed - codes["200"] - codes["429"] > completed * 0.01
            ):
                raise RuntimeError("fault threshold")

    async with asyncio.TaskGroup() as group:
        tasks = [group.create_task(user(i)) for i in range(level)]
        while not all(t.done() for t in tasks):
            peak = max(peak, process.memory_info().rss)
            if peak > 2 * 2**30 or psutil.virtual_memory().available < 2**30:
                raise RuntimeError("memory threshold")
            await asyncio.sleep(0.2)
    elapsed = now() - started
    return dict(
        clients=level,
        codes=dict(codes),
        elapsed=round(elapsed, 3),
        rss_mib=round(peak / 2**20, 2),
        cpu_pct=process.cpu_percent(),
        rps=round(len(times) / elapsed, 2),
        **metrics(times),
    )


async def run(folder):
    out = dict(environment=metadata(), windows=[])
    urls = routes(seed(folder, 100))
    out["db_bytes"] = (folder / "rolematch.sqlite3").stat().st_size
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        sock.listen()
        t = now()
        proc = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "uvicorn",
                "rolematch.main:create_app",
                "--factory",
                "--fd",
                str(sock.fileno()),
                "--no-access-log",
                "--no-proxy-headers",
                "--log-level",
                "warning",
            ],
            pass_fds=(sock.fileno(),),
            env={
                **os.environ,
                "ROLEMATCH_DATA_DIR": str(folder),
                "ROLEMATCH_OLLAMA": "0",
                "ROLEMATCH_LIMITS": "{}",
            },
        )
        try:
            async with httpx.AsyncClient(
                base_url=f"http://127.0.0.1:{sock.getsockname()[1]}/api/v1/",
                headers=HEADERS,
                trust_env=False,
                timeout=10,
            ) as client:
                (await client.get("ready")).raise_for_status()
                out["startup_ms"] = round((now() - t) * 1000, 2)
                client.headers["X-Session"] = (await client.post("session")).json()[
                    "token"
                ]
                for level in (1, 5, 10, 25):
                    for i in range(10):
                        (await client.get(urls[i % 4])).raise_for_status()
                    for _ in range(3):
                        sample = await window(
                            client, psutil.Process(proc.pid), urls, level, 60
                        )
                        out["windows"].append(sample)
                        print(sample, flush=True)
                        save("sustained", out)
                    (await client.get("dashboard")).raise_for_status()
                out["recovery"] = 200
                save("sustained", out)
        finally:
            proc.terminate()
            try:
                proc.wait(10)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()


async def main():
    with tempfile.TemporaryDirectory() as folder:
        async with asyncio.timeout(900):
            await run(Path(folder))


if __name__ == "__main__":
    asyncio.run(main())
