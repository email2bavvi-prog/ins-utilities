# Verify before use, and where each rule comes from

## Why this file exists

The rules in this skill came from a research pass over official documentation (December 2026) plus architectural judgment. Official pages disagreed in places, and many exact names could not be confirmed. Agents tend to write plausible-looking names with confidence, so:

**Before using any class, method, parameter, header or config key, check it against the installed package** (`uv run python -c "import x; help(x.Y)"`, the package source, or current docs). State rules at the level this skill gives them; do not invent specifics.

## Provenance

| Kind | Examples | How to treat |
|---|---|---|
| Sourced from official docs | SDK defaults (openai 2 retries / 10 min; azure-core 10 retries / 7-day timeout; Blob 15 s backoff; bare tenacity retry is infinite), structured-output limits, prompt-cache rules, Document Intelligence limits, Event Hubs constraints, MongoDB transaction limits, conditional-update guidance, outbox pattern, token validation requirements, Motor deprecation dates | Reliable as of the research date; limits and versions drift, re-check when they matter |
| Design judgment | Repo layout, error hierarchy, lease/heartbeat/reaper design, cancellation, progress cadence, SSE gateway design, guardrail pipeline order, evidence check, timeout starting values, local adapter modes, API conventions, config lifecycle | The project's chosen approach; change through an ADR, tune numbers by measurement |
| Team decision | Motor as the MongoDB driver | Do not change without the team |

The full research report with links is kept with the project docs.

## Names and behaviours not confirmed

Check each before relying on it.

**OpenAI SDK / Azure OpenAI**
- Wiring an async Entra token provider into the async client on the v1 endpoint
- Whether the SDK honours `retry-after-ms` on its own
- Exact parse method for structured outputs (Responses vs Chat Completions; `beta` path or not)
- How truncation is reported in the Responses API
- `seed` / `temperature` support on current model families
- Content-filter annotation field names and the 400 error's inner structure
- Cached-token discount, extended cache retention settings, whether caching applies to batch
- `prompt_cache_key` availability on the deployed model

**Document Intelligence**
- Async client import path, the polling-interval parameter name, the batch method name
- Polygon units per file type

**Blob**
- Python names for conditional requests and leases
- SAS generation parameters; malware scan result tag names

**azure-core**
- Which status codes are retried by default and how `Retry-After` is honoured

**Kafka**
- `confluent-kafka` asyncio consumer API and limits; `pause()` / `resume()` semantics
- Event Hubs support for cooperative-sticky assignment and static membership
- OAuth callback shape and scope for Event Hubs

**MongoDB / Motor**
- Whether `pymongo.timeout()` blocks work as expected under Motor
- Transaction error-label names; exact `with_transaction` behaviour under Motor
- Feature support on Azure DocumentDB (JSON Schema validation, retryable writes, encryption)
- A single-node replica-set recipe for compose and testcontainers

**Auth**
- `scp` vs `roles` claim handling; library APIs for token validation

**Resilience**
- Any circuit-breaker or rate-limiter library and its maintenance status (choose and record in an ADR)
- tenacity helper names beyond those shown in `resilience.md`

**Tooling**
- `uv run --env-file`, `docker compose up --wait`, testcontainers extras names

## Open platform decisions

| Decision | Effect on rules |
|---|---|
| MongoDB Atlas vs Azure DocumentDB | Transaction lifetime (60 s vs 30 s), change-stream reliability for the relay, role scoping, encryption options |
| Event Hubs Kafka endpoint vs Apache Kafka | Event size cap, compression, transactions, commit throttling, consumer-group limits, auth settings |

Until decided, code to the stricter profile and keep the difference in settings.

## Not yet designed

Flag these to the team rather than improvising:
- Regulatory retention periods
- Ingress idle timeout for SSE
- Durable workflow engine evaluation
- PII detection tooling for exports
- Token counting before a call
- Disaster recovery objectives and backup schedule
