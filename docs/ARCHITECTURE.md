# ADR 001 · Local modular monolith

Choose a React browser client and one FastAPI process with SQLite. One transaction can save a document and its evidence together. A single writer limits parallel updates, acceptable for one user. Serve built assets on the same origin. In development proxy /api through Vite. Bind both to 127.0.0.1.

|Alternative|Advantage|Reason to defer|
|---|---|---|
|Browser-only with IndexedDB and in-browser inference|No local server|Browser storage eviction and variable model support complicate durable evidence and reproducibility.|
|Hosted API, workers and managed database|Multi-device access and independent scaling|Adds personal data transfer, identity, operational cost and distributed failure modes before demand exists.|

HTTP adapters validate requests and call services. Services own transactions and coordinate parser, embedding and generation interfaces. Pure domain functions normalize facts and compute scores without database or network access. SQLAlchemy repositories map domain records to SQLite. Run expensive parsing in bounded child processes and serialize inference initially. Batch work in small chunks. Measure contention before adding workers. No broker, distributed cache, orchestration platform, retrieval framework or vector service needed.

## Logical schema

Use opaque UUIDs, UTC timestamps, foreign keys enabled per connection and short transactions. Store under ~/Library/Application Support/RoleMatch on Mac or XDG data home on Linux. Keep extracted text, discard raw uploads after parsing.

|Table|Fields beyond primary ID and constraints|
|---|---|
|resume, resume_version|label on parent. Child resume_id, sequence, content_hash, parser_version, created_at, unique parent + sequence. Immutable.|
|evidence, fact|version_id, section, page or paragraph, offsets, exact text. Fact references evidence with type, normalized value, optional date range and review state.|
|job, job_revision|parent normalized external key when known. Child job_id, title, company, location, source_url, description, imported_at, unique job + digest. Index digest.|
|requirement|revision_id, source span, kind, normalized concept, optional minimum, review state. Null means unknown.|
|embedding|evidence or requirement FK exclusively, text hash, encoder SHA, chunk policy, dimension, float32 blob. Unique per owner and configuration.|
|match_run, assessment, citation|unique version + revision + scoring config hash including model and aliases. Store component values, coverage, eligibility and total. Assessment links run and requirement to outcome. Citation links assessment to evidence and similarity.|
|draft, application, status_event|draft references run, selected evidence and edits. One application per job with optional submitted version. Append timestamped status events and derive current state.|

Normalize Unicode, whitespace and case for keys only. Prefer source and listing ID, else normalized URL without known tracking parameters. Hash normalized title, company, location and body with SHA-256. Same key and digest skips, changed body creates revision, digest-only collision across sources prompts review. Never merge by title alone. Version deletion cascades derived runs, citations, drafts and vectors, clears submitted version reference and preserves independent job history. Job deletion removes dependent history after preview.

## Retrieval and generation

Evaluate [all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) at revision 1110a243fdf4706b3f48f1d95db1a4f5529b4d41. Apache-2.0, six-layer English MiniLM, 384 dimensions, truncates beyond 256 word pieces. Preserve license and notices. CPU first on ARM and Linux, no remote code. Split by role and bullet with heading context, subdivide at sentence boundaries under 224 tokens including context, retain offsets. Cache by owner and configuration. Normalize nonzero vectors and multiply against all chunks for exact cosine. Return top three per requirement with stable ID ties. 10,000 vectors use about 15 MB before indexes. Similarity alone cannot prove a credential.

Generation interface accepts reviewed requirements and retrieved snippets only. Disabled returns local templates. Ollama loopback or explicitly enabled Gemini can propose structured operations (move, highlight, omit) on supplied IDs. Validate schema, ownership and allowed operations. Render factual text deterministically from original spans. Reject free-form factual additions. Keep user edits separate. On failure preserve existing draft and offer templates.

## Phase 0.5 deployment boundaries

[ADR 002](ADR-002.md) preserves the local schema, API, AI pipeline and evaluation protocol.

```mermaid
flowchart TB
  subgraph Private["Owner device"]
    UI[Local React] --> API[Loopback FastAPI]
    API --> DB[(Private SQLite)]
    API --> ML[Parsing and hybrid retrieval]
    ML --> RAG[Evidence validation and optional generation]
    RAG --> OL[Optional local Ollama]
  end
  RAG -. approved eligible payload only .-> G[Optional Gemini]
  subgraph Release["Clean synthetic workspace"]
    F[Fictional fixtures] --> P[Same locked Python engine]
    P --> S[Reviewed snapshots]
    S --> B[Static React demo build]
  end
  B --> Q[Tests and explicit release approval]
  Q --> CDN[Amplify Gen 3 Basic static files]
  V[Visitor browser] --> CDN
```

