# Phase 6 · local performance

**For one local user.** Fresh small warm-model pairs took 11.435 ms median in-process. Initial encoder setup alone took 2.30 seconds. The largest historical lookup improved from 1,406.793 to 14.789 ms median on the synthetic library. Neither a general sub-500 ms target nor 1,000 concurrent evaluations is established.

## Environment and separation

Apple M6, 12 logical CPUs, 16 GiB RAM, macOS 27.3 arm64 on AC with low-power mode off. No thermal time series or machine isolation. Python 3.15.3, SQLite 3.55.0, Node 26.15.0, npm 11.21.3, uv 0.13.17. Local CPU MiniLM all-MiniLM-L6-v2 revision 1110a243fdf4706b3f48f1d95db1a4f5529b4d41, two inference threads. One API process. Git 5828f2b8792cf22ead280e6703bf353b7f054df1 with local study changes. Deterministic workload order, seed label 6, no random sampling. UUIDs, timestamps, document metadata and timings vary. No OS cache flushing. Initial one-minute load averages 1.60 for sustained and 4.57 for probes. Other development and short tests occurred during parts of the sustained run. Model diagnostics ran separately.

[Protocol](PHASE_6_PLAN.md) and [commands](PHASE_6.md#reproduce-the-checks). The raw records include per-file SHA-256 hashes, inputs and timings. The load harness and showcase snapshot define the seeded workload. See [sustained baseline](../backend/study6/sustained.json), [short probes](../backend/study6/probes.json) and [historical recheck](../backend/study6/history.json). The latter two use HTTPX in-process ASGI or direct functions. The sustained run used real loopback HTTP. Temporary initialized databases only. No provider or browser rendering is included. All latency figures use nearest-rank milliseconds. No p99 below 100 observations.

## Sustained read baseline · 100 jobs

One Uvicorn child started from the Phase 5 application before the corrections, with reload disabled. Startup to first ready response took 307.16 ms including process launch, excluding migration and encoder. SQLite file 1,499,136 bytes. Ten warmups per level then three closed-loop 60 s windows rotating dashboard, company and minimum-score filtering, gap counts and application listing. Drain and sampling included in elapsed time. The four routes exclude the historical query. This is a baseline, with no claim of improved sustained capacity after fixes.

|Clients|200 responses|Seconds|Success/s|p50 ms|p95 ms|p99 ms|Peak RSS MiB|CPU %|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|1|20580|60.063|342.64|2.588|4.72|4.919|106.45|81.1|
|1|20282|60.063|337.68|2.628|4.774|4.978|106.47|81.2|
|1|20279|60.063|337.63|2.63|4.773|4.983|106.52|81.2|
|5|25365|60.094|422.09|10.316|23.532|28.109|117.91|272.9|
|5|25444|60.096|423.39|10.204|23.685|27.835|118.09|276.6|
|5|25422|60.098|423.01|10.255|23.688|27.744|118.09|276.1|
|10|14258|60.139|237.08|30.676|86.924|93.212|131.89|695.7|
|10|14209|60.139|236.27|30.685|87.675|94.072|132.55|695.6|
|10|14212|60.137|236.33|30.879|87.351|94.13|132.62|694.3|
|25|14564|60.183|241.99|90.378|171.503|201.916|143.95|999.7|
|25|14615|60.204|242.76|90.07|173.057|205.289|144.11|984.7|
|25|14505|60.219|240.87|90.561|171.916|204.963|144.34|999.7|

223,735 successful reads, zero 429s, unexpected errors, transport failures or timeouts. Zero live evaluations in this workload. Each level recovered with a successful dashboard read. CPU is average server process usage per window, 100% equals one logical CPU. RSS sampled about every 200 ms excludes client and system memory. Throughput peaked at five clients and fell sharply at ten as CPU and latency rose. At 25 the server used almost ten cores. No further escalation. A handful of synthetic routes on a shared computer cannot establish service capacity.

## Storage and contention

Each seeded database contains two resume versions, two revisions per job, two copied reports per job assigned to the latest version and one to three events per job. Seeded reports reuse three precomputed scenarios and are only suitable for exercising database operations. No inference was run for these rows. File totals including present sidecars before mixed writes were 393,216 / 1,536,000 / 12,914,688 bytes. Each cell below is p50 / p95 ms from 20 calls after 10 warmups. Plans and timings were collected separately. Short probes follow the source identity and validation fixes. Historical rows show both sides of the subsequent query optimization.

|Operation|10 jobs|100 jobs|1,000 jobs|
|---|---:|---:|---:|
|Dashboard|0.902 / 1.098|1.309 / 1.400|5.573 / 5.801|
|Filtered ranking|1.201 / 1.456|2.055 / 2.243|10.523 / 10.953|
|Skill gaps|1.616 / 1.855|4.004 / 4.223|29.015 / 29.678|
|Missing skill filter|1.382 / 1.691|4.008 / 4.706|28.349 / 30.440|
|Applied filter|1.062 / 1.291|1.827 / 2.259|7.323 / 7.675|
|Application page|1.844 / 1.934|2.195 / 2.296|5.842 / 5.959|
|Single timeline|0.722 / 0.766|0.923 / 1.029|2.742 / 2.871|
|Mixed batch|7.479 / 8.661|11.218 / 17.279|87.198 / 90.360|
|Historical before|1.258 / 1.487|10.552 / 11.498|1406.793 / 1445.462|
|Historical after|1.309 / 1.513|2.412 / 2.621|14.789 / 15.454|

- Historical plans first searched the latest-source window on position only, repeating work as both sources and matches grew. A direct key rewrite alone still took about 1.4 s in a diagnostic call. Materializing only the historical run projection lets SQLite search the latest window by **job ID and position**. This trades temporary storage for fewer repeated lookups. At 10 jobs the small cost increased by .051 ms median. The current path and schema are unchanged. Regression checks cover linked revision IDs, explicit rematch, profile and month filters and deterministic pagination over unchanged data. Independent pages can change under writes. Recheck the plan on the Linux runtime before release.
- Missing and gap reads expand JSON assessments and use temporary sort/group structures. Gaps count distinct matched jobs. The dashboard executed eight statements. Ranking used two including version selection. The application page used 31 for ten entries, including per-item timeline, match and draft lookups. One timeline used four. These remain candidates for batching if real usage warrants it. The 1,000-job application p95 was 5.959 ms.
- Each mixed sample read the previous event then issued one status write alongside four reads. All succeeded and dashboard status totals equaled library size. An independent forced writer lock produced a sanitized 503 and recovered on retry. Counts are per snapshot. A page cursor cannot freeze future writes.

## Live encoder and API diagnostics

One standalone encoder initialization took 2,297.89 ms. A new in-process app took 17.22 ms to readiness. Its first match including a fresh encoder took 88.64 ms with modules and files already warm. These are separate single observations. Process RSS at the end of the loaded diagnostic was 639.94 MiB, a point sample. Input was a 465-byte base TXT plus suffix per version and 80 short job rows (8,380 bytes serialized), with different source IDs. The first pair was reviewed. New pairs use automatic classifications. Each following timing uses ten warmups then 20 measurements.

|Operation|p50 / p95 ms|
|---|---:|
|Encode 1 chunk|1.923 / 2.114|
|Encode 16|4.074 / 4.386|
|Encode 64|15.682 / 15.981|
|Exact top hits from 1 vector|0.003 / 0.003|
|Exact from 16|0.004 / 0.005|
|Exact from 64|0.005 / 0.005|
|New sources, warm model|11.435 / 11.999|
|New pair, both vector sets present|2.413 / 2.914|
|Existing match POST|0.784 / 0.906|
|Stored report GET|0.690 / 0.708|
|Offline Studio preview|1.130 / 1.280|
|Draft create|2.059 / 2.355|
|Draft read|1.048 / 1.082|
|Status write|0.854 / 0.899|
|Export 1,027,361 bytes|241.074 / 245.141|

Direct exact lookup uses one query against an in-memory matrix. This excludes chunking, SQL and serialization. Matching includes those operations but excludes ingestion. Report retrieval also bypasses matching. Export size was sampled immediately after the timing loop. Synthetic inputs are small and repetitive.

## Worker parsing

One warmup then five runs per fixture including worker launch. PDF uses embedded text, DOCX explicit page breaks and TXT page equivalents of 27 lines. Each cell shows input bytes and p50 / p95 ms. With five samples p95 is the maximum. This does not predict complex document costs.

|Type|1 page|3 pages|10 pages|
|---|---:|---:|---:|
|PDF|2096 B · 55.432 / 56.061|5664 B · 56.943 / 57.579|18164 B · 62.255 / 63.321|
|DOCX|36740 B · 55.138 / 55.316|36803 B · 56.306 / 59.029|36929 B · 60.009 / 60.698|
|TXT|1299 B · 21.755 / 21.936|3897 B · 21.760 / 22.065|12990 B · 23.326 / 23.820|

## Admission under simultaneous POSTs

One in-process burst per cell. Each cell gives **new 201 / shared or cached 200 / busy 429**, then elapsed batch ms. A cached POST still enters admission control. The cached GET is a separate route.

|Clients|Identical new pair|Distinct new pairs|Cached pair|
|---:|---:|---:|---:|
|1|1 / 0 / 0 · 12.59|1 / 0 / 0 · 11.69|0 / 1 / 0 · 1.26|
|5|1 / 3 / 1 · 13.12|1 / 0 / 4 · 12.68|0 / 4 / 1 · 2.04|
|10|1 / 3 / 6 · 14.30|1 / 0 / 9 · 13.75|0 / 4 / 6 · 3.16|
|25|1 / 3 / 21 · 18.19|1 / 0 / 24 · 17.42|0 / 4 / 21 · 7.00|

123 attempts yielded eight fresh evaluations, 22 shared or cached replies and 93 busy responses. No unexpected failures or timeouts. The service admitted one active pair and at most four attached requests including its initiating client. All twelve recovery reads via cached POST returned 200. The fixture ended with 69 reports including setup and warmups. Cancellation and deadline tests separately cover native work that may finish after the caller leaves. Do not infer a sustained evaluation rate from these short bursts.

For standalone static timing and human-study limits see [usability](USABILITY_REPORT.md).

## Reproduce the historical comparison without replacing evidence

The standard commands in the [handover](PHASE_6.md#reproduce-the-checks) run today's application. For the earlier query, the following isolated comparison uses only a temporary copy of the Python package. It verifies both source digests against the saved measurements before running. Run from the project root on the Phase 6 tree. Allow about a minute. The sustained baseline used the unchanged application package from 5828f2b with the study files added.

```sh
cd backend
unset ROLEMATCH_OLLAMA ROLEMATCH_LIMITS
.venv/bin/python - <<'PY'
import hashlib, json, shutil, subprocess, sys, tempfile
from pathlib import Path

source = Path("rolematch/workspace.py").read_text()
before = source[:source.index('    )\n    past = f.scope')]
before += '        .subquery()\n    )\n' + source[source.index('    valid = and_('):]
before = before.replace('    join = listings.outerjoin',
    '    past = f.scope == "historical"\n    join = listings.outerjoin')
for record, code in [('probes', before), ('history', source)]:
    hashes = json.loads(Path(f'study6/{record}.json').read_text())['environment']['hashes']
    assert hashlib.sha256(code.encode()).hexdigest() == hashes['workspace.py']
    with tempfile.TemporaryDirectory() as tmp:
        package = Path(tmp) / 'backend' / 'rolematch'
        shutil.copytree('rolematch', package, ignore=shutil.ignore_patterns('__pycache__'))
        shutil.copy('alembic.ini', package.parent)
        shutil.copytree('migrations', package.parent / 'migrations')
        (package / 'workspace.py').write_text(code)
        print(record, flush=True)
        subprocess.run([sys.executable, '-c', """
import asyncio, sys, tempfile
from pathlib import Path
sys.path.insert(0, sys.argv[1])
from study6.probes import capacity
for n in (10, 100, 1000):
    with tempfile.TemporaryDirectory() as db:
        row = asyncio.run(capacity(Path(db), n))['historical']
        print(n, row['p50_ms'], row['p95_ms'])
""", str(package.parent)], check=True)
PY
```
