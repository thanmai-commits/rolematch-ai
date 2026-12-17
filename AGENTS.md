# RoleMatch AI engineering agreement

Read docs/PROJECT_STATUS.md and docs/IMPLEMENTATION_PLAN.md first. Respect the user's current phase authorization. Preserve history and user changes. Never commit, push, publish, deploy, enable billing or create infrastructure without explicit approval.

Keep matching local, reproducible and evidence-backed. Keep generation disabled by default. Never use personal fixtures, print secrets or store user data in the checkout. Review docs/THREAT_MODEL.md before touching data flows.

Check official stable releases, advisories and runtime compatibility before adding dependencies. Use isolated uv and npm projects with reviewed locks, native ARM64 development and Linux verification. Document each addition. Write failure cases first, then test, lint and build affected layers. Report skipped checks honestly.

At every gate update docs/PROJECT_STATUS.md, append dated evidence to docs/BUILD_LOG.md and reconcile affected contracts and README. Explain the problem, implementation, important files, actual results, manual checks and remaining limitations.

## Phase 0.5 cloud boundary

Follow docs/ADR-002.md. Preserve independent local functionality. Public output is an allowlisted static synthetic build only. Never connect to private services, include credentials or enable live uploads in it. Only Gen 3 Basic is eligible. No paid plans, overages, auxiliary services, account changes, repository linking or publication under this planning authorization. CI success alone never authorizes release.
