# LLM gateway, guardrails, prompt caching, evaluation

## Contents
- The gateway
- Client setup
- Structured outputs
- Guardrail pipeline
- Budgets
- Prompt caching
- Application caches
- Prompts, versions, evaluation

## The gateway

`adapters/llm/gateway.py` is the only module that imports `openai`. Everything else calls:

```python
result: LlmResult = await gateway.extract(task)   # task: prompt version, schema, document ref, field group, job budget
```

In order, the gateway does:

1. Budget check (job and tenant).
2. Kill-switch / deployment selection from feature flags.
3. Response-cache lookup.
4. Acquire the per-deployment semaphore and rate limiter (requests and tokens).
5. SDK call with explicit timeout and the single retry policy.
6. Outcome classification.
7. Usage accounting against the job and tenant.
8. One payload-free log line (see `logging.md`).
9. Cache write (successful outcomes only).

`LlmResult.outcome` is one of: `ok`, `blocked_input`, `blocked_output`, `truncated`, `refused`, `invalid`, `budget_exceeded`, `throttled_exhausted`. Callers branch on the outcome; they never catch SDK exceptions.

Backend extraction calls are non-streaming.

## Client setup

- Use the `openai` package's async client against the Azure v1 endpoint: `base_url="https://<resource>.openai.azure.com/openai/v1/"`; `model=` is the deployment name from settings.
- Keyless auth with a bearer token provider from `azure.identity` (scope `https://ai.azure.com/.default`). No API keys outside `local`/`test`. Do not copy Microsoft samples that show a literal `api_key`.
- Construct with `max_retries=0` and an explicit timeout; the gateway's tenacity policy is the only retry owner. SDK defaults are 2 retries and a 10-minute timeout.
- One client per process, closed at shutdown.
- Read rate-limit headers (`x-ratelimit-remaining-requests`, `x-ratelimit-remaining-tokens`, and `retry-after-ms` on 429) via the raw-response interface and feed them to the limiter.
- Prefer the Responses API. Both API styles appear in current docs; verify the exact call shape against the installed SDK.

## Structured outputs

- Every extraction call parses into a Pydantic model with strict structured outputs.
- Strict-mode limits: at most 100 properties and 5 nesting levels; every field required, with optional values expressed as nullable; no additional properties; keywords such as `pattern`, `format`, `minimum`, `maximum`, `maxItems` are not supported; parallel tool calls off.
- Consequences: one call per field group with a small flat model; put range and format checks in Pydantic validators that run after parsing; chunk large repeating tables (schedules of values, loss runs) by page or row range.
- Field shape for every extracted value:

```python
class ExtractedValue(BaseModel):
    value: str | None
    evidence_quote: str | None    # verbatim text from the document
    page: int | None
    not_found_reason: str | None
```

## Guardrail pipeline

1. **Pre-checks (deterministic):** file type and size allowlist, malware verdict present, page and token caps against the job budget.
2. **Prompt construction:** instructions in the system role; document text in one clearly delimited block declared to be data; strip invisible/control characters; no tools with side effects.
3. **Platform filter:** a custom Azure content-filter configuration with document-attack (indirect prompt injection) detection enabled. It is off by default. Start in annotate mode and measure before blocking.
4. **Classify the response:**
   - HTTP 400 with error code `content_filter` -> `blocked_input` (do not retry unchanged)
   - `finish_reason == "content_filter"` -> `blocked_output`
   - `finish_reason == "length"` -> `truncated` (reduce scope or raise the cap; do not accept partial JSON)
   - refusal -> `refused`
   - a filter error object in the results means the request ran unfiltered; record it
5. **Post-checks (deterministic):** Pydantic validation; business rules (dates ordered, limits positive, codes in allowed sets, totals reconcile).
6. **Evidence check:** code verifies `evidence_quote` appears in the OCR text of `page` (normalized whitespace and case), then maps it to Document Intelligence spans and polygons for highlighting. No evidence match -> the value is not accepted.
7. **Bounded repair:** at most the configured number of re-asks (one or two), each including the validation errors. Then stop.
8. **Routing:** `accepted`, `needs_review`, or `rejected`, by per-field thresholds from the published configuration.

