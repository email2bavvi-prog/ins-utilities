# LOB Self-Service Onboarding with GEPA Prompt Optimization_1

**Design specification for the coding agent**

| | |
|---|---|
| Version | 3.0 (one GEPA instance per field with a shared evaluation broker, stepped screen, no holdout, all records in MongoDB) |
| Status | Ready for planning. Items marked **[Open]** must be resolved before they are built. |
| Scope | Design time (portal, preparation, validation, optimizer) and how it uses the runtime extraction agent |
| Out of scope | Internals of the extraction agent (black box) |

### How to read this document

Every statement carries one of these labels when it matters:

- **[Decided]** The product owner stated it. Build it as written.
- **[Proposed]** It came out of design discussion. It is the default. Build it, but keep it easy to change.
- **[Open]** Not decided. Do not guess. Build around it behind an interface, or stop and ask.

Section 20 lists implementation choices that are intentionally left to you, the builder.

---

## Table of contents

1. Problem statement
2. Goal and success criteria
3. Scope: goals, non-goals, anti-goals
4. Constraints and decision log
5. The E2E story (plain language)
6. System overview and component map
7. Component contracts (inbound and outbound calls)
8. Technical flow, phase by phase
9. The extraction round trip (reusable building block)
10. GEPA strategy
11. Configuration (`.env`)
12. Identifiers and correlation
13. Kafka specification
14. Data stores
15. State machines
16. Failure handling
17. Observability
18. Preflight check and canary
19. Acceptance scenarios
20. Left to the builder
21. Open questions

---

## 1. Problem statement

Onboarding a new **line of business (LOB)** into submission extraction depends on engineers today. For each new LOB, someone must write and hand-tune an extraction prompt for every field, run it against sample submissions, inspect the errors, rewrite the prompt, and repeat. This is slow, it does not scale across many LOBs, and the result depends on the skill of the individual engineer.

The business users who know the LOB best (which documents arrive, what each field means, what the correct values are) cannot do this work themselves, because prompt tuning needs engineering skills.

Two more problems make it harder:

- **Submissions are large and varied.** A typical submission has several attachments: broker email, ACORD application, loss runs, financial statements, and others. Training data for one LOB is typically about **100 submissions**. It is not practical to send all of it to an LLM at once.
- **Document conversion is expensive.** Converting documents to markdown with Azure Document Intelligence (ADI) costs money per page. Repeating it on every tuning iteration multiplies that cost.

## 2. Goal and success criteria

**Goal [Decided]:** A business user onboards a new LOB end to end through a self-service portal, **without an engineer hand-tuning extraction prompts**. When the prompts reach the accuracy threshold, they are **frozen** and used by the runtime extraction agent for **QA testing**.

**Success criteria**

| # | Criterion | Measure |
|---|---|---|
| S1 | Every field reaches the threshold | Accuracy ≥ **95% per field on all N training submissions** (N varies by LOB) [Decided, configurable] |
| S2 | No engineer needed in the normal path | A business user goes from empty workspace to frozen prompts without engineering help |
| S3 | ADI runs once per document for the optimizer | 0 ADI calls by the optimizer after preparation |
| S4 | Scores are reproducible | Each field's reported score comes from one final run of its best prompt on all N submissions, with no cached answers. Business users test the prompts separately. [Decided] |
| S5 | Production is untouched | No call from any design-time component reaches a production resource |
| S6 | Full traceability | Every score traces back to run, iteration, submission, output JSON, and ground-truth value |
| S7 | **Fast** | Every step that can run in parallel does. Wall-clock time per iteration is dominated by extraction rounds, not by optimizer overhead. |
| S8 | **Low cost** | No repeated ADI work. No extraction run whose result is already known. Reflection and validation LLM calls reuse cached prompt prefixes. Cache hit rate is measured per run. |

**Design principle [Decided]:** the optimizer must reach the threshold (for example, 95% per field) as **fast** and as **cheaply** as possible. When two designs give the same accuracy, choose the one with fewer extraction runs, fewer uncached LLM tokens, and less wall-clock time.

## 3. Scope: goals, non-goals, anti-goals

**Goals**
- Self-service LOB setup: workspace, metadata, document types, fields. [Decided]
- Ground truth capture and AI-assisted validation, with human override. [Decided]
- Knowledge node per field. [Decided]
- Automatic per-field prompt optimization across all submissions, using GEPA. [Decided]
- Freeze of prompts for QA. [Decided]

**Non-goals**
- Changing the extraction agent, including its chunking, classification, or ADI usage. [Decided]
- Optimizing classification prompts. [Proposed]
- Automatic promotion to production. Freezing makes prompts available to QA only. A production release follows the normal release process. [Proposed]

**Anti-goals (a failure, even if everything "works")**
- Candidate prompts are visible to QA or to other non-prod users while a run is in progress. [Proposed]
- A reported score that was not measured on all N submissions with the final prompt. [Decided]
- Any optimizer output (prompt versions, reflections, scores, state) that exists only on local disk. [Decided]
- Any optimizer message, write, or read touches production Kafka, MongoDB, or Blob. [Proposed]
- Documents are silently truncated or chunked inside the optimizer. [Decided: full markdown is the default]

## 4. Constraints and decision log

| ID | Constraint / decision | Status |
|---|---|---|
| C1 | The extraction agent is a **black box**. No code change. It runs submissions in parallel. | Decided |
| C2 | The extraction agent works at **submission level**: one trigger gives one JSON with all field values. | Decided |
| C3 | The extraction agent reads **one prompt per field** from MongoDB at runtime. | Decided |
| C4 | The extraction agent finds documents in Blob by **submission ID**. | Decided |
| C5 | Raw documents are in **Azure Blob Storage**. | Decided |
| C6 | Messaging is **Confluent Kafka** with **Schema Registry**. | Decided |
| C7 | In production, the **intake service** triggers the extraction agent through Kafka. | Decided |
| C8 | The **optimizer** triggers the extraction agent through its **own** Kafka topic, separate from intake. | Decided |
| C9 | The optimizer runs **only in non-prod**. | Decided |
| C10 | ADI is called **once per document**, at preparation time. The optimizer reuses the markdown in every iteration. | Decided |
| C11 | The optimizer uses the **entire markdown** of each document by default. No chunking. Excerpt mode is available with a flag. | Decided |
| C12 | Training data is N submissions per LOB. N varies (100 is a typical example). | Decided |
| C13 | GEPA evaluates **minibatches** (subsets) per iteration, not all submissions. | Decided |
| C14 | Optimization is **per field**: one GEPA instance per field, running in parallel. | Decided |
| C15 | In each minibatch, all fields are evaluated **in parallel** in the same extraction run, and the submissions run in parallel. | Decided |
| C16 | Reflection and validation LLM calls use **Azure OpenAI (GPT-5.4)**. | Decided |
| C17 | All optimizer and validation LLM calls must be designed for **prompt caching**. The submission markdown is the main content to cache. | Decided |
| C18 | GEPA's built-in mechanisms are used as they are. Project code lives only in GEPA's extension points: adapter, acceptance criterion, stop callbacks, callbacks. | Decided |
| C19 | **No holdout.** All N submissions are used for training, and the 95% target is measured on all N. Business users test separately. | Decided |
| C20 | Accepted candidates pass a **stepped screen** at 25%, 50%, 75%, and 100% of N before they count. | Decided |
| C21 | **All** optimizer and GEPA output is persisted in MongoDB. Nothing is kept on local disk. | Decided |
| D1 | Non-prod extraction topology: one shared deployment, or a separate GEPA deployment | **Open** (Option B is assumed, see 6.3) |

## 5. The E2E story (plain language)

> Priya is an underwriting operations lead. She must onboard **Commercial Auto – Ontario**.

1. **She creates a workspace** for the LOB and enters its metadata: LOB, region, and others.
2. **She describes the documents** this LOB receives (broker email, ACORD 125/127, loss runs, financials), each with a short hint on how to recognize it.
3. **She describes the fields** to extract (`effective_date`, `insured_name`, `fleet_size`, …), each with a type, the documents it comes from, and a short hint.
4. **She uploads about 100 past submissions** and types the correct value for each field. In the background, every document is converted to markdown **once**.
5. **A validation agent double-checks her answers.** It flags values that look wrong. She corrects or confirms them. The agent also writes a short **knowledge node** per field, which explains where and how the field is usually found.
6. **The portal runs a preflight check**: are all answers validated, is every document converted, does every field have enough examples? When it passes, the **Optimize** button becomes active.
7. **She clicks Optimize.** The optimizer works field by field. It runs small batches of submissions through the real extraction agent, looks at the mistakes together with the full document text, rewrites each field's prompt, and keeps the changes that help.
8. **She watches progress** per field in the portal: current score, best score, and status.
9. **At the end**, each field's best prompt is run once more on all of her submissions. Fields at 95% or above show as **met**. Her team then tests the prompts separately.
10. **She freezes the prompts.** They become a new, versioned prompt set that the QA team uses through the normal intake flow.

No engineer touched a prompt.

## 6. System overview and component map

### 6.1 Components

| Component | Type | Role | Env |
|---|---|---|---|
| **Portal** | Web app + API | Business-user UI. Workspace setup, ground truth, validation review, Optimize, progress, freeze. | Non-prod |
| **Preparation Service** | Worker | Converts uploaded documents to markdown with ADI, once. Writes the document manifest. | Non-prod |
| **Validation Agent** | Worker + LLM | Validates ground truth. Generates knowledge nodes. | Non-prod |
| **Optimizer Service** | Worker + LLM | Runs one GEPA instance per field, in parallel, with the Evaluation Broker and the Reflection Gateway. Persists everything to MongoDB. | Non-prod only |
| **Evaluation Broker** | Part of the Optimizer Service | Merges extraction requests from all fields' GEPA instances into one trigger per submission. Owns the evaluation cache. | Non-prod only |
| **Reflection Gateway** | Part of the Optimizer Service | Sends every reflection call to Azure OpenAI. Builds the shared prefix once per minibatch, assigns cache keys and shards, warms the cache. | Non-prod only |
| **Extraction Agent (GEPA instance)** | Existing service, black box | Consumes triggers, extracts all fields of a submission, writes one JSON. | Non-prod |
| **Blob Event Bridge** | Azure Function | Turns `BlobCreated` events for output JSON into Kafka messages. | Non-prod |
| **Azure Document Intelligence (ADI)** | Azure service | Document to markdown. | Non-prod |
| **Reflection LLM** | LLM endpoint | Reads failures and writes improved prompts. | Non-prod |
| **Intake Service** | Existing service | Production trigger path. Shown for context only. | Prod / non-prod |

