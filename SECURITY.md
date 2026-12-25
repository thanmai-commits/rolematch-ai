# Security

This is a local development build for a trusted OS account. Keep loopback binding and disabled access logs. SQLite is plaintext. Protect the user account, storage and backups. Never supply personal documents, keys or credentials to the demo or tests.

Report suspected vulnerabilities privately to the maintainer through repository security reporting when enabled. Until a private channel exists, request one without posting exploit details. Include affected revision and sanitized reproduction steps using synthetic data. Never publish private documents or sensitive logs.

See [threat model](docs/THREAT_MODEL.md) for planned controls. Phase 2 protects private reads and writes with loopback sessions. This is a single-user development service.

Use the [installation guide](docs/INSTALL.md) with a trusted local Docker daemon. Keep port 8000 restricted to 127.0.0.1. Protect both volumes and backups. Do not expose the app through a proxy or tunnel. Consult the [open image findings](docs/PHASE_7.md#image-security) before use. Report the affected image digest and advisory identifier privately. Do not attach raw scanner output, exports or browser traces.
