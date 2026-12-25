# RoleMatch AI · student walkthrough

Use fictional data first. The private app runs on your computer. You decide which applications to send. It never applies to jobs or contacts employers.

## First installation

Use a trusted computer with Git, uv, Python 3.15, Node 26.15 and npm 11. The verified development machine uses Apple Silicon. Keep an internet connection for setup. Work from a checkout containing the Phase 5 files. In a fresh terminal, open the project folder and run these commands once. Substitute your own folder in the first line.

```sh
cd ~/Developer/OpenSource/rolematch-ai
(cd backend && uv sync --locked --no-build && .venv/bin/python -m rolematch.model_setup)
(cd frontend && npm ci --ignore-scripts)
```

The model command verifies or downloads the pinned MiniLM files. Once the packages and weights are ready, you can disconnect. If you have an existing Phase 4 environment, skip installation. Keep the database, uploaded files and exports outside the project.

## Two terminals for daily use

In **Terminal 1**, pick one private folder. The following macOS example chooses a separate persistent student library. Reuse the same path after a restart. To practice with an empty temporary library instead, replace the export line with `export ROLEMATCH_DATA_DIR="$(mktemp -d)"`. Keep that terminal open to reuse its location. Never test bulk deletion on an existing library. Stop the API and back up the entire directory before migrating any existing data.

```sh
cd ~/Developer/OpenSource/rolematch-ai/backend
export ROLEMATCH_DATA_DIR="$HOME/Library/Application Support/RoleMatch Student"
mkdir -p -m 700 "$ROLEMATCH_DATA_DIR"
.venv/bin/alembic upgrade head
.venv/bin/uvicorn rolematch.main:create_app --factory --host 127.0.0.1 --port 8000 --no-access-log --no-proxy-headers
```

The migration initializes a new folder. On later starts with this same initialized database, skip the mkdir and Alembic lines. Phase 5 uses the same migration as Phase 4. To use the app’s normal default folder instead, see [persistent storage](../README.md#terminal-2--ui). SQLite stores extracted text and history unencrypted. Protect the OS account and disk.

In **Terminal 2**, start the interface and leave the first terminal running.

```sh
cd ~/Developer/OpenSource/rolematch-ai/frontend
npm run dev
```

Open [Dashboard](http://127.0.0.1:5173). Look for Connected and Ready below your results. Use the exact address shown. If another instance is running, stop it in its own terminal with Control-C. If your session expires, reconnect, verify the current record and repeat the action only if needed. Neither server needs to be accessible from other devices.

## Owner acceptance checklist

- [ ] Start with an empty practice library and turn off external networking after setup. Save the following fictional text as a UTF-8 TXT file outside the project. Upload it in Resume Library, check the section labels and confirm all evidence. Verify that the original version is still available.

```text
Skills
Linux, Python
Projects
Built a lab monitor with Python on Linux.
```

- [ ] In Job Inbox import the following two descriptions separately, with titles **Lab engineer** and **Cloud assistant**. Open each saved job, check each classification and confirm all classifications. Reimport an identical job to verify duplicate handling.

```text
Required: Linux
Preferred: Terraform
You will maintain Linux servers.
Eligibility: Security clearance
```

```text
Required: Python
Preferred: Terraform
You will monitor cloud services.
```

- [ ] In Match Details choose the reviewed resume version and both jobs. Run matching. Select up to five jobs at a time. Inspect a citation and confirm that clearance stays unknown. Relevance is a comparison of documented evidence. Coverage tells you how much of the rubric contributed.
- [ ] In Dashboard compare the two roles. Verify the preferred Terraform gap in two of two active jobs. Filter by Lab and check that it becomes one of one. Clear filters. Shortlist Lab engineer and open Studio.
- [ ] Approve Linux, preview the offline template, review the text and choose Create draft. Reopen it from the saved list. Keep user edits separate from cited wording. In a real search, copy the reviewed text into your application and submit it yourself.
- [ ] Simulate a submission without sending anything. Choose Track application, record Applied with the reviewed resume version, then record Interviewing. Verify all three dated events. Check the associated job, match and draft links.
- [ ] Stop both servers with Control-C. Restart both using the same folder. For temporary storage, rerun only the server line in Terminal 1. Refresh the page. Check the history, draft and counts.
- [ ] In Settings, export the private JSON to a safe folder. Confirm the application and events are present. On disposable records only, delete the submitted version and check that its matches and drafts disappear while the history survives. Delete the job and check that its history disappears. Exported files survive deletion. There is no restore button.
- [ ] Try the [static preview](../README.md#static-preview) separately. Change the fictional profile, inspect a citation and explore the other views. No upload, provider, export or submission controls should appear.

## Feedback sheet for Phase 6

Use the same invented inputs for every participant. Ask for consent before taking notes. Record only task outcomes and anonymous feedback. Leave personal documents, screenshots of real applications and identifying details out of the notes.

|Question|Observation to record|
|---|---|
|Could you start both services and find the correct page?|First obstacle, time and help needed|
|Which version did you compare, and why?|Selection mistakes or unclear labels|
|Does the higher score establish eligibility?|Participant’s explanation and citation found|
|Why did filtering change the Terraform count?|Explanation of the denominator|
|What did the template preserve and what would you send?|Unsupported claims or confusing edits|
|Did the tracker send anything? Can you correct a mistake?|Steps taken and confidence|
|What survived the restart and deletion?|Expected and observed behavior|
|Could you finish with the keyboard or a small screen?|Lost focus, clipped text or inaccessible actions|

This is a test plan. Independent participant testing remains outstanding. Phase 7 should simplify startup, package the locked environments and verify private persistent storage on Linux.
