---
name: extraction-platform-engineering
description: Use when writing, reviewing, planning or debugging any code in the in-house insurance document extraction platform repo (Python, FastAPI, MongoDB via Motor, Kafka, Azure Blob, Azure OpenAI, Azure Document Intelligence). Covers repo layout, design-time vs run-time, long-running jobs and UI progress over SSE, outbox, retries, rate limits, concurrency, LLM guardrails and prompt caching, authorization, logging, and local runs with .env.local. Use it even for small changes such as adding an endpoint, a Kafka handler, a Mongo query, an LLM call, a settings field or a test.
---

# Extraction platform engineering rules

## What this repo is

An in-house platform that replaces a vendor extraction service. It has two sides:

- **Design time:** business users configure a product line through a portal: document types, classification prompts, fields, prompts, ground truth, trial runs, optimization runs, publish.
- **Run time:** pipelines process broker submissions: ingest, classify, OCR (Document Intelligence), extract fields (LLM), validate, route to review, emit results.

Both sides share one rule that explains most of this skill: **bound everything and give each responsibility exactly one home.** Unbounded retries, unbounded fan-out, dual writes and unvalidated model output are the failures that hurt this kind of system most, and each one is prevented by a single chokepoint.

## The three chokepoints

Almost every rule below is a consequence of these. If a change bypasses one of them, stop and redesign.

| Chokepoint | It is the only place that... | So never... |
|---|---|---|
| **Unit of Work + outbox** | changes state and records the event for that change, in one MongoDB transaction | write to MongoDB and then call Kafka from a use case (dual write) |
| **One adapter per dependency** | imports that SDK, sets its timeout, retry, concurrency cap and rate limit, and translates its errors | import `motor`, `azure.*`, `confluent_kafka` or `openai` outside `adapters/` |
| **LLM gateway** | calls a model, enforces budgets and guardrails, classifies the outcome, records usage | call `openai` directly, even "just for a quick test helper" |

## Before you write code

1. Read the reference file for the area you are touching (table at the end). They are short and hold the exact settings.
2. Check `docs/adr/` for a decision that covers your change. Recorded decisions are not reopened inside a feature change; propose a new ADR instead.
3. Verify any SDK class, parameter or header name against the installed package before using it. `references/verify-before-use.md` lists names the research could not confirm. A wrong name that "looks right" is the most common agent error in this stack.
4. Write the failing test first, then the code.

## Repo layout and dependency direction

```
src/extraction_platform/
  domain/         # entities, value objects, state machines, domain errors. No third-party SDK imports.
  application/    # use cases, ports (interfaces), authorize(). Imports domain only.
  adapters/       # mongo/, kafka/, blob/, docintel/, llm/, auth/, logging/. Only place SDKs are imported.
  entrypoints/
    api/          # FastAPI routers, SSE gateway. Calls use cases.
    worker/       # Kafka consumers, outbox relay, reaper. Calls use cases.
  bootstrap.py    # the only module that constructs adapters and wires them into use cases
  settings.py     # the only module that reads environment variables
tests/{unit,integration,contract}/
docs/adr/         # architecture decision records
compose.yaml  .env.example  justfile  AGENTS.md
```

- Dependencies point inward: `entrypoints -> application -> domain`; `adapters` implement ports defined in `application`.
- `api` and `worker` are two entry points of one codebase (a modular monolith), deployed as separate processes.
- Design time and run time are separate packages inside each layer (`designtime/`, `runtime/`) over a small `shared/` kernel. Run time reads published configuration; it never reads drafts.
- Use constructor injection wired in `bootstrap.py`. No DI framework. In FastAPI use `Annotated[..., Depends(...)]` and the `lifespan` handler; `@app.on_event` is deprecated.

Details and patterns (repository, unit of work, strategy registry, pipeline steps, state machine): `references/architecture.md`.

## Non-negotiable rules

Each has a reason; if a situation seems to need an exception, write an ADR rather than a workaround.

**State and events**
- Every state change is a conditional update that names the expected current state and version in the filter. A zero match is a concurrency conflict to surface, never something to retry with a looser filter. Filtering on `_id` alone silently loses updates.
- State change and outbox insert commit in one transaction. Only the outbox relay produces domain events to Kafka.
- Transactions hold only the state write and the outbox insert. No LLM, OCR, Blob or Kafka call inside one: they outlive the transaction limit and are not rolled back.
- Every Kafka handler is idempotent. Delivery is at-least-once and retry topics lose ordering, so apply only monotonic state transitions and deduplicate by event id.

**Long-running work**
- An HTTP request never does long work. It authorizes, writes the job and outbox row, and returns `202 Accepted` with the job id. Progress reaches the UI as events; MongoDB stays the source of truth. See `references/async-jobs-and-ui.md`.

**Calls to dependencies**
- Every external await has an explicit timeout. SDK defaults are unsafe (the `openai` client waits 10 minutes; azure-core allows a 7-day operation).
- Exactly one retry owner per call. Turn SDK retries off when the project policy owns the retry (`max_retries=0` on `openai`, `retry_total=0` on azure-core clients). Stacked retries multiply load: 3 layers of 3 attempts is 27 calls.
- A bare tenacity `@retry` retries forever with no wait. Always set `stop`, `wait` and `retry`.
- Retry only transient errors (408, 429, 5xx, connection, timeout) and only idempotent operations. Honour the server's retry-after hint.
- Every fan-out is bounded by a per-dependency semaphore and paced by a rate limiter. A semaphore alone does not prevent 429s, because Azure OpenAI enforces request limits over 1 to 10 second windows.

