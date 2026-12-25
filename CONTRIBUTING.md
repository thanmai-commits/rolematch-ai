# Contributing

Read AGENTS.md, the current phase gates and threat model. Reproduce a failing case with fictional data before changing behavior. Use an isolated database and a dedicated branch. Keep API documentation, migration tests and UI types aligned. Generate a new Alembic revision for schema changes and review its upgrade and downgrade before use. Never downgrade a personal database for testing.

Run the README verification commands. Include the environment, commands, results and limitations in your change description. Review dependency lock diffs and licenses. Keep examples, screenshots and logs free of private information. Contributions follow Apache-2.0.

## Packaging checks

Follow [native setup](README.md#local-setup) and review the [workflow](.github/workflows/ci.yml). From the root with the verified model, Chrome, Docker and port 8000 free, run `PATH="$PWD/backend/.venv/bin:$PATH" sh scripts/smoke.sh`. This builds and scans a temporary project and removes its own containers and volumes. It leaves local images, build cache and ignored reports. Never point a test at a personal library. Check [artifact verification](docs/PHASE_7.md#static-candidate) after the demo build.

Update the Docker allowlist when adding required files. Review full registry digests and action SHAs, Linux wheels, license obligations, advisories and all new scan findings. Never relax the frozen checks or expand the HIGH inventory to clear a failed run. Document the cause and request a new checkpoint.
