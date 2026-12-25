# Phase 6 · usability and public preview

## Private workflow

Automated walkthrough completed on local Chrome with fictional records and the installed encoder. A separate two-process API test with outbound socket connections denied verified persistence and deletion after restart. These runs exercised import, evidence review, three-role matching, filters, qualification and eligibility states, grounded Studio drafts, manual tracking, gaps, export and cleanup. See [execution log](BUILD_LOG.md). The private journey and the read-only preview are separate.

Review used selected [WCAG 2.2](https://www.w3.org/TR/WCAG22/) AA criteria. Source inspection, keyboard actions, computed styles, accessible-name checks and visual inspection of desktop and narrow Chrome captures cover a subset of possible interactions. No accessibility certification.

|Area|Observations and changes|
|---|---|
|Keyboard and focus|A new first-tab skip button bypasses repeated navigation. Enter takes focus to the page h1. Route changes focus the heading. Tested Enter on navigation links, native disclosure controls and a destructive action. Dismissing the native confirmation retained visible button focus. No custom modal focus trap.|
|Naming and feedback|Checked h1 against all seven page names. Sampled main form controls have explicit labels or ARIA labeling. Reviewed live status and error text, reconnection after expiration and read-only historical labels. Missing, supported, unknown, partial and conflict use words as well as color. Label presence alone cannot establish a useful spoken name.|
|Reflow|No document-wide horizontal overflow across seven sections in both profiles at 375, 768 and 1280 CSS px. At 360 px the navigation strip scrolls independently and may show partial adjacent labels. The tracker screenshot shows the selected item in view. Enlarged text simulation on Settings at 375 px and 200% passed. Browser zoom, full 320 px reflow, long translations and real touch devices need separate checks.|
|Contrast|Sampled CSS sRGB ratios. Status text on white changed from 4.57 to 6.83. Input border against #fcfdfd changed from 1.49 to 3.41. Secondary copy against #f8fafb was 5.19, action text against white 6.10, focus on white 5.02, active navigation 7.10 and error text on its pale background 6.29. Other combinations, forced colors and focus obstruction require human checks.|

## Recruiter rehearsal

Stop the private servers. Follow the [local preview](../README.md#static-preview). Start a timer on first navigation. These are proposed budgets only.

|Seconds|Action and takeaway|
|---|---|
|0–10|Notice the synthetic, precomputed label. Switch the fictional profile and compare three jobs.|
|10–25|Open the top result. Compare relevance, coverage and eligibility. Expand role evidence and identify a missing skill.|
|25–40|Open Studio. Inspect one source and compare it with the fictional original.|
|40–50|Open Application Tracker. Identify a simulated status. No application was sent.|
|50–60|Open Settings. Find the local architecture, build evidence, source and installation guide.|

The final automated navigation sample reached three dashboard rows in **47 ms** and checked the engineering links by **157 ms** from navigation start. A previous successful run measured 50 and 110 ms. This shorter scripted route changes profile, filters, opens a match, inspects role and draft evidence and checks link destinations. It excludes reading time. The full static suite also exercised tracker navigation, every section, title sorting, reloads, storage and missing script behavior. These measurements cannot establish 60-second comprehension.

**Owner timed runs 0. Independent participants 0.** No invitations, personal data, observations or adoption figures. The [owner checklist](WORKFLOW.md#owner-acceptance-checklist) and [blank consent-based worksheet](WORKFLOW.md#blank-phase-6-observation-worksheet) are ready. Use three to five consenting volunteers, record anonymous obstacles, and time owner and independent tours separately. Ask volunteers to explain partial coverage and eligibility in their own words. Include keyboard and screen-reader users where possible.

## Static isolation and provenance

With FastAPI stopped, Chrome allowed only GET of the local preview root and its same-origin assets. No unexpected requests, private connections, visitor forms, browser storage entries or cookies were observed. No analytics, live provider clients, upload controls, DB files, models, credentials, symlinks or source maps were identified in the inspected build. The demo disables copying the public directory. Documentation links require deliberate navigation. The checks verified destinations without contacting them. Local preview CSP denies connections, framing, objects, base changes and form submission. Preview also sets nosniff and no-referrer. Actual hosting headers and public links require Phase 8 testing.

|Local file|Bytes|SHA-256|
|---|---:|---|
|index.html|548|f0802c1c478d2d2f4b37cf20d4b8f8e1c2c20e644210a94b4b58228ed135b913|
|assets/index-6bfQ9q1N.js|271122|cb42f8248f6579b5c3a6083ccffca73a3ea0fa6b4d0e83ea88cbc3f495dad71c|
|assets/index-B7GNO2mP.css|15009|dae480f1561363d3b464fd14e1d01fafff5e74b4358f068c15abd32af2a3c104|

The [provenance manifest](../backend/study6/provenance.json) distinguishes engine d0a8bdd, generator 5828f2b and the unassigned release. The pinned model regenerated both profiles × three jobs in memory with exact structured equality. The approved snapshot remained unchanged. The runtime guard catches selected malformed data. An unavailable JS asset leaves reload guidance. Validate the actual release build separately under the [release checklist](RELEASE_ACCEPTANCE.md).
