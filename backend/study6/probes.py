"""Short diagnostic probes. No traffic outside the in-process ASGI transport."""

import asyncio
import hashlib
import json
import os
import tempfile
from collections import Counter
from io import BytesIO
from pathlib import Path
from time import perf_counter as now
from uuid import UUID, uuid4

import httpx
import psutil
from docx import Document
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject
from sqlalchemy import event

from rolematch import documents, vectors
from rolematch.config import Settings
from rolematch.db import migrate
from rolematch.main import create_app

from .load import HEADERS, metadata, metrics, routes, save, seed


def document(kind, n):
    lines = ["Experience", "2023-01 to 2025-02 Fictional campus network lab"] + [
        f"- Maintained Linux servers for synthetic team {i}." for i in range(25)
    ]
    if kind == "txt":
        return ("\n".join(lines) + "\n").encode() * n
    buf = BytesIO()
    if kind == "docx":
        doc = Document()
        for page in range(n):
            if page:
                doc.add_page_break()
            for line in lines:
                doc.add_paragraph(line)
        doc.save(buf)
    else:
        writer = PdfWriter()
        font = DictionaryObject(
            {
                NameObject("/Type"): NameObject("/Font"),
                NameObject("/Subtype"): NameObject("/Type1"),
                NameObject("/BaseFont"): NameObject("/Helvetica"),
            }
        )
        for _ in range(n):
            page = writer.add_blank_page(600, 800)
            page[NameObject("/Resources")] = DictionaryObject(
                {NameObject("/Font"): DictionaryObject({NameObject("/F1"): font})}
            )
            content = DecodedStreamObject()
            content.set_data(
                b"BT /F1 10 Tf 15 780 Td 14 TL "
                + b" ".join(b"(" + line.encode() + b") Tj T*" for line in lines)
                + b" ET"
            )
            page[NameObject("/Contents")] = content
        writer.write(buf)
    return buf.getvalue()


async def measure(fn, n=20, warm=10):
    times = []
    for i in range(n + warm):
        t = now()
        answer = await fn(i)
        times.append(now() - t)
        if isinstance(answer, httpx.Response):
            answer.raise_for_status()
    return metrics(times[warm:])


def client(app):
    return httpx.AsyncClient(
        transport=httpx.ASGITransport(app),
        base_url="http://127.0.0.1/api/v1/",
        headers=HEADERS,
        trust_env=False,
    )


async def login(c):
    c.headers["X-Session"] = (await c.post("session")).json()["token"]


async def capacity(folder, n):
    q = seed(folder, n)
    app = create_app(Settings(data_dir=folder))
    out = {}
    async with app.router.lifespan_context(app), client(app) as c:
        await login(c)
        urls = routes(q) + [
            "opportunities" + q + "&scope=historical",
            "opportunities" + q + "&status=applied",
            "opportunities" + q + "&missing=Terraform",
            "applications?job_id=" + str(UUID(int=10)),
        ]
        sql = []

        def capture(conn, cursor, statement, parameters, context, executemany):
            sql.append((statement, parameters))

        engine = app.state.engine
        for name, url in zip(
            [
                "dashboard",
                "filtered",
                "gaps",
                "applications",
                "historical",
                "status",
                "missing",
                "timeline",
            ],
            urls,
            strict=True,
        ):
            sql.clear()
            event.listen(engine, "before_cursor_execute", capture)
            result = (await c.get(url)).raise_for_status().json()
            event.remove(engine, "before_cursor_execute", capture)
            if name == "gaps":
                assert result["analyzed"] == n
            if name == "historical":
                assert result["items"][0]["title"].endswith("v1")
            plans = []
            with engine.connect() as conn:
                for statement, params in sql:
                    plans.extend(
                        x[3]
                        for x in conn.exec_driver_sql(
                            "EXPLAIN QUERY PLAN " + statement, params
                        )
                    )
            out[name] = dict(
                **await measure(lambda _: c.get(url)),
                statements=len(sql),
                temp_trees=sum("TEMP B-TREE" in x for x in plans),
                scans=sum("SCAN " in x for x in plans),
            )
            if n == 1000:
                out[name]["plan"] = list(dict.fromkeys(plans))
        out["db_bytes"] = sum(f.stat().st_size for f in folder.iterdir())
        status = "applications/" + str(UUID(int=10)) + "/events"

        async def mixed(i):
            last = (await c.get(urls[-1])).json()["items"][0]["history"][0]
            bodies = dict(
                request_id=str(uuid4()),
                previous_event_id=last["id"],
                status="applied" if last["status"] == "saved" else "saved",
            )
            reads = await asyncio.gather(
                c.post(status, json=bodies), *(c.get(u) for u in urls[:4])
            )
            for r in reads:
                r.raise_for_status()
            counts = reads[1].json()["counts"]
            assert counts["saved"] + counts["applied"] + counts["interviewing"] == n

        out["mixed_batch"] = await measure(mixed)
    return out