Notes:
- No prompt-injection defence is complete. The real protection is that model output can only fill a typed schema, is verified against the source, and cannot trigger actions or decide access.
- Do not build on Azure groundedness detection (retiring 30 April 2027). The evidence check replaces it.
- Do not add a guardrail library (LLM Guard is archived; NeMo Guardrails targets chat flows). Pydantic, strict outputs and project validators cover this workload.
- Loss runs describe injuries and deaths, so filter blocks on legitimate documents are normal. They route to review and the block rate is tracked.
- Do not redact PII before extraction (it would remove the values being extracted). Keep it out of logs, events and evaluation exports instead.

## Budgets

Hard limits from the published configuration, enforced in the gateway before the call:

- max pages and bytes per document
- max input tokens per call and output token cap
- max LLM calls per job, max re-asks per field group
- token ceiling per job and per tenant per day
- max fan-out and max iterations for any agentic or optimization loop

A breach ends the job in `budget_exceeded` (terminal, logged at ERROR). It is never retried. An API Management token-limit policy may exist as a second line, but its counters are approximate, so the application enforces first.

## Prompt caching

Azure OpenAI caches a prompt when it has at least 1,024 tokens and its first 1,024 tokens exactly match a cached one. Entries usually clear after 5 to 10 idle minutes.

- Order every prompt: static system instructions -> output schema -> field definitions and examples -> document text -> the per-call variable part last.
- Nothing volatile before the final segment: no timestamps, request ids, random ordering. Serialize with deterministic key order.
- The output schema is part of the cached prefix; changing schema, model or tools breaks reuse.
- For a new document, send one primer call and let it finish before the parallel fan-out; simultaneous calls all miss.
- Where the model accepts it, set `prompt_cache_key=f"{prompt_version}:{document_hash}"`. One key above roughly 15 requests per minute starts to miss; shard if needed.
- Record cached tokens from the usage details on every call and store them with usage on the job so the cached ratio per prompt version can be queried.
- Trade-off to measure, not assume: a shared instructions-plus-document prefix with one schema reuses document tokens across field groups but pushes against the 100-property limit; a schema per field group caches only the instructions.

## Application caches

Safe when the key covers every input:

- **OCR results:** key = SHA-256 of file bytes + model id + API version + analysis options. Stored in Blob, written create-if-absent.
- **LLM responses:** key = deployment + pinned model version + prompt version + schema version + sampling parameters + hash of the exact rendered input, scoped per tenant. Bypassed on an explicit re-extraction.
- Cache only `ok` outcomes. Never cache blocked, refused, truncated or invalid results.
- Do not use semantic (similarity) caching for extraction: two submissions can differ only in the number that matters.

## Prompts, versions, evaluation

- Prompts are data, not code: immutable versions in MongoDB with lifecycle `draft -> evaluated -> published -> retired`. Code references a prompt by id and version.
- Deployment names and pinned model versions are settings. Retired models return 410; track retirement dates and re-evaluate before switching.
- Output is not deterministic even with a seed. Do not write tests that assert exact model text; assert on schema, validators and evaluation metrics.
- **Evaluation gate:** a prompt, schema or model change is published only after a run against the ground-truth set with per-field accuracy, no regression beyond tolerance on gated fields (effective date, limits, TIV, losses, named insured), and recorded cost and latency.
- Large evaluation or optimization sweeps use the batch API (cheaper, separate quota, 24-hour target) with `custom_id = f"{run_id}:{document_id}:{field_group}"`. Interactive trial runs use the normal path.
- Optimization loops (prompt evolution) run as a long-running job with max iterations, max candidates per iteration, a token budget, a held-out split, and cooperative cancellation.