### 6.2 Component map (who calls whom)

Edge labels are the step numbers in Section 8 and Section 9. The map is split in two: design time (before a run) and the optimizer loop (during a run).

**Map 1: Design time (Phases A and B)**

```mermaid
flowchart TB
    U([Business user])
    P[Portal]
    PS[Preparation Service]
    VA[Validation Agent]
    ADI[Azure Document Intelligence]
    VLLM[Validation LLM]
    BLOB[(Blob - workspaces)]
    MDB[(MongoDB - design time)]

    U -->|A1 to A4, B5| P
    P -->|A2 raw documents| BLOB
    P -->|A3, B6 submission, GT, overrides| MDB
    P -->|A5 document uploaded| PS
    PS -->|A6 read raw| BLOB
    PS -->|A7 convert once| ADI
    PS -->|A8 markdown| BLOB
    PS -->|A9 manifest| MDB
    VA -->|B1 GT and manifest| MDB
    VA -->|B2 markdown| BLOB
    VA -->|B3 validate, draft knowledge| VLLM
    VA -->|B4 verdicts, knowledge nodes| MDB
```

**Map 2: Optimizer loop (Phases C, D, E and the round trip R)**

```mermaid
flowchart TB
    P[Portal]
    OPT[Optimizer Service - GEPA per field, Broker, Reflection Gateway]
    RLLM[Reflection LLM]
    MDB[(MongoDB)]
    WS[(Blob - workspaces)]
    GIN[(Blob - gepa-input)]
    GOUT[(Blob - gepa-output)]
    T1[[Kafka - gepa.extraction.requests]]
    EXT[Extraction Agent - GEPA instance - black box]
    EG[Event Grid]
    FN[Bridge Function]
    T2[[Kafka - gepa.extraction.completed]]
    T3[[Kafka - completed.dlq]]

    P -->|C1 start run, get status| OPT
    OPT -->|C2 read inputs, D2 D7 write prompts, D11 save state| MDB
    WS -->|C4 markdown, read once| OPT
    OPT -->|D6 reflect per field| RLLM
    OPT -->|R1 copy raw to clone IDs| GIN
    OPT -->|R2 triggers| T1
    T1 -->|R3 consume| EXT
    GIN -->|R4 raw docs| EXT
    MDB -->|R4 field prompts| EXT
    EXT -->|R4 output JSON| GOUT
    GOUT -->|R5 BlobCreated| EG
    EG -->|R5| FN
    FN -->|R6 completion| T2
    T2 -->|R6 consume| OPT
    GOUT -->|R7 read JSON| OPT
    OPT -->|R8 bad events| T3
```

### 6.3 Non-prod extraction topology [Open: D1, Option B assumed]

The product owner requires that non-prod extraction serves both the intake flow (QA) and the optimizer flow. This spec assumes **Option B**:

| | Regular non-prod instance | GEPA instance |
|---|---|---|
| Code | Same image and version as prod | Same image and version as prod |
| Trigger topic | Intake topic | `gepa.extraction.requests` |
| Prompt store | Runtime prompt store (frozen prompts) | GEPA prompt store (candidate prompts) |
| Output container | Regular output | `gepa-output` |
| Used by | QA, through intake | Optimizer only |

This works only if the topic name, the MongoDB prompt target, and the output container are **configuration** in the extraction agent (Q7). If D1 resolves to Option A (one shared instance), the rules marked "Option A" in Section 16 apply.

## 7. Component contracts

Each card lists what the component **receives**, what it **calls**, what it **reads and writes**, and what it must **never** do. These cards define the boundaries. Code must not cross them.

### 7.1 Portal
| | |
|---|---|
| **Inbound** | Business user (browser) |
| **Outbound calls** | Preparation Service (document uploaded), Optimizer Service (start run, cancel run, get status) |
| **Writes** | Blob: raw documents. MongoDB: workspace, document types, fields, ground truth, overrides, freeze records |
| **Reads** | MongoDB: everything in the workspace, run status, scores |
| **Never** | Calls ADI or LLMs directly. Writes prompts to the GEPA prompt store. |

### 7.2 Preparation Service
| | |
|---|---|
| **Inbound** | Portal: "document uploaded" (workspace ID, submission ID, document ID) |
| **Outbound calls** | ADI (analyze document to markdown) |
| **Reads** | Blob: raw document |
| **Writes** | Blob: markdown, raw ADI result. MongoDB: document manifest entry |
| **Never** | Re-converts a document whose content hash and ADI settings already have a successful conversion. |

### 7.3 Validation Agent
| | |
|---|---|
| **Inbound** | Portal or a scheduler: "validate submission" or "validate workspace" |
| **Outbound calls** | Validation LLM |
| **Reads** | MongoDB: ground truth, fields, manifest. Blob: markdown |
| **Writes** | MongoDB: validation result per GT value, knowledge node per field |
| **Never** | Overwrites a human override. Calls ADI. |

### 7.4 Optimizer Service
| | |
|---|---|
| **Inbound** | Portal: start run, cancel run, get status. Kafka: `gepa.extraction.completed` |
| **Outbound calls** | Kafka: `gepa.extraction.requests`, `gepa.extraction.completed.dlq`. Reflection LLM |
| **Reads** | MongoDB: workspace, fields, seed prompts, validated GT, knowledge nodes, manifest. Blob: markdown (once per run), output JSON |
| **Writes** | MongoDB: GEPA prompt store, and every record in 10.14 (runs, field runs, candidates, reflections, evaluations, broker rounds, stage screens, Pareto snapshots, GEPA state, events). Blob: clone copies of raw documents |
| **Never** | Calls ADI. Reads raw documents for content. Writes to the runtime prompt store (only the freeze does). Connects to production resources. Keeps any record only on local disk. |

### 7.5 Extraction Agent (GEPA instance), black box
| | |
|---|---|
| **Inbound** | Kafka: `gepa.extraction.requests` (intake event schema) |
| **Outbound calls** | Its own: classification, ADI, LLM calls |
| **Reads** | Blob: raw documents by submission ID. MongoDB: GEPA prompt store |
| **Writes** | Blob: one output JSON per submission, to `gepa-output` |
| **Note** | Treat as a function: `submission_id → output JSON`. Do not depend on anything else it does. |

### 7.6 Blob Event Bridge (Azure Function)
| | |
|---|---|
| **Inbound** | Event Grid: `BlobCreated` on `gepa-output`, `*.json` only |
| **Outbound calls** | Kafka: `gepa.extraction.completed` |
| **Does** | Parses the clone ID from the blob path. Publishes the completion event. |
| **Never** | Reads the JSON content. Decides success or failure. |

## 8. Technical flow, phase by phase

There are five phases. Each step has a **caller**, a **callee**, an **action**, and its **data**.

```mermaid
flowchart LR
    A[Phase A - Prepare documents<br/>once per document] --> B[Phase B - Validate GT<br/>and build knowledge]
    B --> C[Phase C - Run setup<br/>once per run]
    C --> D[Phase D - One GEPA instance<br/>per field, in parallel]
    D -->|all fields stopped| E[Phase E - Final confirmation<br/>and freeze]
    D -->|continue| D
```

### Phase A: Prepare documents (design time, once per document)

| Step | Caller | Callee | Action | Data |
|---|---|---|---|---|
| A1 | User | Portal | Creates the workspace and enters metadata, document types, and fields | LOB, region, document types and hints, fields with type, sources, hint |
| A2 | Portal | Blob | Uploads the raw attachments of a submission | `workspaces/{ws}/submissions/{sub}/raw/{doc}` |
| A3 | Portal | MongoDB | Saves the submission and the ground-truth values per field | `submissions`, `ground_truth` |
| A4 | User | Portal | Repeats A2–A3 for about 100 submissions | |
| A5 | Portal | Preparation Service | "Document uploaded" | ws, sub, doc |
| A6 | Preparation Service | Blob | Reads the raw document and computes its content hash | SHA-256 |
| A7 | Preparation Service | ADI | Converts to markdown (**the only ADI call for the optimizer**) | model and API version from config |
| A8 | Preparation Service | Blob | Writes the markdown and the raw ADI result | `.../markdown/{doc}.md`, `.../adi/{doc}.json` |
| A9 | Preparation Service | MongoDB | Writes the manifest entry with status `READY` | hash, ADI model, paths, page count, token estimate, document type |

```mermaid
sequenceDiagram
    autonumber
    actor U as Business user
    participant P as Portal
    participant B as Blob
    participant M as MongoDB
    participant PS as Preparation Service
    participant ADI as Azure DI

    U->>P: Upload submission attachments and GT values
    P->>B: Write raw documents
    P->>M: Save submission and GT
    P-)PS: Document uploaded (ws, sub, doc)
    PS->>B: Read raw document
    PS->>PS: Compute content hash
    alt Hash and ADI settings already converted
        PS->>M: Link existing markdown, status READY
    else New or changed document
        PS->>ADI: Analyze to markdown
        ADI-->>PS: Markdown and layout result
        PS->>B: Write markdown and ADI result
        PS->>M: Write manifest, status READY
    end
```

### Phase B: Validate ground truth and build knowledge

| Step | Caller | Callee | Action | Data |
|---|---|---|---|---|
| B1 | Validation Agent | MongoDB | Reads the GT values, fields, and manifest for a submission | |
| B2 | Validation Agent | Blob | Reads the full markdown of the submission's documents | |
| B3 | Validation Agent | Validation LLM | Checks each GT value against the documents. Drafts or updates the knowledge node per field. | |
| B4 | Validation Agent | MongoDB | Writes the verdict per GT value (`CONFIRMED`, `FLAGGED`), evidence location if found, and knowledge nodes | |
| B5 | User | Portal | Reviews flagged values: confirms, or overrides with a new value | |
| B6 | Portal | MongoDB | Saves overrides. The GT value becomes `OVERRIDDEN` and final. | |

**Rule:** the optimizer uses only **final** values (`CONFIRMED` or `OVERRIDDEN`). [Proposed]