No data path from the owner device to the showcase. No public API, database, SSR, middleware or live inference. Both builds can run without the other. An unavailable CDN has no effect on local startup or stored work.

## Phase 1 implementation

The FastAPI factory owns a SQLAlchemy engine for each lifespan. The API layer returns typed status objects. The readiness service checks the current Alembic head and expected tables using a short connection. Startup creates a private database file if missing but never upgrades it automatically. Liveness can succeed before migrations. The domain module defines evidence, encoder and suggestion interfaces without provider implementations.

SQLite connections enable foreign keys, a five-second busy timeout and write-ahead logging (WAL). WAL lets a reader keep its snapshot while another connection writes. SQLite still serializes writers. Keep the database and sidecar files on local storage. Use engine.begin() for a short unit of work, automatically rolling back exceptions. Keep parsing and network calls outside transactions. SQLite stores UTC creation times without a timezone suffix. Future API serializers must explicitly mark them UTC.

Migration aba80706e3fe establishes resume, resume_version, evidence, job, job_revision, requirement, match_run, application and status_event. Evidence locator and requirement source_span are reserved for parser locations. Facts, vectors, component assessments, citations and drafts wait for their owning phases. SQLAlchemy Core keeps storage separate from domain types. A PostgreSQL port would still require dialect and migration review.

Vite selects a local or demo module at build time. The local client uses a four-second timeout per concurrent probe. A successful API response alone cannot prove database readiness. Demo mode imports no live client. The only current endpoints are read-only diagnostics and OpenAPI JSON. Session protection for data access remains a Phase 2 prerequisite.

## Phase 2 · Private ingestion and history

A private request passes Host, Origin and session checks before it reaches ingestion.py. The local-only Workspace calls private.ts. Vite resolves the demo profile to demo.ts without importing the workspace or its client. The local data paths are independent of Amplify.

```mermaid
flowchart LR
  UI[Local React] --> Guard[Session and origin checks]
  Guard --> Upload[Bounded multipart reader]
  Upload --> Child[Disposable document worker]
  Child --> Evidence[Section and span extraction]
  Guard --> Batch[JSON or CSV validation]
  Batch --> Identity[Identity and digest check per row]
  Evidence --> DB[(Private SQLite)]
  Identity --> DB
  DB --> Review[Review latest snapshot]
  Review -->|Append version or revision| DB
```

Migration 27ff7287846e adds document (extracted text, type, byte count), fact (evidence ID, offsets, normalized value and review state) and listing_source (job, revision, sequence, external ID and normalized content hash). The foundation migration remains intact. Text uses newline joins between PDF pages and DOCX paragraphs. Evidence identifies page, paragraph or TXT line. Recognized sections supply candidate types. Explicit skill lists split on commas or semicolons. Section type is stored on evidence. A fact references it once. Uncategorized text remains visible with null normalized value. Dates, employment length and qualifications are never inferred. Reviews reissue evidence IDs in a new snapshot. No previous text changes.

Job identity uses host and normalized external ID (company fallback without host), else normalized URL with sorted query and no fragment or common tracking parameters, else content digest. A separate content hash enables duplicate detection after a review changed the revision fingerprint. Unknown and ambiguous lines require review. Confirmed requirement edits append a revision. No lookup fetches a source URL.

Each write transaction first asks SQLite for the writer lock using an update matching zero rows. This works with the existing non-legacy transaction mode and serializes the check-and-insert sequence before any stale read. Database uniqueness remains the last line of defense. Keep this SQLite-specific step inside storage.write. Use appropriate locking for a future different database. Parsing and input validation precede writes. An individual row failure rolls back its own job and children. Histories use UUID references and per-parent sequences, never timestamps to break ties.

Deletion removes dependent records through foreign keys. Removing the final version removes the empty resume. Job and application history remain independent of the resume and submitted-version references become null. Deleting a job also deletes its application history. Export streams an allowlisted read snapshot. No source file is retained or reconstituted. Logical deletion and export retention are covered in THREAT_MODEL.md.

## Phase 3 · Offline matching

```mermaid
flowchart LR
    UI[Private Match Details] --> Gate[Session and bounded request]
    Gate --> Run[One active pair]
    Run --> Read[Read immutable snapshots or saved report]
    Read --> Token[Role and sentence chunks]
    Token --> Cache[Read owner vector cache]
    Cache --> CPU[Encode missing passages offline]
    CPU --> Exact[NumPy cosine top three]
    Exact --> Score[Evidence checks and weighted score]
    Score --> Check[Recheck owners and commit]
    Check --> SQLite[(SQLite)]
```

