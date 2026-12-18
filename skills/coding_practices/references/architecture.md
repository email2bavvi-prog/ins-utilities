# Architecture, patterns, API design and tests

## Contents
- Layers and what belongs where
- Patterns to use
- Design time vs run time: configuration versioning
- API design
- Data lifecycle and schema evolution
- Testing
- Delivery pipeline and ADRs

## Layers

| Layer | Contains | May import |
|---|---|---|
| `domain` | Entities, value objects, status enums and transition tables, domain errors | Standard library, Pydantic |
| `application` | Use cases, port interfaces, `authorize()`, DTOs | `domain` |
| `adapters` | Implementations of ports: Mongo repositories, Kafka, Blob, Document Intelligence, LLM gateway, auth, logging | `application`, `domain`, SDKs |
| `entrypoints` | FastAPI routers, Kafka consumer loops, relay, reaper | `application`, `bootstrap` |
| `bootstrap.py` | Builds settings, clients, adapters, semaphores, limiters; wires use cases | Everything |

A layer-import check runs in CI. If you need an SDK type in `application`, define a port and a small DTO instead.

## Patterns

- **Repository:** one per aggregate (`JobRepository`, `ConfigVersionRepository`). Methods are intention-revealing (`claim_next`, `transition`), not generic CRUD. Every query method takes a scope argument (tenant / product line).
- **Unit of Work:** `async with uow:` opens a session and transaction, exposes repositories and `uow.outbox.add(event)`, and commits only on explicit `await uow.commit()`. Use cases depend on the UoW port; tests use a fake UoW.
- **Strategy + registry:** one `Extractor` per document type, resolved from a registry keyed by the design-time document-type id. No `if doc_type == ...` chains.
- **Pipeline of steps:** each step is a small idempotent object with `run(ctx) -> StepResult`. One decorator stack wraps every step with logging, timing, status transition and error mapping, so steps contain only their own logic.
- **State machine:** status is a `StrEnum`; allowed transitions live in one table in `domain`; the repository enforces the transition in the update filter.
- **Adapter:** one module per external service; owns timeout, retry, limiter and error translation.
- **Outbox / inbox:** see `mongodb.md` and `kafka.md`.

## Design time vs run time

- A configuration (product line, document types, fields, prompts, thresholds) has versions. Lifecycle: `draft -> evaluated -> published -> retired`.
- Published versions are immutable documents. Editing creates a new draft. At most one draft per configuration.
- Publishing requires an evaluation run against ground truth with no regression on gated fields (see `llm-gateway.md`).
- Every run-time job snapshots the configuration version id at creation and uses it to the end, so portal edits never change in-flight work.
- Every extracted value stores `(config_version, prompt_version, schema_version, deployment, model_version)` so any result can be explained and reproduced.
- Rollback is repointing the active version to a previous published one. Treat a publish like a production deploy: validated, approved, audited.

## API design

- Prefix routes with `/api/v1`. Breaking changes get a new version, not a silent change.
- Resource-oriented nouns; commands that start long work are `POST` to a collection (`POST /api/v1/optimization-runs`) and return `202` with `{job_id, status, status_url}`.
- Accept an `Idempotency-Key` header on every non-idempotent `POST`; store it under a unique index and return the original result on a repeat.
- One error format for every failure: `{code, message, correlation_id, details}`. Map `AuthorizationError` to 403, auth failure to 401, `DomainError` validation to 422, concurrency conflict to 409, `RateLimited` to 429 with `Retry-After`.
- List endpoints use keyset pagination (`?after=<cursor>&limit=`), with a maximum limit.
- Request and response models are Pydantic models in `entrypoints/api/schemas`, separate from domain entities and from Mongo document shapes.
- The OpenAPI document is the contract with the UI. Changes to it are reviewed.

## Data lifecycle and schema evolution

- Every collection document has `schema_version`. Readers accept the current and previous version; a migration upgrades old documents lazily or in a batch job.
- Add fields as optional with defaults; never repurpose a field name.
- Large payloads (files, OCR JSON, transcripts) live in Blob; MongoDB holds URI, hash and size.
- Retention is configuration per data class (submission files, OCR output, extracted values, audit, logs). Implement deletion as a job that removes Blob objects and Mongo documents together and writes an audit record. Regulatory retention periods are a business decision; do not invent numbers.

## Testing

| Level | What | With |
|---|---|---|
| Unit | Domain rules, transitions, use cases | In-memory fakes of ports, fake UoW |
| Contract | One shared test suite per port, run against the fake and the real adapter | pytest parametrization |
| Integration | Real adapters | testcontainers: MongoDB replica set, Kafka, Azurite |
| End to end | 202 -> worker -> SSE for one job | compose stack |

- Fake your own ports; do not mock third-party SDK objects.
- Do not use mongomock for repository tests; behaviour differs from a real server.
- Never call real Azure services from unit or integration tests; use the LLM and Document Intelligence fakes or recorded responses.
- `pytest-asyncio` in `auto` mode. A session-scoped Mongo client needs a session-scoped event loop.
- Integration cases that must exist:
  - two concurrent claimers, exactly one wins
  - illegal transition matches zero documents
  - duplicate idempotency key returns the original result
  - transaction callback run twice leaves one outbox row
  - duplicate Kafka delivery is a no-op
  - poison message reaches the dead-letter topic
  - a user never receives another tenant's event over SSE

## Delivery pipeline and ADRs

- CI gates: `uv sync --locked`, `ruff format --check`, `ruff check` (rule groups `E,F,UP,B,SIM,I,ASYNC,S,DTZ,BLE,G,LOG,FAST,RUF`), pyright, unit tests, layer-import check, secret scan, dependency audit; integration tests on merge.
- Rules that must always hold are enforced by lint and CI, not only by this document.
- Containers run as non-root, one image, two commands (`api`, `worker`). Infrastructure is defined as code; no manual portal changes.
- An ADR is a short file `docs/adr/NNNN-title.md`: context, decision, consequences, date. Required for a new dependency, a new pattern, a change to a chokepoint, or an exception to a rule in this skill.