### Phase C: Run setup (once per run)

| Step | Caller | Callee | Action | Data |
|---|---|---|---|---|
| C0 | Portal | Optimizer | Preflight check (Section 18). The Optimize button is enabled only when it passes. | |
| C1 | User → Portal | Optimizer | Start run | workspace ID, field list (default: all) |
| C2 | Optimizer | MongoDB | Reads fields, seed prompts, final GT, knowledge nodes, and manifest for **all N** submissions | |
| C3 | Optimizer | MongoDB | Builds and saves the **run manifest** (immutable): the N submission IDs, the stratified **evaluation order**, the screen stage sizes, the configuration, and the GEPA version. **No split.** | 10.3, 10.5 |
| C4 | Optimizer | Blob | Reads **all markdown once** and caches it in memory for the run | full or excerpt mode per config |
| C5 | Optimizer | — | Excerpt mode only: pre-computes GT excerpts per field and submission | `OPTIMIZER_USE_FULL_MARKDOWNS=false` |
| C6 | Optimizer | MongoDB | Writes the seed prompts to the GEPA prompt store. Creates one `field_runs` document per field. | |
| C7 | Optimizer | Evaluation Broker | **Baseline:** every field's seed prompt on **all N** submissions, in one broker round (N triggers). Results go to the evaluation cache. | purpose `baseline` |
| C8 | Optimizer | — | Starts **one GEPA instance per field**, in parallel. Each starts with its seed prompt already scored on all N (served from the cache). | 10.1 |

```mermaid
sequenceDiagram
    autonumber
    actor U as Business user
    participant P as Portal
    participant O as Optimizer
    participant M as MongoDB
    participant B as Blob
    participant BR as Evaluation Broker

    U->>P: Click Optimize
    P->>O: Start run (workspace)
    O->>M: Read fields, seed prompts, final GT, knowledge nodes, manifest
    O->>O: Build stratified evaluation order and stage sizes (no split)
    O->>M: Save immutable run manifest, status RUNNING
    O->>B: Read all markdown once
    O->>O: Cache markdown (excerpts only if flag is false)
    O->>M: Write seed prompts, create field_runs
    O->>BR: Baseline - all fields, all N submissions
    BR-->>O: Seed scores per field on all N
    O->>O: Start one GEPA instance per field
    O-->>P: Run started, run ID
```

### Phase D: Optimization (one GEPA instance per field, in parallel)

Each field runs its own standard GEPA loop. The steps below happen **inside each instance**, and all instances run at the same time. Every extraction request goes to the shared Evaluation Broker (10.6), which merges requests from all fields. Every step is written to MongoDB (10.14).

| Step | Caller | Callee | Action | GEPA mechanism |
|---|---|---|---|---|
| D1 | GEPA instance (field X) | — | Samples a **minibatch** of `OPTIMIZER_MINIBATCH_SIZE` submissions from all N. Same seed in every instance, so the minibatches line up. | Native sampler |
| D2 | GEPA instance | — | Selects a **parent** from its Pareto frontier | Native Pareto selection |
| D3 | Adapter | Evaluation Broker | Parent on the minibatch, with traces (usually from the cache) | `adapter.evaluate` |
| D4 | Adapter | — | Builds the reflection records: misses, expected vs actual, validation notes, and document text | `make_reflective_dataset` |
| D5 | Adapter | Reflection Gateway → Azure OpenAI GPT-5.4 | Reflection call with the shared prefix (L1 + L2) and this field's tail. Code checks, at most one repair. A version that fails the checks is discarded before any extraction is spent. | `propose_new_texts` |
| D6 | Adapter | Evaluation Broker | Child on the **same** minibatch | `adapter.evaluate` |
| D7 | Acceptance criterion | — | **Minibatch gate:** child must beat parent on the minibatch. If not, reject. | `acceptance_criterion` |
| D8 | Acceptance criterion | Evaluation Broker | **Stepped screen:** stages 25%, 50%, 75%, 100% of N. Only new submissions are triggered at each stage. Reject early if the child falls behind its parent. | `acceptance_criterion` (ours) |
| D9 | GEPA instance | Evaluation Broker | If accepted: native full evaluation on all N, served **entirely from the cache**. Pareto frontier updated. | Native |
| D10 | Callbacks | MongoDB | Candidate, scores, stage results, Pareto snapshot, GEPA state, progress event | `callbacks` |
| D11 | Stop callbacks | — | Field `DONE` when a candidate has ≥ `needed` correct on all N. Also plateau and budget. | `stop_callbacks` |

**Inside the broker** (for every request from D3, D6, D8, D9): cache lookup → merge with other fields' requests → write each field's prompt to the GEPA prompt store → extraction round trip (Section 9), one trigger per submission → split each JSON by field → score → cache → answer.

```mermaid
sequenceDiagram
    autonumber
    participant GA as GEPA - effective_date
    participant GB as GEPA - insured_name
    participant BR as Evaluation Broker
    participant RT as Extraction round trip
    participant RG as Reflection Gateway
    participant M as MongoDB

    par Same minibatch in both instances
        GA->>BR: Parent on minibatch
        GB->>BR: Parent on minibatch
    end
    BR-->>GA: From cache
    BR-->>GB: From cache
    par Reflect at the same time
        GA->>RG: Misses, notes, shared markdown prefix
        GB->>RG: Misses, notes, shared markdown prefix
    end
    RG-->>GA: Child prompt
    RG-->>GB: Child prompt
    GA->>BR: Child on minibatch
    GB->>BR: Child on minibatch
    BR->>RT: One merged round - 10 triggers, both children
    RT-->>BR: 10 JSON, both fields each
    BR-->>GA: effective_date results
    BR-->>GB: insured_name results
    Note over GA: Gate passed - stepped screen
    GA->>BR: Stage 1 - 25 percent of N
    BR->>RT: Only submissions not yet scored
    RT-->>BR: JSON
    BR-->>GA: Stage 1 results
    Note over GA: Continue to stage 2, 3, 4 or reject early
    Note over GB: Gate failed - rejected, next iteration
    GA->>M: Candidate, stage results, Pareto snapshot
    GB->>M: Rejected candidate
```

### Phase E: Final confirmation and freeze

| Step | Caller | Callee | Action |
|---|---|---|---|
| E1 | Optimizer | — | Waits until every GEPA instance has stopped (`DONE`, `STALLED`, or `BUDGET`) |
| E2 | Optimizer | MongoDB | Writes each field's **best** prompt (highest score on all N) to the GEPA prompt store |
| E3 | Optimizer | Evaluation Broker | **Final confirmation:** all fields' best prompts together, on all N, **bypassing the cache** (N triggers). Controlled by `OPTIMIZER_FINAL_CONFIRM`. |
| E4 | Optimizer | MongoDB | Saves each field's confirmed accuracy on all N. Status `MET` (≥ `needed`) or `BELOW_THRESHOLD`. Run status becomes `COMPLETED`. |
| E5 | Optimizer | MongoDB | Writes the **run report**: per field, seed vs final prompt diff, score history, candidates tried and their outcomes, the misses that remain, cost, and cache hit rates |
| E6 | Portal | User | Shows each field's accuracy on all N against the target |
| E7 | User → Portal | MongoDB | **Freeze:** copies the best prompts to the **runtime prompt store** as a new versioned prompt set, with run ID, scores, approver, and time |
| E8 | Business users | Intake flow | Test the frozen prompts separately, on their own submissions |

If the confirmed score is lower than the score in the loop, the report shows both. The difference shows how stable the extraction agent's answers are.

**[Open] Q1:** what happens to fields that are `BELOW_THRESHOLD`: rerun with more GT, accept a lower score, or escalate?

```mermaid
sequenceDiagram
    autonumber
    actor U as Business user
    participant P as Portal
    participant O as Optimizer
    participant M as MongoDB
    participant BR as Evaluation Broker

    O->>O: Wait for all GEPA instances to stop
    O->>M: Write best prompt per field
    O->>BR: Confirm - all fields, all N, no cache
    BR-->>O: Accuracy per field on all N
    O->>M: Save confirmed scores, status per field, run report
    P->>U: Show per-field accuracy on all N vs target
    U->>P: Freeze
    P->>M: Copy best prompts to runtime prompt store as new version
    Note over U: Business users test separately
```

## 9. The extraction round trip (reusable building block)

Every extraction in Phases C, D, and E uses this **same** procedure. Only the **Evaluation Broker** (10.6) calls it, once per broker round. Build it **once**, as one function: `run_round(run_id, round_id, prompts_by_field, submission_ids) → JSON per submission`. In the steps below, "Optimizer" means the broker inside the Optimizer Service.

| Step | Caller | Callee | Action |
|---|---|---|---|
| R1 | Optimizer | Blob | **Clone**: server-side copy of each submission's raw documents to a new clone ID (Section 12) |
| R2 | Optimizer | Kafka `gepa.extraction.requests` | Publishes one trigger per clone ID (intake event schema, workspace metadata) |
| R3 | Kafka | Extraction Agent | Agent consumes. Processes submissions **in parallel**. |
| R4 | Extraction Agent | Blob, MongoDB (black box) | Reads the raw documents and the field prompts. Extracts. Writes one output JSON to `gepa-output`. |
| R5 | Blob | Event Grid → Bridge | `BlobCreated` (filtered to `gepa-output`, `*.json`) |
| R6 | Bridge | Kafka `gepa.extraction.completed` | Publishes the completion event, key = clone ID |
| R7 | Optimizer | Blob | Consumes the event, reads the output JSON |
| R8 | Optimizer | Kafka DLQ | Sends bad events to `gepa.extraction.completed.dlq` (Section 16) |
| R9 | Optimizer | — | Returns when all clone IDs have a result, or the timeout is reached. Missing ones are `FAILED`. |

```mermaid
sequenceDiagram
    autonumber
    participant O as Optimizer
    participant B as Blob
    participant K1 as Kafka requests
    participant X as Extraction Agent
    participant EG as Event Grid
    participant F as Bridge Function
    participant K2 as Kafka completed
    participant DLQ as Kafka DLQ

    O->>B: Copy raw docs to clone IDs
    O->>K1: Publish one trigger per clone ID
    K1->>X: Consume triggers
    Note over X: Black box - classify, ADI, prompts, LLM, collect
    X->>B: Write output JSON per clone ID
    B-)EG: BlobCreated
    EG->>F: Event
    F->>K2: Completion event, key = clone ID
    K2->>O: Consume
    O->>B: Read output JSON
    alt Valid and matches this round
        O->>O: Store result
    else Invalid after retries
        O->>DLQ: Original event and error reason
    end
    Note over O: Return when all results are in, or timeout marks the rest FAILED
```

