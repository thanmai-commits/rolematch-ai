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
|POST /applications/{job_id}/events|request_id, previous_event_id, status and optional version_id → 201 event or 200 current replay|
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

At Phase 2 the matching, drafting, application, gap and settings endpoints remained proposals. Settings in Phase 2 uses export and deletion directly.

## Phase 3 · Private matching

All matching paths use the same cookie, session header and origin checks as Phase 2. One pair per POST. The UI submits up to five sequential requests. Never put resume text or tokens in a URL.

|Route|Behavior|
|---|---|
|POST /matches|Fixed JSON body up to 2,048 bytes with version_id and revision_id UUIDs plus optional scoring_profile hybrid-v1. Returns 201 on creation, 200 on reuse or joining identical work.|
|GET /matches/{id}|Saved match with current historical status. No model needed. Deleted IDs yield 404.|
|GET /matches|Optional version_id, cursor offset and limit 1–100 (default 25). Returns items and next_cursor. Score descending then UUID ascending. Separate partial and historical entries in the client before presenting a ranking.|

Each summary has id, title, version_id, revision_id, scoring_profile, historical, score (nullable 0–100), coverage (0–1), partial and eligibility. Detail adds components, model and revision, reference date, policy, configuration hash, warnings, role_citations and assessments. Each assessment identifies the exact job text, requirement UUID, span, reviewed flag, group, state, citations and up to three related candidates. Evidence citations use the enclosing version_id, evidence_id, exact text, locator and zero-based exclusive-end offsets. Only candidates carry cosine similarity. Job review now records explicit per-line confirmation.

An unavailable model or malformed vector yields 503. Oversized bodies, over 512 chunks or oversized reports yield 413. Busy returns 429. Deadline returns 504. Retry an identical pair to check whether work finished. A concurrent owner deletion yields 404. A new version preserves prior matches as historical.

GET /export now emits schema_version 3. Includes match_run and match_report with evidence text and configuration identities. Never includes embedding, model files, secrets or sessions. Deletion of a version or revision removes linked results and that owner's cached chunks by foreign key.

## Phase 4 · Private Resume Studio

These routes use the existing session cookie, header, exact Host and Origin rules. All new writes except DELETE require fixed-length JSON up to 32 KiB. Errors use the existing envelope. Invalid provider output returns 502, unavailable 503, deadline 504, budget or capacity 429, denied consent or ineligible data 403. There is no retry or automatic switch.

|Route|Behavior|
|---|---|
|POST /matches|New runs default to hybrid-v2 with reference_date YYYY-MM (UTC month by default). Previous v1 reports remain readable as historical.|
|GET /matches/{id}/studio|Reviewed source blocks, locators, offsets, gaps, related candidates and eligibility. For a compound skill line, each supports label names the specific supported group. The gaps list retains the original line and unresolved group. Historical reports are read-only.|
|POST /matches/{id}/preview|Explicit approved_ids (block anchors), provider template, ollama or gemini. Returns proposed template operations, exact provider body and SHA-256 if applicable. No inference.|
|POST /matches/{id}/consent|Repeat the Gemini preview inputs with payload_hash and confirm true. Returns a single-use approval valid for 120 seconds for the same session, model, match, version, revision and bytes.|
|POST /matches/{id}/drafts|Preview inputs with approval for Gemini. Recheck eligibility, generate and persist a new draft. Returns 201.|
|GET /drafts?match_id=…|Summaries for this match, newest first. Offset cursor and limit up to 100.|
|GET /drafts/{id}|Saved draft with original citations, selected order, separate edits and current historical status.|
|PATCH /drafts/{id}|base_version, order of selected anchors and edits keyed by anchor. Full replacement of the editable fields. Reject stale versions and historical sources with 409.|
|DELETE /drafts/{id}|X-Confirm drafts/{id}, 204.|
|GET /settings, PATCH /settings|Sanitized provider status and limits. PATCH accepts only provider for this session, cannot enable a transport or authorize sending.|
|GET /export|Schema 4 includes draft records. Excludes provider bodies, credentials, approvals, sessions, counters and vectors.|

## Phase 5 private endpoints

All paths below use /api/v1 and the existing session cookie plus X-Session. Writes also require an allowed Origin. The server returns no-store responses and the existing sanitized error envelope. Unknown or stale data can return 404 or 409. Validation failures return 422. Clients must refresh after 403 or 409 and explicitly retry writes. Match summary and detail responses now also carry job_id (UUID), resolved from the revision at read time. Snapshots on disk are unchanged.

In the shapes below `?` after a type permits null. UUID, UTC timestamp and date values are JSON strings. A page is `{items:T[], next_cursor:int?}`. GET cursor is an integer offset from 0 to 100000000, default 0. Limit ranges from 1 to 100, default 10 for opportunities and applications, 25 for versions. Refresh from the first page after concurrent edits.

