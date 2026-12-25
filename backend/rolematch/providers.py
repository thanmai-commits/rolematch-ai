"""Fixed transports, no tools, retries, redirects, credentials or ambient proxies."""

import asyncio
import hashlib
import json
import secrets
from datetime import UTC, datetime
from time import monotonic

import httpx
from fastapi import HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.dialects.sqlite import insert

from .generation import (
    PROMPT,
    Block,
    Generate,
    Mode,
    Operation,
    Preview,
    Proposal,
    Selection,
    Studio,
    order_check,
    select_blocks,
    template,
)
from .schema import provider_usage
from .storage import write

OLLAMA = "qwen3:4b"
DIGEST = "359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7"
LOCAL = "http://127.0.0.1:11434/api/"
EXTERNAL = "https://generativelanguage.googleapis.com/v1/interactions"
GEMINI = "gemini-3.5-flash-lite"
MODELS = {"ollama": OLLAMA, "gemini": GEMINI, "template": "none"}


class Limits(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    input_bytes: int = Field(16384, ge=256, le=32768)
    output_bytes: int = Field(4096, ge=64, le=8192)
    timeout: float = Field(20, gt=0, le=25)
    concurrency: int = Field(1, ge=1, le=2)
    daily: int = Field(0, ge=0, le=10)
    tokens: int = Field(512, ge=32, le=1024)


def encode(data):
    return json.dumps(data, separators=(",", ":"), sort_keys=True, allow_nan=False)


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def unique(items):
    obj = dict(items)
    if len(obj) != len(items):
        raise ValueError
    return obj


def reject_constant(_):
    raise ValueError


def parse(raw):
    return json.loads(
        raw,
        object_pairs_hook=unique,
        parse_constant=reject_constant,
    )


def proposal(raw: str, blocks: list[Block], cap: int) -> list[Operation]:
    if not isinstance(raw, str):
        raise HTTPException(502)
    if len(raw.encode()) > cap:
        raise HTTPException(413)
    result = Proposal.model_validate(parse(raw))
    ids = {f"e{i}": b.id for i, b in enumerate(blocks)}
    order = [ids[op.id] for op in result.operations]
    order_check(blocks, order, 502)
    return [Operation(id=i) for i in order]


def payload(mode: Mode, blocks: list[Block], tokens: int) -> str:
    if mode == "template":
        return ""
    # Project only allowlisted metadata. Neither text nor persistent IDs cross this boundary.
    items = [
        dict(
            id=f"e{i}",
            section=b.section,
            priority=b.priority,
            supported=len(b.supports),
            related=len(b.related),
        )
        for i, b in enumerate(blocks)
    ]
    prompt = (
        "Select relevant items in order. Lower priority numbers first. Keep work history in order. Use only supplied IDs. "
        + encode(items)
    )
    schema = Proposal.model_json_schema()
    if mode == "ollama":
        return encode(
            dict(
                model=OLLAMA,
                prompt=prompt,
                format=schema,
                stream=False,
                think=False,
                keep_alive=0,
                options=dict(num_ctx=4096, num_predict=tokens, temperature=0),
            )
        )
    return encode(
        dict(
            model=GEMINI,
            input=prompt,
            store=False,
            generation_config=dict(max_output_tokens=tokens),
            response_format=dict(
                type="text", mime_type="application/json", schema=schema
            ),
        )
    )


async def exchange(client, url, body=None, cap=65536):
    async with client.stream(
        "POST" if body else "GET",
        url,
        content=body,
        headers={"Content-Type": "application/json", "Accept-Encoding": "identity"},
    ) as response:
        if response.status_code != 200:
            raise HTTPException(429 if response.status_code == 429 else 503)
        if response.headers.get("content-encoding", "identity") != "identity":
            raise HTTPException(502)
        data = bytearray()
        async for chunk in response.aiter_bytes():
            if len(data) + len(chunk) > cap:
                raise HTTPException(413)
            data.extend(chunk)
        obj = parse(data.decode())
        if not isinstance(obj, dict) or "error" in obj:
            raise HTTPException(502)
        return obj


async def verify_local(client):
    status = await exchange(client, LOCAL + "status")
    if status.get("cloud", {}).get("disabled") is not True:
        raise HTTPException(503)
    tags = await exchange(client, LOCAL + "tags")
    entries = [m for m in tags["models"] if m["name"] == OLLAMA]
    if (
        len(entries) != 1
        or entries[0].get("digest") != DIGEST
        or entries[0].get("remote_host")
        or entries[0].get("remote_model")
    ):
        raise HTTPException(503)


def reserve(engine, limit):
    day = datetime.now(UTC).date().isoformat()
    with write(engine) as c:
        count = (
            c.scalar(
                select(provider_usage.c.attempts).where(provider_usage.c.day == day)
            )
            or 0
        )
        if count >= limit:
            raise HTTPException(429)
        c.execute(
            insert(provider_usage)
            .values(day=day, attempts=1)
            .on_conflict_do_update(index_elements=["day"], set_={"attempts": count + 1})
        )


class Providers:
    def __init__(self, limits: Limits, local: bool):
        self.limits = limits
        self.local_enabled = local
        self.local: httpx.MockTransport | None = None
        # No live Gemini transport or key path. Test injection requires MockTransport.
        self.external: httpx.MockTransport | None = None
        self.active = 0
        self.approvals = {}

    def enabled(self, mode: Mode) -> bool:
        return (
            mode == "template"
            or (mode == "ollama" and (self.local_enabled or self.local is not None))
            or (
                mode == "gemini"
                and isinstance(self.external, httpx.MockTransport)
                and self.limits.daily > 0
            )
        )

    def client(self, mode):
        transport = self.local if mode == "ollama" else self.external
        if mode == "ollama" and self.local_enabled and transport is None:
            transport = httpx.AsyncHTTPTransport(retries=0, trust_env=False)
        if not self.enabled(mode) or transport is None:
            raise HTTPException(503)
        return httpx.AsyncClient(
            transport=transport,
            trust_env=False,
            follow_redirects=False,
            timeout=self.limits.timeout,
        )

    async def available(self, mode: Mode) -> bool:
        if mode != "ollama" or not self.enabled(mode):
            return self.enabled(mode)
        try:
            async with asyncio.timeout(2), self.client(mode) as client:
                await verify_local(client)
            return True
        except (
            HTTPException,
            TimeoutError,
            httpx.HTTPError,
            ValueError,
            KeyError,
            AttributeError,
            TypeError,
            RecursionError,
        ):
            return False

    def plan(self, studio: Studio, body: Selection) -> tuple[list[Block], Preview]:
        mode = body.provider
        blocks = select_blocks(studio, body, self.limits.input_bytes)
        if not self.enabled(mode):
            raise HTTPException(503)
        if mode == "gemini" and not studio.fictional:
            raise HTTPException(403)
        content = payload(mode, blocks, self.limits.tokens)
        if len(content.encode()) > self.limits.input_bytes:
            raise HTTPException(413)
        operations = template(blocks)
        if (
            len(encode([op.model_dump(mode="json") for op in operations]).encode())
            > self.limits.output_bytes
        ):
            raise HTTPException(413)
        return blocks, Preview(
            operations=operations,
            model=MODELS[mode],
            payload=content,
            payload_hash=digest(content),
        )

    def binding(self, session, studio, blocks, preview):
        return (
            session,
            "gemini",
            preview.model,
            preview.payload_hash,
            studio.match_id,
            studio.version_id,
            studio.revision_id,
            tuple(b.id for b in blocks),
            PROMPT,
        )

    def approve(self, binding):
        now = monotonic()
        self.approvals = {k: v for k, v in self.approvals.items() if v[0] > now}
        if len(self.approvals) >= 32:
            raise HTTPException(429)
        token = secrets.token_urlsafe(32)
        self.approvals[token] = (now + 120, binding)
        return token

    async def run(
        self,
        engine,
        session: str,
        studio: Studio,
        body: Generate,
        blocks: list[Block],
        preview: Preview,
    ) -> list[Operation]:
        mode = body.provider
        if mode == "gemini":
            # Single process/event loop. Pop and compare before the first await.
            expires, binding = self.approvals.pop(body.approval, (0, None))
            if expires <= monotonic() or binding != self.binding(
                session, studio, blocks, preview
            ):
                raise HTTPException(403)
        elif body.approval is not None:
            raise HTTPException(403)
        if mode == "template":
            return preview.operations
        if self.active >= self.limits.concurrency:
            raise HTTPException(429)
        self.active += 1
        try:
            async with (
                asyncio.timeout(self.limits.timeout),
                self.client(mode) as client,
            ):
                if mode == "ollama":
                    await verify_local(client)
                    data = await exchange(client, LOCAL + "generate", preview.payload)
                    if (
                        data.get("model") != OLLAMA
                        or data.get("done") is not True
                        or data.get("done_reason") == "length"
                    ):
                        raise HTTPException(502)
                    raw = data["response"]
                else:
                    reserve(engine, self.limits.daily)
                    data = await exchange(client, EXTERNAL, preview.payload)
                    if (
                        data["status"] != "completed"
                        or data.get("model", GEMINI) != GEMINI
                    ):
                        raise HTTPException(502)
                    (step,) = data["steps"]
                    (item,) = step["content"]
                    if step["type"] != "model_output" or item["type"] != "text":
                        raise HTTPException(502)
                    raw = item["text"]
                return proposal(raw, blocks, self.limits.output_bytes)
        except (TimeoutError, httpx.TimeoutException) as exc:
            raise HTTPException(504) from exc
        except httpx.HTTPError as exc:
            raise HTTPException(503) from exc
        except (ValueError, KeyError, TypeError, RecursionError, AttributeError) as exc:
            raise HTTPException(502) from exc
        finally:
            self.active -= 1