**Clone copies must be byte-identical** to the originals. Use server-side copy (no download).

## 10. GEPA strategy

### 10.1 Architecture: one GEPA instance per field, one shared evaluation broker [Decided]

GEPA's own mechanisms are used **as they are**. The project adds code only at GEPA's documented extension points: the **adapter**, the **acceptance criterion**, **stop callbacks**, and **callbacks**. There is no custom optimization loop and no fork of GEPA. [Decided]

- **One `gepa.optimize` instance per field**, all running at the same time. Each has its own minibatch sampling, reflection, acceptance, Pareto frontier, budget, and stop rule. With 2 fields there are 2 instances. [Decided]
- **One Evaluation Broker per run**, shared by all instances. An adapter never triggers extraction itself. It asks the broker: "score field X with prompt P on these submissions". The broker merges the requests of all instances into **one trigger per submission**. Each trigger produces one JSON with every field, and each field's result goes back to its instance. [Decided]

```mermaid
flowchart TB
    subgraph OPT[Optimizer Service]
        direction TB
        subgraph GI[One GEPA instance per field - in parallel]
            direction LR
            G1[effective_date]
            G2[insured_name]
            GN[field N]
        end
        BR[Evaluation Broker]
        RG[Reflection Gateway]
    end
    EC[(MongoDB - evaluation cache and all run records)]
    RT[Extraction round trip - Section 9]
    RL[Azure OpenAI GPT-5.4]

    GI <-->|evaluate field, prompt, submissions / per-field results| BR
    GI <-->|reflection calls / child prompts| RG
    RG <--> RL
    BR <-->|lookup, store| EC
    BR <-->|one trigger per submission, all fields' prompts / one JSON per submission| RT
```

Example (N = 100 submissions, 2 fields, minibatch 10): both instances ask for the same 10 submissions, each with its own prompt. The broker sends **10** triggers, not 20. Each JSON scores both fields.

### 10.2 What is native GEPA and what is ours

| Mechanism | Source | Notes |
|---|---|---|
| Minibatch sampling from the training set | GEPA native | Same seed and submission list in every instance, so minibatches line up across fields |
| Parent evaluated on the minibatch, with traces | GEPA native | Usually served from the evaluation cache |
| Reflection and proposal of a new prompt | GEPA native, through the adapter's `make_reflective_dataset` and `propose_new_texts` | Our reflection input (10.7), code checks, and one repair |
| Child evaluated on the same minibatch | GEPA native | Through the broker |
| Accept or reject | GEPA native hook: `acceptance_criterion` | Our **stepped screen** (10.5) runs inside it |
| Full evaluation of an accepted candidate | GEPA native | Served **entirely from the evaluation cache**, because the screen already scored all N |
| Pareto frontier per submission, parent selection | GEPA native | `candidate_selection_strategy="pareto"`, instance frontier |
| Budget and stopping | GEPA native: `max_metric_calls`, `stop_callbacks` | Our threshold, extraction budget, and plateau callbacks (10.9) |
| Progress and audit records | GEPA native: `callbacks` | Every event goes to MongoDB (10.14) |
| Merging extraction across fields | **Ours**: Evaluation Broker, below the adapter | GEPA sees an ordinary adapter |

**Builder rule:** if a behaviour can be had from a GEPA parameter or hook, use it. Do not re-implement sampling, Pareto selection, or budgeting. Pin the GEPA version, and confirm at startup that it supports every hook listed here (Q18).

### 10.3 Data: all N submissions, no split [Decided]

- All N validated submissions are used for training **and** for the 95% measure. N varies by LOB (100 is an example). [Decided]
- There is no holdout. Business users test the frozen prompts separately. [Decided]
- In GEPA terms: `trainset = valset = all N`.
- **Evaluation order.** At run start, the optimizer builds one fixed order of all N submissions. It is **stratified** (broker, document-type mix, field presence spread evenly through the order) and **seeded** (`OPTIMIZER_RANDOM_SEED`). The order is saved in the run manifest. It defines the screen stages (10.5).
- **Field coverage.** For every field, count the submissions where the field is present. If the count is below `OPTIMIZER_MIN_FIELD_PRESENCE`, the preflight fails for that field. Keep submissions where a field is correctly absent, so prompts are tested for not inventing values.
- **Target count:** `needed = ceil(OPTIMIZER_TARGET_SCORE × N)`. With N = 100 and 95%, a field needs **95** correct submissions.

### 10.4 Minibatch [Proposed]

- Size `OPTIMIZER_MINIBATCH_SIZE` (default **10**), passed to GEPA as `reflection_minibatch_size`. [Decided example]
- Every instance gets the same submission list and the same sampler seed, so in the same GEPA iteration they draw the **same** minibatch. The broker then sends one trigger per submission for all fields.
- Instances can drift apart, for example when one skips a round because its minibatch was all correct. Then the broker triggers the **union** of the requested submissions. Extra results go into the cache for later rounds.
- **[Open] Q13:** uniform sampling (GEPA default), or a custom batch sampler weighted toward current failures.

### 10.5 Acceptance: minibatch gate, then stepped screen [Decided]

The screen lives **inside** GEPA's `acceptance_criterion`. GEPA calls it after the child has been scored on the minibatch, and before GEPA's own full evaluation.