async def inference(folder):
    cfg = Settings(data_dir=folder)
    migrate(cfg)
    t = now()
    app = create_app(cfg)
    out = {}
    async with app.router.lifespan_context(app), client(app) as c:
        (await c.get("ready")).raise_for_status()
        out["lifespan_ready_ms"] = (now() - t) * 1000
        await login(c)
        txt = "Skills\nLinux, Python\nExperience\n" + "\n".join(
            f"Operated a Linux lab {n} with Python." for n in range(12)
        )
        batch = [
            dict(
                title=f"Lab {n}",
                description=f"Required: Linux\nPreferred: Terraform\nYou will operate fleet {n}.",
            )
            for n in range(80)
        ]
        out["input_sha256"] = hashlib.sha256(
            (txt + json.dumps(batch)).encode()
        ).hexdigest()
        out["input_bytes"] = [len(txt), len(json.dumps(batch))]
        jobs = (await c.post("jobs/import", json=batch)).json()["results"]

        async def pair(i):
            r = (
                await c.post(
                    "resumes",
                    files={"file": ("profile.txt", txt + f" {i}", "text/plain")},
                )
            ).json()
            if i == 0:
                r = (
                    await c.post(
                        "resumes/" + r["resume_id"] + "/review",
                        json=dict(
                            base_version_id=r["version_id"],
                            changes={x["id"]: x["section"] for x in r["evidence"]},
                        ),
                    )
                ).json()
                path = "jobs/" + jobs[0]["job_id"]
                j = (await c.get(path)).json()
                jobs[0] = (
                    await c.post(
                        path + "/revisions",
                        json=dict(
                            base_revision_id=j["revision_id"],
                            changes={x["id"]: x["kind"] for x in j["requirements"]},
                        ),
                    )
                ).json()
            return dict(version_id=r["version_id"], revision_id=jobs[i]["revision_id"])

        pairs = [await pair(i) for i in range(80)]

        def post(body):
            return c.post("matches", json=body)

        def compute(i):
            return post(pairs[i])

        t = now()
        first = (await compute(0)).raise_for_status().json()
        out["first_model_and_match_ms"] = (now() - t) * 1000
        encoder = app.state.matcher.encoder
        for n in [1, 16, 64]:
            lines = [f"Linux fleet {k}." for k in range(n)]
            matrix = encoder.encode(lines)

            async def encode(_):
                encoder.encode(lines)

            async def retrieve(_):
                vectors.nearest(matrix[0], matrix)

            out[f"encode{n}"] = await measure(encode)
            out[f"retrieve{n}"] = await measure(retrieve)
        out["new_pair"] = await measure(lambda i: compute(i + 1))

        async def vector(i):
            reply = await post(dict(pairs[0], revision_id=pairs[i + 1]["revision_id"]))
            assert reply.status_code == 201

        out["vector_reuse"] = await measure(vector)
        out["cached_post"] = await measure(lambda _: compute(0))
        path = "matches/" + first["id"]
        out["cached_get"] = await measure(lambda _: c.get(path))
        blocks = (await c.get(path + "/studio")).json()["blocks"]
        payload = dict(approved_ids=[b["id"] for b in blocks])
        out["preview"] = await measure(
            lambda _: c.post(path + "/preview", json=payload)
        )
        out["draft_create"] = await measure(
            lambda _: c.post(path + "/drafts", json=payload)
        )
        d = (await c.get("drafts?match_id=" + first["id"])).json()["items"][0]
        out["draft_get"] = await measure(lambda _: c.get("drafts/" + d["id"]))
        out["export"] = await measure(lambda _: c.get("export"))
        out["export_bytes"] = len((await c.get("export")).content)
        previous = None

        async def update(i):
            nonlocal previous
            key = str(uuid4())
            r = await c.post(
                "applications/" + jobs[0]["job_id"] + "/events",
                json=dict(
                    request_id=key,
                    previous_event_id=previous,
                    status="saved" if i % 2 == 0 else "applied",
                ),
            )
            previous = key
            return r

        out["event"] = await measure(update)
        out["bursts"] = []
        for level in [1, 5, 10, 25]:
            for mode in ["same", "distinct", "cached"]:
                start = now()
                tasks = [
                    asyncio.create_task(
                        compute(
                            0
                            if mode == "cached"
                            else 31 + [1, 5, 10, 25].index(level)
                            if mode == "same"
                            else 35 + sum(x for x in [1, 5, 10, 25] if x < level) + k
                        )
                    )
                    for k in range(level)
                ]
                peak = 0
                while not all(t.done() for t in tasks):
                    peak = max(peak, app.state.matcher.waiters)
                    await asyncio.sleep(0.0005)
                replies = await asyncio.gather(*tasks)
                codes = Counter(str(r.status_code) for r in replies)
                assert set(codes) <= {"200", "201", "429"}
                assert peak <= 4
                out["bursts"].append(
                    dict(
                        mode=mode,
                        level=level,
                        codes=codes,
                        ms=(now() - start) * 1000,
                        waiters=peak,
                    )
                )
                assert (await compute(0)).status_code == 200
        out["reports"] = len((await c.get("matches?limit=100")).json()["items"])
        out["rss_end_mib"] = psutil.Process().memory_info().rss / 2**20
    return out


async def main():
    os.environ.pop("ROLEMATCH_LIMITS", None)
    os.environ.pop("ROLEMATCH_OLLAMA", None)
    data = dict(environment=metadata(), parse={}, capacity={})
    for n in (10, 100, 1000):
        with tempfile.TemporaryDirectory() as tmp:
            data["capacity"][n] = await capacity(Path(tmp), n)
            print("capacity", n, flush=True)
    for n in (1, 3, 10):
        for kind in ("txt", "pdf", "docx"):
            raw = document(kind, n)
            data["parse"][kind + str(n)] = dict(
                bytes=len(raw),
                digest=hashlib.sha256(raw).hexdigest(),
                **await measure(lambda _: documents.parse(kind, raw), 5, 1),
            )
    t = now()
    model = vectors.Encoder()
    data["encoder_init_ms"] = (now() - t) * 1000
    del model
    with tempfile.TemporaryDirectory() as tmp:
        data["inference"] = await inference(Path(tmp))
    save("probes", data)


if __name__ == "__main__":
    asyncio.run(main())
