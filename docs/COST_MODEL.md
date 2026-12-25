# Operating budget · USD · 2026-12-17

Local target $0/month in mandatory service fees using existing hardware, SQLite and downloaded weights. Electricity, storage, initial downloads and optional backups still consume resources. Local Ollama adds memory and power demand. No subscription dependency.

## External generation

[Supported regions](https://ai.google.dev/gemini-api/docs/available-regions) include the US. [Pricing](https://ai.google.dev/gemini-api/docs/pricing) offers limited free access on selected models. Gemini 4 Carbon standard is paid only at $4 per million input tokens and $20 per million output including thinking. For illustration 100 requests of 2,000 input and 500 output tokens each cost $1.80 before extras. No model selected or calls authorized.

[Rate limits](https://ai.google.dev/gemini-api/docs/rate-limits) vary by project, tier and model. Check active requests/minute, tokens/minute and daily limits in AI Studio before enabling. Account access, billing state and quotas remain unknown. Google AI Pro and Antigravity establish no project allowance here.

[Terms](https://ai.google.dev/gemini-api/terms) allow improvement and human review under unpaid terms and prohibit submitting personal, sensitive or confidential information there. Restrict unpaid testing to approved synthetic public samples. Paid data-use terms differ, including no product improvement under standard paid terms. Recheck region, retention, permitted use and billing before any real data. Require separate paid enablement and per-payload personal consent. Default external budget zero. Fail closed if tier or budget unknown. Proposed enabled limits one in flight, 3/minute, 10/day, bounded tokens, 30 second timeout, no automatic retries or provider switch. Cache validated operations locally by payload, model and prompt version. Stop on quota errors.

## Optional reduced cloud scenario

Only after local acceptance and separate approval. Synthetic static demo first. For a US East HTTP API and x86 Lambda estimate without credits, 10,000 small requests/month at 512 MiB and 0.2 billed seconds each consume 1,000 GB-seconds. [Gateway](https://aws.amazon.com/api-gateway/pricing/) at $1/million costs $0.010. [Lambda](https://aws.amazon.com/lambda/pricing/) at $0.20/million plus $0.0000166667/GB-second costs about $0.0187. Subtotal about $0.029/month, not a total or cap.

Exclude model inference. Price hosting, authentication, DynamoDB reads/writes/storage, logging, backups, egress, DNS, taxes and abuse separately before approval. Verify Pages usage rules and AWS region. Set alerts, throttles, log retention, concurrency limits and teardown procedures. Alerts do not cap charges. Validate packaging, memory, cold starts and cost before considering hosted PyTorch. AWS may incur charges even for a demo.

## Phase 0.5 · Basic-only policy · 2026-12-17

The earlier Lambda estimate is historical and excluded from the selected design. [Gen 3 pricing](https://aws.amazon.com/amplify/pricing/) and the [plan guide](https://docs.aws.amazon.com/amplify/latest/userguide/pricing.html) govern. [Legacy Amplify Hosting](https://aws.amazon.com/amplify/amplifyhosting/) meters builds, storage and delivery separately. Older Gen 1/2 backend resources such as Cognito, AppSync and DynamoDB retain their own pricing. Do not treat existing apps as migrated or apply legacy free-tier periods to Basic.

Basic is the default free individual plan, up to ten Basic plans per AWS organization, subject to abuse restrictions and account quotas. Published maxima include 25 apps, two environments per app and two backends. Verify available capacity before use. Monthly usage pools span regions and apps within the account except as indicated. No Basic overage option. Never upgrade, enable paid overages or attach billable services. Billing alerts notify only.

|Meter|Basic allowance|If exhausted|
|---|---|---|
|CDN requests and outgoing transfer|1,000,000 requests and 100 GB per month|Passing either stops site delivery until next billing cycle. Accept downtime.|
|Active CPU and memory including builds and server code|5 vCPU-hours and 400 GB-hours monthly|Server compute pauses, new builds and app creation blocked until reset. Existing static delivery has separate limits.|
|Backend compute|100 BCU-hours per backend across branches, maximum 1 BCU|All branches pause. Wait for monthly reset then explicitly resume.|
|Postgres storage|2 GB-months per account, up to 1 GB-month per branch|Physical 1 GiB branch threshold pauses the whole backend. Monthly storage accounting alone does not trigger pause. Reset does not fix a full branch.|

A BCU combines about 2 GiB of memory with CPU and networking. After five idle minutes backend compute metering stops and a request wakes it in seconds. After seven days without use across branches Basic pauses it. Requests cannot wake a paused backend. Data persists and storage still counts. [Recovery guidance](https://docs.aws.amazon.com/amplify/latest/userguide/backend-capacity.html) requires explicit resume once blockers clear. For a full branch stop and review recovery options. Never automatically delete data or change plans.

### Monthly planning scenarios

Assume 2 MB delivered and 20 CDN requests per visit, decimal GB, no cache savings. Static only. Two or four approved releases using prebuilt files skip AWS install and build commands. Figures are estimates for this app alone, excluding other account activity.

|Scenario|Visits|Releases|Transfer|Requests|AWS build vCPU-h / GB-h|BCU-h / DB GB-month|
|---|---:|---:|---:|---:|---:|---:|
|Personal portfolio|500|2|1 GB|10,000|0 / 0|0 / 0|
|Recruiting spike|5,000|4|10 GB|100,000|0 / 0|0 / 0|

Both target $0 in mandatory hosting fees. At this payload 50,000 visits consume both delivery allowances. Bots, asset growth and retries reduce headroom. Measure real requests and bytes before publication. For comparison four hosted builds averaging 2 active vCPUs and 4 GB for 3 minutes each consume 0.4 vCPU-hours and 0.8 GB-hours. Sixty such builds consume 6 vCPU-hours, exceeding Basic. Check actual usage after any approved release and freeze releases at 75% of any shared allowance as an internal precaution.

### Costs beyond Basic

- CloudWatch Logs is separately billed. AWS describes 5 GB/month shared across ingestion, archive and queries. Verify account headroom, mandatory logs and retention. Disable optional exports, minimize sampling and retention where available. Even 100,000 records at 1 KB each add about 0.1 GB before storage and queries. No assurance against external charges.
- Use the supplied amplify.app address. Domain registration, renewals, Route 53 zones and queries are outside the budget. No external analytics, S3, Lambda, Bedrock, external AI, standalone WAF, premium rules or other integrations. No EC2, RDS, NAT gateways, EKS or managed vector services.
- [GitHub Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions) allows standard hosted runners for public repositories. Check private quotas, storage and cache usage separately. No larger runners or paid usage. Prefer brief artifact retention and local checks if quotas are uncertain.
- If the account, region, plan or external meters cannot be verified within budget, keep the demo offline. No automatic paid fallback.

## Phase 4 · Actual provider gate

Required third-party service spend remains $0. No runtime purchase, account access, billing activation, cloud action or generative inference was performed. [Gemini 3.5 Flash-Lite pricing](https://aistudio.google.com/docs/models/gemini-3.5-flash-lite#pricing) lists free standard input and output on eligible projects. [Billing](https://ai.google.dev/gemini-api/docs/billing) and [rate limits](https://ai.google.dev/gemini-api/docs/rate-limits) depend on the Developer API project. A consumer subscription establishes no quota or credits here. Actual eligibility, requests per minute, tokens per minute, requests per day and billing status are unknown. Check them independently before any future integration. [Unpaid service terms](https://aistudio.google.com/docs/terms) permit product improvement and human review. Restrict even future free-tier requests to approved fictional material.

The default daily external budget is zero. Only mocked requests are possible and even these require an explicit test budget. Reserve a UTC attempt before execution, including on later failure. Local counters cannot guarantee a provider-side spending cap. Fail on 429 without retry, model change or paid fallback. Existing drafts survive. Choose the template explicitly to recover. [Provider setup](TECHNOLOGY_STACK.md) describes limits and local hardware costs. No Gemini project or AWS account was inspected.

## Phase 7 · 2026-12-25

Public repository at reconciliation. Use two [standard Ubuntu runners](https://docs.github.com/en/actions/reference/runners/github-hosted-runners) with 30 and 35 minute timeouts and cancellation on superseding pushes. [GitHub Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions) distinguishes public standard runner compute from storage and larger runners. No shared caches. Retain only main's synthetic candidate and manifest for three days. The local site measured 286,679 bytes before packaging. Hosted minutes, artifact storage and actual account usage remain unmeasured. Record them at Gate B. Recheck allowances and visibility before changing scope.

Local work used existing hardware, registries and downloads. No paid resource or new recurring fee was requested. Review [Docker Desktop terms](https://docs.docker.com/subscription/desktop-license/) for the user's organization. No AWS eligibility check or deployment occurred.
