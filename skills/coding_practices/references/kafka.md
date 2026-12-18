# Kafka

All Kafka code lives in `adapters/kafka/`. Clients are built from a broker profile in settings (`local`, `eventhubs`, `kafka`), so the same code runs against either platform.

## Who produces

- Domain events are produced only by the outbox relay. Use cases never call a producer.
- The relay uses the synchronous `confluent_kafka.Producer` run off the event loop (executor thread with a `poll()` loop). The async batched produce path does not carry per-message headers, and the retry and dead-letter flow relies on headers, so one producer style is used everywhere.
- The only other producers are the retry/dead-letter publisher inside the consumer framework.

## Producer settings

```
enable.idempotence=true        # forces acks=all and safe retries
acks=all
allow.auto.create.topics=false
client.id=<service>-<instance>
compression.type=gzip          # only codec Event Hubs supports
delivery.timeout.ms=<explicit>
```

- `produce()` only enqueues. Delivery callbacks fire from `poll()`, so the relay must poll continuously.
- Mark an outbox row sent only when its delivery report shows success.
- Handle `BufferError` (local queue full) by polling and retrying, not by dropping.
- `flush()` at shutdown only, never per message.

## Consumer settings

```
group.id=<service>.<purpose>            # never shared between services
enable.auto.commit=true
enable.auto.offset.store=false          # store offsets only after processing succeeds
auto.offset.reset=earliest              # pipeline workers; UI gateway uses latest
partition.assignment.strategy=cooperative-sticky
max.poll.interval.ms=<explicit>
```

- Call `store_offsets()` only after the MongoDB state-plus-outbox write commits, or after the message has been handed to a retry or dead-letter topic. Never for work that is neither done nor parked.
- Commits happen on the auto-commit timer, plus a final synchronous commit on partition revoke and shutdown. Never commit per message (Event Hubs throttles commits to 2 per second per partition).
- Always call `close()`.
- Keep polling during long work: dispatch to a bounded pool, `pause()` partitions at the concurrency limit, `resume()` when capacity frees. Exceeding `max.poll.interval.ms` gets the consumer evicted and the work redelivered.
- When processing a partition in parallel, store only the highest contiguous completed offset.
- Kafka transactions do not make MongoDB writes exactly-once. The guarantee here is at-least-once plus idempotent handlers.

## Handler contract

```python
async def handle(event: CloudEvent, ctx: HandlerContext) -> Ack | Retry | DeadLetter: ...
```

- A handler: clears context variables, binds the correlation id from the envelope, deduplicates, authorizes scope, calls one use case, returns an outcome. No SDK imports.
- Deduplicate with `processed_events` under a unique `(consumer_group, event_id)` index written in the same transaction as the state change, or with a sequence-guarded conditional update.
- Apply only monotonic transitions; a late or replayed event must not move state backwards.
- Do not trust ids in the payload for authorization: reload the resource and verify tenant and product line.

## Retries and dead letters

- Classify first. Deserialization or schema failure -> dead-letter immediately with original bytes and headers. `PermanentError` -> dead-letter. `TransientError` -> retry.
- A few quick in-place attempts are done by the adapter retry policy, not by the handler loop. After that, publish to a delayed retry topic and move on, so one bad message does not block its partition.
- Topics, owned by the consuming service: `<consumer-group>.retry.<delay>` (for example `30s`, `5m`, `30m`) and `<consumer-group>.dlq`.
- Retry headers: `x-original-topic`, `x-original-partition`, `x-original-offset`, `x-attempt`, `x-error-class`, `x-not-before`.
- Retry topics lose ordering; this is why handlers must be idempotent and monotonic.
- When the LLM is rate limited, pause consumption and back off instead of flooding retry topics.
- Provide tooling to list, inspect, replay and purge dead letters, with an audit record for each replay. Each dead-lettered message is logged at ERROR.

## Event design

- Envelope: CloudEvents 1.0 in structured mode (all metadata in the value, including the correlation id).
  - `id`: generated when the outbox row is written
  - `source`: `/services/<service>`
  - `type`: `com.<org>.extraction.<entity>.<past-tense-verb>.v<major>`
  - `subject`: `jobs/<id>` or `submissions/<id>/documents/<id>`
  - extensions: `tenantid`, `productlineid`, `correlationid`, `causationid`, `sequence`
- Key by job or submission id so one aggregate's events stay ordered in one partition.
- Events are thin: ids, new status, timestamps, counts, blob references. Never document bytes, OCR text, prompts or extracted values. Large payloads use claim check: write to Blob first, publish the reference only after the write succeeds, and never put a SAS token in an event.
- Keep events small; Event Hubs caps them at 1 MB and CloudEvents intermediaries need only forward 64 KiB.
- Topic names: `<domain>.<entity>.<event>.v1`.
- Schema changes are backward compatible: add optional fields with defaults, upgrade consumers before producers. A breaking change means a new `v<major>` type and topic.
- Event models are Pydantic classes in `application/events/`, with a contract test that old sample payloads still parse.

## Event Hubs profile

Applies only when the broker is the Azure Event Hubs Kafka endpoint.

- Not Apache Kafka: transactions are preview on higher tiers only; gzip only; no built-in dead-letter queue.
- Client settings: `request.timeout.ms=60000`, `socket.keepalive.enable=true`, `metadata.max.age.ms=180000`, `session.timeout.ms=30000`.
- Auth: `security.protocol=SASL_SSL`, `sasl.mechanism=OAUTHBEARER` with Microsoft Entra ID; grant Data Sender and Data Receiver roles at the narrowest scope. No SAS keys.
- Consumer groups are capped per namespace; keep UI gateway instance ids stable.

## Testing

- Integration tests use a real broker in a container, pinned to an explicit image.
- Required cases: duplicate delivery is a no-op; poison message reaches the dead-letter topic with headers; transient failure lands in the retry topic; offsets are not stored for failed work; rebalance during processing does not lose or double-apply an event.
