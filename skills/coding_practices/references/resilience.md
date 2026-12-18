# Resilience: timeouts, retries, rate limits, concurrency, safety nets

## Timeouts

- Every external await sits inside `async with asyncio.timeout(seconds):`. Catch `TimeoutError` outside the block and translate to `DependencyTimeout`.
- Each dependency has `connect` and `read`/`total` timeouts in settings. Starting points to tune by measurement: MongoDB operation 10 s; Kafka produce delivery explicit; Blob small ops 10 to 30 s; Document Intelligence submit 30 s and overall analysis several minutes; LLM extraction 60 to 120 s.
- A job step has its own deadline, and remaining time is passed down so inner calls do not outlive the step.
- Do not give async functions a `timeout` parameter (Ruff ASYNC109); the caller applies the timeout.

## Retries

One owner per call. The layers are:

| Layer | Owner | Scale | Ends in |
|---|---|---|---|
| Inner | The adapter's tenacity policy (SDK retries off) | Seconds, few attempts | Raises `TransientError` |
| Outer | Kafka retry topics / job attempts | Minutes, bounded attempts | Dead-letter topic or `failed` |

Policy template, defined once in `adapters/_resilience.py`:

```python
retrying = AsyncRetrying(
    retry=retry_if_exception_type(TransientError),
    stop=(stop_after_attempt(4) | stop_after_delay(60)),
    wait=wait_random_exponential(multiplier=1, max=20),   # capped exponential with full jitter
    before_sleep=before_sleep_log(logger, logging.WARNING),
    reraise=True,
)
```

- Always set `retry`, `stop` and `wait`. A bare `@retry` never stops.
- When the server gives a retry-after hint (`RateLimited.retry_after_s`), wait at least that long.
- Retry only idempotent operations. Make operations idempotent with deterministic ids, create-if-absent writes and conditional updates.
- Not retryable: 400, 401, 403, 404, 412, 413, 422, content-filter blocks, validation failures, budget breaches.
- Add a retry budget per dependency (for example, retries may not exceed about 10% of calls in a window). When it is exhausted, fail fast.
- Log each retry at WARNING with attempt number and error class; log ERROR only on exhaustion.

Why this matters: the SDK's 2 retries inside a 5-attempt wrapper inside 3 Kafka redeliveries turns one throttled call into up to 45 requests, and Azure OpenAI counts rejected requests against the quota.

## Rate limits and concurrency

- Each dependency gets, built once in `bootstrap.py`:
  - a semaphore bounding in-flight calls (bulkhead: one slow dependency cannot take all capacity)
  - a token-bucket limiter pacing requests per second; for the LLM also tokens per minute
- A semaphore alone is not enough. Azure OpenAI enforces requests per minute over 1 to 10 second windows, so bursts get 429 under the minute quota.
- With N worker replicas, divide the quota by N in settings or share limiter state. Deployments of the same model and version in one subscription share one quota pool across regions.
- Feed limiters from response headers where available.
- On sustained 429s: slow the limiter, pause Kafka consumption for that stage, and let the backlog wait in Kafka (queue-based load leveling). Do not push the burst into retry topics.
- Consider per-tenant limits so one product line's trial run cannot starve live processing. Live run-time work has priority over design-time sweeps.

## Structured concurrency

```python
async with asyncio.TaskGroup() as tg:
    for group in field_groups:
        tg.create_task(extract_group(group))     # each acquires semaphore + limiter inside the gateway
```

- `TaskGroup` cancels siblings on the first failure. When partial results are the requirement (one field group failing must not lose the others), have each child return a result object instead of raising.
- Bound fan-out width as well as in-flight calls: cap pages per document, field groups per call wave, documents per job wave.
- Use bounded `asyncio.Queue` between stages for backpressure.
- CPU-heavy work (PDF splitting, spreadsheet parsing, hashing large files) goes to a process pool; sync-only libraries go through `asyncio.to_thread`.

## Circuit breakers

Use sparingly. Backoff, retry budgets, pausing consumption and dead-lettering cover most cases in a message-driven design. At most one breaker per Azure OpenAI deployment, used to trigger pause or fallback to another deployment, with an ERROR log line on every state change and a manual override.

## Safety nets

- **Dead-letter topics and replay tooling** (see `kafka.md`).
- **Leases, heartbeats and a reaper** for stuck jobs; maximum age per non-terminal status, logged at ERROR when exceeded (see `async-jobs-and-ui.md`).
- **Kill switches** as feature flags (Azure App Configuration), read at safe points before a job or step starts:
  - global intake pause
  - per-tenant / product-line pause
  - per-stage disable (for example, stop all LLM calls)
  - deployment selection / fallback
  - force human review for everything
- **Budgets** per job and tenant (see `llm-gateway.md`).
- **Human review** as the default destination for anything uncertain: low confidence, failed evidence check, filter block, unsupported document, budget breach.
- **Graceful degradation:** if the LLM is unavailable, jobs wait; the portal stays usable for configuration and review.
- **Shadow / parallel run:** a new configuration or pipeline version can run alongside the current one on live submissions with only the current output sent downstream, and agreement measured, before cutover.
- **Rollback:** repoint the active configuration version; redeploy the previous image. Both are tested paths.

## Health and shutdown

- Liveness: the process is running and the loop is responsive. Readiness: dependencies reachable and, for workers, the consumer is assigned. Do not put deep dependency checks in liveness.
- On SIGTERM: mark not ready, stop polling Kafka, stop claiming jobs, let in-flight steps finish within a deadline (or release leases so another worker resumes), store and commit offsets, flush the producer, close clients.
- A step interrupted by shutdown must be safe to resume: that is what idempotent steps and persisted step outputs are for.

## Orchestration choice

The pipeline is a state machine in MongoDB driven by Kafka events, owned by one orchestrating service. That fits a short, mostly linear stage chain. If flows grow long waits (days), many branches, or frequent versioning of in-flight work, raise an ADR to evaluate a durable workflow engine rather than extending the hand-rolled one.
