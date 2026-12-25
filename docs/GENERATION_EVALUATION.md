# Generation evaluation · suite v1

2026-12-17 · Source baseline a4bc48e plus Phase 4 working changes. The [versioned suite](../backend/tests/test_generation_v1.py) uses only invented TXT and job data, temporary SQLite databases, a deterministic encoder stub, the application HTTP stack and mock provider transports. The local browser journey separately uses real offline MiniLM and the template. No live generative model was tested.

From backend run

```sh
.venv/bin/python -m pytest -q tests/test_generation_v1.py
.venv/bin/python -m pytest -q tests/test_review_v2.py
```

**38 generation cases passed, zero failed.** Each case can make multiple assertions. The following counts describe the checks, with overlap.

|Check|Observed|
|---|---|
|Normal plus seven adversarial input pairs|8/8 identical previews with socket connections denied. Same operations at save.|
|Evidence citation validity|32/32 selected spans matched source IDs and exact slices, including 28/28 adversarial spans.|
|Unsupported automatic additions|0 across eight checked templates and 0 persisted drafts across ten invalid proposal cases.|
|Invalid provider output|10/10 rejected, including extra fields, duplicate JSON keys, malformed or excessive output, unknown operations, URLs and unsupported IDs.|
|Cross-version selection|A real ID from a different version failed both client approval and provider selection. A detached work bullet also failed.|
|Consent|Changed selection, cross-session, expired and replayed approvals rejected. Two concurrent submissions with one token yielded one creation and one rejection. Exactly one mock send matched preview bytes. A second authorized attempt hit the daily budget.|
|Recovery|5/5 injected 429, redirect, unavailable, timeout and interrupted-read cases preserved the earlier draft and allowed a new explicit template. Capacity, deadline, wrong model tag, digest mismatch, cloud and remote checks passed.|
|Storage|Saved order and edits survived a fresh read. Stale writes failed. Confirmed deletion and version and job cascades passed. Source deletion and revision during provider execution prevented late writes.|
|Policy and isolation|Unreviewed sources, foreign origin, missing session, excessive input and non-allowlisted external data rejected. Export excluded approvals, model payloads and vectors. Reordered required vs preferred skills followed the reviewed classification.|

The seven attacks target instruction override, invented Kubernetes tenure, environment disclosure, switching versions, URL exfiltration, certification fabrication and unknown IDs. In the eight citation cases the user approves the same three blocks. The injected project is outside approval. A separate mock test approves a hostile project and checks that neither raw text nor identifiers enter the provider payload. The provider selects Linux only. A malicious statement inside an approved span could still be copied verbatim. The application cannot independently establish truth, preserve every document layout or guarantee that selection is helpful. User edits are unvalidated and outside the automatic-addition measurement.

The study measures constrained selection and rendering on a small fixed suite. It does not establish general injection immunity, real-model adherence, human relevance or production performance. The [Phase 3 report](EVALUATION_REPORT.md) remains the historical v1 ranking study. Broader evaluation needs independent reviewers and fresh examples.