One matcher per FastAPI lifespan, single local process. Lazy CPU initialization is shared by requests. The event loop handles admission and waits for a worker thread. Up to four callers can await one identical pair. Other work gets 429 with no queue. The 25-second waiting deadline and caller cancellation release the waiter. Native inference can continue, retaining its slot until completion. Shutdown drains outstanding work. This is bounded admission with cooperative lifetime management. There is no hard kill for a wedged native thread.

Immutable snapshots keep race handling simple. Read and close before tokenizing, read cache separately and close before inference. Acquire the SQLite writer lock only to recheck prior runs and ownership and insert cache misses and the report atomically. Concurrent deletion prevents stale inserts. Read-time comparison of latest source sequences and configuration marks outdated results historical.

Migration 17173c4e34f6 extends 27ff7287846e. Existing requirements default to unreviewed. Each embedding belongs to exactly one evidence or requirement row. The owner links to its version or revision. Unique owner/config/index, SHA-256 of context and text, span, model ID, revision, policy, dimension and 1,536-byte little-endian float32 payload support reuse. Validate shape, finite values and unit norm within 0.0001. Exact NumPy dot products use stable source-order ties. The match_run key adds version and revision to the configuration digest (weights, alias table, model, revision, token limit, policy, dimension, numerical mode, frozen date and scoring profile). Bump profile or policy when changing behavior.

match_report stores the typed result as one JSON snapshot referenced by the match_run primary key. This keeps citations and assessments immutable together and avoids additional joins for detail reads. There are no cross-report edits or analytics queries yet. A later analytics phase should reassess normalization. Reports over 4 MiB are rejected. The UI shows up to 100 saved summaries per selected version. The API supports pagination.

Chunks use original evidence sections, page/paragraph/line locators and source offsets, with a short preceding role context when recognized. Split bullets and sentences before tokenizer-offset subdivision. Account for context and special tokens in the 224-token budget. Preserve original evidence independently of chunk text. Retrieval uses experience/project chunks for responsibilities. Qualification decisions use explicit source checks. The UI can show close neighbors even when no qualification is supported.

## Phase 4 · Grounded drafting

The current application uses hybrid-v2. The [scoring notes](EVALUATION.md) explain the historical boundary. Resume Studio is reachable only through the local build profile.

```mermaid
flowchart LR
  Report[Saved report and source snapshots] --> Review[Reviewed requirements and evidence]
  Review --> UI[Explicit block approval]
  UI --> Plan[Grounded template and request preview]
  Plan --> Order[Ordered selection]
  Plan --> Local[Optional verified local service]
  Plan --> Gate[Fictional allowlist and single use consent]
  Gate --> Mock[Gemini mock transport only]
  Local --> Validate[Validate operations and ownership]
  Mock --> Validate
  Validate --> Order
  Order --> Commit[Recheck source IDs and commit]
  Commit --> Display[Render original text plus separate edits]
```

The retrieval step reads saved explicit citations and the top three related passages per assessment, with no additional encoder pass. The service reloads the report's exact version and revision, checks classifications and validates source slices. It joins evidence by ID. Each skill is individually selectable. Other contiguous sections form indivisible blocks anchored at the first evidence UUID. A block is available only when all members have been reviewed. Unknown sections stay out. A separate approval step selects specific blocks for each draft. Approval covers every visible span in that block. Review and approval are user decisions and cannot establish an independent credential check.

Each block receives the best applicable priority in this order.

1. Explicit required support.
2. Duty similarity, marked as related only.
3. Explicit preferred support.
4. Other semantic neighbors.
5. Remaining approved content.

Resolve ties by source offset. The template orders sections by first priority, orders skills within their section and keeps contextual sections in original order internally. A provider may omit or reorder supplied blocks through an ordered, unique list of select operations. Preserve relative order within repeated contextual sections. The renderer supplies section headings and copies original text. An item selected for similarity remains a quotation, without a new claim of qualification. Gaps and conflicts stay in the review pane. A user can reorder selections and replace text manually. Edited values never become matching evidence.

Migration fa964b0605cb follows 17173c4e34f6. Each draft links to match_run (the report key), resume_version and job_revision with cascading foreign keys. It stores the approved block anchors, immutable validated operations, current order, separate edit map, policy and configuration identities, provider, model, revision counter, status and UTC timestamps. Reconstruct citations from immutable evidence. A new generation creates a separate draft. Saving uses optimistic version checks and replaces the current edit map, without retaining a per-keystroke history. Historical drafts can be read and deleted. provider_usage holds a daily UTC count without content or user identifiers. Clearing source data preserves this operational budget counter.

