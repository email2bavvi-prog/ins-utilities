# Logging

The project uses structured logs only. There is no tracing, metrics or telemetry SDK (OpenTelemetry, Azure Monitor); do not add one without an ADR. Logs plus the job record in MongoDB are how a run is diagnosed.

## Setup

- One `logging_setup.configure(settings)` in `adapters/logging/`, called first in each entry point. Nothing else configures logging.
- structlog, JSON to stdout, one event per line. Locally, a readable console renderer when attached to a terminal.
- `merge_contextvars` first in the processor chain; a central redaction processor last, as a backstop.
- Log level comes from settings (`APP_LOG__LEVEL`).

## Correlation

A `correlation_id` ties one user action to everything it causes, across processes.

- The API takes it from the `X-Correlation-ID` request header or generates one, returns it in the response header and in every error body, and stores it on the job document.
- It is written into the outbox row and carried in the event envelope (`correlationid`); handlers read it from there.
- Clear context variables at the start of each HTTP request and each Kafka message, then bind:
  `correlation_id`, `tenant_id`, `product_line_id`, `job_id`, `document_id`, `pipeline_step`, `attempt`.
- The UI shows the `correlation_id` as a support reference.

## What to log

Event names are stable snake_case strings (`step_completed`, `job_transitioned`); data goes in key-value fields, not in formatted messages.

| Level | Use for |
|---|---|
| DEBUG | Local diagnosis only; off in production |
| INFO | One line per step completion and per state transition, with `duration_ms` and counts; one line per external call with dependency, outcome and `duration_ms` |
| WARNING | Retries, 429s, lease lost, degraded mode, validation re-asks |
| ERROR | Failure after retries, dead-lettered message, job failed, unexpected exception (with stack) |

For every LLM call, the gateway logs one payload-free line: deployment, prompt version, outcome, finish reason, input, cached and output token counts, `duration_ms`, attempt. Token usage is also accumulated on the job document, which is the record used for budgets and cost.

## Never log

Document text, OCR output, prompts, completions, extracted values, evidence quotes, tokens, keys, connection strings, SAS URLs, full request or response bodies.

Log ids, sizes, hashes, counts, durations and outcome codes instead.

## Operational signals without telemetry

These are read from logs and from MongoDB, not from a metrics system:

- Job counts by status and jobs past the maximum age for their status (query on `jobs`).
- Outbox backlog and oldest unsent row (query on `outbox`).
- Dead-lettered messages (ERROR log line per message, plus the dead-letter topic itself).
- Throttling and retry volume (WARNING lines by dependency).
- Token usage and review rate per job, product line and configuration version (fields on `jobs` and `extracted_fields`).

Kafka consumer lag is read from the broker's own tooling.
