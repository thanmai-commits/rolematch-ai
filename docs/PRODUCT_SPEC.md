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
