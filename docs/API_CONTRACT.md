# /api/v1 contract

JSON except multipart upload. UUID identifiers, ISO 8601 UTC, null for unknowns. Collections return items and next_cursor, default 25, maximum 100. Local session and origin rules in THREAT_MODEL.md. No arbitrary paths or outbound URL parameters.

|Method and path|Input → success|
|---|---|
|GET /health|200 status only, no model download|
|POST /resumes, POST /resumes/{id}/versions|file and label → 201 resume_id, version_id, facts and evidence|
|GET /resumes, GET /versions/{id}|200 library or version with source spans|
|POST /jobs/import|JSON rows array (paste uses one) or multipart CSV → 200 results per row with index, created/revised/duplicate/conflict/invalid, IDs and errors. Commit each valid row independently.|
|GET /jobs, GET /jobs/{id}|200 summaries or latest revision with requirements|
|POST /jobs/{id}/revisions|base_revision_id and reviewed fields → 201 new immutable revision|
|POST /matches|version_id, revision_id, scoring_profile → 201 run or 200 cached run|
|GET /matches/{id}, GET /matches?version_id=…|200 detailed run or ranked summaries with coverage and warnings|
|POST /matches/{id}/drafts|provider and optional single-use approval → 201 operations and citations|
|POST /applications/{job_id}/events|status, occurred_at, optional version_id → 201 event|
|GET /applications, GET /gaps?version_id=…|200 current statuses or skill counts|
|GET /settings, PATCH /settings|provider preferences only → 200 sanitized settings|
|GET /export|200 local JSON attachment with schema version, records and citations, excluding secrets and derived vectors|
|DELETE /resumes/{id}, /versions/{id}, /jobs/{id}, /data|confirmed scope → 204 after purge|

Example run fragment for a synthetic posting with only one scored dimension
```json
{"score":100,"coverage":0.35,"eligibility":"unknown","components":{"required":1,"semantic":null,"experience":null,"preferred":null,"education":null,"role":null},"assessments":[{"requirement":"Linux","state":"supported","evidence":[{"id":"11111111-1111-4111-8111-111111111111","quote":"Administered Linux servers"}]}]}
```
Mark this result partial and exclude from default ranking. Missing evidence returns an empty list and a reason.

Errors return code, safe message, request_id and optional field or row. Use 400 malformed, 403 origin/session/consent, 404 missing, 409 stale base, 413 size, 415 type, 422 invalid/scanned, 429 limited, 503 unavailable and 504 timeout. No raw exceptions. Generate OpenAPI and test examples against schemas as endpoints land.

## Implemented in Phase 1

GET /api/v1/health returns status ok and version. GET /api/v1/ready returns status ready and version or a structured 503. Both reject unexpected query fields with 422. Use X-Request-ID to correlate responses with server events. Error codes are http_ followed by status. GET /openapi.json provides the schema without remote documentation assets. At the Phase 1 gate other routes were planned.

## Phase 2 implemented contract

Paths below are relative to /api/v1. Use the same-origin local UI. Health, readiness and /openapi.json remain public. Other data routes require both the rm_session HttpOnly cookie and X-Session header. Every mutation including session creation requires Origin http://127.0.0.1:5173 or http://127.0.0.1:8000. Responses are no-store. Errors carry code, message and request_id. Never pass tokens in URLs.

|Request|Body and response|
|---|---|
|POST /session|X-RoleMatch header value local, empty body. Returns token and Strict cookie for /api/v1. Keep token in memory.|
|DELETE /session|Invalidates session and clears cookie, 204. Re-establish on expiration. Never automatically replay failed writes.|
|POST /resumes|Multipart file plus optional label up to 120 characters. 201 version detail.|
|POST /resumes/{resume_id}/versions|Multipart file. Retains parent label. 201 version detail.|
|GET /resumes or /jobs|cursor is a zero-based offset, limit 1–100, default 25. Items contain id, label, optional company, current_id and sequence. Refresh from zero after changes.|
|GET /versions/{version_id}|Version detail with extracted_text, SHA-256 content_hash, kind, byte_count, parser_version, history newest first, evidence and normalized facts. Unknown values and dates are null.|
|POST /resumes/{resume_id}/review|JSON base_version_id and changes mapping evidence UUIDs to skills, education, experience, projects, certifications or unknown. 201 new version.|
|POST /jobs/import|JSON array or multipart file (.csv or .json). Paste is a one-element array. 200 results with zero-based index, status, nullable job_id, revision_id and error.|
|GET /jobs/{job_id}|Latest details, requirements and history. Optional revision_id selects a historical snapshot belonging to this job.|
|POST /jobs/{job_id}/revisions|JSON base_revision_id and changes mapping requirement UUIDs to required, preferred, eligibility or unknown. 201 new revision.|
|GET /export|JSON attachment rolematch-private.json, schema_version 2, arrays keyed by the twelve application table names documented in ARCHITECTURE.md. IDs link facts to evidence. Excludes session data, upload bytes, filesystem paths and Alembic internals. No restore API.|
|DELETE /resumes/{id}, /versions/{id}, /jobs/{id}, /data|Send X-Confirm equal to the relative resource path without a leading slash, e.g. jobs/UUID or data. 204. Missing or wrong confirmation yields 403.|

Both review bodies require a fixed Content-Length up to 256 KiB, one to 2,000 changes and current base IDs. Stale edits yield 409. Unknown child IDs yield 422. Relabeling preserves exact text. Correct underlying source text by uploading a new version or importing changed content with a stable identity. Offsets and start:end spans are zero-based Unicode character ranges with exclusive ends.

Batch rows require nonblank title (300 characters maximum) and description (50,000). Optional company, location and external_id allow 300 characters each. Optional source_url is HTTP(S) only, maximum 2,048 characters, no embedded credentials. Extra fields yield invalid. Malformed containers fail before any writes. Valid rows commit independently. A conflict points to a saved listing for review and never merges it automatically. An old replay may identify a historical revision without changing the current one. New source-free content cannot be linked reliably across edits.

The earlier matching, drafting, application, gap and settings endpoints remain proposals. Settings in Phase 2 uses export and deletion directly.
