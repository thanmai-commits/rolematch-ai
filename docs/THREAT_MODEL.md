# Trust boundaries and checks

Protect documents, inferred gaps, vectors, drafts, credentials and application history. Assume hostile web pages, uploads, listings and model output. Trust the local OS account. Proposed limits require fixture tests.

|Boundary|Controls and negative tests|
|---|---|
|Browser to local API|Loopback only, exact Host allowlist against DNS rebinding, same-origin default, no wildcard CORS. Require session token in custom header, SameSite strict cookie and exact Origin on writes. Reject foreign forms, missing tokens and hostile hosts.|
|Uploads to parser|Stream cap 5 MiB per document, 50 pages, 200k extracted characters. Check suffix, media type, signature and actual structure. Reject binary TXT, encrypted, malformed or image-only PDFs. Random private temp files, no client paths. Limit parser time and memory, terminate on breach, clean on failure.|
|DOCX archives|Reject traversal, absolute names, symlinks, macros, external loads, DTDs and entities. No filesystem unpacking. Limit 500 entries, 25 MiB actual inflated bytes and 100:1 ratio. Test misleading sizes and nested archives.|
|Job imports and display|Cap 100 rows and 2 MiB per batch, 50k characters per description. Parameterized SQL, allowlisted sorting, render plain text, restrictive CSP, no raw HTML. Allow only HTTP(S) display links, no server fetch. Test scripts, SQL strings and internal URLs.|
|Provider boundary|Treat snippets as data. No tools, secrets, arbitrary endpoints or application actions. Redact contact details. Preview exact payload and bind one-time consent to provider and payload hash. Reject injected instructions, invented numbers, unknown IDs and cross-version citations.|
|Disk and logs|Directory 0700, files 0600 including temporary data. Keep keys backend-only outside repo. Log codes, counts and timings only. Test export exclusions, deletion cascades, purge cached responses and checkpoint SQLite WAL. No guarantee of forensic erasure on SSDs, backups or exports. SQLite plaintext depends on OS access and disk encryption.|
|Supply chain|Review locks, pin model and actions, prefer safe tensor files, disable remote code, scan changes and synthetic fixtures for secrets.|

A compromised local account can read local data. Internet exposure requires a separate review, TLS, authentication, per-object authorization, tenant isolation, rate and spend limits, audit logging and abuse tests.

## Phase 0.5 · Public static surface

Treat every published byte as permanently public. Build in a clean workspace without home data, real documents, provider keys or production exports. Allowlist fictional source fixtures and inspect rendered text, filenames, metadata and generated chunks. Reject source maps, environment files, symlinks, SQLite files, migrations and unreviewed assets. Prebuilt uploads can include ignored files. Never upload a checkout. Keep personal data out of URLs and logs.

Use same-origin static assets, deny framing and form submissions, restrict script and connection origins, and avoid third-party tracking. Browser tests with FastAPI stopped must fail on any localhost, private-network, /api, third-party or write request. Verify upload handlers and provider clients are absent from the demo bundle. Never allow the demo origin in local CORS. Test local operation with AWS blocked.

[Basic protection](https://docs.aws.amazon.com/amplify/latest/userguide/pricing.html) includes a managed firewall and always-on DDoS protection, without customer web ACLs or advanced layer-7 protection. Quota exhaustion remains an availability risk. Do not rely on firewall behavior for privacy. Keep untrusted pull requests credential-free and prevent artifact substitution by verifying the approved digest before upload.