**Step 1: minibatch gate (GEPA's standard rule).** The child must score higher than its parent on the same minibatch. If not, reject.

**Step 2: stepped screen.** Stage sizes are fractions of N (`OPTIMIZER_EVAL_STAGES`, default `0.25, 0.5, 0.75, 1.0`).

| Stage | Size for N = 100 | Size for N = 60 | Size for N = 240 |
|---|---|---|---|
| 1 | 25 | 15 | 60 |
| 2 | 50 | 30 | 120 |
| 3 | 75 | 45 | 180 |
| 4 | 100 | 60 | 240 |

Rules:
- **Stage size** = `ceil(fraction × N)`, at least `OPTIMIZER_EVAL_MIN_STAGE_SIZE` (default 10). Remove duplicate sizes. If N is at most the minimum stage size, there is one stage: all N.
- **Nested stages.** Stage *k* is the first *size_k* submissions of the evaluation order. Each stage contains the previous one, so moving to the next stage triggers **only the new submissions**. Reaching 100% costs N in total, not 25 + 50 + 75 + 100.
- **Cache first.** Submissions already scored for this exact prompt (for example, from the minibatch) are not triggered again.
- **Compare like with like.** The parent's result on every submission is known, because every candidate in the pool was scored on all N (the seed by the baseline, the others by passing stage 4). At each stage, compare child and parent on **the same** stage set.
- **Continue** if the child's correct count on the stage set ≥ the parent's correct count on that set, minus `OPTIMIZER_STAGE_TOLERANCE` (default 0).
- **Early reject (bound):** if the child's misses so far are already more than the parent's misses on all N, reject. It cannot do better than the parent.
- **Accept** when the child passes the last stage. GEPA then runs its native full evaluation, which is served entirely from the cache, and updates the Pareto frontier.
- `OPTIMIZER_STAGE_RULE=not_worse` (default) accepts a child that ties the parent on all N, so GEPA's Pareto frontier can keep it if it is best on some submissions. `strictly_better` accepts only a child that beats its parent on all N.

**Cost per proposed child (N = 100):**

| Outcome | Extraction triggers (before cache savings) |
|---|---|
| Rejected at minibatch | 10 |
| Rejected at stage 1 | about 25 |
| Rejected at stage 2 or 3 | about 50 or 75 |
| Accepted | 100 in total |

Native GEPA would spend 100 on **every** child that passes the minibatch gate. The screen spends that only on real improvements.

### 10.6 Evaluation Broker [Decided mechanism, Proposed details]

**Interface (what an adapter sees):** `evaluate(field, prompt, submission_ids, purpose) → per-submission results for that field`. `purpose` is one of `baseline`, `parent`, `child`, `stage1`…`stage4`, `confirm`.

**One broker round:**
1. Collect requests from all instances for `OPTIMIZER_BROKER_MERGE_WINDOW_MS` (default 2,000 ms), or until every active instance is waiting.
2. Look up the cache for every requested (field, prompt hash, submission). Pairs already known are answered at once.
3. **One prompt per field per round.** The extraction agent reads one prompt record per field (C3). If two requests in the window need **different** prompts for the same field, the later one waits for the next round.
4. For a field with no request in the round, use its **resting prompt** (its current best, or its frozen prompt if it has stopped). Its results also go into the cache.
5. Write each field's prompt for the round to the GEPA prompt store.
6. Run the extraction round trip (Section 9) for the **union** of submissions that still need a result: one trigger per submission.
7. Split each JSON by field, score each field against the ground truth, write every result to the cache, and answer each waiting request.

**Only one round is in flight at a time.** The extraction agent reads the prompt store while it runs, so a new round must not change the prompts until the current round is complete. Merging requests makes up for this.

**Determinism note.** Reusing a cached result assumes that the same prompt on the same submission gives the same answer. If the extraction agent is noticeably non-deterministic, the final confirmation run (Phase E) shows the gap.

### 10.7 Reflection input [Decided: full markdown default, configurable]

Each reflection call is for **one field**, made by that field's GEPA instance through the adapter (`make_reflective_dataset` builds the records, `propose_new_texts` sends the call through the Reflection Gateway and runs the code checks). Its input:

1. The field definition: name, type, sources, extraction hint.
2. The knowledge node.
3. The current prompt.
4. Up to `OPTIMIZER_REFLECTION_MAX_EXAMPLES` failing submissions, each with the expected value, the actual value, and **document text**:
   - `OPTIMIZER_USE_FULL_MARKDOWNS=true`: the **entire markdown** of each document. No chunking.
   - `OPTIMIZER_USE_FULL_MARKDOWNS=false`: excerpts around the GT value and around the wrong prediction (window = `OPTIMIZER_EXCERPT_WINDOW_CHARS`). If the GT value cannot be found in the text, use the full markdown of that submission's source documents.
   - `OPTIMIZER_REFLECTION_SOURCE_DOCS_ONLY=true`: send only the documents whose type is in the field's sources.
5. Optional, recommended: one or two **passing** examples, so the new prompt does not break what already works.

**Token guard (full mode):** if the input exceeds `OPTIMIZER_REFLECTION_MAX_TOKENS`, drop failing examples (the largest first) until it fits. **Never cut a document in the middle.** If a single example does not fit, log it and skip that example in reflection. It still counts in the score.

**Context mode (`OPTIMIZER_REFLECTION_CONTEXT_MODE`)** decides which documents go into each field's call. It is the main lever for prompt caching (10.12).

| Mode | Documents in each field's call | Caching | Call size |
|---|---|---|---|
| `shared` (default) | The **same** minibatch documents for every field, in the same order. Failures refer to them by submission ID. `SOURCE_DOCS_ONLY` and `MAX_EXAMPLES` do not filter documents in this mode. They only limit which failures are listed. | Best: every field's call on the same minibatch shares one large prefix | Larger |
| `minimal` | Only that field's failing submissions (up to `MAX_EXAMPLES`), and only its source documents if `SOURCE_DOCS_ONLY=true` | Poor: each field has a different prefix | Smaller |

Rule: use `shared` when the shared block plus the largest per-field tail fits in `OPTIMIZER_REFLECTION_MAX_TOKENS`. Otherwise, fall back to `minimal` for that minibatch and log the fallback.

### 10.8 Evaluation cache [Proposed]

- Key: `(run_id, field, prompt_hash, original_submission_id)`. Value: extracted value, expected value, correct or not, broker round, clone ID. Stored in MongoDB (10.14).
- Because fields are independent (Q11), a field's result on a submission depends only on its own prompt. A result made while another field was being tested is still valid.
- The cache serves: the parent's minibatch results, overlap between the minibatch and the screen stages, overlap between stages, and GEPA's native full evaluation after a child passes the screen.
- The **final confirmation** (Phase E) **bypasses** the cache.
- Answers that came back with an error are not cached. They are asked again.

### 10.9 Stop conditions [Proposed]

**Per field (stop callbacks of its GEPA instance)**

| Condition | Field status |
|---|---|
| A candidate scores ≥ `needed` correct on **all N** | `DONE` |
| No new candidate accepted for `OPTIMIZER_PATIENCE` iterations | `STALLED` |
| The field's share of `OPTIMIZER_MAX_EXTRACTION_RUNS` or `OPTIMIZER_MAX_ITERATIONS` is used | `BUDGET` |

Because every accepted candidate has been scored on all N, the threshold check needs no extra extraction.

**Per run**

| Condition | Stop reason |
|---|---|
| Every field is `DONE`, `STALLED`, or `BUDGET` | `COMPLETE` |
| Total `OPTIMIZER_MAX_EXTRACTION_RUNS` (real triggers, screen included) used | `BUDGET_EXTRACTIONS` |
| Failure rate in a broker round > `OPTIMIZER_MAX_FAILURE_RATE` | `PIPELINE_FAILURE` |
| User cancels | `CANCELLED` |

**Budget counting.** GEPA's `max_metric_calls` counts its own evaluate calls, including calls served from the cache. The **real** budget is the number of extraction triggers. The broker counts them, and a stop callback enforces `OPTIMIZER_MAX_EXTRACTION_RUNS`. Set `max_metric_calls` high enough that it never stops a run first.

A stopped field keeps its **best** prompt (the highest score on all N), not its last one.

### 10.10 Cost model [Proposed]

Triggers for one GEPA iteration of one field:

```
child on minibatch           m        (parent usually cached)
+ screen, if the gate passes up to N in total, only the new part of each stage
```

The broker merges the minibatch triggers of all fields that are in the same iteration. Screens are merged when they overlap.

**Fixed costs per run:** the baseline (N triggers: all seed prompts, all fields, one round) and the final confirmation (N triggers).

**Illustrative example** (N = 100, m = 10, 2 fields, 30 iterations each, minibatches aligned). Assume that 12 children per field pass the minibatch gate, and that of these, 6 stop at stage 1, 3 at stage 2 or 3, and 3 are accepted:
- Minibatches: 30 × 10 = 300, shared by both fields.
- Screens per field: 6 × ~20 + 3 × ~55 + 3 × ~95 ≈ 570. Both fields: about 1,140.
- Baseline and confirmation: 200.
- **Total: about 1,640 triggers.** With native full evaluation (100 for every child that passes the gate), it would be about 300 + 2 × 12 × 100 + 200 = **2,900**.

The portal shows an estimate before the user clicks Optimize.

### 10.11 Parallelism [Decided]

Every independent step runs at the same time. Only true data dependencies are sequential.

| Level | Runs in parallel | Owner |
|---|---|---|
| Fields | One GEPA instance per field, all running at once (one thread or task each) | Optimizer |
| Extraction across fields | One trigger per submission serves every field. The broker merges the instances' requests. | Evaluation Broker |
| Submissions in a broker round | All triggers of a round are published together | Broker. The extraction agent processes them in parallel. |
| Fields inside a submission | Every field of a submission is extracted at the same time | Extraction agent (black box) |
| Reflection | Each instance reflects for its own field. Instances in the same iteration reflect at the same time, through the Reflection Gateway (10.12). | Optimizer |
| Scoring | Each submission is scored for every field as soon as its JSON arrives | Broker |
| Blob clone copies | All copies of a round at once (server-side copy) | Broker |

**Sequential by necessity (inside one GEPA instance, one iteration):**

```
parent on minibatch  →  reflection  →  child on minibatch  →  screen stage 1 → 2 → 3 → 4  →  (native full evaluation, from cache)
```

**Only one broker round is in flight at a time** (10.6), because the extraction agent reads the prompt store while it runs.

**Time savers**
- The parent's minibatch results usually come from the cache, so that step costs nothing.
- The broker merges minibatch and screen requests from all instances into the same round whenever they overlap.
- Scoring streams: each JSON is scored when it arrives, not when the round ends.
- The shared reflection prefix for a minibatch is built while that minibatch's extraction is still running.
- A field that has reached its target stops reflecting. Its resting prompt still rides along in every round at no extra cost.

### 10.12 Prompt caching (Azure OpenAI, GPT-5.4) [Decided: caching required; Proposed: mechanism]

Azure OpenAI caches automatically when a request begins with the **same prefix** as an earlier request. There are no explicit cache markers. The prompt layout is what makes caching work.

**Azure behaviours this design depends on** (verify in the spike, 10.13):
- Caching applies only to prompts of at least 1,024 tokens. Our prompts carry full markdown, so they are far above this.
- `prompt_cache_key` is combined with the prefix hash for routing. Reusing a key for requests with the same prefix improves hit rates.
- If more than about 15 requests per minute share the same prefix and key, some overflow to other machines, and hit rates drop.
- In-memory caches are usually cleared after 5–10 minutes of inactivity, and always within 1 hour. They are not shared across Azure subscriptions.
- Extended retention (up to 24 hours, through `prompt_cache_retention`) depends on the model and the deployment. Support for GPT-5.4 on your deployment is unconfirmed.
- Cache reads are discounted on Standard deployments and can be fully discounted on Provisioned deployments.

**Rule 1: Layer every prompt from most stable to least stable.**

Reflection call:

| Layer | Content | Changes |
|---|---|---|
| L1: run prefix | Reflection instructions, output format, LOB context, document type definitions | Never during a run |
| L2: minibatch prefix | Full markdown of the minibatch submissions, in a fixed order (submission ID, then document ID) | Once per minibatch. Shared by every field's instance that reflects on the same minibatch. |
| L3: per-field tail | Field definition, knowledge node, current prompt, expected vs actual per submission | Every call |

Validation agent call:

| Layer | Content | Changes |
|---|---|---|
| L1 | Validation instructions, output format, LOB context | Never |
| L2 | The submission's full markdown | Once per submission |
| L3 | The field, its GT value, and the question | Every call |

**Rule 2: Nothing that changes goes in L1 or L2.** Clone IDs, run IDs, iteration numbers, timestamps, request IDs, and random seeds go in L3 only. One different character early in the prompt breaks the cache for everything after it.

**Rule 3: Identical serialization.** The same markdown must always produce the same bytes: fixed document order, fixed document header format (for example, `### {submission_id} / {document_id} ({document_type})`), normalized line endings, and no trailing whitespace changes. Build the L1+L2 string **once** per minibatch, in the Reflection Gateway, and reuse the same string for every field's call.

**Rule 4: Use cache keys.**

| Caller | `prompt_cache_key` |
|---|---|
| Reflection | `{run_id}:{minibatch_hash}:reflect:{shard}` |
| Validation agent | `{workspace_id}:{submission_id}:validate` |

**Reflection Gateway.** Each field's GEPA instance makes its own reflection call. A small shared component in the optimizer, the **Reflection Gateway**, sits between the instances and Azure OpenAI. It builds the shared prefix once per minibatch, assigns cache keys and shards, and runs the warm-up (Rules 5 and 6) across instances. Every call and its token usage is written to MongoDB (10.14).

**Rule 5: Shard the fan-out.** Keep each key under about 15 requests per minute. Split the failing fields into shards of `OPTIMIZER_PROMPT_CACHE_SHARD_SIZE`. Each shard has its own key. Example: 30 failing fields with shard size 10 give 3 shards. Each shard writes its prefix once and reads it 9 times.

**Rule 6: Warm, then fan out.** For each shard, send one call first. When it returns, send the rest of the shard in parallel. Different shards warm at the same time. Without warm-up, simultaneous calls all miss, because nothing is cached yet. Controlled by `OPTIMIZER_PROMPT_CACHE_WARMUP`.

**Rule 7: Expect hits within a minibatch.** Between two minibatches there are extraction rounds that can take longer than the in-memory cache lifetime. Do not count on L2 hits across minibatches. L1 hits across iterations depend on timing and on extended retention (`OPTIMIZER_PROMPT_CACHE_RETENTION`).

**Rule 8: Measure.** Record `cached_tokens` and total input tokens from the usage data of every response. Compute the hit rate per run, per field, per minibatch, per caller, and per shard. A falling hit rate means that something is changing the prefix. Show it in the run report.

**Expected effect (illustrative):** 20 failing fields, a shared L1+L2 of 120k tokens, a tail of 3k tokens, shard size 10. Without caching, the input is about 2.5M full-price tokens per iteration. With caching, it is 2 shard prefixes at full price (240k) plus about 2.2M at the cached rate, plus the tails. Actual prices depend on the deployment type.

### 10.13 Caching spike (do this first) [Proposed]

Caching behaviour can differ between Azure and OpenAI, between the Chat Completions and Responses APIs, and between models. Before you build the reflection client, run a short spike on the **actual** GPT-5.4 deployment:

| # | Test | Decides |
|---|---|---|
| 1 | Two identical 20k-token prompts a few seconds apart, through Chat Completions and through Responses. Compare `cached_tokens`. | `OPTIMIZER_LLM_API` |
| 2 | Send `prompt_cache_retention: "24h"`. Is it accepted? Does a prefix still hit after 15 minutes? | `OPTIMIZER_PROMPT_CACHE_RETENTION` |
| 3 | Send 25 calls with the same prefix and key within one minute. Plot the hit rate per call. | `OPTIMIZER_PROMPT_CACHE_SHARD_SIZE` |
| 4 | Fire 10 calls at once with no warm-up vs warm-up with 1 call then 9. Compare hits. | `OPTIMIZER_PROMPT_CACHE_WARMUP` |
| 5 | Change one character in L3, then in L2. Confirm that the L3 change keeps the L2 hit and the L2 change loses it. | Validates Rules 1–3 |

Record the results in the repository documentation. The client must read all of these choices from configuration, so that a later Azure change needs only a config update.

### 10.14 Persistence: everything in MongoDB, nothing on local disk [Decided]

Every output of the optimizer and of every GEPA instance is written to **MongoDB** as it happens. Nothing is kept in local files: no GEPA run folders, no journey files, no local logs as a record. [Decided]

| Collection | One document per | Content |
|---|---|---|
| `optimization_runs` | run | Run manifest (inputs snapshot, evaluation order, stage sizes, configuration, GEPA version), status, stop reason, timings, final report |
| `field_runs` | run × field | GEPA instance settings, status, best candidate, iteration count, budget used, stop reason |
| `candidates` | prompt version | Field, prompt text and hash, parent, origin (`seed`, `reflection`, `repair`), outcome (`discarded_by_checks`, `rejected_minibatch`, `rejected_stage_k`, `accepted`), minibatch scores, stage scores, full score on N, diff from the parent |
| `reflections` | reflection call | Field, iteration, parent, prefix hash, the per-field tail, reply, token usage (`cached_tokens` included), latency |
| `reflection_prefixes` | shared prefix (L1 + L2) | The prefix text, stored **once** per hash. Large prefixes go to GridFS. |
| `evaluations` | field × prompt × submission | The evaluation cache (10.8) |
| `broker_rounds` | broker round | Submissions triggered, each field's prompt hash and purpose, clone IDs, timings, failures |
| `stage_screens` | screen of one child | Stage by stage: set size, child and parent correct counts, decision |
| `pareto_snapshots` | field × iteration | GEPA's frontier: candidates and the submissions each one wins |
| `gepa_state` | field × iteration | Serialized GEPA state, for resume |
| `run_events` | event | The live progress feed for the portal (replaces a journey file) |

**Rules**
- Writes happen in GEPA's callbacks and in the broker, **before** the next step starts. A crash never loses a completed step.
- **Do not pass a persistent `run_dir` to GEPA.** If the pinned GEPA version needs a directory to resume, the optimizer writes the latest `gepa_state` from MongoDB to a temporary directory at resume time, and deletes it afterwards. The temporary directory is never a source of truth (Q19).
- Application logs go to the platform's log service, with the correlation fields of Section 17. They are not stored as local files.
- A document over MongoDB's size limit goes to GridFS, with a reference in the parent document.


## 11. Configuration (`.env`)

All settings are read **once at run start** and saved in the run manifest. Changes to `.env` never affect a run in progress.

### 11.1 Optimizer behaviour

| Variable | Default | Meaning |
|---|---|---|
| `OPTIMIZER_USE_FULL_MARKDOWNS` | `true` | `true`: entire markdown per document in reflection. `false`: excerpts. **[Decided]** |
| `OPTIMIZER_REFLECTION_SOURCE_DOCS_ONLY` | `true` | Send only the field's source document types to reflection |
| `OPTIMIZER_REFLECTION_MAX_EXAMPLES` | `3` | Max failing submissions per reflection call |
| `OPTIMIZER_REFLECTION_INCLUDE_PASSING` | `1` | Passing examples added per reflection call |
| `OPTIMIZER_REFLECTION_MAX_TOKENS` | `150000` | Token guard for one reflection call |
| `OPTIMIZER_EXCERPT_WINDOW_CHARS` | `1500` | Characters before and after a match (excerpt mode only) |
| `OPTIMIZER_REFLECTION_CONCURRENCY` | `8` | Max reflection calls in flight at the same time (also bounded by the Azure deployment's rate limits) |
| `OPTIMIZER_REFLECTION_CONTEXT_MODE` | `shared` | `shared`: same minibatch documents in every field call (best caching). `minimal`: per-field documents only. See 10.7. |
| `OPTIMIZER_LLM_API` | `chat_completions` | `chat_completions` or `responses`. Set from the spike result (10.13). |
| `OPTIMIZER_PROMPT_CACHE_RETENTION` | `in_memory` | `in_memory` or `24h`. Use `24h` only if the spike confirms support. |
| `OPTIMIZER_PROMPT_CACHE_SHARD_SIZE` | `10` | Max field calls per cache key in one burst. Keep each key under ~15 requests per minute. |
| `OPTIMIZER_PROMPT_CACHE_WARMUP` | `true` | Send one call per shard first, then the rest in parallel |
| `OPTIMIZER_STREAM_SCORING` | `true` | Score each submission as its JSON arrives |
| `OPTIMIZER_TARGET_SCORE` | `0.95` | Per-field threshold **[Decided]** |
| `OPTIMIZER_MIN_FIELD_PRESENCE` | `10` | Minimum submissions (of all N) in which the field is present |
| `OPTIMIZER_MINIBATCH_SIZE` | `10` | Submissions per minibatch (GEPA `reflection_minibatch_size`) |
| `OPTIMIZER_EVAL_STAGES` | `0.25,0.5,0.75,1.0` | Screen stages as fractions of N (10.5) **[Decided]** |
| `OPTIMIZER_EVAL_MIN_STAGE_SIZE` | `10` | Smallest stage, in submissions |
| `OPTIMIZER_STAGE_RULE` | `not_worse` | `not_worse` or `strictly_better` (10.5) |
| `OPTIMIZER_STAGE_TOLERANCE` | `0` | Submissions the child may trail its parent by at a stage |
| `OPTIMIZER_BROKER_MERGE_WINDOW_MS` | `2000` | How long the broker collects requests before a round (10.6) |
| `OPTIMIZER_FINAL_CONFIRM` | `true` | Run all best prompts on all N, with no cache, at the end |
| `OPTIMIZER_GEPA_MAX_METRIC_CALLS` | `100000` | GEPA's own counter. Set high. The real budget is `OPTIMIZER_MAX_EXTRACTION_RUNS`. |
| `OPTIMIZER_GEPA_VERSION` | pinned | The GEPA version checked at startup (Q18) |
| `OPTIMIZER_MAX_ITERATIONS` | `30` | Iteration budget |
| `OPTIMIZER_MAX_EXTRACTION_RUNS` | `2000` | Budget of real extraction triggers, screen included |
| `OPTIMIZER_PATIENCE` | `5` | Iterations without an accepted candidate before a field is `STALLED` |
| `OPTIMIZER_MIN_GAIN` | `0.005` | Minimum improvement that counts |
| `OPTIMIZER_MAX_FAILURE_RATE` | `0.20` | Pipeline failure stop |
| `OPTIMIZER_EXTRACTION_TIMEOUT_SECONDS` | `1800` | Wait for one extraction round |
| `OPTIMIZER_RANDOM_SEED` | `42` | Seed for the evaluation order and for GEPA's sampler (same in every instance) |
| `OPTIMIZER_CLONE_RETENTION_DAYS` | `7` | Delete clone inputs and outputs after this |
| `OPTIMIZER_DRY_RUN` | `false` | Run setup and preflight, but publish no triggers |
| `OPTIMIZER_MONGO_GRIDFS_THRESHOLD_BYTES` | `8000000` | Documents above this size go to GridFS (10.14) |

### 11.2 Models

| Variable | Meaning |
|---|---|
| `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_API_VERSION` | Azure OpenAI resource used by the optimizer and the validation agent |
| `REFLECTION_LLM_DEPLOYMENT` | GPT-5.4 deployment name for reflection **[Decided model]** |
| `VALIDATION_LLM_DEPLOYMENT` | GPT-5.4 deployment name for the validation agent **[Decided model]** |
| `VALIDATION_PROMPT_CACHE_KEY_PREFIX` | Prefix for validation cache keys (10.12, Rule 4) |
| `ADI_ENDPOINT`, `ADI_MODEL_ID`, `ADI_API_VERSION` | Must match the extraction agent's settings |

### 11.3 Infrastructure

| Variable | Meaning |
|---|---|
| `KAFKA_BOOTSTRAP_SERVERS`, `KAFKA_API_KEY`, `KAFKA_API_SECRET` | Confluent non-prod cluster |
| `SCHEMA_REGISTRY_URL`, `SCHEMA_REGISTRY_KEY`, `SCHEMA_REGISTRY_SECRET` | Schema Registry |
| `KAFKA_TOPIC_REQUESTS` | `gepa.extraction.requests` |
| `KAFKA_TOPIC_COMPLETED` | `gepa.extraction.completed` |
| `KAFKA_TOPIC_DLQ` | `gepa.extraction.completed.dlq` |
| `KAFKA_CONSUMER_GROUP` | `gepa-evaluator` |
| `MONGO_URI`, `MONGO_DB_DESIGN` | Design-time database |
| `MONGO_DB_GEPA_PROMPTS`, `MONGO_COLLECTION_GEPA_PROMPTS` | Prompt store read by the GEPA extraction instance |
| `MONGO_DB_RUNTIME_PROMPTS`, `MONGO_COLLECTION_RUNTIME_PROMPTS` | Runtime prompt store (freeze target) |
| `BLOB_ACCOUNT_URL` | Non-prod storage account |
| `BLOB_CONTAINER_WORKSPACES`, `BLOB_CONTAINER_GEPA_INPUT`, `BLOB_CONTAINER_GEPA_OUTPUT` | Containers |

Secrets come from Key Vault or the platform's secret store in deployed environments. `.env` is for local development only.

**Startup guard:** at startup, the optimizer checks that every endpoint, cluster, database, and container name is on a **non-prod allow-list**. If one is not, it refuses to start.

## 12. Identifiers and correlation

| ID | Format | Example |
|---|---|---|
| Run ID | `r{NN}` per workspace, or a ULID | `r07` |
| Broker round | `b{NNNN}`, increasing within a run | `b0042` |
| **Clone submission ID** | `{original}__{run}_{round}` | `SUB-1__r07_b0042` |
| Field iteration | GEPA iteration number of one field's instance | `effective_date` iteration 12 |
| Purpose | `baseline`, `parent`, `child`, `stage1` … `stage4`, `confirm` | `stage2` |

- One broker round can serve several fields, each with its own purpose and GEPA iteration. So the clone ID carries the **round**, and the `broker_rounds` document maps each field in that round to its prompt hash, purpose, and iteration.
- The **clone ID** is the correlation key everywhere: the Blob input path, the Kafka key on both topics, the output JSON path, and the result records.
- The broker parses run and round from the clone ID, and finds GT with the original ID.

**Must confirm (Q5, Q6):** the extraction agent puts the submission ID in the output path, accepts this ID format (length, `_` characters), and does not need intake data from anywhere other than Blob.

## 13. Kafka specification (Confluent Cloud)

### 13.1 Topics

| Topic | Producer | Consumer | Partitions | Retention | Key |
|---|---|---|---|---|---|
| `gepa.extraction.requests` | Optimizer | Extraction Agent (GEPA instance) | 3 | 3 days (`259200000`) | clone ID |
| `gepa.extraction.completed` | Bridge Function | Optimizer (`gepa-evaluator`) | 3 | 7 days (`604800000`) | clone ID |
| `gepa.extraction.completed.dlq` | Optimizer | Person, through an alert | 1 | 30 days (`2592000000`) | clone ID |

All topics: `cleanup.policy=delete`. Replication and `min.insync.replicas` are fixed by Confluent Cloud. Messages carry **IDs and paths only**.

### 13.2 Schemas (Schema Registry)

| Subject | Schema | Owner | Compatibility |
|---|---|---|---|
| `gepa.extraction.requests-value` | **Same as the intake event schema**, registered again | Kept in sync with intake | `BACKWARD` |
| `gepa.extraction.completed-value` | clone ID, blob path, blob size, event time, Event Grid event ID | GEPA | `BACKWARD` |
| `gepa.extraction.completed.dlq-value` | original completed event (nested), error reason, retry count, failure time, run ID (optional), iteration (optional) | GEPA | `BACKWARD` |

- The optimizer producer: `auto.register.schemas=false`, `use.latest.version=true`.
- Add "update the GEPA subject" to the intake schema release checklist.
- Use the same format as the intake topic (Avro, JSON Schema, or Protobuf).

### 13.3 Access

| Service account | Permissions |
|---|---|
| `sa-gepa-optimizer` | WRITE `requests`, READ `completed` (group `gepa-evaluator`), WRITE `dlq` |
| `sa-extraction-gepa` | READ `requests` (its consumer group) |
| `sa-blob-bridge` | WRITE `completed` |

No GEPA account has access to the intake topic or to any production cluster.

### 13.4 Client settings

- Producers: `acks=all`, `enable.idempotence=true`.
- Optimizer consumer: `enable.auto.commit=false`. Commit after the result is stored or sent to the DLQ.

### 13.5 Event Grid subscription

`BlobCreated` only. Container `gepa-output` only. Subject ends with `.json`. Delivery is at-least-once, so duplicates are expected.

## 14. Data stores

### 14.1 Blob layout

```
workspaces/                                  (container: BLOB_CONTAINER_WORKSPACES)
  {workspace_id}/
    submissions/{submission_id}/
      raw/{document_id}.{ext}                 uploaded by the Portal
      markdown/{document_id}.md               written once by the Preparation Service
      adi/{document_id}.json                  raw ADI result, for audit

gepa-input/                                  (container: BLOB_CONTAINER_GEPA_INPUT)
  {clone_id}/...                              byte-identical copy of raw/, deleted after retention

gepa-output/                                 (container: BLOB_CONTAINER_GEPA_OUTPUT)
  {clone_id}/...json                          written by the extraction agent, deleted after retention
```

The `gepa-input` path must match where the extraction agent looks for a submission's documents (C4). Confirm the exact layout (Q5).

### 14.2 MongoDB collections

| Collection | Key | Content | Writer |
|---|---|---|---|
| `workspaces` | ws | LOB, region, metadata, status | Portal |
| `document_types` | ws, type | name, classification hint | Portal |
| `fields` | ws, field | type, sources, extraction hint, seed prompt reference | Portal |
| `submissions` | ws, sub | broker, document list, upload status | Portal |
| `document_manifest` | ws, sub, doc | content hash, ADI model and version, markdown path, pages, token estimate, document type, status | Preparation Service |
| `ground_truth` | ws, sub, field | value, origin (`USER`, `OVERRIDE`), validation status, evidence location | Portal, Validation Agent |
| `knowledge_nodes` | ws, field, version | knowledge text | Validation Agent |
| **GEPA prompt store** | LOB, field | current prompt for the GEPA instance (same shape as runtime) | Optimizer |
| **Runtime prompt store** | LOB, field | frozen prompt read by the regular instance | Freeze only |
| Optimizer records | see 10.14 | `optimization_runs`, `field_runs`, `candidates`, `reflections`, `reflection_prefixes`, `evaluations`, `broker_rounds`, `stage_screens`, `pareto_snapshots`, `gepa_state`, `run_events` | Optimizer |
| `prompt_versions` | LOB, version | frozen prompt set, run ID, confirmed accuracy on all N per field, approver, time | Freeze |

## 15. State machines

### 15.1 Run

```mermaid
stateDiagram-v2
    [*] --> PREFLIGHT
    PREFLIGHT --> BLOCKED: preflight fails
    BLOCKED --> PREFLIGHT: user fixes inputs
    PREFLIGHT --> SETUP: user clicks Optimize
    SETUP --> BASELINE
    BASELINE --> OPTIMIZING
    OPTIMIZING --> OPTIMIZING: GEPA instances iterate
    OPTIMIZING --> CONFIRMING: every field stopped
    OPTIMIZING --> FAILED: pipeline failure
    OPTIMIZING --> CANCELLED: user cancels
    CONFIRMING --> COMPLETED
    COMPLETED --> FROZEN: user freezes
    FROZEN --> [*]
    FAILED --> [*]
    CANCELLED --> [*]
```

### 15.2 Field (within a run)

```mermaid
stateDiagram-v2
    [*] --> ACTIVE
    ACTIVE --> ACTIVE: child rejected at gate or screen, or accepted
    ACTIVE --> DONE: a candidate reaches target on all N
    ACTIVE --> STALLED: no accepted candidate for PATIENCE iterations
    ACTIVE --> BUDGET: budget share used
    DONE --> MET: confirmation reaches target
    DONE --> BELOW_THRESHOLD: confirmation below target
    STALLED --> MET: confirmation reaches target
    STALLED --> BELOW_THRESHOLD: confirmation below target
    BUDGET --> MET: confirmation reaches target
    BUDGET --> BELOW_THRESHOLD: confirmation below target
```

When a field stops, its GEPA instance ends. Its best prompt becomes its **resting prompt**: it is still extracted in every broker round (C2), but it gets no new candidates.

### 15.3 Ground-truth value

```mermaid
stateDiagram-v2
    [*] --> ENTERED
    ENTERED --> CONFIRMED: validation agent agrees
    ENTERED --> FLAGGED: validation agent disagrees
    FLAGGED --> CONFIRMED: user confirms original
    FLAGGED --> OVERRIDDEN: user enters new value
    CONFIRMED --> [*]
    OVERRIDDEN --> [*]
```

Only `CONFIRMED` and `OVERRIDDEN` values enter a run.

## 16. Failure handling

| Situation | Detected by | Action | Effect on score |
|---|---|---|---|
| Duplicate completion event | Optimizer (clone ID already has a result) | Skip | None |
| Stale event (old iteration or old run) | Optimizer (clone ID does not match the active round) | Skip and log | None |
| Clone ID does not match the pattern | Optimizer | DLQ. **Option A:** skip quietly (intake runs share the output). | None |
| Malformed completion event | Optimizer | DLQ | Submission `FAILED` if it can be identified |
| Output JSON missing, empty, or invalid | Optimizer | Retry 3 times, then DLQ | Submission `FAILED` |
| No event before timeout | Optimizer | Check Blob directly once. If there is no file: `FAILED`. No DLQ entry. | Submission `FAILED` |
| Field missing from the output JSON | Optimizer | Count as wrong. Feedback says "missing". | Field wrong |
| Reflection LLM error or rate limit | Optimizer | Retry with exponential backoff. If it still fails, the field keeps its current prompt for this iteration. | None |
| Reflection input too large | Optimizer | Token guard (10.7) | None |
| Failure rate > `OPTIMIZER_MAX_FAILURE_RATE` | Optimizer | Stop the run with `PIPELINE_FAILURE` | Run stops |
| Optimizer restarts during a run | Optimizer | Restore each field's latest `gepa_state` and the evaluation cache from MongoDB, and resume every GEPA instance. Clone IDs make late events safe to ignore. | None |
| One field's GEPA instance fails | Optimizer | That field becomes `FAILED` with the reason. The other instances and the broker continue. | That field only |
| A broker round partly fails | Broker | Requests whose submissions failed get `FAILED` results. Each instance scores them as misses. | Misses for those submissions |
| MongoDB write fails | Optimizer | Retry with backoff. If it still fails, pause the run: no step continues without its record. | Run paused |
| Preparation (ADI) fails for a document | Preparation Service | Retry, then status `FAILED`. Preflight blocks the run. | Run blocked |

`FAILED` submissions count as wrong for every field in that round, and they are reported separately in the portal. "The prompt is wrong" and "the pipeline failed" are different problems.

## 17. Observability

**Correlation:** every log line and trace carries `workspace_id`, `run_id`, `iteration`, `phase`, and, where relevant, `clone_id` and `field`.

**Metrics**

| Metric | Why |
|---|---|
| Per-field best score on all N, by iteration | Progress, plateau detection |
| Acceptance rate per field | Is reflection producing useful candidates? |
| Extraction round duration (p50, p95), failures, timeouts | Pipeline health |
| Extraction runs used vs budget | Cost control |
| Reflection calls, tokens in and out, examples dropped by the token guard | LLM cost, context pressure |
| DLQ message count | Alert on any message |
| ADI calls by the optimizer | Must always be **0** (S3) |
| **Prompt cache hit rate** (`cached_tokens` ÷ input tokens) per run, iteration, caller, shard | Confirms that caching works (S8). Alert if it drops below an agreed level. |
| Uncached input tokens per iteration | The real LLM cost driver |
| Context-mode fallbacks (`shared` → `minimal`) | Shows when the minibatch is too large to share |
| Requests answered from the evaluation cache | Savings from 10.8 |
| **Broker merge ratio** (field-submission results delivered ÷ triggers) | Shows how much fields share extraction. 2 fields with aligned minibatches give close to 2. |
| Screen outcomes per stage (rejected at stage 1, 2, 3, accepted) | Shows how much the stepped screen saves |
| Wall-clock time per field iteration, split by step (parent, reflection, child, each screen stage) and broker wait | Finds the slowest step (S7) |
| Iterations and cost to reach the threshold, per field | The main efficiency measure across runs and LOBs |

**Portal progress view:** per field, the current, best, and baseline score, a sparkline of validation scores, the status, and the number of accepted candidates. For the run: iteration, budget used, estimated cost, and failures.

## 18. Preflight check and canary

The **Optimize** button is enabled only when the preflight passes. Run it on demand and before every run. [Proposed]

| Check | Fails when |
|---|---|
| GT complete | A GT value is not `CONFIRMED` or `OVERRIDDEN` |
| Documents prepared | A document's manifest status is not `READY` |
| Field coverage | A field is present in fewer than `OPTIMIZER_MIN_FIELD_PRESENCE` of the N submissions |
| GEPA hooks | The pinned GEPA version does not support a hook listed in 10.2 (Q18) |
| Seed prompts | A field has no seed prompt (Q3) |
| Knowledge nodes | A field has no knowledge node |
| Non-prod guard | Any configured resource is not on the non-prod allow-list |
| Connectivity | Kafka, Schema Registry, MongoDB, Blob, or the reflection LLM is unreachable |
| No active run | The workspace already has a run in `SETUP`, `BASELINE`, `OPTIMIZING`, or `CONFIRMING` |
| **Canary** | One submission sent through the extraction round trip (Section 9) does not come back within the timeout, or its output does not parse |
| **Reflection fit** (full mode) | The largest single example for a field exceeds `OPTIMIZER_REFLECTION_MAX_TOKENS`. This is a warning, not a block. |

The canary catches configuration problems (topic names, schema, output path, clone ID format) before any budget is spent. `OPTIMIZER_DRY_RUN=true` runs the preflight and setup with no triggers.

## 19. Acceptance scenarios

Use these as end-to-end tests.

1. **ADI once.** Given 5 prepared submissions, when a run completes 10 iterations, then the optimizer made **0** ADI calls, and the manifest shows exactly one conversion per document.
2. **Full markdown flag.** Given `OPTIMIZER_USE_FULL_MARKDOWNS=true`, when a field fails on a submission, then the reflection input contains the **complete** markdown of that submission's source documents, byte for byte. Given `false`, then it contains excerpts. If the GT value is not found, the full source documents are sent for that submission.
3. **Token guard.** Given full mode and examples larger than the limit, when reflection runs, then examples are dropped whole and no document is cut.
4. **All N, no split.** Given N submissions, then the baseline and the final confirmation each trigger exactly N submissions, and every submission can appear in a minibatch.
5. **Stale event.** Given a completion event from broker round 3 that arrives during round 4, then it is ignored, and the iteration-4 scores are unchanged.
6. **Duplicate event.** Given the same completion event delivered twice, then the submission is scored once.
7. **Lost event.** Given an output JSON with no completion event, then after the timeout the optimizer finds the file in Blob and scores it.
8. **Mid-run GT edit.** Given a user overrides a GT value during a run, then the running scores are unchanged, and the next run uses the new value.
9. **Prompt isolation.** Given a run in progress, then the runtime prompt store is unchanged until the freeze.
10. **Non-prod guard.** Given a production endpoint in the configuration, then the optimizer refuses to start.
11. **Best, not last.** Given a field whose last accepted candidate scores lower on all N than an earlier one, then the final confirmation uses the earlier, better prompt.
12. **Freeze versioning.** Given a freeze, then a new prompt version exists with run ID, confirmed accuracy on all N per field, approver, and time, and the previous version is kept.
13. **Restart from MongoDB.** Given the optimizer is killed mid-run, when it restarts on a fresh machine, then every field's GEPA instance resumes from its latest `gepa_state` in MongoDB, with the same evaluation order and Pareto frontier.
14. **Broker merge.** Given 2 fields and a minibatch of 10 that is the same in both instances, when both children are evaluated, then the broker sends **10** triggers (not 20), and each JSON scores both fields.
15. **Stable prefix.** Given `shared` mode, when two fields reflect on the same minibatch, then their L1+L2 parts are byte-identical, and no run ID, clone ID, iteration number, or timestamp appears in L1 or L2.
16. **Cache hits.** Given a shard of 10 field calls with warm-up, then calls 2–10 report `cached_tokens` covering at least the L1+L2 length (allowing for the provider's cache granularity).
17. **Shard limit.** Given 30 failing fields and a shard size of 10, then reflection uses 3 cache keys, and no key receives more than 10 requests in the burst.
18. **Validation caching.** Given one submission and 20 fields, when the validation agent runs, then calls 2–20 read the submission markdown from cache.
19. **Skip known results.** Given every requested (field, prompt, submission) is already in the evaluation cache, then the broker publishes **no** triggers.
20. **Stepped screen, nested.** Given N = 100 and a child that passes stage 1, when it moves to stage 2, then only submissions 26–50 of the evaluation order (minus any already cached) are triggered.
21. **Early reject.** Given a child that trails its parent on the 25 stage-1 submissions, then it is rejected, and no stage-2 submission is triggered.
22. **Native full evaluation is free.** Given a child that passes stage 4, when GEPA runs its own full evaluation, then the broker answers every submission from the cache and publishes no triggers.
23. **One prompt per field per round.** Given two requests in the merge window that need different prompts for the same field, then they go to different broker rounds.
24. **Real budget.** Given `OPTIMIZER_MAX_EXTRACTION_RUNS=500`, then the run stops after 500 real triggers, counting screen stages, even though GEPA's own counter is far lower or higher.
25. **Nothing on local disk.** Given a completed run, then every candidate (including discarded and rejected ones), reflection, evaluation, stage result, Pareto snapshot, and event is in MongoDB, and no run file remains on local disk.

## 20. Left to the builder

- Language, framework, and service structure of each component.
- Exact MongoDB schemas and indexes, and exact Kafka message schemas (the fields are listed above).
- Normalization rules per field type (dates, money, names, numbers, empty values).
- The reflection prompt template. It must use the inputs in 10.7.
- The portal UI design.
- Retention jobs, dashboards, and alert routing.
- How the Portal triggers the Preparation Service and the Validation Agent (direct call, queue, or Kafka).

## 21. Open questions

| # | Question | Blocks |
|---|---|---|
| D1 | One shared non-prod extraction deployment (A) or a separate GEPA deployment (B)? | Topology, DLQ rule, prompt isolation |
| Q1 | When a field stays below 95% after the budget: rerun with more GT, accept a lower score, or escalate? | End of the flow, the "no engineer" goal |
| Q2 | Is Optimize only manual (proposed), or also automatic after validation? | Portal flow |
| Q3 | Where do seed prompts come from: generated from hint and knowledge node, or a template? | Run setup, preflight |
| Q4 | `OPTIMIZER_MIN_FIELD_PRESENCE`: how many of the N submissions must contain a field for 95% to be meaningful? | Preflight |
| Q5 | Exact Blob layout that the extraction agent reads and writes. Does the output path contain the submission ID? | Clone copies, correlation |
| Q6 | Does the extraction agent need intake data from outside Blob, or check the submission ID format? | Clone IDs |
| Q7 | Are the input topic, prompt store target, and output container configurable in the extraction agent? | Option B |
| Q8 | Are prompt records keyed by LOB and field? | Parallel runs for different workspaces |
| Q9 | Does the extraction agent cache prompts in memory? For how long? | Each candidate must be used in its round |
| Q10 | Should a classification check on the GT submissions run in preflight? | Misclassification looks like a prompt failure |
| Q11 | Are fields fully independent, or does any post-processing combine fields? | Per-field accept or reject, evaluation cache |
| Q12 | Budget per run: iterations, extraction runs, cost | Defaults in Section 11 |
| Q13 | Minibatch sampling: uniform, or weighted toward current failures? | Section 10.4 |
| Q14 | Spike results (10.13): which API caches on GPT-5.4, is 24h retention supported, what shard size holds the hit rate? | Reflection client settings |
| Q15 | Deployment type for GPT-5.4: Standard or Provisioned? | Cache discount, rate limits, `OPTIMIZER_REFLECTION_CONCURRENCY` |
| Q16 | Does the full minibatch (8 submissions of full markdown) fit in GPT-5.4's context window for typical LOBs? | Whether `shared` mode is the usual case |
| Q17 | Stage rule: `not_worse` (keeps ties for GEPA's Pareto frontier) or `strictly_better`? | Section 10.5 |
| Q18 | Does the pinned GEPA version support every hook in 10.2: custom adapter with `propose_new_texts`, `acceptance_criterion`, `stop_callbacks`, `callbacks`, shared seeded sampler? | Feasibility of the native design |
| Q19 | Can the pinned GEPA version resume from state restored from MongoDB, or does it need a run directory? If it needs one, is a temporary directory rebuilt from MongoDB at resume time acceptable? | Section 10.14, restart |
