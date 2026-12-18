# Long-running jobs and UI progress

Applies to every operation that takes more than a moment: trial runs, optimization runs, ground-truth validation, evaluation, live submission processing. Define it once, reuse it everywhere.

## The flow

```
UI --POST (Idempotency-Key)--> API: authorize, validate
API: one transaction { insert job(status=queued), insert outbox(job.queued) }  --> 202 {job_id, status_url}
Relay: outbox --> Kafka
Worker: consume --> claim job (conditional update + lease) --> run steps
Worker: each status/progress change = conditional update + outbox row (same transaction)
Relay: outbox --> Kafka status topic
API gateway consumer: status topic --> filter by permission --> SSE to browsers
UI: on event, refetch or patch from GET status_url (MongoDB is the source of truth)
```

The browser never talks to Kafka. Commands go over HTTP so authentication, authorization and validation happen in one place.

## API side

- The handler does only: authenticate, authorize, validate, check idempotency key, open UoW, insert job, add outbox event, commit, return `202`.
- Response body: `{job_id, status: "queued", status_url, events_url}`.
- `GET /api/v1/jobs/{id}` returns current status, progress, step, timestamps, error code, and `version`.
- Never start work with FastAPI `BackgroundTasks` or `asyncio.create_task`: the work would die with the process and bypass the outbox.

## Job document

```
_id, type, tenant_id, product_line_id, config_version_id, initiated_by,
status, version, attempt, max_attempts,
progress: {done, total, step, message},
lease_owner, lease_expires_at, heartbeat_at,
cancel_requested, budget: {...}, usage: {...},
error: {code, message}, correlation_id,
created_at, started_at, finished_at, schema_version
```

States: `queued -> running -> succeeded | failed | cancelled | budget_exceeded`, plus `running -> queued` when a lease expires and attempts remain. Terminal states never change.

## Worker side

- **Claim:** `find_one_and_update` with filter `status == queued` (or lease expired), setting `status=running`, `lease_owner`, `lease_expires_at`, incrementing `attempt` and `version`. Zero match means another worker has it; ack and move on.
- **Heartbeat:** extend `lease_expires_at` and `heartbeat_at` on an interval shorter than the lease, with `lease_owner` in the filter. If the heartbeat update matches nothing, the worker has lost the job and must stop.
- **Do not hold the Kafka poll loop** during OCR or LLM work. Either hand the work to a bounded pool and pause the partition at the concurrency limit, or let the message only enqueue the job and commit quickly while a job runner picks up claimed jobs.
- **Steps are idempotent and resumable.** Persist step outputs (to Blob by deterministic name, or to Mongo) so a retried job skips completed steps.
- **Completion** is a conditional transition from `running` with the worker's `lease_owner` in the filter, plus the outbox event.

## Progress events

- Emit on step change and on a timer (every few seconds) or every N items, never per item. A 700-item run must not produce 700 events.
- Progress writes update `progress` on the job with `lease_owner` in the filter; they do not need to bump the state machine.
- Each event carries `job_id`, `status`, `progress`, a per-job monotonically increasing `sequence`, and tenant scope. No payload data.
- On Event Hubs, offset commits are throttled, which is another reason to keep event and commit rates low.

## Cancellation

- `POST /api/v1/jobs/{id}/cancel` authorizes, sets `cancel_requested=true` with a conditional update on a non-terminal status, and returns `202`.
- The worker checks the flag between steps and between batches of a fan-out, cancels its `TaskGroup`, and transitions to `cancelled` with an outbox event.
- A queued job is cancelled directly by the API with a conditional `queued -> cancelled` transition.
- Cancellation is cooperative; in-flight LLM calls finish or time out. Record usage already spent.

## SSE gateway

- Endpoint `GET /api/v1/events?job_id=...` (or by product line) using FastAPI's `fastapi.sse.EventSourceResponse` (FastAPI 0.135.0 or later). It sends keep-alive comments automatically.
- Authenticate the SSE request exactly like REST and authorize each subscription at connect time.
- One Kafka consumer per API process, never one per browser connection. Each instance uses its own stable consumer group (`ui-gateway.<instance-id>`) with `auto.offset.reset=latest`, so every instance sees every event. Keep instance ids stable: Event Hubs caps consumer groups per namespace.
- In-process registry: scope key -> set of bounded `asyncio.Queue`. If a client's queue is full, close that connection; the browser reconnects and resyncs.
- Filter every event by tenant/product line on the server before sending. Send a small UI DTO, not the raw Kafka payload.
- Use the per-job `sequence` as the SSE `id`. On reconnect: subscribe and buffer first, read a snapshot from MongoDB, then deliver buffered events newer than the snapshot's sequence.
- Events are hints. The UI must render correctly from `GET` alone; a missed event may only delay an update, never leave a wrong state.
- Confirm the idle timeout of the ingress in front of the API; long-lived connections need it to exceed the keep-alive interval.

## Stuck jobs

- A reaper runs on a jittered interval, finds `running` jobs with expired leases, and either requeues (attempts remain) or fails them, each with an outbox event.
- Every non-terminal status has a maximum age; exceeding it is logged at ERROR by the reaper.

Provenance: the outbox, at-least-once delivery, consumer-group semantics and FastAPI SSE features come from the research sources. The lease, heartbeat, cancellation and progress-cadence design is architectural judgment; adjust intervals by measurement.
