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

## Phase 5 workspace

Imports count retained original and changed listings. An exact replay, rejected conflict or classification review adds no import. Unique jobs count identities. Matches and drafts count saved records including history. Ever applied counts distinct jobs with an explicit Applied event, even after later corrections. Each stage count reflects only the latest event. The owner may start or move to any stage to record a late update or correction. Recording Applied again can change the linked resume. Times record when the owner logged a change. The application holds one current submitted version link. Its draft shortcut is a convenience and cannot establish what was sent.

The current ranking requires the latest resume version and job revision, the current engine configuration and UTC month, and coverage of at least 50%. Partial reports have their own view. Prior months and superseded versions remain inspectable. Needs matching shows current jobs without a report for the current configuration. Rematching uses the latest versions and the existing one-pair queue. Ranking by relevance never overrides an eligibility warning.

For the selected group and filters, analyze distinct active jobs with at least one reviewed required or preferred skill group that is supported or missing. Require reviewed resume evidence. Exclude rejected and withdrawn jobs, historical and unmatched records, ambiguous or unreviewed criteria, tenure, eligibility, degrees and similarity candidates. Count each missing group once per job and classification. An alternative such as “go or python” is one group. A gap concerns the selected resume’s evidence. It cannot prove that the person lacks a skill. The denominator spans every matching page. If a review changes the evidence, match again.

The read-only preview offers two fictional profiles and three jobs with citations, template drafts and simulated histories. The [Phase 8 goal](RELEASE_ACCEPTANCE.md) remains a recruiter-ready HTTPS website independent of the owner’s Mac, conditional on approval and verified AWS Amplify Gen 3 Basic eligibility and cost controls.