**LLM**
- All model calls go through the gateway, use strict structured outputs parsed into Pydantic models, and return a typed outcome. Inspect `finish_reason` on every response.
- Document text is untrusted data. Put it in one delimited block, never in the system role, and never let model output decide authorization or trigger side effects.
- Every extracted value carries evidence (quote and page) that code verifies against the OCR text. Values that fail validation or evidence checks go to human review; they are never silently accepted.
- Every job has hard budgets (pages, tokens, calls, re-asks). Exceeding one ends in a terminal `BUDGET_EXCEEDED` state, not a retry.

**Security**
- Deny by default. Every route has an auth dependency; every use case calls `authorize(principal, action, resource)`; every repository query takes a tenant/product-line scope argument. Workers run the same check, because events are not proof of permission.
- No secrets, tokens, SAS URLs, document text, OCR output, prompts, completions or extracted values in logs, events or exception messages.
- Keyless auth to Azure (managed identity). Connection strings are accepted only when `APP_ENV` is `local` or `test`.

**Async code**
- No blocking calls inside `async def`. Use `asyncio.to_thread` for sync libraries and a process pool for CPU-heavy work.
- Fan out with `asyncio.TaskGroup`. No fire-and-forget `create_task`; the loop keeps only weak references to tasks.
- Never swallow `CancelledError`.

## Error model

Adapters are the only place SDK exceptions are caught. They translate into the project hierarchy so that callers can decide by type, not by string matching.

```
PlatformError(code, message, retryable, details)
├── DomainError                 # invalid transition, validation, concurrency conflict
├── AuthorizationError
└── InfrastructureError
    ├── TransientError          # RateLimited(retry_after_s), DependencyTimeout, DependencyUnavailable
    └── PermanentError          # ContentFiltered, UnsupportedDocument, BadRequestToDependency, QuotaExhausted
```

Expected per-field outcomes (not found, low confidence) are result data, not exceptions. Full retry, limiter, dead-letter and stuck-job design: `references/resilience.md`.

## Decisions already made

| Decision | Choice | Note |
|---|---|---|
| MongoDB driver | **Motor** (`motor.motor_asyncio.AsyncIOMotorClient`) | Team decision. Motor is deprecated and gets critical fixes only until 14 May 2027, so it must stay confined to `adapters/mongo/` behind repository ports with one client factory. Do not "upgrade" it on your own; migration to PyMongo's async client is a planned, separate change. |
| Kafka client | `confluent-kafka` | Constructed only in `adapters/kafka/`. |
| LLM SDK | `openai` package against the Azure endpoint | Imported only by the LLM gateway. |
| API framework | FastAPI | Native SSE for UI push. |
| UI push | Server-Sent Events | One-way status; commands go over HTTP. |
| Retry library | tenacity | Policies defined once in `adapters/_resilience.py`. |
| Settings | pydantic-settings | `.env.local` for local runs. |
| Toolchain | uv, Ruff, pyright, pytest + pytest-asyncio | |
| Observability | Structured logs only (structlog) | No tracing, metrics or telemetry SDK. Do not add OpenTelemetry or Azure Monitor without an ADR. |

Open platform choices (MongoDB Atlas vs Azure DocumentDB; Azure Event Hubs Kafka endpoint vs Apache Kafka) are handled as configuration profiles. Until they are settled, code to the stricter profile: transactions under 30 seconds, events under 1 MB, gzip only, no Kafka transactions, offset commits on a timer and never per message.

## Definition of done

Run these and show the output before claiming a change is complete:

```
just check        # ruff format --check, ruff check, pyright, pytest -m "not integration"
just test-int     # when you touched an adapter, a handler or a transaction
```

Also confirm:
- New state transitions are in the transition table and covered by a test for the illegal case.
- New handlers have a duplicate-delivery test.
- New settings fields appear in `.env.example` with a safe placeholder.
- New external calls have a timeout, one retry owner, a limiter and error translation.
- New routes have an auth dependency and an object-level authorization test.
- No new dependency or pattern was introduced without an ADR.

Keep changes small and single-purpose. Do not edit `.env*` files other than `.env.example`, and do not hand-edit `uv.lock`.

## Reference files

Read the one for the area you are working in.

| File | Read when |
|---|---|
| `references/architecture.md` | Adding a module, use case, port, adapter, pipeline step or test; API design; config versioning |
| `references/async-jobs-and-ui.md` | Anything long-running: trial runs, optimization, submissions; progress, cancel, SSE |
| `references/mongodb.md` | Any query, update, index, transaction, schema change or outbox work |
| `references/kafka.md` | Producing or consuming events, event schemas, retry and dead-letter topics |
| `references/llm-gateway.md` | Any model call, prompt, guardrail, prompt caching, budget or evaluation |
| `references/azure-services.md` | Document Intelligence or Blob Storage calls, uploads, SAS |
| `references/resilience.md` | Retries, timeouts, rate limits, concurrency, safety nets, shutdown |
| `references/security.md` | Auth, authorization, secrets, PII, audit, uploads |
| `references/logging.md` | Logging, correlation ids, what never to log |
| `references/local-dev.md` | Settings, `.env.local`, compose, seeding, running locally |
| `references/verify-before-use.md` | Before quoting any SDK name, and to see which rules are sourced vs design judgment |
