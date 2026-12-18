# MongoDB (Motor)

## Driver decision

The project uses **Motor** by team decision. Motor is deprecated in favour of PyMongo's async API and receives critical fixes only until 14 May 2027. Consequences for how you write code:

- Import `motor` only inside `adapters/mongo/`. Nothing else may import it.
- One `client_factory.py` builds the single `AsyncIOMotorClient` per process; `bootstrap.py` calls it once.
- Repositories expose domain-shaped methods and return domain objects or DTOs, never Motor cursors or raw documents.
- Do not add an ODM. Plain driver plus Pydantic models gives exact control of filters and update operators, which the concurrency rules need.
- Do not migrate drivers inside a feature change. When the migration happens it should touch only `adapters/mongo/`.

Motor reminders: `find()` returns a cursor without awaiting; use `async for` or `await cursor.to_list(length=N)` with an explicit bound; create the client inside the running event loop that will use it.

## Client settings

Set explicitly; defaults leave operations unbounded.

```python
AsyncIOMotorClient(
    uri,
    appname="extraction-platform-<api|worker>",
    timeoutMS=10_000,            # bounds the whole operation including pool checkout
    maxPoolSize=<task concurrency + change streams + headroom>,
    retryWrites=True,
    w="majority",
)
```

- Application concurrency against MongoDB must not exceed the pool size.
- The driver retries single-document writes, and a timed-out write may still have been applied, so every write must be safe to repeat.
- `update_many` is not retried by the driver.

## Concurrency: conditional writes

```python
result = await jobs.update_one(
    {"_id": job_id, "status": expected, "version": version, "tenant_id": scope.tenant_id},
    {"$set": {"status": new, "updated_at": now}, "$inc": {"version": 1}},
    session=session,
)
if result.matched_count == 0:
    raise ConcurrencyConflict(job_id)   # re-read and decide; never retry with a looser filter
```

- The filter states the expected current state. That is what makes a second concurrent writer match nothing.
- Use atomic operators (`$set`, `$inc`, `$push` with care). Never read, modify in Python, then replace the whole document.
- Claim work with `find_one_and_update` (see `async-jobs-and-ui.md`).
- Uniqueness (idempotency keys, one draft per config, one outbox row per event) is enforced by unique indexes, not by a check-then-insert.

## Transactions

```python
async with await client.start_session() as session:
    async def txn(s):
        await repo.transition(job_id, expected, new, session=s)
        await outbox.insert_one(event_doc, session=s)
    await session.with_transaction(txn)
```

- Require a replica set, including locally and in tests.
- The callback may run more than once; it must contain only database operations and no side effects.
- Keep them to the state write plus the outbox insert. Default lifetime is 60 seconds (30 on Azure DocumentDB) and lock waits are 5 ms; long transactions fail and block others.
- No concurrent operations on one session (no `gather` / `TaskGroup` inside a transaction).
- Never call Kafka, Blob, Document Intelligence or the LLM inside one.

## Outbox

Document shape (insert-only):

```
_id (event id), aggregatetype, aggregateid (Kafka key), type, payload (CloudEvent),
tenant_id, correlation_id, created_at, sent_at (set by relay)
```

- The use case adds events through `uow.outbox.add(event)`; the UoW inserts them in the same transaction as the state change.
- The relay is the only producer of domain events. It reads unsent rows in order, produces to Kafka, and marks a row sent only after the delivery report succeeds.
- Run a single active relay under a leader lease to preserve per-aggregate order.
- Default relay mechanism is a polling sweep on an indexed `sent_at: null` query; a change stream on outbox inserts may be added for latency, with the sweep kept as fallback (required on Azure DocumentDB, whose change-stream history is limited).
- Expire sent rows with a TTL index.
- Consumers must deduplicate; the relay can send a row twice.

## Schema

- Separate collections: `config_versions`, `jobs`, `job_status_history`, `documents`, `extracted_fields`, `ground_truth_labels`, `audit_events`, `outbox`, `processed_events`, `idempotency_keys`.
- No unbounded arrays inside a document (history, events, per-page results). Use a separate collection; the document limit is 16 MB and large arrays hurt index performance.
- Every document has `schema_version`, `tenant_id`, `product_line_id`, `created_at`, `updated_at`.
- Published config versions are immutable, unique on `(config_id, version)`; one draft enforced with a partial unique index.
- Files, OCR JSON and transcripts live in Blob; store URI, SHA-256 and size.

## Indexes and queries

- All indexes are declared in one `ensure_indexes()` routine run as a deploy step, not at request time.
- Compound index order follows Equality, Sort, Range.
- Every query used by the app has a supporting index; check with `explain` when adding one.
- Paginate by keyset (`_id` or `(created_at, _id)` greater than cursor), not `skip`.
- Always bound result sizes.
- On Azure DocumentDB, unique index builds block writes; add them in a maintenance step.

## Query safety

- Build filters only from validated, typed fields. Never pass a request body or user dict into a filter or update.
- Reject keys beginning with `$` or containing `.` in any user-supplied map that is stored.
- Do not use `$where` or server-side JavaScript.
- The tenant/product-line scope is a required parameter of every repository method and is always part of the filter.
