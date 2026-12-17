"""Send untrusted bytes to a disposable interpreter, never a client path."""

import asyncio
import json
import sys
from pathlib import Path

import psutil

MAX_BYTES = 5 * 1024**2
RSS_LIMIT = 384 * 1024**2


class Rejected(Exception):
    def __init__(self, status=422):
        self.status = status


async def parse(kind: str, raw: bytes, timeout: float = 8) -> list[str]:
    if len(raw) > MAX_BYTES:
        raise Rejected(413)
    if kind not in ("pdf", "docx", "txt"):
        raise Rejected(415)
    proc = await asyncio.create_subprocess_exec(
        sys.executable,
        "-I",
        "-B",
        str(Path(__file__).with_name("worker.py")),
        kind,
        stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.DEVNULL,
        env={},
    )
    task = asyncio.create_task(proc.communicate(raw))
    try:
        async with asyncio.timeout(timeout):
            while not task.done():
                try:
                    if psutil.Process(proc.pid).memory_info().rss > RSS_LIMIT:
                        raise Rejected(413)
                except psutil.NoSuchProcess:
                    break
                await asyncio.wait([task], timeout=0.02)
            output, _ = await task
        if proc.returncode:
            raise Rejected({2: 413, 3: 422, 4: 423}.get(proc.returncode, 422))
        return json.loads(output)
    except TimeoutError as exc:
        raise Rejected(504) from exc
    finally:
        if proc.returncode is None:
            try:
                proc.kill()
            except ProcessLookupError:
                pass
        await asyncio.gather(task, return_exceptions=True)
        await proc.wait()
