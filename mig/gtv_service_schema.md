# GT Validator: inputs, outputs and service design (v3)

**Audience:** the coding agent that will build the GT validator backend.

**What this document covers.** Only the GT validator:
- **Inputs:** what it reads from the collections and blobs you already have, and the request a person sends.
- **Processing:** runs, the slot pool, the work queue and the agentic loop.
- **Outputs:** the collections the validator owns, the fields it writes onto your existing collections, the blobs it writes, the API responses and live updates.
- **Human-in-the-loop (HITL):** a person's decision on each flagged value, written back as a GT update.

**What it doesn't cover.** Workspaces, users, memberships, ontology, knowledge nodes, submissions, documents, GT values and GT history are **already defined in your schema**. This document doesn't redefine them. Section 3 lists only the fields of those collections the validator reads. Section 4.2 lists the fields it adds or writes there. The optimizer, Kafka and the UI are also out of scope.

**Goal for the build:**
1. load mock data into your existing collections;
2. start a validation run;
3. watch it go through the slot pool with live updates;
4. decide the flagged values.

---

## Contents

0. Decisions
1. Architecture
2. Conventions
3. Inputs
4. Outputs
5. State machines
6. Run lifecycle and the slot pool
7. Workers and the agentic loop
8. HITL: review decisions (GT updates)
9. Live updates
10. HTTP API
11. LLM rate limiter and configuration
12. Local setup, mock data and the fake validator
13. Acceptance checklist
14. Open questions (with the default to build)

---

## 0. Decisions

| # | Decision |
|---|---|
| D1 | **No Kafka, no outbox, no summarizer.** Work is handed out through `validation_tasks`. Live updates come from one MongoDB change stream in the API. Run counts are computed when requested. |
| D2 | **Slot pool.** A run has at most `slotLimit` submissions active at once (default 5), in the order the person selected them. When one finishes, the next waiting one starts in the same transaction. A **workspace cap** (default 10) limits active submissions across all runs in a workspace. |
| D3 | Within an active submission, field checks run in parallel, limited only by the shared LLM rate limiter. |
| D4 | Every agent stage is checkpointed. A retry resumes at the first unfinished stage. |
| D5 | Results are write-once. The only later change is `resolution`, set once by a review decision. |
| D6 | **Inputs are pinned when a submission becomes active:** GT revision, GT values, document versions, ontology version, knowledge nodes and validator config. While active, the submission's GT, documents and classifications are read-only (contract C1). They stay editable while it is waiting. |
| D7 | Starting a run for a submission that has open reviews is refused by default. |
| D8 | Files stay in Azure Blob. The validator stores and reads only blob references. No SAS token or key is stored. |
| D9 | Review decisions: `use_agent`, `keep_mine` (reason required), `another_value` (value and evidence required), `cannot_settle` (reason required). Each one writes a GT history event. |
| D10 | Lease times are set and compared with the database clock (`$$NOW`). |
| D11 | **All reads of existing collections go through one adapter module, `gtv.inputs`.** If your field names differ from the names in section 3, only that module changes. |

---

## 1. Architecture

### 1.1 Processes

| Process | Count | Does |
|---|---|---|
| **api** (FastAPI) | 2+ | Validation endpoints, review decisions, document read links, live updates (SSE) |
| **validation-worker** | N, autoscaled on queued tasks | Claims `validation_tasks` and runs prepare, field and finalize tasks |
| **sweeper** | 1–2 (safe to run several) | Every 60 s: reclaims expired leases, fills empty slots, creates missing finalize tasks, completes runs, fixes counter drift, refreshes config stats |

### 1.2 Stack

- Python 3.12, FastAPI, motor (async MongoDB), pydantic v2.
- `azure-storage-blob` (aio) with `azure-identity` (`DefaultAzureCredential`).
- `python-ulid`, `tiktoken`, `structlog`, OpenTelemetry.
- **MongoDB 7.0+ as a replica set.** Transactions and change streams are required.
- Azurite for blob in local dev.
- Redis for the production rate limiter.

### 1.3 Inputs → processing → outputs

```
INPUTS (read)                               PROCESSING                       OUTPUTS (write)
request: submissionIds[], fieldCodes?  ─┐
workspaces (settings, current versions) │   eligibility                      validation_runs
memberships (role)                      ├─▶ run + items (line) ──admit──▶    validation_run_items
ontology_versions (field cards)         │   prepare (context)                validation_tasks
knowledge_nodes (approved)              │   field tasks (agentic loop)       validation_results (+citations, trace ref)
validator_configs (validator-owned)     │   settle                           blob: context, traces, stage checkpoints
submissions (gt status, revision)       │   finalize (slot release)          submissions.validation.*
submission_documents (blob, layout)     │                                    gt_values.review / lastResultId / validatedRevision
gt_values (value, state, evidence)      │                                    gt_value_events (validator rows)
blob: originals, layouts               ─┘                                    knowledge_nodes (proposals only)
                                                                             workspaces.validation.activeCount
HITL: review decision ────────────────────▶ one transaction ──────────────▶ gt_values, gt_value_events,
                                                                             validation_results.resolution, submissions
```

---

## 2. Conventions

- **IDs** for validator-owned documents: `vc_` (config), `vr_` (run), `vri_` (run item), `vt_` (task), `vres_` (result), each followed by a ULID.
- Every validator document carries `workspaceId` and `tenantId`. `workspaceId` is the first key of every compound index.
- Write concern `majority`, read concern `majority`. Transactions use read concern `snapshot` through `session.with_transaction` (it retries transient errors and write conflicts). No network calls (blob, LLM) inside a transaction.
- **Shared shapes.** The validator relies on the shared shapes you already use. It needs these properties:

| Shape | Properties the validator relies on |
|---|---|
| **TypedValue** | `kind` (the field's `dataType`), `value`, `display`, `normKey`, `raw` |
| **Evidence** | `documentId`, `docTypeCode`, `page`, `quote`, `label`, `span`, `bbox`, `located` |
| **BlobRef** | `container`, `path`, `versionId`, `sha256`, `sizeBytes`, `contentType` |

- **Value logic.** The validator uses your shared `values` module: `parse(raw, field)`, `normalize(value, field)` and `matches(a, b, field)`, which applies `matchRule`. If that module doesn't exist yet, build it as part of this work, because the validator's checks depend on it.
- **`located`** is always computed by code: true when the quote is found, ignoring whitespace, in that page's parsed text. Never trust an LLM's claim that a quote is present.

```python
async def in_txn(client, fn):
    async with await client.start_session() as s:
        return await s.with_transaction(
            fn, read_concern=ReadConcern("snapshot"),
            write_concern=WriteConcern("majority"), read_preference=ReadPreference.PRIMARY)
```

---

## 3. Inputs

### 3.1 The request

A person starts validation from the Workbench:

| Input | Type | Rules |
|---|---|---|
| `submissionIds[]` | string[] | 1 to `maxSubmissionsPerRun`. **Order matters:** it becomes the order of the line. Duplicates are removed, keeping the first. |
| `fieldCodes[]` | string[], optional | Default: every active field of the approved ontology version |
| `supersedeOpenReviews` | bool, optional | Default false. Owners only. |
| `kind` | `batch` \| `field_recheck` | A field recheck takes `submissionId` and `fieldCode` instead of the arrays |
| header `Idempotency-Key` | string | The same key from the same user returns the same run |

### 3.2 What is read from existing collections

These are **read-only** for the validator, except the fields listed in 4.2. Implement all of these reads in `gtv.inputs` (D11).

| Collection | Fields read | Used for |
|---|---|---|
| `workspaces` | `_id`, `tenantId`, `status`, `current.ontologyVersion`, `settings.validation` (4.2) | scope, pins, slot settings |
| `memberships` | `workspaceId`, `userId`, `role`, `status` | access: viewer reads; editor starts runs, cancels own runs and decides reviews; owner also cancels any run and supersedes reviews |
| `ontology_versions` | `version`, `status` (must be `approved`), `docTypes[].{code, name, order, status}`, `fields[].{code, displayName, dataType, valueShape, required, description, format, matchRule, sources[].{docTypeCode, priority}, aliases, exclusions, status}` | the field card for each check; document order for the context; source priority for checks |
| `knowledge_nodes` | `_id`, `fieldCode`, `kind`, `text`, `status` (only `approved`) | guidance in the field card; node IDs are pinned per run |
| `submissions` | `_id`, `ref`, `name`, `ownerId`, `gt.status`, `gt.ontologyVersion`, `gt.revision`, plus `validation.*` (owned by the validator, 4.2) | eligibility and pinning |
| `submission_documents` | `_id`, `submissionId`, `status`, `fileName`, `order`, `sha256`, `blob` (BlobRef), `parse.status`, `parse.layout` (BlobRef), `classification.status`, `classification.docTypeCode` | eligibility, pinning, building the context, read links for citations |
| `gt_values` | `submissionId`, `fieldCode`, `state` (`draft`, `confirmed` or `not_present`), `value` (TypedValue), `evidence[]`, `rev`, plus `review` (written by the validator, 4.2) | what is being checked |

### 3.3 What is read from blob

| Blob | Referenced by | Read by | Check |
|---|---|---|---|
| Document layout (Document Intelligence output): `{pages: [{page, lines: [{text, span, bbox}]}]}` | `submission_documents.parse.layout` | prepare | download at the pinned `versionId`; the sha256 must match (otherwise `blob_integrity`, not retried) |
| Original file | `submission_documents.blob` | the API's read-link endpoint only | none: a short-lived link is issued |
| Prompts | `validator_configs.prompts.*` | field tasks | pinned by the config version |

### 3.4 Eligibility (computed from the inputs)

Checked when the estimate is requested, when the run starts, and again when a waiting submission is admitted.

| Check | Reason code if it fails |
|---|---|
| `gt.status == "approved"` | `not_approved` |
| `gt.ontologyVersion == workspaces.current.ontologyVersion` (or the run's pinned version, at admission) | `ontology_mismatch` |
| at least one active document | `no_documents` |
| every active document has `parse.status == "ready"` | `parse_not_ready` |
| every active document has `classification.status == "confirmed"` | `unclassified_documents` |
| no `gt_values` with `state == "draft"` for the run's fields | `draft_values` |
| no `gt_values` with `review.status == "open"` (unless superseding) | `open_reviews` |
| not waiting or active in another run | `already_queued` |

### 3.5 Pinned inputs (frozen when a submission becomes active)

Stored on the run item (`pinned`) and copied onto each result (`pins`). Together they make every result reproducible.

| Pin | Source | Where it's stored |
|---|---|---|
| ontology version | `workspaces.current.ontologyVersion` at run start | `validation_runs.pins` |
| validator config version | the active `validator_configs` (frozen on first use) | `validation_runs.pins` |
| knowledge node IDs per field | approved `knowledge_nodes` at run start | `validation_runs.pins` |
| GT revision | `submissions.gt.revision` at admission | `validation_run_items.pinned` |
| GT snapshot hash | sha256 of the sorted `(fieldCode, state, value.normKey)` list at admission | `validation_run_items.pinned` |
| each GT value's `rev` | `gt_values.rev` at intake | `validation_results.pins.gtValueRev` |
| documents | `{documentId, docTypeCode, sha256, blobVersionId, layout}` at admission | `validation_run_items.pinned` |
| model versions | the response's model version for each stage | `validation_results.pins.modelVersions` |

### 3.6 Contracts the existing services must keep

| # | Contract | Why |
|---|---|---|
| C1 | While `submissions.validation.lockedForRun` is true, refuse GT edits, document upload or removal, and reclassification (409 `locked_for_run`). | Pinned inputs stay true (D6) |
| C2 | Every accepted GT edit increments `submissions.gt.revision` and `gt_values.rev`. If the submission was validated, add the field to `validation.changedFieldCodes` and set `validation.status = "changed"`. | Staleness detection, and "changed since validation" |
| C3 | Approved ontology versions are never changed in place. | Runs pin a version |
| C4 | Approved knowledge nodes are never edited in place (retire one and add another). | Runs pin node IDs |
| C5 | Each document's layout is in blob, and `parse.status` becomes `ready` only once the layout is written. | Prepare depends on it |

---

## 4. Outputs

### 4.1 Validator-owned collections (5)

#### 4.1.1 `validator_configs`

Everything that decides how the agent behaves. It is frozen the first time a run uses it; editing it creates version N+1.

```json
{ "_id": "vc_…", "workspaceId": "ws_…", "tenantId": "…", "version": 1,
  "status": "active", "frozen": true,
  "mode": "llm",
  "pipelineVersion": "gtv-agent 1.4.0",
  "models": {
    "validator":  {"deployment": "gpt-4.1-validator", "modelVersion": "2025-04-14", "temperature": 0, "seed": 7, "maxOutputTokens": 2000},
    "challenger": {"deployment": "gpt-4.1-validator", "modelVersion": "2025-04-14", "temperature": 0, "seed": 7, "maxOutputTokens": 1500} },
  "prompts": { "validator": "BlobRef", "challenger": "BlobRef", "defend": "BlobRef" },
  "decision": { "settleMinConfidence": 0.85, "challengeBelowConfidence": 0.95, "maxChallengeTurns": 3,
                "criticalChecks": ["quote_located", "format_valid"] },
  "limits": { "stageTimeoutSec": 180, "maxAttempts": 3 },
  "stats": { "avgSecondsPerField": 48, "avgSecondsPerSubmission": 210, "avgTokensPerField": 18500, "samples": 812 },
  "createdAt": "…", "createdBy": "u_pk" }
```

- `mode` is `llm`, or `fake` for local runs (section 12.3).
- `stats` is the only field changed on a frozen config; the sweeper updates it.

Indexes: `{workspaceId:1, version:1}` unique; `{workspaceId:1}` unique, partial `{status: "active"}`.

#### 4.1.2 `validation_runs`

| Field | Notes |
|---|---|
| `_id`, `workspaceId`, `tenantId` | |
| `ref` | e.g. `VR-0118`, from `workspaces.seq.validationRun` |
| `kind` | `batch` \| `field_recheck` |
| `startedBy`, `startedAt`, `idempotencyKey` | |
| `pins` | `{ontologyVersion, validatorConfigVersion, knowledgeNodeIds: {fieldCode: [ids]}}` |
| `fieldCodes[]` | |
| `status` | `running` \| `cancelling` \| `completed` \| `completed_with_failures` \| `cancelled` |
| `slotLimit` | |
| `activeCount` | this run's active items |
| `waitingSince` | `queuedAt` of its oldest waiting item, or null |
| `estimate` | `{minutes, tokens, costUsd}` |
| `usage` | `{tokensIn, tokensOut, costUsd}`, added at each finalize |
| `countsAtEnd` | written at completion. Live counts are computed (10.2). |
| `cancelRequested`, `cancelledBy`, `cancelledAt`, `completedAt` | |

Indexes: `{workspaceId:1, startedAt:-1}`; `{workspaceId:1, status:1, waitingSince:1}`; `{workspaceId:1, ref:1}` unique; `{workspaceId:1, startedBy:1, idempotencyKey:1}` unique, partial `{idempotencyKey: {$exists: true}}`.

#### 4.1.3 `validation_run_items`

One per submission in a run. These are the places in line in the slot pool.

| Field | Notes |
|---|---|
| `_id`, `workspaceId`, `tenantId`, `runId`, `submissionId`, `submissionRef` | |
| `seq` | position in line, in selection order |
| `status` | `waiting` \| `active` \| `done` \| `failed` \| `skipped` \| `cancelled` |
| `open` | `true` while `waiting` or `active`; **unset** otherwise |
| `prevValidationStatus` | restored on cancel or skip |
| `skipReason` | eligibility reason code (3.4) |
| `retryOf` | the failed item this one retries |
| `pinned` | `{gtRevision, gtSnapshotHash, documents: [...]}` (3.5) |
| `context` | `{mode: shared\|per_field, ref: BlobRef, tokens}` |
| `fieldsTotal`, `fieldsDone`, `fieldsFailed`, `fieldsCancelled`, `settled`, `flagged` | per-item counters |
| `prepareFailed` | bool |
| `usage` | summed at finalize |
| `queuedAt`, `admittedAt`, `finishedAt` | |

Indexes:
- `{workspaceId:1, submissionId:1}` unique, partial `{open: true}`: a submission can be waiting or active in only one run;
- `{runId:1, status:1, seq:1}`;
- `{workspaceId:1, status:1}`.

#### 4.1.4 `validation_tasks`

The work queue.

| Field | Notes |
|---|---|
| `_id`, `workspaceId`, `tenantId`, `runId`, `runItemId`, `submissionId` | |
| `kind` | `prepare` \| `field` \| `finalize` |
| `fieldCode` | field tasks only |
| `taskKey` | `"{runItemId}:prepare"`, `"{runItemId}:field:{code}"` or `"{runItemId}:finalize"`; unique |
| `priority` | 0 = recheck, 1 = finalize, 2 = field, 3 = prepare. Lower is claimed first. |
| `status` | `queued` \| `running` \| `done` \| `failed` \| `cancelled` |
| `availableAt`, `enqueuedAt` | |
| `attempts`, `maxAttempts` | |
| `lease` | `{token, workerId, until}`; `until` is set from `$$NOW` |
| `stages` | `{name: {status, output? (≤16 KB), outputRef?, tokensIn, tokensOut, ms, at}}`, the checkpoints |
| `lastError` | `{class, message, attempt, at}` |
| `resultId`, `startedAt`, `finishedAt` | |

Indexes: `{taskKey:1}` unique; `{status:1, availableAt:1, priority:1, enqueuedAt:1}`; `{status:1, "lease.until":1}`; `{runItemId:1, kind:1, status:1}`.

#### 4.1.5 `validation_results`: the main output

One per run × submission × field. Write-once, except `resolution`.

| Field | Notes |
|---|---|
| `_id`, `workspaceId`, `tenantId`, `runId`, `runItemId`, `taskId`, `submissionId`, `fieldCode` | |
| `pins` | `{gtRevision, gtValueRev, ontologyVersion, validatorConfigVersion, knowledgeNodeIds[], modelVersions}` |
| `gtState`, `gtValue` | the GT as it was checked |
| `verdict` | `CORRECT` \| `CORRECT_DIFFERENT_LOCATION` \| `NOT_CORRECT` |
| `settlement` | `SETTLED_GT_CONFIRMED` \| `NEEDS_HUMAN_REVIEW` |
| `agentValue` | TypedValue, or null meaning "not in the documents" |
| `confidence` | 0–1 |
| `checks[]` | `{code, passed, detail}` |
| `citations[]` | Evidence + `{n, role: supports_gt\|supports_agent\|contradicts\|lookalike, valueNormKey}`, at most 12 |
| `alternatives[]` | at most 3: `{value: TypedValue, citationNs[], why}` |
| `challenge` | `{ran, turns, outcome: upheld\|overturned\|inconclusive, raised[]}` |
| `summary` | at most 200 characters, for the UI |
| `trace` | `{ref: BlobRef, steps: [{stage, ms, tokensIn, tokensOut, calls}], reasoningSummary (≤500 characters)}` |
| `knowledgeProposalIds[]` | |
| `stale` | guard |
| `usage` | `{tokensIn, tokensOut, costUsd, ms}` |
| `resolution` | null, or `{decision, reasonCode, decidedBy, decidedAt, newNormKey}`, written once |
| `createdAt` | |

Indexes: `{runId:1, submissionId:1, fieldCode:1}` unique; `{workspaceId:1, submissionId:1, fieldCode:1, createdAt:-1}`; `{workspaceId:1, settlement:1}`; `{workspaceId:1, "citations.documentId":1}`.

**Example**

```json
{ "_id": "vres_01JFS…", "runId": "vr_…", "submissionId": "sub_…", "fieldCode": "total_incurred_losses",
  "gtState": "confirmed", "gtValue": {"kind": "currency", "display": "$1,036,200", "normKey": "USD:1036200.00", "…": "…"},
  "verdict": "NOT_CORRECT", "settlement": "NEEDS_HUMAN_REVIEW",
  "agentValue": {"kind": "currency", "display": "$1,284,600", "normKey": "USD:1284600.00", "…": "…"},
  "confidence": 0.74,
  "checks": [ {"code": "quote_located", "passed": true}, {"code": "format_valid", "passed": true},
              {"code": "source_priority", "passed": true}, {"code": "gt_agrees", "passed": false} ],
  "citations": [
    {"n": 1, "role": "supports_gt", "documentId": "doc_A", "docTypeCode": "loss_run", "page": 3,
     "quote": "Total incurred  $1,036,200", "located": true, "valueNormKey": "USD:1036200.00"},
    {"n": 2, "role": "supports_agent", "documentId": "doc_B", "docTypeCode": "loss_run", "page": 2,
     "quote": "Total incurred  $248,400", "located": true, "valueNormKey": "USD:1284600.00"} ],
  "challenge": {"ran": true, "turns": 2, "outcome": "upheld", "raised": ["C3"]},
  "summary": "A second loss run adds $248,400; the agents total $1,284,600.",
  "trace": {"ref": {"container": "validation-traces", "path": "…/total_incurred_losses.jsonl.gz", "…": "…"},
            "steps": [{"stage": "validator", "ms": 5210, "tokensIn": 12034, "tokensOut": 611, "calls": 1}],
            "reasoningSummary": "…"},
  "resolution": null }
```

### 4.2 Fields the validator writes on existing collections

Add these to your existing models. The validator is their **only writer**, except where noted.

| Collection | Field | Written when |
|---|---|---|
| `workspaces` | `settings.validation` `{slotLimit: 5, workspaceCap: 10, maxSubmissionsPerRun: 50, contextMaxTokens: 120000}` | written by the workspace service or seed; read by the validator |
| `workspaces` | `validation.activeCount` | admission and finalize only |
| `workspaces` | `seq.validationRun` | run start (`$inc`) |
| `submissions` | `validation.status` (`never`, `waiting`, `active`, `review`, `done`, `failed`, `changed`) | queue, admit, finalize, review decision. The submission service may set `changed` (C2). |
| `submissions` | `validation.runId`, `validation.runItemId` | queue, admit |
| `submissions` | `validation.lockedForRun` | admit (true), finalize (false) |
| `submissions` | `validation.lastValidatedRevision`, `validation.lastCompletedAt` | finalize, review decision |
| `submissions` | `validation.inReviewFieldCodes[]` | finalize, review decision |
| `submissions` | `validation.changedFieldCodes[]` | review decision. The submission service may add to it (C2). |
| `gt_values` | `review` `{status: open\|resolved\|superseded, runId, resultId, agentValue, openedAt, decision, reasonCode, note, decidedBy, decidedAt}` | result written (open), review decision (resolved), supersede |
| `gt_values` | `lastResultId`, `validatedRevision` | result written, review decision |
| `gt_values` | `excludedFromScoring` | `cannot_settle` decision |
| `gt_values` | `value`, `state`, `evidence`, `source`, `rev` | **only** in a review decision (section 8) |
| `gt_value_events` | new rows with `action` `validated`, `review_opened`, `review_decided` or `review_superseded`, plus `runId`, `resultId`, `decision`, `reasonCode`, `note`, `before`, `after`, `gtRevision` | result written, review decision, supersede |
| `knowledge_nodes` | new rows with `status: "proposed"`, `contentHash`, `sourceResultIds[]`, `proposedBy: "svc:validator"` | result written. The validator never changes a node that isn't `proposed`. |

Indexes to add on existing collections:
- `gt_values`: `{workspaceId:1, "review.status":1}`;
- `submissions`: `{workspaceId:1, "validation.status":1}`;
- `knowledge_nodes`: `{workspaceId:1, fieldCode:1, contentHash:1}` unique;
- `gt_value_events`: `{workspaceId:1, runId:1}`.

### 4.3 Blob outputs

| Container | Path | Holds | Lifecycle |
|---|---|---|---|
| `derived` | `{tenantId}/{workspaceId}/{submissionId}/context/{runItemId}.json` | the context built by prepare | cool tier after 30 days |
| `validation-traces` | `{tenantId}/{workspaceId}/{runId}/{submissionId}/{fieldCode}.jsonl.gz` | the full trace | write-once; cool tier after 90 days |
| `validation-stages` | `{tenantId}/{workspaceId}/{runId}/{taskId}/{stage}.json` | stage checkpoints larger than 16 KB | delete 30 days after the run |

**Traces** are JSONL, one line per LLM call, check or challenge turn:
```json
{"t":"…","stage":"validator","type":"llm_call","deployment":"…","modelVersion":"…","messages":[…],"response":{…},"tokensIn":12034,"tokensOut":611,"ms":5210}
{"t":"…","stage":"code_checks","type":"check","code":"quote_located","passed":false,"detail":"not found on page 3"}
{"t":"…","stage":"challenger","type":"turn","n":1,"challenge":"C5","claim":"…","response":"…"}
```
During a task, write them to an append blob, flushing after each stage. At the end, compress them to the final path and delete the append blob.

**Access:**
- Workers use managed identity: read on `submissions` and `derived`, write on `validation-traces`, `validation-stages` and the context prefix.
- The browser gets only short-lived user-delegation SAS links (read only, that one blob version, 5 minutes) from `GET /api/documents/{id}/content` and `GET …/validation-results/{id}/trace`.

### 4.4 API and live-update outputs

See 10.2 (run view), 10.3 (submission validation view), 10.4 (result view) and section 9 (live update hints).

---

## 5. State machines

**Run item**
```
waiting ─admit─▶ active ─finalize─▶ done | failed | cancelled
waiting ─not eligible at admission─▶ skipped ;  waiting ─run cancelled─▶ cancelled
```
`open: true` exactly while the item is `waiting` or `active`.

**Task**
```
queued ─claim─▶ running ─ok─▶ done
running ─retryable, attempts < max─▶ queued (back-off) ;  running ─otherwise─▶ failed
running ─lease expired─▶ queued, or failed if out of attempts ;  queued|running ─run cancelling─▶ cancelled
```

**Run**
```
running ─nothing waiting or active─▶ completed | completed_with_failures
running ─cancel─▶ cancelling ─nothing active─▶ cancelled
```

**Submission `validation.status`**
```
never|done|changed|failed ─queued─▶ waiting ─admitted─▶ active
active ─finalize─▶ done | review | failed | (cancelled → prevValidationStatus)
review ─last decision─▶ done | changed ;  waiting ─skipped or cancelled─▶ prevValidationStatus
```

**GT value review**
```
(none) ─flagged result─▶ open ─decision─▶ resolved ;  open ─supersede─▶ superseded
```

---

## 6. Run lifecycle and the slot pool

### 6.1 Estimate: `POST /api/workspaces/{ws}/validation-runs/estimate`

Input `{submissionIds[], fieldCodes?}`:

```json
{ "eligible": ["sub_…"], "ineligible": [{"submissionId":"sub_…","ref":"SUB-1050","reason":"open_reviews"}],
  "fields": 17, "checks": 136, "slotLimit": 5,
  "aheadOfYou": { "activeSubmissions": 7, "waitingSubmissions": 4 },
  "estimate": { "minutes": 38, "tokens": 2516000, "costUsd": 9.40 } }
```

How the estimate is worked out:
- `parallel = min(slotLimit, workspaceCap)`;
- `minutes = ceil((ahead + eligible) / parallel) × stats.avgSecondsPerSubmission / 60`;
- `tokens = checks × stats.avgTokensPerField`.

### 6.2 Start a run: `POST /api/workspaces/{ws}/validation-runs`

```python
async def start_run(ws, user, ids, field_codes, supersede, idem_key):
    if run := await find_run_by_idem(ws, user, idem_key): return 200, run_view(run)
    require_role(ws, user, {"owner"} if supersede else {"editor", "owner"})
    onto = await inputs.approved_ontology(ws)
    fields = field_codes or [f.code for f in onto.fields if f.status == "active"]
    elig = await inputs.check_eligibility(ws, ids, onto.version, supersede)        # 3.4
    if elig.ineligible: raise 409 {"code": "ineligible", "ineligible": elig.ineligible}
    cfg = await active_validator_config(ws)
    pins = {ontologyVersion: onto.version, validatorConfigVersion: cfg.version,
            knowledgeNodeIds: await inputs.approved_node_ids(ws, fields)}

    async def txn(s):
        seq = await inc(ws._id, "seq.validationRun", s)
        run = new_run(ws, user, pins, fields, ref=f"VR-{seq:04d}",
                      slotLimit=ws.settings.validation.slotLimit, idempotencyKey=idem_key)
        await db.validation_runs.insert_one(run, session=s)
        subs = await inputs.load_submissions(elig.eligible, s)
        items = [new_item(run, sub, seq=i + 1, prev=sub.validation.status) for i, sub in enumerate(subs)]
        await db.validation_run_items.insert_many(items, session=s)        # partial unique index
        await db.submissions.update_many({_id: {$in: elig.eligible}},
            {$set: {"validation.status": "waiting", "validation.runId": run._id}}, session=s)
        if supersede: await supersede_open_reviews(elig.eligible, run._id, s)
        await db.validator_configs.update_one({_id: cfg._id}, {$set: {frozen: True}}, session=s)
        await db.validation_runs.update_one({_id: run._id}, {$set: {waitingSince: items[0].queuedAt}}, session=s)
        await admit(ws._id, run._id, s)                                    # 6.3
        return run

    try: run = await in_txn(client, txn)
    except DuplicateKeyError as e:
        if "idempotencyKey" in str(e): return 200, run_view(await find_run_by_idem(ws, user, idem_key))
        raise 409 {"code": "already_queued"}
    return 201, run_view(run)
```

`supersede_open_reviews` sets `review.status = "superseded"` on each open review and inserts a `review_superseded` event for it.

### 6.3 Admission: filling slots

`admit(ws_id, run_id, s)` always runs inside a transaction. It's called when a run starts, after a finalize, after a skip, after a cancel, and by the sweeper. It fills the given run first, then other running runs that have waiting items, longest waiting first, while workspace capacity is left.

```python
async def admit(ws_id, run_id, s):
    ws = await db.workspaces.find_one({_id: ws_id}, {"validation": 1, "settings.validation": 1}, session=s)
    cap, active_ws = ws.settings.validation.workspaceCap, ws.validation.activeCount
    candidates = ([await db.validation_runs.find_one({_id: run_id}, session=s)] if run_id else []) + \
        await db.validation_runs.find({workspaceId: ws_id, status: "running", kind: "batch",
             cancelRequested: {$ne: True}, waitingSince: {$ne: None}, _id: {$ne: run_id}},
             session=s).sort("waitingSince", 1).limit(20).to_list(None)

    for run in candidates:
        if not run or run.status != "running" or run.get("cancelRequested"): continue
        bypass = run.kind == "field_recheck"
        while run.activeCount < run.slotLimit and (bypass or active_ws < cap):
            item = await db.validation_run_items.find_one({runId: run._id, status: "waiting"},
                                                          sort=[("seq", 1)], session=s)
            if not item: break
            sub = await inputs.submission(item.submissionId, s)
            if reason := await inputs.eligibility_reason(sub, run, s, ignore_item=item._id):
                await skip_item(item, sub, reason, s); continue
            pinned = await inputs.build_pins(sub, s)                       # 3.5
            await db.validation_run_items.update_one({_id: item._id, status: "waiting"},
                {$set: {status: "active", pinned: pinned, admittedAt: now()}}, session=s)
            await db.submissions.update_one({_id: sub._id}, {$set: {"validation.status": "active",
                "validation.runItemId": item._id, "validation.lockedForRun": True}}, session=s)
            await db.validation_tasks.insert_one(new_task(item, "prepare", priority=0 if bypass else 3), session=s)
            await db.validation_runs.update_one({_id: run._id}, {$inc: {activeCount: 1}}, session=s)
            run.activeCount += 1
            if not bypass:
                await db.workspaces.update_one({_id: ws_id}, {$inc: {"validation.activeCount": 1}}, session=s)
                active_ws += 1
        await refresh_waiting_since(run._id, s)
```

**Why it's safe.** Concurrent finalizes in one workspace all write `workspaces.validation.activeCount` and the run document. Write conflicts force a retry with fresh data, so neither the run limit nor the workspace cap can be exceeded, and a freed slot is never left empty.

### 6.4 Cancel: `POST …/validation-runs/{runId}/cancel`

Allowed for the editor who started the run, or an owner. In one transaction:
1. Run: `status: "cancelling"`, `cancelRequested: true`.
2. Waiting items: `cancelled`, `open` unset, submission status restored.
3. Queued tasks of active items: `cancelled`, with `$inc fieldsCancelled` on their items. A cancelled prepare sets `fieldsTotal = 0`.
4. Create finalize for every active item that is now complete (7.7).

Running tasks stop at the next stage boundary (7.2) and count as cancelled. Finalize sets the item to `cancelled` and keeps the results written so far. The run becomes `cancelled` when `activeCount` reaches 0.

### 6.5 Retry failed: `POST …/validation-runs/{runId}/retry-failed`

Only after the run has completed. In one transaction: for each failed item, insert a new waiting item at the end of the line (`retryOf` set), set the run back to `running`, and call `admit`. The new item's prepare creates field tasks only for fields that don't already have a non-stale result in this run.

### 6.6 Field recheck

`POST …/validation-runs` with `{kind: "field_recheck", submissionId, fieldCode}` creates a one-item, one-field run:
- `slotLimit` 1;
- task priority 0;
- **bypasses the workspace cap**.

Used after `another_value`. Eligibility as in 3.4, except `open_reviews` applies only to the target field.

---

## 7. Workers and the agentic loop

### 7.1 Claim, lease, fence

Each worker process runs `WORKER_CONCURRENCY` coroutines (default 8).

```python
LEASE_MS = 120_000

async def claim(worker_id):
    token = str(ULID())
    return await db.validation_tasks.find_one_and_update(
        {"status": "queued", "availableAt": {"$lte": utcnow()}},
        [{"$set": {"status": "running", "startedAt": {"$ifNull": ["$startedAt", "$$NOW"]},
                   "attempts": {"$add": ["$attempts", 1]},
                   "lease": {"token": token, "workerId": worker_id, "until": {"$add": ["$$NOW", LEASE_MS]}}}}],
        sort=[("priority", 1), ("enqueuedAt", 1)], return_document=ReturnDocument.AFTER)

async def heartbeat(task):                    # every LEASE_MS / 4
    r = await db.validation_tasks.update_one(
        {"_id": task._id, "status": "running", "lease.token": task.lease.token},
        [{"$set": {"lease.until": {"$add": ["$$NOW", LEASE_MS]}}}])
    if r.matched_count == 0: task.lost = True

async def fence(task, s):                     # first statement of every completion transaction
    r = await db.validation_tasks.update_one(
        {"_id": task._id, "status": "running", "lease.token": task.lease.token},
        {"$set": {"fencedAt": utcnow()}}, session=s)
    if r.matched_count == 0: raise LeaseLost()
```

**Error classes and retries**

| Class | Retry? |
|---|---|
| `rate_limited` | yes, without using an attempt |
| `llm_timeout`, `llm_5xx`, `stage_timeout`, `blob_unavailable`, `mongo_transient` | yes |
| `schema_error` | once more, then fail |
| `blob_integrity`, `parse_not_ready`, `config_missing`, `bad_input`, `value_parse_error` | no |

- **Back-off:** `min(30 s × 2^(attempts − 1), 10 min) ± 20 %`.
- **A failed prepare** sets `prepareFailed: true` and `fieldsTotal = 0`, then creates finalize, which ends the item as `failed`.
- **Finalize** retries without limit (back-off capped at 10 minutes), with an alert after 3 attempts.

### 7.2 Between stages

- If `task.lost` is set, raise `LeaseLost` and write nothing more.
- If `cancelRequested` is set on the run (cached for 5 s), stop and cancel the task.
- Each stage runs under `asyncio.wait_for(stageTimeoutSec)`.

### 7.3 Prepare task

1. For each pinned document, download its layout at the pinned version and verify the sha256.
2. Build the context. Order documents by the ontology's doc type `order`, then `fileName`. For each page, keep its text plus lines with spans and boxes.
3. Count tokens:
   - **At or under `contextMaxTokens`:** `mode: shared`. Every field gets the same context, which makes Azure OpenAI prompt caching possible (it needs at least 1,024 identical leading tokens).
   - **Over the budget:** `mode: per_field`. Each field gets only the documents of its `sources`, in priority order, cut at the budget.
4. Upload the context blob (4.3).
5. In one transaction:
   - `fence`;
   - set the item's `context` and `fieldsTotal`;
   - insert one field task per field (priority 2, or 0 for a recheck), using upsert by `taskKey`;
   - mark the task done.

```json
{ "runItemId": "vri_…", "mode": "shared", "tokens": 41230,
  "documents": [ { "documentId": "doc_…", "docTypeCode": "acord_125", "fileName": "ACORD125.pdf",
    "pages": [ { "page": 1, "text": "…", "lines": [ {"text": "FEIN: 84-2917753", "span": {…}, "bbox": {…}} ] } ] } ] }
```

### 7.4 Field task stages

Each stage writes a fenced checkpoint to `stages.{name}`. Outputs over 16 KB go to the `validation-stages` container. A retry loads finished stages and skips them.

| Stage | Reads | Produces | LLM |
|---|---|---|---|
| `intake` | context; field card from the pinned ontology; pinned knowledge nodes; the GT value (its `rev` and the submission's `gt.revision` must match the pins, otherwise `stale`) | `{fieldCard, nodes, gtState, gtValue, gtValueRev, truncated}` | no |
| `validator` | intake | `{verdict, agentValueRaw, citations[], alternatives[], selfConfidence, reasoning, knowledgeProposals[]}` | yes |
| `code_checks` | validator + context | `{checks[], citations with located}` | no |
| `decision` | validator + checks | `{confidence, needsChallenge}` | optional (Decision Model) |
| `challenger` | everything above; only if `needsChallenge` or the verdict isn't `CORRECT` | `{ran, turns[], outcome, raised[]}` | yes, up to `maxChallengeTurns` |
| `settle` | everything above | `{verdict, settlement, agentValue, confidence, summary}` | no |

**Code checks**

| Check | Passes when |
|---|---|
| `quote_located` | every `supports_*` citation's quote is found on its page |
| `format_valid` | the agent value parses for the field's `dataType` and `format` |
| `source_priority` | the supporting citation is from the highest-priority source present. Not critical; feeds the decision. |
| `period_matches` | for period fields: dates and amounts fall within the policy period |
| `gt_agrees` | `matches(gtValue, agentValue, field)` |

**Decision.** The Decision Model's confidence. Without one, use a rule: start from self-confidence, subtract 0.1 for each failed non-critical check, and cap at 0.7 when no citation is located. `needsChallenge = confidence < challengeBelowConfidence or verdict != "CORRECT"`.

**Settle** (code):

```python
def settle(v, checks, decision, challenge, cfg):
    verdict = v.verdict
    if challenge.ran and challenge.outcome == "overturned":
        verdict = "NOT_CORRECT" if verdict != "NOT_CORRECT" else "CORRECT"
    critical_failed = any(not c.passed for c in checks if c.code in cfg.decision.criticalChecks)
    if (verdict in ("CORRECT", "CORRECT_DIFFERENT_LOCATION") and not critical_failed
            and decision.confidence >= cfg.decision.settleMinConfidence
            and (not challenge.ran or challenge.outcome == "upheld")):
        return verdict, "SETTLED_GT_CONFIRMED"
    return verdict, "NEEDS_HUMAN_REVIEW"
```

**`not_present` handling:**
- GT `not_present` and nothing found: `CORRECT`, `agentValue: null`.
- GT `not_present` and a value found: `NOT_CORRECT` with that value.
- GT `confirmed` and nothing found: `NOT_CORRECT`, `agentValue: null`.

### 7.5 Structured LLM output

Both schemas use `strict: true` and `additionalProperties: false`, and list every property as required.

**Validator stage:**

```json
{ "type": "object", "additionalProperties": false,
  "required": ["verdict","agent_value","citations","alternatives","self_confidence","reasoning","knowledge_proposals"],
  "properties": {
    "verdict": {"enum": ["CORRECT","CORRECT_DIFFERENT_LOCATION","NOT_CORRECT"]},
    "agent_value": {"type": ["string","null"]},
    "citations": {"type": "array", "maxItems": 8, "items": {"type": "object", "additionalProperties": false,
      "required": ["document_id","page","quote","label","role"],
      "properties": {"document_id": {"type": "string"}, "page": {"type": "integer"},
        "quote": {"type": "string", "maxLength": 300}, "label": {"type": ["string","null"]},
        "role": {"enum": ["supports_gt","supports_agent","contradicts","lookalike"]}}}},
    "alternatives": {"type": "array", "maxItems": 3, "items": {"type": "object", "additionalProperties": false,
      "required": ["value","why"], "properties": {"value": {"type": "string"}, "why": {"type": "string", "maxLength": 300}}}},
    "self_confidence": {"type": "number", "minimum": 0, "maximum": 1},
    "reasoning": {"type": "string", "maxLength": 1500},
    "knowledge_proposals": {"type": "array", "maxItems": 2, "items": {"type": "object", "additionalProperties": false,
      "required": ["kind","text"], "properties": {"kind": {"enum": ["learning","alias","exclusion","source_rule"]},
        "text": {"type": "string", "maxLength": 500}}}} } }
```

**Challenger turn:** `{challenge_code: "C1".."C9", claim, defended, outcome: upheld|overturned|inconclusive, reasoning}`.

Validate with pydantic. Drop any citation whose `document_id` isn't in the context, and log the drop in the trace.

Every LLM call:
1. goes through the rate limiter (11.1);
2. appends a trace line;
3. records its model version.

### 7.6 Writing the output (one transaction)

The trace blob is uploaded first. If the transaction fails, the same path is overwritten on retry.

```python
async def write_result(task, item, run, out, s):
    await fence(task, s)
    sub = await inputs.submission_gt(item.submissionId, s)                   # gt.revision
    gv = await inputs.gt_value(item.submissionId, task.fieldCode, s)
    stale = sub.gt.revision != item.pinned.gtRevision or gv.rev != out.intake.gtValueRev
    result = build_result(task, item, run, out, stale)
    ins = await db.validation_results.update_one(
        {runId: run._id, submissionId: item.submissionId, fieldCode: task.fieldCode},
        {$setOnInsert: result}, upsert=True, session=s)
    if ins.upserted_id is not None:                                          # first successful write
        flagged = result.settlement == "NEEDS_HUMAN_REVIEW" and not stale
        if flagged:
            await db.gt_values.update_one({_id: gv._id, rev: gv.rev}, {
                $set: {review: {status: "open", runId: run._id, resultId: result._id,
                                agentValue: result.agentValue, openedAt: now()}, lastResultId: result._id},
                $inc: {rev: 1}}, session=s)
            await insert_event(s, gv, "review_opened", run._id, result._id)
        elif not stale:
            await db.gt_values.update_one({_id: gv._id}, {$set: {lastResultId: result._id,
                                           validatedRevision: item.pinned.gtRevision}}, session=s)
            await insert_event(s, gv, "validated", run._id, result._id)
        if ids := await upsert_proposals(out.validator.knowledgeProposals, result, s):
            await db.validation_results.update_one({_id: result._id}, {$set: {knowledgeProposalIds: ids}}, session=s)
        inc = {fieldsFailed: 1} if stale else {fieldsDone: 1, "settled" if not flagged else "flagged": 1}
        await db.validation_run_items.update_one({_id: item._id}, {$inc: inc}, session=s)
    await db.validation_tasks.update_one({_id: task._id, "lease.token": task.lease.token},
        {$set: {status: "done", finishedAt: now(), resultId: result._id}, $unset: {lease: ""}}, session=s)
    await create_finalize_if_last(item._id, s)
```

**Upserting proposals:**

```python
db.knowledge_nodes.update_one(
    {workspaceId, fieldCode, contentHash},
    {$setOnInsert: {_id: new_kn_id(), kind, text, status: "proposed", proposedBy: "svc:validator", proposedAt: now()},
     $addToSet: {sourceResultIds: resultId}},
    upsert=True)
```

Never change a node whose status isn't `proposed`. If the hash matches an approved or rejected node, skip the proposal.

### 7.7 Detecting the last field

```python
async def create_finalize_if_last(item_id, s):
    item = await db.validation_run_items.find_one({_id: item_id}, session=s)
    if item.fieldsDone + item.fieldsFailed + item.fieldsCancelled >= item.fieldsTotal:
        await db.validation_tasks.update_one({taskKey: f"{item_id}:finalize"},
            {$setOnInsert: new_task(item, "finalize", priority=1)}, upsert=True, session=s)
```

This is correct because each completing transaction has already done `$inc` on the same item. Concurrent completions conflict, one retries, and the retry sees the final counts. `fail_task` for a field task does `$inc fieldsFailed` and then calls this same function.

### 7.8 Finalize (one transaction)

```python
async def finalize(task, s):
    await fence(task, s)
    item = await db.validation_run_items.find_one({_id: task.runItemId}, session=s)
    if item.status != "active": return await mark_task_done(task, s)
    run = await db.validation_runs.find_one({_id: item.runId}, session=s)
    open_fields = await db.gt_values.distinct("fieldCode",
        {workspaceId: ws, submissionId: item.submissionId, "review.status": "open"}, session=s)
    usage = await sum_result_usage(item._id, s)
    status = ("cancelled" if run.cancelRequested and item.fieldsCancelled > 0
              else "failed" if item.get("prepareFailed") or item.fieldsFailed > 0 else "done")
    sub_status = {"cancelled": item.prevValidationStatus, "failed": "failed",
                  "done": "review" if open_fields else "done"}[status]
    sub_set = {"validation.status": sub_status, "validation.lockedForRun": False,
               "validation.inReviewFieldCodes": open_fields, "validation.lastCompletedAt": now()}
    if status == "done" and not open_fields:
        sub_set |= {"validation.lastValidatedRevision": item.pinned.gtRevision, "validation.changedFieldCodes": []}
    await db.submissions.update_one({_id: item.submissionId}, {$set: sub_set}, session=s)
    await db.validation_run_items.update_one({_id: item._id},
        {$set: {status: status, finishedAt: now(), usage: usage}, $unset: {open: ""}}, session=s)
    await db.validation_runs.update_one({_id: run._id}, {$inc: {activeCount: -1,
        "usage.tokensIn": usage.tokensIn, "usage.tokensOut": usage.tokensOut, "usage.costUsd": usage.costUsd}}, session=s)
    if run.kind == "batch":
        await db.workspaces.update_one({_id: ws}, {$inc: {"validation.activeCount": -1}}, session=s)
    await mark_task_done(task, s)
    await admit(ws, run._id, s)
    await complete_run_if_finished(run._id, s)
```

`complete_run_if_finished`: if no item is waiting or active:
- set status to `cancelled`, `completed_with_failures` or `completed`;
- set `completedAt`;
- set `countsAtEnd` from an aggregation over the items.

### 7.9 Sweeper (every 60 s; several may run)

1. **Expired leases.** For `{status: "running", $expr: {$lt: ["$lease.until", "$$NOW"]}}`: requeue (filtered on the old token), or fail if out of attempts.
2. **Empty slots.** For running batch runs with `activeCount < slotLimit` and `waitingSince` set: `admit` in a transaction.
3. **Missing finalize.** For complete active items: `create_finalize_if_last`.
4. **Missing prepare.** For active items without a prepare task or context: insert the prepare task (upsert by `taskKey`).
5. **Counter drift.** Recompute run and workspace `activeCount` from active items; repair with a conditional `$set` and log a warning.
6. **Finished runs.** `complete_run_if_finished` for running and cancelling runs.
7. **Stats.** Hourly: refresh `validator_configs.stats` from the last 500 finished field tasks.

---

## 8. HITL: review decisions (GT updates)

This is the last step of the validator flow: a person settles each value the validator flagged.

### 8.1 What the reviewer is given (inputs to the decision)

From `GET …/validation-results/{resultId}` (10.4):
- their GT value and its evidence;
- the agent's value;
- the citations for each, with `located`;
- the confidence, the checks and the challenge outcome;
- the alternatives (look-alikes);
- the summary;
- the reasoning summary, with the full trace available on request.

### 8.2 Endpoint

`POST /api/workspaces/{ws}/submissions/{subId}/fields/{fieldCode}/review-decision`

```json
{ "decision": "use_agent | keep_mine | another_value | cannot_settle",
  "reasonCode": "lookalike | priority | period | other | missing_document | conflicting_documents",
  "note": "…",
  "value": { "raw": "$1,284,600" },
  "evidence": [ { "documentId": "doc_…", "page": 3, "quote": "…", "label": "…" } ],
  "expectedRev": 4 }
```

**Validation** (422 if broken):

| Decision | Requires |
|---|---|
| `keep_mine` | `reasonCode` in `lookalike`, `priority`, `period`, `other` |
| `cannot_settle` | `reasonCode` in `missing_document`, `conflicting_documents`, `other` |
| `other` (either) | a `note` |
| `another_value` | a `value` that parses, and evidence. `located` is computed against the pinned layout; if none is located, 422 `evidence_not_found`. |
| `use_agent` | at least one located `supports_agent` citation, or `agentValue` is null |

**Refused with 409** when the submission is `lockedForRun`, there's no open review on the value, or `expectedRev` doesn't match.

### 8.3 One transaction: the GT update

Read the submission first. Let `newRev = gt.revision + 1`.

1. **Update `gt_values`**, filtered on `rev == expectedRev` and `review.status == "open"`:

| Decision | `state` | `value` and `evidence` | `source` | `validatedRevision` |
|---|---|---|---|---|
| `use_agent` (agent value present) | confirmed | the agent value; evidence from up to 5 located `supports_agent` citations | `{kind: agent_accepted, resultId}` | `newRev` |
| `use_agent` (agent value null) | not_present | null, [] | `{kind: agent_accepted, resultId}` | `newRev` |
| `keep_mine` | unchanged | unchanged | unchanged | `newRev` |
| `another_value` | confirmed | parsed value; given evidence | `{kind: person}` | unchanged |
| `cannot_settle` | unchanged | unchanged | unchanged | unchanged; set `excludedFromScoring: true` |

   For every decision, also set `review.status = "resolved"`, the decision, reason, note, `decidedBy` and `decidedAt`, and do `rev + 1`.

2. **Insert a `gt_value_events` row:** `action: "review_decided"`, before and after `{state, normKey, display}`, decision, reason, note, `runId`, `resultId`, `gtRevision: newRev`.

3. **Write the resolution once:** `validation_results.update_one({_id: resultId, resolution: null}, {$set: {resolution: {decision, reasonCode, decidedBy, decidedAt, newNormKey}}})`.

4. **Update `submissions`:**
   - `gt.revision = newRev`;
   - remove the field from `validation.inReviewFieldCodes`;
   - for `another_value`, add it to `validation.changedFieldCodes`;
   - when `inReviewFieldCodes` becomes empty: status `changed` if `changedFieldCodes` isn't empty, otherwise `done` with `lastValidatedRevision = newRev`.

**Response:** the updated GT value, the submission's validation block, and the result's resolution.

**After `another_value`,** the UI offers "Recheck this field", which starts a field recheck (6.6).

---

## 9. Live updates

`GET /api/workspaces/{ws}/events` returns `text/event-stream`.

### Server (each API instance)

- **One change stream** over `validation_runs`, `validation_run_items`, `validation_results`, `gt_values` (changes to `review`, `value` or `lastResultId` only) and `submissions` (changes to `validation.*` only). Use `full_document="updateLookup"` and a `$project` that keeps only IDs, `workspaceId`, `runId`, `submissionId`, `fieldCode` and statuses.
- **Registry** `{workspaceId: set of queues}`. Membership is checked when a client connects and every 5 minutes.
- **Batching.** Hints are collected per workspace for 1 s, de-duplicated, and sent as one event.
- **Heartbeat.** `: ping` every 15 s.
- **`resync`** is sent on every connect and reconnect, and whenever the change stream is reopened.

### Event

```
event: hints
data: {"hints":[{"type":"run","runId":"vr_…","status":"running"},
                {"type":"item","runId":"vr_…","submissionId":"sub_…","status":"active"},
                {"type":"result","runId":"vr_…","submissionId":"sub_…","fieldCode":"fein"},
                {"type":"gt_value","submissionId":"sub_…","fieldCode":"fein"},
                {"type":"submission","submissionId":"sub_…","status":"review"}]}
```

Hints never contain values.

### Client

| Hint | The client re-fetches |
|---|---|
| `run` or `item` | the run view |
| `result` | that row |
| `gt_value` or `submission` | the submission validation view |
| `resync` | everything on screen |

Use a cookie or `@microsoft/fetch-event-source` for auth. After three failed reconnects in a row, fall back to polling every 15 s.

---

## 10. HTTP API

All routes are under `/api` and check membership. Errors are `{"error": {"code", "message", "details"}}`.

### 10.1 Routes

| Method | Path | Purpose | Role |
|---|---|---|---|
| POST | `/workspaces/{ws}/validation-runs/estimate` | 6.1 | viewer |
| POST | `/workspaces/{ws}/validation-runs` | batch (6.2) or field recheck (6.6) | editor |
| GET | `/workspaces/{ws}/validation-runs?status=&cursor=` | list runs | viewer |
| GET | `/workspaces/{ws}/validation-runs/{run}` | run view (10.2) | viewer |
| POST | `/workspaces/{ws}/validation-runs/{run}/cancel` | 6.4 | starter or owner |
| POST | `/workspaces/{ws}/validation-runs/{run}/retry-failed` | 6.5 | editor |
| GET | `/workspaces/{ws}/validation-runs/{run}/items/{item}/results` | field results of one submission (no citations) | viewer |
| GET | `/workspaces/{ws}/validation-results/{result}` | result view (10.4) | viewer |
| GET | `/workspaces/{ws}/validation-results/{result}/trace` | `{url, expiresAt}` | editor |
| GET | `/workspaces/{ws}/submissions/{sub}/validation` | submission validation view (10.3) | viewer |
| POST | `/workspaces/{ws}/submissions/{sub}/fields/{code}/review-decision` | section 8 | editor |
| GET | `/documents/{doc}/content?page=` | `{url, expiresAt}` | viewer |
| GET | `/workspaces/{ws}/events` | SSE | viewer |

### 10.2 Run view

```json
{ "run": { "id": "vr_…", "ref": "VR-0118", "kind": "batch", "status": "running", "startedBy": "u_pk",
           "slotLimit": 5, "activeCount": 5, "usage": {…}, "estimate": {…} },
  "counts": { "items": 8, "waiting": 3, "active": 5, "done": 0, "failed": 0, "skipped": 0, "cancelled": 0,
              "fieldsTotal": 85, "fieldsDone": 41, "fieldsFailed": 0, "settled": 37, "flagged": 4 },
  "items": [ { "id": "vri_…", "seq": 1, "ref": "SUB-1041", "name": "Acme Logistics", "status": "active",
               "fieldsTotal": 17, "fieldsDone": 12, "flagged": 0, "positionInLine": null },
             { "seq": 6, "ref": "SUB-1046", "status": "waiting", "positionInLine": 1 } ],
  "etaMinutes": 22 }
```

- `counts` comes from one `$group` over the items.
- `positionInLine` is the number of waiting items with a lower `seq`, plus 1.
- `etaMinutes` uses the average item duration in this run so far, or `stats` before any item finishes.

### 10.3 Submission validation view

The submission's `validation` block, plus one row per field:

| Part | Contents |
|---|---|
| GT | state, display |
| latest result | verdict, settlement, confidence, summary, agent value display |
| review | status and decision |
| citations | count of located citations, by role |

### 10.4 Result view

The full `validation_results` document (4.1.5), plus document names for the citations and the pinned GT value's evidence. The trace blob isn't included; use `/trace`.

---

## 11. LLM rate limiter and configuration

### 11.1 Rate limiter

```python
class RateLimiter(Protocol):
    async def acquire(self, deployment: str, est_tokens: int) -> Permit: ...
    async def settle(self, permit: Permit, actual_tokens: int) -> None: ...
```

- Limits come from configuration, `{deployment: {tpm, rpm}}`, set to 80 % of the Azure quota.
- **Production:** Redis, with a 60-second sliding window of one-second buckets, checked and added atomically by a Lua script.
- **Dev:** an in-process `asyncio` limiter.
- **Token estimate:** prompt tokens (`tiktoken`) plus `maxOutputTokens`; `settle` corrects the difference.
- **A 429 anyway:** honour `Retry-After`, then raise `rate_limited`.

### 11.2 Configuration

| Variable | Default |
|---|---|
| `GTV_ENV` | `dev` (enables `/dev` routes, `Bearer dev:{userId}` auth and account-key SAS) |
| `MONGO_URI` | `mongodb://localhost:27017/?replicaSet=rs0` |
| `MONGO_DB` | `gtv` |
| `AZURE_STORAGE_CONNECTION_STRING` / `BLOB_ACCOUNT_URL` | Azurite |
| `TASK_LEASE_SECONDS` | 120 |
| `TASK_MAX_ATTEMPTS` | 3 |
| `WORKER_CONCURRENCY` | 8 |
| `SWEEPER_INTERVAL_SECONDS` | 60 |
| `SSE_COALESCE_SECONDS` | 1 |
| `SSE_HEARTBEAT_SECONDS` | 15 |
| `LLM_LIMITS` | `{"gpt-4.1-validator": {"tpm": 400000, "rpm": 2400}}` |
| `REDIS_URL` | unset, meaning in-process |
| `FAKE_STAGE_SECONDS` | 1.5 |
| `FAKE_SCENARIO_PATH` | `seed/scenario.yaml` |

Per-workspace values (`slotLimit`, `workspaceCap`, `maxSubmissionsPerRun`, `contextMaxTokens`) come from `workspaces.settings.validation`.

Startup runs `ensure_indexes()` for the indexes in 4.1 and 4.2, and `ensure_containers()` for the containers in 4.3.

---

## 12. Local setup, mock data and the fake validator

### 12.1 Containers and commands

```yaml
services:
  mongo:
    image: mongo:7.0
    command: ["--replSet", "rs0", "--bind_ip_all"]
    ports: ["27017:27017"]
    healthcheck:
      test: ["CMD", "mongosh", "--quiet", "--eval",
             "try { rs.status().ok } catch (e) { rs.initiate({_id:'rs0',members:[{_id:0,host:'localhost:27017'}]}).ok }"]
      interval: 5s
      retries: 20
  azurite:
    image: mcr.microsoft.com/azure-storage/azurite
    command: ["azurite-blob", "--blobHost", "0.0.0.0", "--loose"]
    ports: ["10000:10000"]
```

```bash
docker compose up -d
python -m gtv.tools.seed --reset
python -m gtv.api & python -m gtv.worker --id w1 & python -m gtv.worker --id w2 & python -m gtv.sweeper &
curl -X POST localhost:8080/api/workspaces/$WS/validation-runs -H 'Authorization: Bearer dev:u_pk' \
  -H 'Idempotency-Key: demo-1' -H 'Content-Type: application/json' -d '{"submissionIds":[…8 IDs…]}'
curl -N localhost:8080/api/workspaces/$WS/events -H 'Authorization: Bearer dev:u_pk'
```

If Azurite returns no blob `versionId`, store null, read the latest version, and log this once. Keep the sha256 checks on.

### 12.2 Seed (`gtv/tools/seed.py --reset`)

The seed writes **your existing collections through your existing models**, filling at least the input fields in 3.2. It also writes the validator's own config. It's deterministic (seeded ULIDs, fixed timestamps).

**Existing collections (inputs)**

| Collection | Mock data |
|---|---|
| `users` | `u_pk` Priya Kumar, `u_jm` Jordan Mills, `u_rs` Rina Shah |
| `workspaces` | "Commercial auto", tenantId `us.commercial-auto.middle-market`, `current.ontologyVersion: 1`, `settings.validation: {slotLimit: 5, workspaceCap: 10, maxSubmissionsPerRun: 50, contextMaxTokens: 120000}`, `validation.activeCount: 0`, `seq.validationRun: 113` |
| `memberships` | `u_pk` owner, `u_jm` editor, `u_rs` viewer |
| `ontology_versions` | v1, approved and frozen: 7 doc types and 17 fields (tables below) |
| `knowledge_nodes` | 3 approved and 1 proposed (below) |
| `submissions` | 10 (below), `gt.status: approved` except SUB-1049 |
| `submission_documents` | 7 per submission (8 for SUB-1044), `parse.status: ready`, `classification.status: confirmed` |
| `gt_values` | 17 per submission, all confirmed, except `radius_of_operation` (`not_present`) on SUB-1046 |
| `gt_value_events` | one `created` event per value |

**Validator-owned**

| Collection | Mock data |
|---|---|
| `validator_configs` | v1, `mode: "fake"`, `frozen: false`, placeholder prompt blobs, `stats` as in 4.1.1 |
| `validation_runs`, items, results | one completed run `VR-0113` for SUB-1050 only. One of its 17 results is flagged and the open review on SUB-1050 `fein` points at it, so the review view has data. |

**Document types**, in order: `broker_email`, `acord_125`, `acord_127`, `vehicle_schedule`, `driver_list`, `loss_run`, `prior_policy_dec`.

**Fields:**

| code | dataType | sources (priority order) | matchRule |
|---|---|---|---|
| `insured_name` | text | acord_125, broker_email | normalized |
| `fein` | identifier `^\d{9}$` | acord_125, prior_policy_dec | exact |
| `entity_type` | choice: llc, corporation, partnership, sole_prop | acord_125 | exact |
| `mailing_address` | address | acord_125 | normalized |
| `years_in_business` | integer | acord_125, broker_email | exact |
| `producer_name` | text | acord_125, broker_email | normalized |
| `producer_email` | email | broker_email, acord_125 | exact |
| `effective_date` | date | acord_125, broker_email | same_date |
| `expiration_date` | date | acord_125 | same_date |
| `requested_liability_limit` | currency USD | acord_127, broker_email | normalized |
| `prior_carrier` | text | prior_policy_dec, loss_run | normalized |
| `prior_premium` | currency USD | prior_policy_dec | tolerance, abs 1 |
| `vehicle_count` | integer | vehicle_schedule, acord_127 | exact |
| `driver_count` | integer | driver_list | exact |
| `radius_of_operation` | integer (optional) | acord_127 | exact |
| `total_incurred_losses` | currency USD | loss_run | tolerance, abs 1 |
| `claim_count` | integer | loss_run | exact |

**Knowledge nodes**

Approved:
- `total_incurred_losses`: "Add every loss run in the submission, not only the current carrier's."
- `total_incurred_losses`: "Count a claim listed by two carriers once."
- `fein`: "Use the FEIN on the ACORD 125 applicant block, not the producer's tax ID."

Proposed:
- `requested_liability_limit`: "If the broker email and ACORD 127 disagree, the email is usually the latest request."

**Submissions**

| ref | name | owner | notes |
|---|---|---|---|
| SUB-1041 | Acme Logistics | u_jm | eligible |
| SUB-1042 | Bayview Freight | u_pk | eligible |
| SUB-1043 | Cedar Ridge Haulers | u_jm | eligible |
| SUB-1044 | Granite Transport | u_jm | eligible; second `loss_run` from another carrier |
| SUB-1045 | Harbor Line Movers | u_pk | eligible |
| SUB-1046 | Ironwood Delivery | u_rs | eligible |
| SUB-1047 | Juniper Couriers | u_pk | eligible |
| SUB-1048 | Keystone Cartage | u_jm | eligible |
| SUB-1049 | Lakeside Paving | u_pk | `gt.status: complete` → `not_approved` |
| SUB-1050 | Atlas Movers | u_jm | open review on `fein` → `open_reviews` |

**GT values, two full examples.** The other submissions get values from `Faker`, seeded with their ref.

| field | SUB-1044 | SUB-1041 |
|---|---|---|
| insured_name | Granite Transport Holdings, LLC | Acme Logistics Inc. |
| fein | 84-2917735 | 47-1180322 |
| entity_type | llc | corporation |
| mailing_address | 410 Quarry Rd, Barre, VT 05641, US | 88 Harbor Blvd, Long Beach, CA 90802, US |
| years_in_business | 14 | 22 |
| producer_name | Dana Cho | Marcus Bell |
| producer_email | dana.cho@ridgelineib.com | mbell@marsh-example.com |
| effective_date | 2027-03-01 | 2027-02-15 |
| expiration_date | 2028-03-01 | 2028-02-15 |
| requested_liability_limit | $1,000,000 | $2,000,000 |
| prior_carrier | Progressive Commercial | Travelers |
| prior_premium | $184,300 | $412,950 |
| vehicle_count | 42 | 118 |
| driver_count | 47 | 131 |
| radius_of_operation | 300 | 500 |
| total_incurred_losses | $1,036,200 | $642,000 |
| claim_count | 9 | 6 |

**Blobs (inputs).** Each document gets:
- a placeholder PDF made with `reportlab`;
- a layout JSON in which each GT value appears as a line `"{label}: {display}"` on the right document's page, among 10–20 filler lines.

Planted look-alikes:
- SUB-1044's ACORD 125 shows "FEIN: 84-2917753" (the GT has the digits transposed) and a decoy "Producer tax ID: 47-5510023".
- SUB-1044's second loss run shows "Total incurred  $248,400".
- SUB-1042's broker email shows "Umbrella limit: $5,000,000".

### 12.3 Fake validator (`mode: "fake"`)

The fake replaces only the `validator` and `challenger` stages. Everything else runs for real: tasks, leases, checkpoints, code checks, decision, settle, outputs, reviews, traces, and rate-limiter calls with fake token counts.

For each field task it:
1. looks up the scenario case (default `confirm`);
2. sleeps `FAKE_STAGE_SECONDS` per LLM stage, ±30 %, plus any `slow`;
3. cites lines found in the context, by GT `display` (`supports_gt`) and by `agentDisplay` (`supports_agent`);
4. returns schema-valid output with fake usage.

```yaml
defaults: { outcome: confirm, self_confidence: 0.96 }
cases:
  - { sub: SUB-1044, field: fein, outcome: mismatch, agentDisplay: "84-2917753", self_confidence: 0.93, challenge: upheld }
  - { sub: SUB-1044, field: total_incurred_losses, outcome: mismatch, agentDisplay: "$1,284,600", self_confidence: 0.74,
      proposal: { kind: learning, text: "Check for loss runs from more than one carrier before totalling." } }
  - { sub: SUB-1042, field: requested_liability_limit, outcome: lookalike, agentDisplay: "$5,000,000", self_confidence: 0.81 }
  - { sub: SUB-1043, field: effective_date, outcome: different_location, self_confidence: 0.92 }
  - { sub: SUB-1045, field: claim_count, outcome: low_confidence, self_confidence: 0.62 }
  - { sub: SUB-1046, field: prior_premium, outcome: transient_error, times: 2 }
  - { sub: SUB-1047, field: vehicle_count, outcome: fatal_error }
  - { sub: SUB-1048, field: "*", outcome: confirm, slow: 6 }
```

**Expected end state** for SUB-1041 to SUB-1048 with two workers:

| Submissions | Final state |
|---|---|
| SUB-1041, 1043, 1046, 1048 | `done` (SUB-1046 after its retries) |
| SUB-1042 | `review`, 1 flagged |
| SUB-1044 | `review`, 2 flagged, plus 1 proposed knowledge node |
| SUB-1045 | `review`, 1 flagged |
| SUB-1047 | `failed` |

The run ends `completed_with_failures`.

Dev routes:
- `POST /dev/seed`;
- `POST /dev/scenario` (reload the scenario file);
- `POST /dev/workers/{id}/crash-next` (that worker exits during its next field task).

---

## 13. Acceptance checklist

Automate with pytest, a real MongoDB replica set, Azurite, and the fake validator with `FAKE_STAGE_SECONDS=0.05`.

**Inputs**
- [ ] The estimate returns `not_approved` for SUB-1049 and `open_reviews` for SUB-1050.
- [ ] All reads of existing collections go through `gtv.inputs`; no other module queries them.
- [ ] Pins on each result match the run, the item and the GT value at intake.
- [ ] An edit to a waiting submission is included in its pinned revision. An edit to an active submission is refused by the submission service (C1).

**Run start and slot pool**
- [ ] Ineligible → 409 with nothing written. The same idempotency key returns the same run. Two starts sharing a submission → one 201 and one 409.
- [ ] 8 submissions → 5 active and 3 waiting, in selection order. The run and workspace limits are never exceeded (sampled every 50 ms).
- [ ] A finishing item admits the next `seq` in the same transaction.
- [ ] With two runs in one workspace, freed slots go to the run waiting longest.
- [ ] A submission made ineligible while waiting is skipped, and the next one is admitted.
- [ ] A field recheck runs while the workspace is at its cap.

**Tasks**
- [ ] A crash mid-task resumes at the first unfinished stage. A worker with an expired lease can't write.
- [ ] Transient errors retry; `rate_limited` uses no attempt; a fatal error fails the field and the item and releases the slot.
- [ ] 17 fields finishing at once create exactly one finalize task.
- [ ] A context over budget uses `per_field` mode.
- [ ] The sweeper repairs `activeCount` and creates missing finalize tasks.

**Outputs**
- [ ] Every finished field has one result with citations, checks and a trace reference whose blob exists.
- [ ] Settled: a `validated` event, plus `validatedRevision` and `lastResultId`. Flagged: an open review with the agent value, plus a `review_opened` event.
- [ ] A quote not on its page has `located: false`, and a failed critical check forces review.
- [ ] A duplicate knowledge proposal is stored once, with both result IDs. An approved node is never changed.
- [ ] The run view's counts match the items. Run `usage` equals the sum of its results' usage.

**HITL**
- [ ] Each of the four decisions writes `gt_values`, `gt_value_events`, the result's `resolution` and the submission exactly as in 8.3.
- [ ] `use_agent` is refused without a located agent citation. A stale `expectedRev` returns 409. A missing reason or evidence returns 422.
- [ ] After the last decision, the submission is `done` or `changed` as specified.

**Cancel, retry and live updates**
- [ ] Cancel ends the run `cancelled`, keeps the written results, restores waiting submissions and unlocks active ones.
- [ ] Retry failed re-runs only the failed fields.
- [ ] SSE: `resync` on connect, hints during a run at most once per second, a heartbeat every 15 s, no values in hints, and 403 for non-members.

---

## 14. Open questions (with the default to build)

| Question | Default |
|---|---|
| Is `another_value` validated by the person's choice? | No. The field is marked changed, and a recheck is offered. |
| Who decides reviews? | Any editor or owner |
| Re-validating with open reviews | Refused; owners can supersede |
| `cannot_settle` | Excluded from scoring until new documents are added |
| Trace retention | 90 days hot, then cool tier |
| MongoDB hosting | Atlas on Azure. If Cosmos DB for MongoDB is required, confirm transactions, change streams with `updateLookup`, partial indexes and `$$NOW` in update pipelines on that tier first. |
