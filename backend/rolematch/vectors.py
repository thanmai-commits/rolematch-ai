"""Pure chunk boundaries and CPU-only embedding operations."""

import hashlib
import os
import re
from dataclasses import dataclass

import numpy as np

from .model_setup import directory, verify

DIM = 384
POLICY = "role-sentence-v1"
MAX_TOKENS = 224


class InvalidVector(ValueError):
    pass


class Unavailable(Exception):
    pass


class Encoder:
    def __init__(self):
        os.environ.update(
            HF_HUB_OFFLINE="1",
            HF_HUB_DISABLE_TELEMETRY="1",
            TOKENIZERS_PARALLELISM="false",
        )
        try:
            path = directory()
            verify(path)
            import torch
            from sentence_transformers import SentenceTransformer

            torch.set_num_threads(2)
            self.model = SentenceTransformer(
                str(path),
                device="cpu",
                trust_remote_code=False,
                local_files_only=True,
                model_kwargs={"use_safetensors": True},
            )
            self.tokenizer = self.model.tokenizer
        except Exception as exc:  # noqa: BLE001 - one safe boundary for native and file errors
            raise Unavailable from exc

    def encode(self, texts):
        return self.model.encode(
            texts,
            batch_size=16,
            normalize_embeddings=True,
            show_progress_bar=False,
            convert_to_numpy=True,
        )


@dataclass(frozen=True)
class Chunk:
    owner: str
    index: int
    start: int
    end: int
    text: str
    context: str
    locator: str
    section: str

    @property
    def input(self):
        return self.context + self.text

    @property
    def digest(self):
        return hashlib.sha256(self.input.encode()).hexdigest()


def chunks(rows, tokenizer, job=False):
    result = []
    role = ""
    for row in rows:
        section = row["kind"] if job else row["section"]
        text = row["concept"] if job else row["text"]
        start = int(row["source_span"].split(":")[0]) if job else row["start"]
        if section != "experience":
            role = ""
        elif len(text) < 80 and re.search(
            r"\b(engineer|developer|administrator|sre)\b", text, re.I
        ):
            role = text
        prefix = (
            ""
            if job
            else section + (": " + role if role and role != text else "") + ": "
        )
        # Split at source boundaries first. Use actual tokenizer offsets for overlong sentences.
        index = 0
        for sentence in re.finditer(r"[^•\n]+?(?:[.!?](?=\s)|(?=[•\n]|$))", text):
            cursor = sentence.start()
            while cursor < sentence.end():
                rest = text[cursor : sentence.end()]
                if not rest.strip():
                    break
                # Bound tokenizer work even for a single enormous paragraph.
                part = rest[:4096]
                tokens = tokenizer(
                    prefix + part,
                    add_special_tokens=True,
                    truncation=False,
                    return_offsets_mapping=True,
                    verbose=False,
                )
                if len(tokens["input_ids"]) > MAX_TOKENS:
                    cut = tokens["offset_mapping"][MAX_TOKENS - 2][1] - len(prefix)
                    part = part[: max(1, cut)]
                while (
                    part
                    and len(
                        tokenizer(
                            prefix + part,
                            add_special_tokens=True,
                            truncation=False,
                            verbose=False,
                        )["input_ids"]
                    )
                    > MAX_TOKENS
                ):
                    part = part[:-1]
                if not part:
                    raise ValueError("No token budget")
                result.append(
                    Chunk(
                        str(row["id"]),
                        index,
                        start + cursor,
                        start + cursor + len(part),
                        part,
                        prefix,
                        row.get("locator", row.get("source_span")),
                        section,
                    )
                )
                index += 1
                cursor += len(part)
                if len(result) > 512:
                    raise OverflowError
    return result


def checked(vector):
    v = np.asarray(vector, dtype="<f4")
    if (
        v.shape != (DIM,)
        or not np.isfinite(v).all()
        or abs(float(np.linalg.norm(v)) - 1) > 1e-4
    ):
        raise InvalidVector("Invalid embedding")
    return v


def nearest(query, matrix):
    if not len(matrix):
        return []
    values = np.clip(np.asarray(matrix) @ checked(query), -1, 1)
    return [(int(i), float(values[i])) for i in np.argsort(-values, kind="stable")[:3]]


def retrieve(evidence, reqs, vectors):
    candidates = {}
    # Only experience and project passages participate in semantic scoring.
    work = [x for x in evidence if x.section in {"experience", "projects"}]
    matrices = {
        k: np.asarray([vectors[c.digest] for c in pool])
        for k, pool in [(True, work), (False, evidence)]
    }
    for q in reqs:
        duty = is_duty(q.text) or q.section == "unknown"
        pool = work if duty else evidence
        best = candidates.setdefault(q.owner, {})
        for i, similarity in nearest(vectors[q.digest], matrices[duty]):
            c = pool[i]
            key = (c.owner, c.index)
            if key not in best or similarity > best[key]["similarity"]:
                best[key] = dict(
                    evidence_id=c.owner,
                    locator=c.locator,
                    start=c.start,
                    end=c.end,
                    text=c.text,
                    similarity=similarity,
                )
    return {
        k: sorted(items.values(), key=lambda x: -x["similarity"])[:3]
        for k, items in candidates.items()
    }


def is_duty(text):
    return bool(
        re.match(
            r"\s*(?:responsibilit(?:y|ies):|you will\b|duties:|build |design |maintain |operate |develop |manage |support |deploy )",
            text,
            re.I,
        )
    )
