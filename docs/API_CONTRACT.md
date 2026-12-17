# Proposed /api/v1 contract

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

GET /api/v1/health returns status ok and version. GET /api/v1/ready returns status ready and version or a structured 503. Both reject unexpected query fields with 422. Use X-Request-ID to correlate responses with server events. Error codes are http_ followed by status. GET /openapi.json provides the schema without remote documentation assets. Other routes above are planned.
