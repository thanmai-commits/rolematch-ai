# Phase 8 · Public release acceptance

**Pending. No verified public URL.** This checklist defines the release target. It grants no permission to deploy. Follow the [phase gates](IMPLEMENTATION_PLAN.md), [hosting decision](ADR-002.md), [cost policy](COST_MODEL.md) and [threat model](THREAT_MODEL.md).

## The first minute

Test the following short guided demonstration with someone unfamiliar with the project. Let them use a clean browser without installation, sign-in, credentials or payment. Record actual elapsed time and any point where they needed help. The target is approximately 60 seconds.

|Time target|What the visitor can do|
|---|---|
|0–10 seconds|Understand how a job seeker can compare roles and tailor a resume using evidence. See the synthetic, precomputed label and start the interactive tour.|
|10–25 seconds|Pick a fictional resume and compare at least two jobs. Switch examples and see the scores and coverage change.|
|25–40 seconds|Open a requirement, trace a citation, inspect a missing qualification and see how scoring weights, uncertainty and eligibility affect interpretation.|
|40–50 seconds|Compare original and tailored passages. Explain why an unsupported skill stayed out of the resume.|
|50–60 seconds|Find the architecture overview, verified test and evaluation results, source code and private installation guide.|

Check the tour and the self-guided experience on a narrow phone screen and desktop. Require legible typography, clear actions, keyboard navigation, visible focus, readable citations, no clipped content and no dead controls. Make the short demonstration replayable. Keep advanced engineering detail available after the first minute.

## Before requesting publication approval

- [ ] Confirm the Phase 5–7 gates and identify the exact release commit. Complete a clean-machine private installation and offline walkthrough. Check licensing, notices and privacy.
- [ ] Generate fictional examples with the existing locked Python matching and template engine. Record source fixture digests, encoder revision, scoring profile, reference month, template policy, schema and code revision. Compare displayed scores, citations, gaps and drafts with the regenerated snapshots. Resolve any unexplained differences.
- [ ] Show engineering outcomes with measured sample sizes, dates, environments and limitations. Distinguish mocked providers from live tests. Keep v1 ranking results labeled as v1 and disclose the synthetic labels.
- [ ] Verify public access to the [source repository](https://github.com/thanmai-commits/rolematch-ai), the [installation guide](../README.md#local-setup), [contribution instructions](../CONTRIBUTING.md) and [security guidance](../SECURITY.md). Provide a working feedback channel for students and contributors. Request fictional reproduction steps only. Direct security reports to a private channel.
- [ ] Build the precomputed showcase separately from the private application. Bundle only allowlisted static files, approved fictional data and self-hosted demonstration assets. Inspect all files, including ignored files. Reject credentials, real resumes, private exports, model weights, databases, source maps and live API or provider clients.
- [ ] With the local API stopped, test every public route and reload. Inspect browser requests. The showcase must fetch only its own static assets, with no visitor uploads, write requests, analytics, third-party embeds or calls to local services. External documentation links open only on visitor action.
- [ ] Verify actual AWS Amplify Gen 3 Basic account and region eligibility, available shared allowances, expected traffic, log settings and separately billed services. Record the date and findings without account identifiers. Require $0 in mandatory recurring service fees and no paid subscriptions, AI APIs or infrastructure. If any required cost is unknown or nonzero, stop before deployment.
- [ ] Record the approved artifact digest and recovery plan. Obtain explicit owner authorization for provisioning and publication. No billing changes, repository connection to AWS, paid overages, hosted backend, public tunnels, EC2, RDS, EKS, NAT gateway or managed vector database. Keep FastAPI, SQLite and Ollama private.

## After explicit approval and publication

- [ ] Upload only the reviewed prebuilt artifact and compare the deployed assets with the approved manifest. Recheck usage and any separately metered services.
- [ ] Disconnect the owner's Mac from the network. From another device on an independent internet connection, use a fresh browser with an empty cache. Open the exact public HTTPS URL without a login. Verify a valid certificate, successful page and asset responses, working deep links and reloads, and no mixed content or private network calls.
- [ ] Complete the first-minute tour, repeat the privacy checks and test the source, installation, feedback and contribution links. Record any defects. If a check fails, withhold the resume link and follow the approved recovery plan. Never switch hosting or upgrade to paid services automatically.
- [ ] Record the canonical HTTPS URL, UTC verification date, release commit, artifact digest, devices, browsers, network conditions, tour timing, test results, cost evidence and unresolved limitations in the release record. Verify the URL again from the README and the proposed resume link before marking Phase 8 complete.

## Phase 6 rehearsal only

Use the [local preview and timed script](USABILITY_REPORT.md). Automated local checks cannot verify public HTTPS, actual CDN headers, delivery costs, recruiter comprehension or performance from another device. Phase 8 must repeat the checks after approval with the owner’s computer offline. Retain the selected AWS Amplify Gen 3 Basic target and the zero mandatory service cost gate.

[Provenance manifest](../backend/study6/provenance.json) identifies the unchanged Phase 4 engine baseline and the distinct Phase 5 generator commit plus file hashes. The generator did not exist at the engine baseline. The original JSON source_revision field describes only the underlying algorithm. Record the future approved release commit and built artifact digest in an external release record after building that commit. Do not embed the commit’s own identifier into its source. The preview links target public source documentation and activate only on request. Confirm link availability at release.

## Phase 7 prerequisite

Require [Gate B](PHASE_7.md#hosted-verification-after-separate-approval) on the exact approved SHA, documented resolution or review of all outstanding advisories, and a clean synthetic candidate with an independently checked manifest digest. Record deferred human studies. Preserve the reviewed files before CI retention expires. Only the contents of site are eligible for future public upload. Keep the manifest, SBOM, private image and logs separate. The local uncommitted candidate is rehearsal evidence. CI grants no permission to publish.
