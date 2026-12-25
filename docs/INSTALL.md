# Run RoleMatch on your computer

Use a trusted local account with disk encryption. The private app stores extracted text and job history in plaintext on your device. Start with the [fictional walkthrough](WORKFLOW.md#owner-acceptance-checklist). The public example has no uploads.

## What you need

- Git, a terminal and a local Linux container engine. Use Docker Engine 28 or newer, a current Compose plugin with health wait and start interval support (2.20.2 or later) and BuildKit. Check Docker Desktop licensing for your use. Start Docker Desktop on a Mac. Use the local context only. Never point this setup at a remote engine.
- Tested on macOS 27.3 Apple Silicon with Docker 29.10.1 and Compose 5.8.1, Linux ARM64 containers and emulated AMD64. Native Linux AMD64 hosted verification is pending. Windows, rootless volume mapping and other combinations are unverified.
- Internet for the initial build and public model files. No Python, Node, cloud login, API key or external generation service required on the host for the Docker workflow. The runtime image alone measured about 1.62 GB on ARM64 and 1.79 GB on emulated AMD64. Allow additional space for layers, build cache, weights, your data and backups. No universal installation time or total disk estimate.

## First installation

Use a checkout containing Phase 7. If the cloned repository lacks the local script, check whether the Phase 7 push has been approved and completed. Skip cloning if you already have this checkout. Keep the folder separate from documents and exports.

```sh
git clone https://github.com/thanmai-commits/rolematch-ai.git
cd rolematch-ai
docker version
docker compose version
./local setup
./local start
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000). Use that exact address. Stop any native RoleMatch development servers first. The initial setup builds the private UI and API, explicitly runs the model installer, checks its manifest and initializes an empty library. It checks existing installations without silently migrating them. Rerun setup with the app stopped. A failed initialization may leave an incomplete library that requires recovery.

## Daily use

From the repository folder run `./local start`. Check `./local status`, `./local logs` and `./local verify` as needed. Stop with `./local stop`. Restart with `./local start`. Equivalent daily Compose commands are `docker compose up -d --wait app` and `docker compose stop app`. Docker may need to be started again after a reboot. No automatic restart policy.

The default project is rolematch. Named volumes rolematch_library and rolematch_model live in Docker storage. Keep the same project name. Other clones using this name share the same volumes. The native application uses different storage. Stopping or recreating a container keeps the volumes. **Never remove volumes or reset Docker to troubleshoot.**

- Use Settings to export a private JSON copy outside the checkout. It contains text and history. There is no JSON restore command.
- Delete only the records you intend to remove. Deleting a resume version clears associated reports and drafts. Job history remains until the job is deleted. Logical deletion cannot erase earlier exports, backups, swap, snapshots or SSD blocks.
- New matching needs the verified model. For explicit setup or verification use `docker compose run --rm -T model` with the app stopped, then `./local verify`. Ordinary start and matching do not download weights. The packaged app is designed for offline templates. Leave all providers disabled.

## Back up and update

1. Finish work, close open exports and run `./local stop`. Keep the current image and record the current Git revision with `git rev-parse HEAD`.
2. Run `./local backup`. It takes an exclusive app lock, uses SQLite's backup API including committed WAL contents and checks integrity. It writes a standalone plaintext database to a fresh private folder under your home directory. Ensure there is space for a complete copy on both the volume and host. Keep it encrypted and outside the repository. An interrupted file named partial is unusable until independently verified. Never copy only a live database file or discard WAL sidecars.
3. Review release notes, confirm the backup and select the approved new revision. On an unmodified main checkout use `git pull --ff-only` only after reviewing the target. Run `./local setup`. The current schema is fa964b0605cb and no Phase 7 migration is needed.
4. Only for an intentional upgrade from a known earlier schema, after backup and review, run `docker compose run --rm -T app upgrade`, then `./local start`. Startup refuses stale or incomplete storage. Do not downgrade a library or stamp it as current.
5. Verify the expected versions, one report and the timeline. If migration fails, stop. Preserve the original and its sidecars. Have a maintainer validate the backup with the matching older image in a new isolated project before switching over. There is no automatic rollback. Do not overwrite the only copy.

## Troubleshooting

|Symptom|Safe next step|
|---|---|
|Docker unavailable, version rejected|Start the local engine and check docker version, docker context show and docker compose version. Ask the owner before changing Docker settings.|
|Port already occupied|Check docker compose ps and, on macOS, lsof -nP -iTCP:8000 -sTCP:LISTEN. Close only a service you own. Keep loopback and port 8000.|
|Build or locked install fails|Check disk space, access to the pinned registries and the exact checkout. Retry docker compose build app. Keep locks and hashes intact. Never switch to floating image tags or bypass TLS.|
|Out of space|Stop the app and inspect docker system df. Make room outside the library or request more space. Avoid global pruning.|
|Start interrupted or unhealthy|Check ./local status and ./local logs. Use curl -fsS http://127.0.0.1:8000/api/v1/health and the corresponding /api/v1/ready. A failed startup can leave both unreachable. Fix the underlying fault before retrying.|
|Storage unavailable, incompatible or locked|Stop other RoleMatch processes sharing the project. Check the selected volume and owner 10001, directory mode 0700 and writable storage. Preserve any previous database and consult the backup steps. Never recursively change permissions on home directories.|
|Model missing or corrupt|Verify the model, then explicitly run the installer for a missing snapshot. It refuses an existing damaged snapshot. Preserve that cache for inspection. Rebuild only the model volume in a separate test project before planned replacement. The data volume is independent.|
|Old browser tab or busy response|Refresh after restart to renew the session. Check saved results before retrying. A timed-out native job may still finish.|
|Static checksum mismatch or CI failure|Withhold the candidate. Follow the [engineering checks](PHASE_7.md#hosted-verification-after-separate-approval). Never fix a mismatch by simply changing the expected checksum.|