|Request|200 response|
|---|---|
|GET /dashboard|{counts:{imported:int, jobs:int, versions:int, matches:int, drafts:int, submitted:int, saved:int, applied:int, interviewing:int, offer:int, rejected:int, withdrawn:int}, recent:[{action:string, label:string, at:timestamp}]} with the six latest activities at most|
|GET /versions|Page of {id:UUID, label:string, sequence:int, latest_id:UUID} ordered by creation and sequence descending, then ID|
|GET /opportunities|Page of Opportunity with two additional top-level fields reference_date (current UTC YYYY-MM) and latest_id (UUID for the latest version of this resume)|
|GET /gaps|{analyzed:int, items:[{kind:required or preferred, skill:string, count:int}]} ordered by count descending, then kind and skill. Each frequency is count divided by analyzed. Empty populations return zero and an empty list.|
|GET /applications|Page of Record ordered by most recent event first, then job ID. Optional status, job_id UUID and history_cursor offset. With job_id, an existing untracked job is returned with null status and empty history. No match returns an empty page. Positive history_cursor requires job_id.|

Opportunity and gap queries require version_id UUID. Optional scope is current (default), partial, historical, unmatched or all. The last combines current groups with complete results first. The UI keeps the groups separate. Optional title, company, location and missing are literal substring filters up to 150 characters each, case-insensitive for ASCII. Missing searches the original requirement text. Optional status is a known status or untracked. Eligibility accepts meets, conflict, unknown or not applicable. min_score and min_coverage take integers 0–100. since is an inclusive UTC date YYYY-MM-DD. Sort accepts score (default), coverage, title, company, location, status, eligibility, missing, newest or oldest. Scores and coverage descend, missing counts ascend, text sorts ascending. Ties use IDs. Historical score and coverage sorts use creation time descending within completeness groups. Gaps ignore ordering and pagination, use all matching active jobs and return no statistics for historical or unmatched views.

```text
Opportunity = {job_id:UUID, title:string, company:string?, location:string?,
  imported_at:timestamp, revision_id:UUID, latest_revision_id:UUID, status:Status?, match_id:UUID?,
  score:number?, coverage:number?, partial:boolean?, eligibility:string?,
  reference_date:string?, scoring_profile:string?, missing:int}
Status = saved | applied | interviewing | offer | rejected | withdrawn
Event = {id:UUID, application_id:UUID, status:Status, occurred_at:timestamp}
Record = {job_id:UUID, title:string, company:string?, status:Status?,
  version_id:UUID?, submitted_label:string?, match_id:UUID?, draft_id:UUID?,
  draft_match_id:UUID?, history:Event[], history_cursor:int?}
```

Opportunity revision_id identifies the displayed revision. Use latest_revision_id only for explicit rematching. Historical title, company and location come from the matched revision. Imported time means first import of the job. Score uses 0–100 and coverage 0–1. Missing counts required or preferred assessment groups marked missing. Unmatched reports have null score, eligibility and coverage, with zero missing observations. Record links select the newest match and most recently updated draft independently, restricted to the submitted version when linked. Draft opening uses draft_match_id. History is newest first, up to 20 events. Pass history_cursor back to read earlier entries.

POST /applications/{job_id}/events requires a JSON object with request_id (fresh UUID), previous_event_id (UUID of the latest event or explicit null for the first), and status (Status). Optional version_id (UUID or null) is allowed only with applied. Omission preserves the link, null clears it. Extra fields are rejected. The server requires a bounded Content-Length up to 32768 bytes and supplies the UTC timestamp. A successful append returns 201 Event with id equal to request_id. Repeating the current request with the same predecessor and effective state returns 200 without another row. Older replays, stale predecessors, ID collisions, and unchanged status without a version correction return 409. Missing job or submitted version returns 404. No event editing or sending endpoint exists. Export stays at schema 4 and already includes application and status_event.

## Phase 6 contract corrections

Clients following a historical result should request GET /jobs/{job_id}?revision_id={revision_id}. The parent and revision must match. For a new POST /matches use latest_revision_id and the selected resume’s latest_id after the user requests rematching. Old clients assuming revision_id is always current must update that action. No stored report is rewritten.

Typed JSON mutations for reviews, revisions, matches, drafts, consent, preview, tracker events and settings require one application/json media type, an allowed Content-Length and completion within 15 seconds. Bad media returns 415, invalid JSON, duplicate keys or nonstandard constants return 400, and schema errors return 422. Listing JSON, including multipart JSON files, uses the same strict decoder within the existing import envelope. Invalid individual rows in a valid batch remain per-row errors. Database operational failures during request handling return a sanitized 503. Refresh to inspect the current state before repeating a write. An interrupted streaming download must be discarded.