Read, close, execute, validate, then acquire the writer lock and recheck the report and latest sources. A missing source or a new revision prevents a late save. A short independent write counts external attempts before execution. No database transaction spans a provider await. The one-process event loop owns admissions and consumes in-memory approvals before yielding. Multiple API workers are outside this design.

## Phase 5 · workspace queries and presentation

Two additional FastAPI routers share the existing private engine, middleware and session. The tracker uses the indexed job and application foreign keys and the existing unique application job constraint. A short serialized write checks the latest event before append. The client UUID is the event primary key. The server records a UTC timestamp with microsecond precision and advances past the last event even if the clock moves backward. The current resume link can change on Applied. Individual events retain status and time only. Deleting the linked version clears that reference. Deleting the job cascades through its application and events.

The dashboard reads one SQLite snapshot per request. Window functions select the latest revision, version and status. The matching configuration hash already includes the month, weights, aliases, chunk policy and encoder revision. The selected version and latest job revision plus this hash identify at most one current report. SQL projects scalar report fields for filtering and sorting. SQLite JSON expansion counts missing requirements and aggregates distinct reviewed groups without sending full evidence, vectors or reports to the dashboard. Existing composite uniqueness and foreign key indexes support these joins. No new dependencies, cache tables, background inference or migration were needed. Aggregation still scans the filtered set. Measure large libraries and concurrency before adding indexes or normalized projections.

The private client uses bounded pages, explicit load-more controls and validated UUID fragment links. Dashboard filters and selection live in memory. The two Vite profiles share the shell, evidence report and frequency display. Only the private entry imports the session and network client. The demo entry reads a generated JSON snapshot. The generator fixes two resumes, three jobs, a month and sample histories, assigns reproducible IDs and uses the locked Python retrieval, scoring and template functions. Source revision identifies the engine baseline. Fixture hashes cover each resume and each job with its simulated history. Regenerate and review snapshots when the engine or fixtures change. Final artifact approval remains [Phase 8](RELEASE_ACCEPTANCE.md).

## Phase 6 · validation boundaries

Kept the process model, dependencies, migration head and scoring configuration. FastAPI now shares strict JSON decoding across listing imports, typed changes and provider response parsing. Historical result metadata and links use the matched revision. An explicit rematch uses a separate latest revision ID. The static profile excludes Vite’s public directory and renders engineering links without issuing automatic requests.

The [validation harness](../backend/study6/) separates a frozen corpus and rubric, offline model evaluation, bounded loopback reads and short diagnostic probes. Benchmark-only database seeding copies synthetic JSON projections. These rows are for query costs only. They do not stand in for ML work. Compare real inference separately. Database and benchmark servers run under temporary data roots. There is no production benchmark endpoint.

The historical view materializes its selected run projection in SQLite so that the query planner can join the latest-source window on job ID and position. It retains only scalar report fields in this temporary relation. Current rankings keep their original query. See [before and after plans](PERFORMANCE_REPORT.md#storage-and-contention).

## Private Docker runtime · Phase 7

```text
BuildKit
  Node + npm lock -> private Vite assets ──┐
  Python + uv lock -> CPU environment ─────┴─> private runtime image
                                                     │
browser -> host 127.0.0.1:8000 -> app:8000 on a Docker bridge
                                    │
                     one Uvicorn process + FastAPI
                     ├─ /api/v1 + bounded parser children and local matching
                     ├─ / -> private built assets
                     ├─ /state/data    -> library volume (SQLite + WAL, writable)
                     └─ /state/models  -> model volume (read-only)
                                              ↑
                          one-shot model installer (no library mount)

Separate demo build -> candidate/site + adjacent manifest -> local or CI review
```

One origin avoids a separate proxy, two exposed ports and a second server to patch. One worker preserves in-process admission limits, session ownership and SQLite coordination. Changing the private UI requires rebuilding the image. Container listening on all internal interfaces is needed for port forwarding. Only the host loopback is published. An internal-only bridge failed host reachability in testing even when the container was healthy. Validate host access independently.

[Compose](../compose.yaml) supplies init and a 25-second stop window around Uvicorn's 15-second graceful shutdown. Readiness checks database compatibility. Liveness, model verification and optional providers are independent. Startup checks the existing library under an exclusive directory lock. Only explicit initialization or upgrade runs Alembic. See [installation and backup](INSTALL.md) and [Phase 7 evidence](PHASE_7.md).
