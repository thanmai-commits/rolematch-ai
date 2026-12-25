# Product contract

Help one job seeker decide which roles deserve time and which claims they can support. Start with English cloud, DevOps, SRE, platform and infrastructure roles. Keep skill aliases editable and test other technical roles. Assume one trusted OS account and hundreds of listings.

1. Resume library accepts text PDFs, DOCX and UTF-8 TXT. Review skills, education, employment, projects and certifications against source excerpts. Corrections create a new version. Explain unreadable or scanned files and offer TXT.
2. Job inbox accepts paste and CSV/JSON rows with title, company, location, source_url and description. Require title and description. Record import time. Show duplicates, conflicts and row errors. Review required, preferred, eligibility and uncertain clauses before ranking.
3. Match details pairs each requirement with evidence or a visible gap. Show weights, uncertainty and independent eligibility warnings. A relevance index is neither hiring probability nor an official ATS score.
4. Resume studio suggests moving or emphasizing supported bullets. Let the user inspect citations and accept into a draft. Never invent credentials or submit applications.
5. Tracker records saved, applied, interviewing, offer, rejected or withdrawn with dated changes. Dashboard ranks comparable jobs for one version, filters by status and counts distinct active jobs missing each skill. Exclude unknowns and duplicates. Show denominator.
6. Settings controls local data export, deletion and optional providers. Every page needs accessible loading, empty, success and recoverable error states on phone and desktop. Clearly label synthetic demos.

Acceptance journey after initial model download: disconnect network, import synthetic documents, review requirements, rank two jobs, trace a score, save a draft, update status, restart, export and delete. No OCR, restricted scraping, automatic applications or server URL fetching. Future HiringCafe, Handshake, Searchtern and public API adapters require permission review and the same import contract.

## Phase 0.5 profiles

|Capability|Private local|Public portfolio|
|---|---|---|
|Inputs|Owner files, pasted jobs and imports|Select fictional fixtures only|
|Analysis|Fresh Python scores, retrieval and gap analysis|Precomputed scores and inspectable excerpts|
|Studio|Evidence-constrained drafts and optional providers|Read-only example suggestions|
|Tracking|Persistent SQLite history, export and delete|Simulated history, in-memory filters reset on reload|
|Settings|Privacy and provider controls|Explain local setup and limitations|

Display “Synthetic demo · Precomputed results” on every route, including deep links. Explain unavailable controls inline, for example “Open the local app to analyze your own resume.” No visitor input collection, sign-in or hidden local dependency. If examples fail to load, show a retry message without switching to live mode.

## Public experience required for Phase 8

A first-time recruiter should be able to explain the problem, compare fictional jobs, inspect one supported and one missing qualification and see a tailored draft in about a minute. Friends and students should be able to follow the same tour for free and find the private installation guide, source code and safe feedback instructions. Use the [release acceptance checklist](RELEASE_ACCEPTANCE.md) to test the complete journey.

## Post-release proposal

Explore a separate browser-native workflow for people who want to analyze a real resume on their own device without uploading it. This proposal has no implementation authorization. Keep the current public build fictional-only and retain the Python engine as the reference.

Possible experiments include ONNX Runtime Web or Transformers.js with WebAssembly for CPU execution and optional WebGPU acceleration. Start with in-memory processing. Consider IndexedDB only for explicit opt-in storage with visible deletion controls. Evaluate model licensing, download size, low-memory phones, browser compatibility, document parsing, network isolation and parity with the Python engine on synthetic fixtures. Require a new privacy and architecture review before accepting any real documents in a browser-only workflow.
