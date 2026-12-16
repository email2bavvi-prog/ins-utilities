# LOB Self-Service Onboarding with GEPA Prompt Optimization

**Design specification for the coding agent**

| | |
|---|---|
| Version | 4.0 (final) |
| Status | Ready for planning. Items marked **[Open]** must be resolved before they are built. |
| Scope | Design time: portal, document preparation, ground-truth validation, optimizer (Part 1 and Part 3), real testing (Part 2), triage, approval, and freeze |
| Out of scope | Internals of the extraction agent (black box) |

### How to read this document

Every statement that matters carries one of these labels:

- **[Decided]** The product owner stated it. Build it as written.
- **[Proposed]** It came out of design discussion. It is the default. Build it, but keep it easy to change.
- **[Open]** Not decided. Do not guess. Build around it behind an interface, or stop and ask.

Section 21 lists the choices that are intentionally left to you, the builder.

### What changed in version 4.0

- The optimizer **never calls the extraction agent**. It tests prompts with its own **in-built tester** (an LLM call over the prepared markdown). [Decided]
- The work is split into **three parts**: Part 1 optimizes, Part 2 is real testing by the user, Part 3 repairs prompts for failures that the user found. [Decided]
- A **triage** step between Part 2 and Part 3 makes sure that only real prompt problems reach the optimizer. [Decided]
- The Evaluation Broker, the clone-and-trigger round trip, and Kafka are **removed from the optimizer**. Kafka is used only by the real tests in Part 2. [Decided]

---

## Table of contents

1. Problem statement
2. Goal and success criteria
3. Scope: goals, non-goals, anti-goals
4. Constraints and decision log
5. The E2E story (plain language)
6. System overview and component maps
7. Component contracts
8. Flow, phase by phase
9. The in-built tester
10. GEPA strategy
11. Real testing path (Part 2)
12. Triage
13. Prompt versions and approval
14. Configuration (`.env`)
15. Data stores
16. State machines
17. Failure handling
18. Observability
19. Preflight check
20. Acceptance scenarios
21. Left to the builder
22. Open questions

---

## 1. Problem statement

Onboarding a new **line of business (LOB)** into submission extraction depends on engineers today. For each new LOB, someone must write and hand-tune an extraction prompt for every field, run it against sample submissions, inspect the errors, rewrite the prompt, and repeat. This is slow, it does not scale across many LOBs, and the result depends on the skill of the individual engineer.

The business users who know the LOB best (which documents arrive, what each field means, what the correct values are) cannot do this work themselves, because prompt tuning needs engineering skills.

Three more problems make it harder:

- **Submissions are large and varied.** A typical submission has several attachments: broker email, ACORD application, loss runs, financial statements, and others. Training data for one LOB is N submissions (typically about 100).
- **Document conversion is expensive.** Converting documents to markdown with Azure Document Intelligence (ADI) costs money per page. Repeating it on every tuning iteration multiplies that cost.
- **Testing through the real extraction agent is slow and expensive.** It runs classification, ADI, chunking, and LLM calls for every submission. Running it on every candidate prompt would make optimization slow and costly.

## 2. Goal and success criteria

**Goal [Decided]:** A business user onboards a new LOB end to end through a self-service portal, **without an engineer hand-tuning extraction prompts**. The optimizer produces prompts that reach the accuracy threshold. The user verifies them with real extraction runs, sends real prompt failures back for repair, and freezes the prompts when satisfied.

**Design principle [Decided]:** reach the threshold as **fast** and as **cheaply** as possible. When two designs give the same accuracy, choose the one with fewer LLM calls, fewer uncached tokens, and less wall-clock time.

| # | Criterion | Measure |
|---|---|---|
| S1 | Every field reaches the threshold in Part 1 | ≥ **95% per field on all N submissions**, measured by the in-built tester [Decided target, configurable] |
| S2 | No engineer needed in the normal path | A business user goes from empty workspace to frozen prompts without engineering help |
| S3 | ADI runs once per document | 0 ADI calls by the optimizer or the tester |
| S4 | The optimizer is self-contained | 0 extraction-agent calls and 0 Kafka messages from the optimizer [Decided] |
| S5 | Real behaviour is verified by the user | Every approved prompt version has at least one user-selected real test before freeze [Proposed] |
| S6 | Repairs do not break what works | A Part 3 result breaks no field-and-submission pair that passed with the approved prompt (in-built tester, all N) [Decided] |
| S7 | Production is untouched | No call from any design-time component reaches a production resource |
| S8 | Full traceability | Every score traces back to prompt version, run, submission, answer, and ground-truth value |
| S9 | Fast | Every step that can run in parallel does |
| S10 | Low cost | Cached prompt prefixes for every tester, reflection, and validation call. Cache hit rate measured per run. |

## 3. Scope: goals, non-goals, anti-goals

**Goals**
- Self-service LOB setup: workspace, metadata, document types, fields. [Decided]
- Ground-truth capture and AI-assisted validation, with human override. [Decided]
- A knowledge node per field. [Decided]
- Part 1: automatic per-field prompt optimization with GEPA and the in-built tester, until 95% per field on all N. [Decided]
- Part 2: user approval and user-selected real tests through the extraction agent. [Decided]
- Triage of real-test failures. [Decided]
- Part 3: repair of real prompt problems, with a regression check on all N. [Decided]
- Freeze of approved prompts. [Decided]

**Non-goals**
- Changing the extraction agent, including its classification, chunking, or ADI usage. [Decided]
- Fixing classification or chunking problems. Triage routes them to the extraction agent's owners. [Decided]
- Optimizing classification prompts. [Proposed]
- Automatic promotion to production. [Proposed]

**Anti-goals (a failure, even if everything "works")**
- The optimizer calls the extraction agent or publishes to Kafka. [Decided]
- A classification or chunking failure is sent to the optimizer as a prompt problem. [Decided]
- A Part 3 repair fixes the reported failures but silently breaks cases that passed before. [Decided]
- Unapproved prompts reach a real test or the runtime prompt store. [Proposed]
- Any optimizer output (prompt versions, reflections, scores, GEPA state) exists only on local disk. [Decided]
- Documents are silently truncated or chunked inside the optimizer. [Decided]

## 4. Constraints and decision log

| ID | Constraint / decision | Status |
|---|---|---|
| C1 | The extraction agent is a **black box**. No code change. | Decided |
| C2 | The extraction agent works at **submission level**: one trigger gives one JSON with all field values. | Decided |
| C3 | The extraction agent reads **one prompt per field** from MongoDB at runtime. | Decided |
| C4 | The extraction agent returns, for each field, the **extracted value and its reasoning**. | Decided |
| C5 | Raw documents are in **Azure Blob Storage**. | Decided |
| C6 | Messaging is **Confluent Kafka** with **Schema Registry**. Used only for real tests (Part 2). | Decided |
| C7 | In production, the **intake service** triggers the extraction agent through Kafka. | Decided |
| C8 | ADI is called **once per document**, at preparation time. Everything else reuses the markdown. | Decided |
| C9 | The optimizer uses the **entire markdown** of each document by default. No chunking. Excerpt mode is available with a flag. | Decided |
| C10 | Training data is N submissions per LOB. N varies (100 is a typical example). | Decided |
| C11 | **No holdout.** All N submissions are used for optimization, and 95% is measured on all N. | Decided |
| C12 | **One GEPA instance per field**, running in parallel. | Decided |
| C13 | GEPA's built-in mechanisms are used as they are. Project code lives only in GEPA's extension points: adapter, acceptance criterion, stop callbacks, callbacks (and a batch sampler in Part 3). | Decided |
| C14 | The optimizer **never calls the extraction agent**. It tests with its **in-built tester**. | Decided |
| C15 | Real tests (Part 2) run only on **user-selected** submissions. | Decided |
| C16 | **Triage** rules out classification and chunking problems before anything reaches Part 3. | Decided |
| C17 | Part 3 **regression** runs on all N with the in-built tester, through GEPA. | Decided |
| C18 | Accepted candidates pass a **stepped screen** at 25%, 50%, 75%, and 100% of N. | Decided |
| C19 | Reflection, tester, and validation calls use **Azure OpenAI (GPT-5.4)**, designed for **prompt caching**. | Decided |
| C20 | **All** optimizer and GEPA output is persisted in **MongoDB**. Nothing is kept on local disk. | Decided |
| C21 | Optimization and testing run **only in non-prod**. | Decided |
| D1 | Non-prod topology for real tests: a dedicated onboarding extraction instance, or the shared non-prod instance | **Open** (dedicated instance assumed, see 11.1) |

## 5. The E2E story (plain language)

> Priya is an underwriting operations lead. She must onboard **Commercial Auto – Ontario**.

1. **She creates a workspace** for the LOB and enters its metadata: LOB, region, and others.
2. **She describes the documents** this LOB receives (broker email, ACORD 125/127, loss runs, financials), each with a short hint on how to recognize it.
3. **She describes the fields** to extract (`effective_date`, `insured_name`, …), each with a type, the documents it comes from, and a short hint.
4. **She uploads about 100 past submissions** and types the correct value for each field. In the background, every document is converted to markdown **once**.
5. **A validation agent double-checks her answers.** She confirms or corrects the flagged ones. The agent writes a **knowledge node** per field: where and how the field is usually found.
6. **She clicks Optimize (Part 1).** For each field, GEPA writes and rewrites the prompt. Every version is tested by the optimizer's own LLM on all her submissions, using the prepared markdown. It stops when each field is right on at least 95% of them. No extraction agent is involved, so this is fast and cheap.
7. **She reviews and approves the prompts (Part 2).** She picks a handful of submissions and runs the **real extraction agent** on them. For each field she sees the value and the agent's reasoning.
8. **Triage.** Two answers are wrong. For one, the agent never saw the loss run, because it was classified as a financial statement. That's a classification problem and goes to the agent's owners. For the other, the agent read the right ACORD page but picked the quote date instead of the effective date. That's a **prompt problem**.
9. **Part 3.** The optimizer gets the prompt problem with the agent's answer and reasoning. GEPA repairs the `effective_date` prompt, and checks it on all 100 submissions so that nothing that passed before breaks.
10. **She reviews the repaired prompt, approves it, and runs another real test.** It passes. She **freezes** the prompts.

No engineer touched a prompt.
## 6. System overview and component maps

### 6.1 Components

| Component | Type | Role | Env |
|---|---|---|---|
| **Portal** | Web app + API | Business-user UI: workspace setup, ground truth, validation review, Optimize, approval, real-test selection, triage, repair requests, freeze | Non-prod |
| **Preparation Service** | Worker | Converts uploaded documents to markdown with ADI, once. Writes the document manifest. | Non-prod |
| **Validation Agent** | Worker + LLM | Validates ground truth. Generates knowledge nodes. | Non-prod |
| **Optimizer Service** | Worker + LLM | Part 1 and Part 3. Runs one GEPA instance per field, in parallel. Contains the **In-built Tester** and the **Reflection Gateway**. Talks only to MongoDB, Blob (read), and Azure OpenAI. | Non-prod only |
| ↳ **In-built Tester** | Part of the Optimizer | Extracts one field from one submission's markdown with a candidate prompt, through one LLM call. Mirrors the extraction agent as closely as possible (Section 9). | Non-prod only |
| ↳ **Reflection Gateway** | Part of the Optimizer | Sends every reflection call to Azure OpenAI. Builds shared prefixes, assigns cache keys, runs warm-ups. | Non-prod only |
| **Real Test Runner** | Part of the Portal backend | Part 2. Writes the approved prompts to the onboarding prompt store, triggers the extraction agent through Kafka for user-selected submissions, and collects results. | Non-prod |
| **Extraction Agent (onboarding instance)** | Existing service, black box | Consumes triggers, extracts all fields of a submission, writes one JSON with values and reasoning | Non-prod |
| **Blob Event Bridge** | Azure Function | Turns `BlobCreated` events for real-test output JSON into Kafka messages | Non-prod |
| **Azure Document Intelligence (ADI)** | Azure service | Document to markdown | Non-prod |
| **Azure OpenAI (GPT-5.4)** | LLM endpoint | Tester, reflection, and validation calls | Non-prod |
| **Intake Service** | Existing service | Production trigger path. Context only. | Prod / non-prod |

### 6.2 Component maps (who calls whom)

Edge labels are the step numbers in Section 8.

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

**Map 2: Optimizer (Part 1 and Part 3). No extraction agent, no Kafka.**

```mermaid
flowchart TB
    P[Portal]
    subgraph OPT[Optimizer Service]
        direction TB
        subgraph GI[One GEPA instance per field - in parallel]
            direction LR
            G1[effective_date]
            G2[insured_name]
            GN[field N]
        end
        T[In-built Tester]
        RG[Reflection Gateway]
    end
    MDB[(MongoDB - inputs, prompt versions, all run records)]
    BLOB[(Blob - prepared markdown)]
    AOAI[Azure OpenAI GPT-5.4]

    P -->|C1 start Part 1, F1 start Part 3| OPT
    MDB -->|C2, F2 GT, knowledge nodes, prompts, triage cases| OPT
    BLOB -->|C4, F3 markdown, read once per run| OPT
    GI <-->|evaluate prompt on submissions / answers| T
    GI <-->|reflect / child prompts| RG
    T <-->|tester calls| AOAI
    RG <-->|reflection calls| AOAI
    OPT -->|every step, C9, F10 results| MDB
```

**Map 3: Real testing and triage (Part 2). The only place the extraction agent is used.**

```mermaid
flowchart TB
    U([Business user])
    P[Portal]
    RTR[Real Test Runner]
    MDB[(MongoDB)]
    WS[(Blob - workspaces)]
    IN[(Blob - onboarding-input)]
    OUT[(Blob - onboarding-output)]
    T1[[Kafka - onboarding.extraction.requests]]
    EXT[Extraction Agent - onboarding instance - black box]
    EG[Event Grid]
    FN[Bridge Function]
    T2[[Kafka - onboarding.extraction.completed]]

    U -->|D1 approve, D2 select submissions, E1 triage| P
    P -->|D3 start real test| RTR
    RTR -->|D4 write approved prompts| MDB
    WS -->|D5 copy raw docs| IN
    RTR -->|D6 triggers| T1
    T1 -->|D7 consume| EXT
    IN -->|D7 raw docs| EXT
    MDB -->|D7 prompts| EXT
    EXT -->|D7 JSON - values and reasoning| OUT
    OUT -->|D8 BlobCreated| EG
    EG --> FN
    FN -->|D8 completion| T2
    T2 -->|D9 consume| RTR
    OUT -->|D9 read JSON| RTR
    RTR -->|D10 results, scores| MDB
    P -->|E2 triage verdicts, F1 repair request| MDB
```

## 7. Component contracts

Each card lists what the component **receives**, what it **calls**, what it **reads and writes**, and what it must **never** do. Code must not cross these boundaries.

### 7.1 Portal
| | |
|---|---|
| **Inbound** | Business user (browser) |
| **Outbound calls** | Preparation Service (document uploaded), Validation Agent (validate), Optimizer (start Part 1, start Part 3, cancel, status), Real Test Runner (start real test) |
| **Writes** | Blob: raw documents. MongoDB: workspace, document types, fields, ground truth, overrides, approvals, real-test selections, triage verdicts, repair requests, freeze records |
| **Reads** | MongoDB: everything in the workspace, run status, scores, prompt versions, real-test results |
| **Never** | Calls ADI or LLMs directly. Writes prompts into any prompt store except through the Real Test Runner (approved versions) and the freeze. |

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
| **Inbound** | Portal: "validate submission" or "validate workspace" |
| **Outbound calls** | Azure OpenAI (validation) |
| **Reads** | MongoDB: ground truth, fields, manifest. Blob: markdown |
| **Writes** | MongoDB: validation verdict per GT value, knowledge node per field |
| **Never** | Overwrites a human override. Calls ADI. |

### 7.4 Optimizer Service (with In-built Tester and Reflection Gateway)
| | |
|---|---|
| **Inbound** | Portal: start Part 1 run, start Part 3 run, cancel, status |
| **Outbound calls** | Azure OpenAI only (tester and reflection calls) |
| **Reads** | MongoDB: workspace, fields, seed or approved prompts, final GT, knowledge nodes, manifest, triage cases. Blob: prepared markdown (once per run) |
| **Writes** | MongoDB: every record in 10.13 (runs, field runs, prompt versions as `DRAFT` or `CANDIDATE`, candidates, tester answers, reflections, screens, Pareto snapshots, GEPA state, events) |
| **Never** | Calls the extraction agent. Publishes to or consumes from Kafka. Calls ADI. Writes to the onboarding or runtime prompt stores. Keeps any record only on local disk. Connects to production resources. |

### 7.5 Real Test Runner
| | |
|---|---|
| **Inbound** | Portal: start real test (approved prompt version, selected submissions) |
| **Outbound calls** | Kafka `onboarding.extraction.requests`. Kafka `onboarding.extraction.completed.dlq` (bad events) |
| **Reads** | MongoDB: approved prompt version, GT. Blob: raw documents, output JSON |
| **Writes** | MongoDB: onboarding prompt store (approved version only), real-test records, per-field results with value and reasoning. Blob: clone copies of raw documents |
| **Never** | Writes a prompt version that is not `APPROVED`. Runs on submissions the user did not select. |

### 7.6 Extraction Agent (onboarding instance), black box
| | |
|---|---|
| **Inbound** | Kafka: `onboarding.extraction.requests` (intake event schema) |
| **Outbound calls** | Its own: classification, ADI, chunking, LLM calls |
| **Reads** | Blob: raw documents by submission ID. MongoDB: onboarding prompt store |
| **Writes** | Blob: one output JSON per submission, with every field's value and reasoning |
| **Note** | Treat as a function: `submission_id → JSON`. Do not depend on anything else it does. |

### 7.7 Blob Event Bridge (Azure Function)
| | |
|---|---|
| **Inbound** | Event Grid: `BlobCreated` on `onboarding-output`, `*.json` only |
| **Outbound calls** | Kafka: `onboarding.extraction.completed` |
| **Never** | Reads the JSON content. Decides success or failure. |

## 8. Flow, phase by phase

Each step has a **caller**, a **callee**, an **action**, and its **data**.

```mermaid
flowchart TB
    A[Phase A - Prepare documents<br/>ADI once per document] --> B[Phase B - Validate GT<br/>and build knowledge nodes]
    B --> C[Phase C - Part 1 Optimize<br/>GEPA per field, in-built tester]
    C --> D[Phase D - Part 2 Approve<br/>and real test - user selected]
    D --> E[Phase E - Triage<br/>of real-test failures]
    E -->|prompt problems| F[Phase F - Part 3 Repair<br/>GEPA, regression on all N]
    F --> D
    E -->|classification or chunking| X[Extraction agent owners]
    E -->|wrong ground truth| B
    D -->|user satisfied| G[Phase G - Freeze]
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

**Rule:** the optimizer and the real-test scoring use only **final** values (`CONFIRMED` or `OVERRIDDEN`). [Proposed]

### Phase C: Part 1, optimize (in-built tester only)

| Step | Caller | Callee | Action | Data |
|---|---|---|---|---|
| C0 | Portal | Optimizer | Preflight check (Section 19). The Optimize button is enabled only when it passes. | |
| C1 | User → Portal | Optimizer | Start a Part 1 run | workspace ID, field list (default: all) |
| C2 | Optimizer | MongoDB | Reads fields, seed prompts, final GT, knowledge nodes, and manifest for all N submissions | |
| C3 | Optimizer | MongoDB | Saves the **run manifest** (immutable): N submission IDs, the stratified **evaluation order**, stage sizes, configuration, GEPA version, tester settings | 10.3, 10.5 |
| C4 | Optimizer | Blob | Reads **all markdown once** and holds it in memory for the run | full or excerpt mode |
| C5 | Optimizer | In-built Tester | **Baseline:** every field's seed prompt on all N submissions. Answers go to the evaluation cache. | 9, 10.7 |
| C6 | Optimizer | — | Starts **one GEPA instance per field**, in parallel. Each seed is already scored on all N (from the cache). | 10.1 |
| C7 | Each GEPA instance | In-built Tester, Reflection Gateway | The GEPA loop: minibatch, parent answers, reflection, child answers, minibatch gate, stepped screen, native full evaluation (from cache), Pareto update | 10.4–10.6 |
| C8 | Each GEPA instance | — | Stops when a candidate reaches ≥ `needed` correct on all N, or on plateau or budget | 10.9 |
| C9 | Optimizer | MongoDB | Writes each field's best prompt as a new **prompt version** with status `DRAFT`, its accuracy on all N, and the run report. Every step before this was already written as it happened. | 13 |

```mermaid
sequenceDiagram
    autonumber
    actor U as Business user
    participant P as Portal
    participant O as Optimizer
    participant M as MongoDB
    participant B as Blob
    participant T as In-built Tester
    participant RG as Reflection Gateway

    U->>P: Click Optimize
    P->>O: Start Part 1 run
    O->>M: Read fields, seed prompts, GT, knowledge nodes, manifest
    O->>M: Save run manifest - evaluation order, stages
    O->>B: Read all markdown once
    O->>T: Baseline - seed prompts, all fields, all N
    T-->>O: Answers, cached
    par One GEPA instance per field
        loop Until 95 percent on all N, plateau, or budget
            O->>T: Parent on minibatch - usually from cache
            O->>RG: Reflect - misses, reasoning, markdown
            RG-->>O: Child prompt
            O->>T: Child on minibatch
            O->>O: Minibatch gate
            O->>T: Stepped screen 25, 50, 75, 100 percent
            O->>M: Candidate, scores, Pareto snapshot, state
        end
    end
    O->>M: Best prompt per field as DRAFT version, report
    O-->>P: Part 1 complete
```

### Phase D: Part 2, approve and real test (user-selected)

| Step | Caller | Callee | Action |
|---|---|---|---|
| D1 | User → Portal | MongoDB | Reviews each field's `DRAFT` (or `CANDIDATE`) prompt: text, diff from the previous version, accuracy on all N, misses. **Approves** it. The version becomes `APPROVED`. |
| D2 | User → Portal | MongoDB | **Selects** the submissions for a real test. They can be any of the N, or new submissions uploaded for testing. |
| D3 | Portal | Real Test Runner | Starts a real test: approved prompt version per field, selected submission IDs |
| D4 | Real Test Runner | MongoDB | Writes the approved prompts to the **onboarding prompt store** that the onboarding extraction instance reads |
| D5 | Real Test Runner | Blob | Copies each selected submission's raw documents to a clone ID (11.4) |
| D6 | Real Test Runner | Kafka `onboarding.extraction.requests` | One trigger per clone ID |
| D7 | Extraction Agent | Blob, MongoDB (black box) | Classifies, converts, chunks, extracts every field. Writes one JSON per submission with **value and reasoning** per field. |
| D8 | Blob → Event Grid → Bridge | Kafka `onboarding.extraction.completed` | Completion event per JSON |
| D9 | Real Test Runner | Blob | Reads each JSON |
| D10 | Real Test Runner | MongoDB | Scores each field against the GT (same normalization as the optimizer). Saves value, reasoning, expected value, and pass or fail per field and submission. |
| D11 | Portal | User | Shows the results. The user reviews them and opens triage for the failures. |

```mermaid
sequenceDiagram
    autonumber
    actor U as Business user
    participant P as Portal
    participant R as Real Test Runner
    participant M as MongoDB
    participant B as Blob
    participant K as Kafka
    participant X as Extraction Agent

    U->>P: Approve prompt versions
    P->>M: Status APPROVED
    U->>P: Select submissions, start real test
    P->>R: Real test - approved version, submissions
    R->>M: Write approved prompts to onboarding prompt store
    R->>B: Copy raw docs to clone IDs
    R->>K: One trigger per clone ID
    K->>X: Consume
    Note over X: Black box - classify, ADI, chunk, extract
    X->>B: JSON - value and reasoning per field
    B-)K: Completion event via Event Grid and bridge
    K->>R: Consume completion
    R->>B: Read JSON
    R->>M: Per-field results - value, reasoning, pass or fail
    P->>U: Show results
```

### Phase E: Triage

| Step | Caller | Callee | Action |
|---|---|---|---|
| E1 | User → Portal | — | Opens each failed field-and-submission pair. Sees the expected value, the agent's value and reasoning, and the submission's documents. |
| E2 | User → Portal | MongoDB | Records a **verdict** per failure (Section 12): `PROMPT`, `CLASSIFICATION`, `CHUNKING`, `GT_WRONG`, or `OTHER`, with a note |
| E3 | Portal | MongoDB | Routes each verdict. `PROMPT` → eligible for a repair request. `CLASSIFICATION`, `CHUNKING`, `OTHER` → report for the extraction agent's owners. `GT_WRONG` → ground-truth correction (back to Phase B). |
| E4 | User → Portal | MongoDB | Creates a **repair request**: the `PROMPT` cases to fix, per field |

### Phase F: Part 3, repair (in-built tester only)

| Step | Caller | Callee | Action |
|---|---|---|---|
| F1 | User → Portal | Optimizer | Starts a Part 3 run for a repair request |
| F2 | Optimizer | MongoDB | Reads the approved prompt version per affected field, the triaged cases (agent value, reasoning, note), final GT, knowledge nodes, manifest |
| F3 | Optimizer | Blob | Reads all markdown once |
| F4 | Optimizer | In-built Tester | **Regression baseline:** the approved prompt on all N. This defines the **protected set**: every submission it gets right. |
| F5 | Optimizer | In-built Tester | **Reproduce:** the approved prompt on each triaged case. A case the tester also gets wrong is `REPRODUCED`. A case the tester gets right is a **tester gap**. |
| F6 | Optimizer | — | Starts one GEPA instance per **affected field only**, seeded with its approved prompt. Other fields are untouched. |
| F7 | Each GEPA instance | In-built Tester, Reflection Gateway | The GEPA loop with repair rules (10.8): minibatches always include reproduced cases. Reflection includes the agent's value and reasoning for every triaged case. |
| F8 | Acceptance criterion | In-built Tester | A child is accepted only if it fixes more reproduced cases than its parent, breaks **no** protected submission, and keeps the field at ≥ 95% on all N. The stepped screen checks this stage by stage. |
| F9 | Each GEPA instance | — | Stops when all reproduced cases are fixed with a clean regression, or on plateau or budget |
| F10 | Optimizer | MongoDB | Writes the result as a new prompt version with status `CANDIDATE`. The report lists cases fixed, cases still failing, tester-gap cases (**"verify in Part 2"**), and the regression result. |

Then back to **Phase D**: the user reviews the candidate, approves it, and runs a real test.

```mermaid
sequenceDiagram
    autonumber
    actor U as Business user
    participant P as Portal
    participant O as Optimizer
    participant M as MongoDB
    participant T as In-built Tester
    participant RG as Reflection Gateway

    U->>P: Send PROMPT cases for repair
    P->>O: Start Part 3 run
    O->>M: Approved prompts, triaged cases, GT, knowledge nodes
    O->>T: Approved prompt on all N - protected set
    O->>T: Approved prompt on triaged cases
    T-->>O: Reproduced cases and tester gaps
    par One GEPA instance per affected field
        loop Until reproduced cases fixed, plateau, or budget
            O->>RG: Reflect - misses plus agent value and reasoning
            RG-->>O: Child prompt
            O->>T: Child on minibatch with reproduced cases
            O->>T: Stepped screen - no protected case may break
            O->>M: Candidate, scores, state
        end
    end
    O->>M: CANDIDATE version and repair report
    P->>U: Review - fixed, still failing, verify in Part 2
```

### Phase G: Freeze

| Step | Caller | Callee | Action |
|---|---|---|---|
| G1 | User → Portal | MongoDB | Freezes an `APPROVED` prompt set that has passed at least one real test (S5). Status `FROZEN`. |
| G2 | Portal | MongoDB | Copies the frozen prompts to the **runtime prompt store** as a new versioned set, with scores, real-test history, approver, and time |

**[Open] Q1:** what happens to a field that cannot reach 95% in Part 1 within the budget: add ground truth and rerun, accept a lower score, or escalate?

## 9. The in-built tester

### 9.1 Purpose [Decided]

The in-built tester is how the optimizer scores a prompt without the extraction agent. One tester call = **one field, one submission, one candidate prompt**. It sends the submission's prepared markdown and the field prompt to Azure OpenAI and gets back a value and its reasoning. Code then scores the value against the ground truth.

It is used for every evaluation in Part 1 and Part 3: baselines, minibatches, screens, GEPA's full evaluations, regression, and reproduction of triaged cases.

### 9.2 Mirror the extraction agent [Proposed]

A prompt is only as good as its behaviour in the real agent. The tester must be as close to the agent as possible, so that a 95% in Part 1 is a good predictor of Part 2.

| Aspect | Tester behaviour | Why |
|---|---|---|
| Model | Same model family and settings the agent uses for field extraction (`TESTER_LLM_DEPLOYMENT`). Temperature 0, or the agent's setting. | Same reading behaviour |
| Prompt wrapper | Same instructions and output contract that the agent wraps around a field prompt, as far as they are known (Q20) | The field prompt is read in the same context |
| Field prompt | Inserted exactly as the agent inserts it | Same wording effect |
| Documents | The submission's markdown for the field's **source document types** (`OPTIMIZER_TESTER_DOC_SCOPE=source_types`). This mirrors the agent's classification routing. | Same documents in view |
| Chunking | None. Whole documents. | Triage removes chunking failures, so Part 3 cases are ones where the agent had the right text |
| Output | Same fields as the agent's output for one field: status, value, and **reasoning** (plus document and quote, if the agent gives them) | Same answer shape. Reasoning feeds reflection. |
| Normalization and scoring | The same code that the Real Test Runner uses | Part 1 and Part 2 scores mean the same thing |

### 9.3 Prompt layout for caching [Proposed]

| Layer | Content | Shared by |
|---|---|---|
| L1 | Tester instructions and output format (the agent wrapper) | Every tester call in the run |
| L2 | The submission's markdown for the document scope, in a fixed order (document type, then document ID), with a fixed header per document | Every field with the same document scope, and every candidate prompt, on that submission |
| L3 | Field definition and the **candidate prompt** | One call |

The documents come **before** the field prompt, so every candidate and every field on the same submission reads one cached prefix. If the agent places the field prompt before the documents, keep the agent's wording and contract, but keep this order. Track the effect with the agreement rate (9.5). [Open: Q20]

### 9.4 Answers and scoring [Proposed]

- Status `FOUND` with a value, or `NOT_FOUND`.
- A field whose GT is empty is correct only with `NOT_FOUND`.
- Values are normalized by field type (dates, numbers and money, names, lists) before comparison. There is no substring matching.
- A call that errors is retried once. If it still fails, it counts as a miss and is not cached.
- Every answer is stored with its reasoning (10.13).

### 9.5 Fidelity tracking: how close is the tester to the agent? [Proposed]

- **Agreement rate.** Every real test (Phase D) also runs the tester with the same approved prompts on the same submissions. This is cheap. For each field: agreement = pairs where the tester and the agent give the same normalized value ÷ pairs tested.
- **Tester gaps.** Part 3 counts triaged `PROMPT` cases that the tester could not reproduce.
- If a field's agreement drops below `OPTIMIZER_TESTER_MIN_AGREEMENT` (default 0.9), or tester gaps keep growing, the portal flags that the tester needs to be brought closer to the agent (for example, wrapper or model settings). Both numbers are in every run report.

## 10. GEPA strategy

### 10.1 One GEPA instance per field [Decided]

- **One `gepa.optimize` instance per field**, all running at the same time, in Part 1 and in Part 3. Each has its own minibatch sampling, reflection, acceptance, Pareto frontier, budget, and stop rule.
- Because the tester scores one field at a time, the instances are **fully independent**. They share only the markdown in memory, the evaluation cache, the In-built Tester, and the Reflection Gateway, which together enforce the Azure OpenAI rate limits.
- GEPA's mechanisms are used **as they are**. Project code lives only in GEPA's extension points. There is no custom optimization loop and no fork of GEPA.

### 10.2 What is native GEPA and what is ours

| Mechanism | Source | Notes |
|---|---|---|
| Minibatch sampling | GEPA native (Part 1). Custom `batch_sampler` in Part 3 (10.8). | Same seed and submission list in every instance |
| Parent evaluated on the minibatch | GEPA native, through `adapter.evaluate` | In-built tester. Usually served from the cache. |
| Reflection and new prompt | GEPA native, through `make_reflective_dataset` and `propose_new_texts` | Our reflection input (10.6), code checks, one repair |
| Child evaluated on the same minibatch | GEPA native | In-built tester |
| Accept or reject | GEPA hook: `acceptance_criterion` | Our minibatch gate, stepped screen (10.5), and Part 3 regression rules (10.8) |
| Full evaluation of an accepted candidate | GEPA native | Served **entirely from the cache**, because the screen already scored all N |
| Pareto frontier, parent selection | GEPA native | `candidate_selection_strategy="pareto"`, instance frontier |
| Budget and stopping | GEPA native: `max_metric_calls`, `stop_callbacks` | Our threshold, call budget, and plateau callbacks (10.9) |
| Records | GEPA native: `callbacks` | Every event to MongoDB (10.13) |

**Builder rule:** if a behaviour can be had from a GEPA parameter or hook, use it. Do not re-implement sampling, Pareto selection, or budgeting. Pin the GEPA version and confirm at startup that it supports every hook listed here (Q18).

### 10.3 Data: all N submissions, no split [Decided]

- All N validated submissions are used for optimization **and** for the 95% measure. N varies by LOB. In GEPA terms, `trainset = valset = all N`.
- There is no holdout. Real behaviour is checked by the user in Part 2.
- **Evaluation order.** At run start, the optimizer builds one fixed order of all N submissions. It is **stratified** (broker, document-type mix, and field presence spread evenly) and **seeded** (`OPTIMIZER_RANDOM_SEED`). It is saved in the run manifest and defines the screen stages.
- **Field coverage.** If a field is present in fewer than `OPTIMIZER_MIN_FIELD_PRESENCE` of the N submissions, the preflight fails for that field. Keep submissions where a field is correctly absent, so prompts are tested for not inventing values.
- **Target count:** `needed = ceil(OPTIMIZER_TARGET_SCORE × N)`. With N = 100 and 95%: **95** correct.

### 10.4 Minibatch [Proposed]

- Size `OPTIMIZER_MINIBATCH_SIZE` (default **10**), passed to GEPA as `reflection_minibatch_size`.
- Part 1: GEPA's default epoch-shuffled sampling over all N. Every submission is seen before any repeats.
- Part 3: see 10.8.
- **[Open] Q13:** in Part 1, uniform sampling, or weighted toward current failures.

### 10.5 Acceptance: minibatch gate, then stepped screen [Decided]

The screen lives **inside** GEPA's `acceptance_criterion`. GEPA calls it after the child has been scored on the minibatch, and before GEPA's own full evaluation.

**Step 1: minibatch gate (GEPA's standard rule).** The child must score higher than its parent on the same minibatch. If not, reject.

**Step 2: stepped screen** at `OPTIMIZER_EVAL_STAGES` (default `0.25, 0.5, 0.75, 1.0`) of N.

| Stage | N = 100 | N = 60 | N = 240 |
|---|---|---|---|
| 1 | 25 | 15 | 60 |
| 2 | 50 | 30 | 120 |
| 3 | 75 | 45 | 180 |
| 4 | 100 | 60 | 240 |

- **Stage size** = `ceil(fraction × N)`, at least `OPTIMIZER_EVAL_MIN_STAGE_SIZE` (default 10). Duplicate sizes are removed. If N is at most the minimum size, there is one stage: all N.
- **Nested stages.** Stage *k* is the first *size_k* submissions of the evaluation order. Each stage contains the previous one, so the next stage tests **only the new submissions**. Reaching 100% costs N tester calls in total.
- **Cache first.** Submissions already scored for this exact prompt are not tested again.
- **Compare like with like.** Every candidate in the pool was scored on all N (the seed by the baseline, the others by passing stage 4), so the parent's result on every submission is known. At each stage, compare child and parent on the **same** set.
- **Continue** if the child's correct count on the stage set ≥ the parent's correct count on that set, minus `OPTIMIZER_STAGE_TOLERANCE` (default 0).
- **Early reject:** if the child's misses so far already exceed the parent's misses on all N, reject.
- **Accept** after the last stage. GEPA then runs its native full evaluation (served from the cache) and updates the Pareto frontier.
- `OPTIMIZER_STAGE_RULE=not_worse` (default) accepts a child that ties its parent on all N, so the Pareto frontier can keep it if it is best on some submissions. `strictly_better` accepts only a child that beats its parent (Q17).

| Outcome of one child (N = 100) | Tester calls |
|---|---|
| Rejected at the minibatch gate | 10 |
| Rejected at stage 1 | about 25 |
| Rejected at stage 2 or 3 | about 50 or 75 |
| Accepted | 100 in total |

### 10.6 Reflection input [Decided: full markdown default, configurable]

Each reflection call is for **one field**, made by that field's GEPA instance through the adapter: `make_reflective_dataset` builds the records, and `propose_new_texts` sends the call through the Reflection Gateway and runs the code checks (one repair allowed; a version that still fails is discarded before any tester call). Its input:

1. The field definition: name, type, sources, extraction hint.
2. The knowledge node.
3. The current prompt.
4. Up to `OPTIMIZER_REFLECTION_MAX_EXAMPLES` failing submissions, each with the expected value, the tester's value **and reasoning**, and **document text**:
   - `OPTIMIZER_USE_FULL_MARKDOWNS=true`: the **entire markdown** of each document. No chunking.
   - `OPTIMIZER_USE_FULL_MARKDOWNS=false`: excerpts around the GT value and around the wrong prediction (window = `OPTIMIZER_EXCERPT_WINDOW_CHARS`). If the GT value cannot be found in the text, use the full markdown of that submission's source documents.
   - `OPTIMIZER_REFLECTION_SOURCE_DOCS_ONLY=true`: send only the documents whose type is in the field's sources.
5. Optional, recommended: one or two **passing** examples, so the new prompt does not break what already works.
6. **Part 3 only:** for every triaged case of the field, the **extraction agent's value and reasoning** and the reviewer's note, marked as "real agent failure". For tester-gap cases, this is the only evidence of the failure.

**Token guard (full mode):** if the input exceeds `OPTIMIZER_REFLECTION_MAX_TOKENS`, drop failing examples (the largest first) until it fits. **Never cut a document in the middle.** If a single example does not fit, log it and skip that example in reflection. It still counts in the score.

**Context mode (`OPTIMIZER_REFLECTION_CONTEXT_MODE`)** decides which documents go into each field's call. It is the main lever for prompt caching (10.12).

| Mode | Documents in each field's call | Caching | Call size |
|---|---|---|---|
| `shared` (default) | The **same** minibatch documents for every field, in the same order. Failures refer to them by submission ID. `SOURCE_DOCS_ONLY` and `MAX_EXAMPLES` do not filter documents in this mode. They only limit which failures are listed. | Best: every field's call on the same minibatch shares one large prefix | Larger |
| `minimal` | Only that field's failing submissions (up to `MAX_EXAMPLES`), and only its source documents if `SOURCE_DOCS_ONLY=true` | Poor: each field has a different prefix | Smaller |

Rule: use `shared` when the shared block plus the largest per-field tail fits in `OPTIMIZER_REFLECTION_MAX_TOKENS`. Otherwise, fall back to `minimal` for that minibatch and log the fallback.
### 10.7 Evaluation cache [Proposed]

- Key: `(run_id, field, prompt_hash, submission_id, tester_config_hash)`. Value: status, value, reasoning, expected value, correct or not. Stored in MongoDB (`tester_answers`, 10.13).
- `tester_config_hash` covers the model deployment, wrapper version, document scope, and GT version. A change to any of them makes old answers unusable.
- The cache serves: parents on minibatches, overlap between minibatch and screen, overlap between stages, and GEPA's native full evaluation after a child passes the screen.
- Answers that came back with an error are not cached.
- Part 3 starts with a fresh regression baseline (F4), so GT corrections from triage are always reflected.

### 10.8 Part 3: repair mode [Decided rules, Proposed details]

**Input:** a repair request (Phase E) with, per affected field, the approved prompt version and the triaged `PROMPT` cases: submission, expected value, the agent's value and reasoning, and the reviewer's note.

**Setup**
1. **Protected set (F4).** The approved prompt on all N with the tester. Every submission it gets right is protected.
2. **Reproduce (F5).** The approved prompt on each triaged case with the tester:
   - Tester also wrong → `REPRODUCED`. GEPA can score fixes for it.
   - Tester right → `TESTER_GAP`. The tester cannot show this failure. It is used as reflection evidence only, and its fix is marked **"verify in Part 2"**.
   - If the triaged submission is not among the N (a new submission the user uploaded for testing), its markdown is prepared first (Phase A), and it joins the evaluation set for this run.
3. One GEPA instance per affected field, **seeded with the approved prompt**. Fields without triaged cases are not touched.

**Sampling.** A custom `batch_sampler`: every minibatch contains all `REPRODUCED` cases of the field (up to half the minibatch, `OPTIMIZER_REPAIR_MINIBATCH_TRIAGED_SHARE`), and the rest is drawn from the other N submissions in epoch order.

**Reflection.** Includes the agent's value and reasoning for **all** triaged cases of the field, reproduced or not (10.6, item 6).

**Acceptance (inside `acceptance_criterion`)**
1. **Minibatch gate:** the child fixes more reproduced cases than its parent on the minibatch, or ties on them and scores higher on the minibatch overall.
2. **Stepped screen with the regression rule.** At every stage: **no protected submission may break** (allowed breaks: `OPTIMIZER_REGRESSION_TOLERANCE`, default 0). Reject at the first break.
3. **Final check at 100%:** the field is at ≥ `needed` on all N, and no protected submission is broken.

**Stop**

| Condition | Field result |
|---|---|
| All reproduced cases fixed, regression clean | `REPAIRED` |
| Some reproduced cases fixed, plateau or budget reached | `PARTIAL`: the best accepted candidate, with the cases still failing listed |
| No accepted candidate | `NOT_REPAIRED`: the approved prompt stays |
| Only tester-gap cases | `GAP_ONLY`: GEPA still proposes a revision from the agent's reasoning, accepted on the regression rule alone, marked "verify in Part 2" |

**Output:** a new prompt version with status `CANDIDATE` (Section 13), with the repair report.

### 10.9 Stop conditions [Proposed]

**Part 1, per field (stop callbacks)**

| Condition | Field status |
|---|---|
| A candidate scores ≥ `needed` correct on all N | `DONE` |
| No candidate accepted for `OPTIMIZER_PATIENCE` iterations | `STALLED` |
| The field's share of `OPTIMIZER_MAX_TESTER_CALLS` or `OPTIMIZER_MAX_ITERATIONS` used | `BUDGET` |

**Per run**

| Condition | Stop reason |
|---|---|
| Every field has stopped | `COMPLETE` |
| Total `OPTIMIZER_MAX_TESTER_CALLS` used | `BUDGET_CALLS` |
| Tester error rate > `OPTIMIZER_MAX_FAILURE_RATE` in a window of calls | `PIPELINE_FAILURE` |
| User cancels | `CANCELLED` |

**Budget counting.** GEPA's `max_metric_calls` counts its own evaluate calls, including cached ones. The **real** budget is the number of tester calls actually sent to Azure OpenAI. The tester counts them, and a stop callback enforces `OPTIMIZER_MAX_TESTER_CALLS`. Set `max_metric_calls` high so it never stops a run first. Reflection calls have their own cap (`OPTIMIZER_MAX_REFLECTION_CALLS`).

A stopped field keeps its **best** prompt (highest score on all N), not its last one.

### 10.10 Cost model [Proposed]

Tester calls for one Part 1 field iteration:

```
child on minibatch        m   (parent usually cached)
+ screen, if gate passes  up to N in total (only the new part of each stage)
```

Plus, per run: the baseline (N × number of fields) and the reflection calls (one per iteration per field, plus repairs of failed code checks).

**Illustrative Part 1 example** (N = 100, m = 10, 2 fields, 30 iterations each; per field, 12 children pass the gate, of which 6 stop at stage 1, 3 at stage 2 or 3, and 3 are accepted):
- Baseline: 2 × 100 = 200
- Minibatches: 2 × 30 × 10 = 600
- Screens: 2 × (6 × ~20 + 3 × ~55 + 3 × ~95) ≈ 1,140
- **About 1,940 tester calls and 60 reflection calls.** Most of each tester call is the cached submission prefix (10.12).

**Part 3** is usually much smaller: one baseline of N per affected field, a few iterations, and screens that stop at the first broken protected case.

The portal shows an estimate before the user starts a run.

### 10.11 Parallelism [Decided]

| Level | Runs in parallel |
|---|---|
| Fields | One GEPA instance per field, all at once |
| Tester calls | All calls of a minibatch, a stage, or a baseline at once, up to `OPTIMIZER_TESTER_CONCURRENCY` and the Azure rate limits |
| Reflection | Instances reflect at the same time, through the Reflection Gateway |
| Scoring | Each answer is scored as it arrives |

**Sequential by necessity (inside one instance, one iteration):** parent on minibatch → reflection → child on minibatch → stage 1 → 2 → 3 → 4 → native full evaluation (from cache).

**Time savers:** parents come from the cache; the warm-up for a submission's prefix is done once and shared by every field and candidate; reflection prefixes are built while tester calls are still running; a field that has stopped makes no further calls.

### 10.12 Prompt caching (Azure OpenAI, GPT-5.4) [Decided: caching required; Proposed: mechanism]

Azure OpenAI caches automatically when a request begins with the **same prefix** as an earlier request. There are no explicit cache markers. The prompt layout is what makes caching work.

**Azure behaviours this design depends on** (verify in the spike, 10.14):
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

Tester call: see 9.3 (L1 wrapper, L2 the submission's markdown, L3 the candidate prompt).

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
| Tester | `{run_id}:{submission_id}:{doc_scope_hash}:test:{shard}` |
| Reflection | `{run_id}:{minibatch_hash}:reflect:{shard}` |
| Validation agent | `{workspace_id}:{submission_id}:validate` |

**Shared gateways.** Each field's GEPA instance makes its own calls. The **In-built Tester** and the **Reflection Gateway** sit between the instances and Azure OpenAI. They build each shared prefix once, assign cache keys and shards, and run the warm-ups (Rules 5 and 6) across instances. Every call and its token usage is written to MongoDB (10.13).

**Rule 5: Shard the fan-out.** Keep each key under about 15 requests per minute. Split the calls that share a prefix into shards of `OPTIMIZER_PROMPT_CACHE_SHARD_SIZE`. Each shard has its own key. Example: 30 calls on one submission's prefix with shard size 10 give 3 shards. Each shard writes the prefix once and reads it 9 times.

**Rule 6: Warm, then fan out.** For each shard, send one call first. When it returns, send the rest of the shard in parallel. Different shards (and different submissions) warm at the same time. Without warm-up, simultaneous calls all miss, because nothing is cached yet. Controlled by `OPTIMIZER_PROMPT_CACHE_WARMUP`.

**Rule 7: Keep prefixes warm.** A submission's tester prefix is reused across iterations whenever that submission returns in a minibatch or a screen. Tester calls are fast, so gaps are often inside the in-memory cache lifetime, but do not count on it. Extended retention (`OPTIMIZER_PROMPT_CACHE_RETENTION`) helps most here, if the spike confirms support. L1 hits across iterations depend on timing and on extended retention (`OPTIMIZER_PROMPT_CACHE_RETENTION`).

**Rule 8: Measure.** Record `cached_tokens` and total input tokens from the usage data of every response. Compute the hit rate per run, per field, per caller (tester, reflection, validation), and per shard. A falling hit rate means that something is changing the prefix. Show it in the run report.

**Expected effect (illustrative):** one submission prefix of 40k tokens, used by 2 fields × 20 candidates over a run = 40 tester calls. Without caching: 1.6M full-price input tokens for that submission. With caching: about 40k at full price plus 1.56M at the cached rate, plus the short tails. Actual prices depend on the deployment type.

### 10.13 Persistence: everything in MongoDB, nothing on local disk [Decided]

Every output of the optimizer and of every GEPA instance is written to **MongoDB** as it happens. Nothing is kept in local files: no GEPA run folders, no journey files, no local logs as a record.

| Collection | One document per | Content |
|---|---|---|
| `optimization_runs` | run | Part (1 or 3), run manifest (inputs snapshot, evaluation order, stage sizes, configuration, GEPA version, tester config), status, stop reason, timings, report |
| `field_runs` | run × field | GEPA instance settings, status, best candidate, iterations, calls used, stop reason; Part 3: protected set, reproduced and gap cases, repair result |
| `candidates` | prompt candidate | Field, text and hash, parent, origin (`seed`, `approved`, `reflection`, `repair`), outcome (`discarded_by_checks`, `rejected_minibatch`, `rejected_stage_k`, `rejected_regression`, `accepted`), minibatch and stage scores, score on all N, diff from parent |
| `tester_answers` | field × prompt × submission × tester config | The evaluation cache (10.7): status, value, reasoning, expected, correct, token usage |
| `reflections` | reflection call | Field, iteration, parent, prefix hash, per-field tail, reply, token usage (`cached_tokens` included), latency |
| `prompt_prefixes` | shared prefix | Prefix text stored **once** per hash (tester and reflection). Large ones in GridFS. |
| `stage_screens` | screen of one child | Stage by stage: set size, child and parent counts, broken protected cases (Part 3), decision |
| `pareto_snapshots` | field × iteration | GEPA's frontier: candidates and the submissions each one wins |
| `gepa_state` | field × iteration | Serialized GEPA state, for resume |
| `run_events` | event | The live progress feed for the portal |

**Rules**
- Writes happen in GEPA's callbacks and in the tester and gateway, **before** the next step starts. A crash never loses a completed step.
- **Do not pass a persistent `run_dir` to GEPA.** If the pinned GEPA version needs a directory to resume, the optimizer writes the latest `gepa_state` from MongoDB to a temporary directory at resume time and deletes it afterwards. The temporary directory is never a source of truth (Q19).
- Application logs go to the platform log service with the correlation fields of Section 18.
- Documents over MongoDB's size limit go to GridFS, referenced from the parent document.

### 10.14 Caching spike (do this first) [Proposed]

Caching behaviour can differ between Azure and OpenAI, between the Chat Completions and Responses APIs, and between models. Before you build the tester and reflection clients, run a short spike on the **actual** GPT-5.4 deployment:

| # | Test | Decides |
|---|---|---|
| 1 | Two identical 20k-token prompts a few seconds apart, through Chat Completions and through Responses. Compare `cached_tokens`. | `OPTIMIZER_LLM_API` |
| 2 | Send `prompt_cache_retention: "24h"`. Is it accepted? Does a prefix still hit after 15 minutes? | `OPTIMIZER_PROMPT_CACHE_RETENTION` |
| 3 | Send 25 calls with the same prefix and key within one minute. Plot the hit rate per call. | `OPTIMIZER_PROMPT_CACHE_SHARD_SIZE` |
| 4 | Fire 10 calls at once with no warm-up vs warm-up with 1 call then 9. Compare hits. | `OPTIMIZER_PROMPT_CACHE_WARMUP` |
| 5 | Change one character in L3, then in L2. Confirm that the L3 change keeps the L2 hit and the L2 change loses it. | Validates Rules 1–3 |

Record the results in the repository documentation. The client must read all of these choices from configuration, so that a later Azure change needs only a config update.

## 11. Real testing path (Part 2)

This is the **only** place the extraction agent is called, and only for submissions the user selects. [Decided]

### 11.1 Non-prod topology [Open: D1, dedicated instance assumed]

| | Regular non-prod instance | Onboarding instance (assumed) |
|---|---|---|
| Code | Same image and version as prod | Same image and version as prod |
| Trigger topic | Intake topic | `onboarding.extraction.requests` |
| Prompt store | Runtime prompt store (frozen prompts) | **Onboarding prompt store** (approved versions under test) |
| Output container | Regular output | `onboarding-output` |
| Used by | QA, through intake | Real Test Runner only |

This works without code change only if the topic name, the prompt store target, and the output container are **configuration** in the extraction agent (Q7). Option A (one shared instance) would make real tests read the same prompt store as QA, so a real test could change QA's prompts while it runs.

### 11.2 Real-test round trip

The Real Test Runner calls this once per real test. Build it as one function: `run_real_test(test_id, approved_versions, submission_ids) → per-field results`.

| Step | Caller | Callee | Action |
|---|---|---|---|
| R1 | Real Test Runner | MongoDB | Writes each field's **approved** prompt to the onboarding prompt store |
| R2 | Real Test Runner | Blob | **Clone:** server-side copy of each selected submission's raw documents to a clone ID (11.4). Copies must be byte-identical. |
| R3 | Real Test Runner | Kafka `onboarding.extraction.requests` | One trigger per clone ID (intake event schema, workspace metadata) |
| R4 | Kafka | Extraction Agent | Consumes. Processes the submissions in parallel. |
| R5 | Extraction Agent | Blob, MongoDB (black box) | Reads the documents and prompts, extracts, writes one JSON per clone ID to `onboarding-output`, with value and reasoning per field |
| R6 | Blob → Event Grid → Bridge | Kafka `onboarding.extraction.completed` | Completion event, key = clone ID |
| R7 | Real Test Runner | Blob | Consumes the event, reads the JSON |
| R8 | Real Test Runner | Kafka DLQ | Bad events to `onboarding.extraction.completed.dlq` (11.5) |
| R9 | Real Test Runner | MongoDB | Scores each field with the shared normalization code (9.4). Saves value, reasoning, expected, pass or fail. |
| R10 | Real Test Runner | In-built Tester | **Fidelity check:** the same approved prompts on the same submissions with the tester. Saves the agreement per field (9.5). |

**One real test per LOB at a time.** The onboarding prompt store holds one prompt per field (C3), so a second test for the same LOB waits until the first one is complete. Tests for different LOBs can run at the same time if prompt records are keyed by LOB (Q8).

```mermaid
sequenceDiagram
    autonumber
    participant R as Real Test Runner
    participant M as MongoDB
    participant B as Blob
    participant K1 as Kafka requests
    participant X as Extraction Agent
    participant EG as Event Grid
    participant F as Bridge Function
    participant K2 as Kafka completed
    participant DLQ as Kafka DLQ

    R->>M: Write approved prompts to onboarding prompt store
    R->>B: Copy raw docs to clone IDs
    R->>K1: One trigger per clone ID
    K1->>X: Consume
    Note over X: Black box - classify, ADI, chunk, extract
    X->>B: JSON per clone ID - value and reasoning
    B-)EG: BlobCreated
    EG->>F: Event
    F->>K2: Completion event, key = clone ID
    K2->>R: Consume
    R->>B: Read JSON
    alt Valid and belongs to this test
        R->>M: Score and save per-field results
    else Invalid after retries
        R->>DLQ: Original event and error reason
    end
```

### 11.3 Kafka specification (Confluent Cloud)

| Topic | Producer | Consumer | Partitions | Retention | Key |
|---|---|---|---|---|---|
| `onboarding.extraction.requests` | Real Test Runner | Extraction Agent (onboarding instance) | 3 | 3 days (`259200000`) | clone ID |
| `onboarding.extraction.completed` | Bridge Function | Real Test Runner (group `onboarding-realtest`) | 3 | 7 days (`604800000`) | clone ID |
| `onboarding.extraction.completed.dlq` | Real Test Runner | A person, through an alert | 1 | 30 days (`2592000000`) | clone ID |

- All topics: `cleanup.policy=delete`. Replication and `min.insync.replicas` are fixed by Confluent Cloud. Messages carry IDs and paths only.
- **Schemas:** `onboarding.extraction.requests-value` = the intake event schema, registered again and kept in sync with intake (`BACKWARD`). The producer uses `auto.register.schemas=false` and `use.latest.version=true`. The completed and DLQ schemas are new: clone ID, blob path, blob size, event time, Event Grid event ID; the DLQ adds the original event, error reason, retry count, failure time, test ID. Use the same format as the intake topic.
- **Access:** `sa-realtest-runner` WRITE requests, READ completed, WRITE dlq. `sa-extraction-onboarding` READ requests. `sa-blob-bridge` WRITE completed. No account has access to the intake topic or a production cluster.
- **Clients:** producers `acks=all`, `enable.idempotence=true`. Consumer `enable.auto.commit=false`; commit after the result is stored or sent to the DLQ.
- **Event Grid:** `BlobCreated` only, container `onboarding-output` only, subject ends with `.json`. Delivery is at-least-once.

### 11.4 Identifiers

| ID | Format | Example |
|---|---|---|
| Real test ID | `t{NNNN}` per workspace | `t0007` |
| **Clone submission ID** | `{original}__{test_id}` | `SUB-1__t0007` |

The clone ID is the correlation key on the Blob paths, both Kafka topics, the output JSON, and the result records. GT is found with the original ID. **Confirm (Q5, Q6):** the agent puts the submission ID in the output path, accepts this ID format, and needs no intake data from outside Blob.

### 11.5 Event handling

| Situation | Action |
|---|---|
| Duplicate completion event (clone ID already has a result) | Skip |
| Event for a test that is no longer active | Skip and log |
| Malformed event, or clone ID not in the expected pattern | DLQ |
| JSON missing, empty, or invalid | Retry 3 times, then DLQ. Submission `FAILED`. |
| No event before `REALTEST_TIMEOUT_SECONDS` | Check Blob directly once. If there is no file, `FAILED`. |
| A field missing from the JSON | That field fails, with "missing from agent output" |

`FAILED` submissions are shown separately. "The prompt is wrong" and "the pipeline failed" are different problems, and pipeline failures never go to triage as prompt problems.

### 11.6 Expected agent output [Decided content, Open format]

For each field, the JSON must carry at least the **value** and the **reasoning** (C4). Document ID and quote are used if present. Confirm the exact JSON shape before building the parser (Q21).

## 12. Triage

### 12.1 Purpose [Decided]

Only real prompt problems may reach Part 3. Triage sorts every failed field-and-submission pair from a real test by cause, using the agent's value and reasoning, before anything is sent to the optimizer.

### 12.2 Verdicts

| Verdict | Meaning | Typical evidence | Routed to |
|---|---|---|---|
| `PROMPT` | The agent had the right document and text, and still answered wrong | Reasoning cites the right document but picks the wrong value, or misreads an instruction | **Part 3** (repair request) |
| `CLASSIFICATION` | The document holding the value was given the wrong type, so it was not in view for the field | Reasoning says the value was not found, or cites the wrong document type | Extraction agent owners |
| `CHUNKING` | The text holding the value was not in what the agent saw | Reasoning shows a partial document, or the value sits across a chunk boundary | Extraction agent owners |
| `GT_WRONG` | The agent was right and the ground truth is wrong | Reasoning and documents support the agent's value | Ground-truth correction (Phase B) |
| `OTHER` | Anything else (pipeline, format, agent error) | | Extraction agent owners, with a note |

### 12.3 Rules [Proposed]

- A person records every verdict. An optional **triage assistant** (an LLM call over the agent's reasoning and the markdown) may suggest a verdict, but never decides one.
- Each verdict carries a short note. For `PROMPT`, the note says what the agent did wrong ("took the quote date").
- A repair request contains only `PROMPT` cases, grouped by field.
- Every verdict is stored in MongoDB (`triage_cases`), including the ones that don't go to Part 3. Recurring `CLASSIFICATION` and `CHUNKING` causes are reported to the agent's owners.
- A `GT_WRONG` verdict updates the ground truth through the normal override flow. The next Part 3 regression baseline (F4) uses the corrected value.

## 13. Prompt versions and approval

### 13.1 Lifecycle [Decided intent, Proposed mechanism]

Every prompt the user can review is a **prompt version**: one prompt per field, numbered within the workspace.

| Status | Set by | Meaning |
|---|---|---|
| `DRAFT` | Optimizer, end of Part 1 | Reached its result in Part 1. Not yet reviewed. |
| `CANDIDATE` | Optimizer, end of Part 3 | A repair of an approved version. Not yet reviewed. |
| `APPROVED` | User | Reviewed. Can be used in real tests. Starting point for Part 3. |
| `REJECTED` | User | Not accepted. Kept for history. |
| `SUPERSEDED` | System | A newer version of the field was approved |
| `FROZEN` | User | Final. Copied to the runtime prompt store. |

### 13.2 Rules

- Only `APPROVED` versions reach the onboarding prompt store and real tests. [Proposed]
- Part 3 always starts from the field's current `APPROVED` version. [Decided]
- A version stores its prompt text, parent version, origin run, accuracy on all N (tester), real-test history, triage cases it was meant to fix, its "verify in Part 2" cases, approver, and times.
- The review screen shows: the text, the diff from the parent, accuracy on all N, remaining misses, and for a `CANDIDATE`, the repair report (fixed, still failing, verify in Part 2, regression result).
- **Freeze** needs an `APPROVED` version per field with at least one completed real test (S5). The frozen set is copied to the runtime prompt store as a new versioned record. Earlier frozen sets are kept.

## 14. Configuration (`.env`)

Optimizer settings are read **once at run start** and saved in the run manifest. Changes never affect a run in progress. Secrets come from Key Vault or the platform's secret store in deployed environments; `.env` is for local development only.

### 14.1 Optimizer: loop and budget

| Variable | Default | Meaning |
|---|---|---|
| `OPTIMIZER_TARGET_SCORE` | `0.95` | Per-field threshold on all N **[Decided]** |
| `OPTIMIZER_MIN_FIELD_PRESENCE` | `10` | Minimum submissions (of N) in which a field is present |
| `OPTIMIZER_MINIBATCH_SIZE` | `10` | GEPA `reflection_minibatch_size` |
| `OPTIMIZER_EVAL_STAGES` | `0.25,0.5,0.75,1.0` | Screen stages as fractions of N **[Decided]** |
| `OPTIMIZER_EVAL_MIN_STAGE_SIZE` | `10` | Smallest stage, in submissions |
| `OPTIMIZER_STAGE_RULE` | `not_worse` | `not_worse` or `strictly_better` (10.5) |
| `OPTIMIZER_STAGE_TOLERANCE` | `0` | Submissions a child may trail its parent by at a stage |
| `OPTIMIZER_MAX_ITERATIONS` | `30` | GEPA iterations per field |
| `OPTIMIZER_MAX_TESTER_CALLS` | `5000` | Real budget: tester calls sent to Azure OpenAI per run |
| `OPTIMIZER_MAX_REFLECTION_CALLS` | `200` | Reflection calls per run, repairs included |
| `OPTIMIZER_PATIENCE` | `5` | Iterations without an accepted candidate before a field is `STALLED` |
| `OPTIMIZER_MAX_FAILURE_RATE` | `0.20` | Tester error rate that stops the run |
| `OPTIMIZER_GEPA_MAX_METRIC_CALLS` | `100000` | GEPA's own counter. Set high. |
| `OPTIMIZER_GEPA_VERSION` | pinned | Checked at startup (Q18) |
| `OPTIMIZER_RANDOM_SEED` | `42` | Evaluation order and GEPA's sampler (same in every instance) |
| `OPTIMIZER_DRY_RUN` | `false` | Run preflight and setup, but make no tester or reflection calls |
| `OPTIMIZER_MONGO_GRIDFS_THRESHOLD_BYTES` | `8000000` | Documents above this go to GridFS |

### 14.2 In-built tester

| Variable | Default | Meaning |
|---|---|---|
| `TESTER_LLM_DEPLOYMENT` | — | Azure OpenAI deployment that mirrors the agent's extraction model (9.2) |
| `OPTIMIZER_TESTER_TEMPERATURE` | `0` | Or the agent's setting |
| `OPTIMIZER_TESTER_WRAPPER_VERSION` | `v1` | Version of the agent-like wrapper. Part of the cache key. |
| `OPTIMIZER_TESTER_DOC_SCOPE` | `source_types` | `source_types` (mirror classification) or `all` (best caching) |
| `OPTIMIZER_TESTER_CONCURRENCY` | `32` | Tester calls in flight, also bounded by Azure rate limits |
| `OPTIMIZER_TESTER_MIN_AGREEMENT` | `0.9` | Agreement with the agent below which the portal flags the tester (9.5) |

### 14.3 Reflection and Part 3

| Variable | Default | Meaning |
|---|---|---|
| `REFLECTION_LLM_DEPLOYMENT` | — | GPT-5.4 deployment for reflection **[Decided model]** |
| `OPTIMIZER_USE_FULL_MARKDOWNS` | `true` | `true`: entire markdown in reflection. `false`: excerpts. **[Decided]** |
| `OPTIMIZER_REFLECTION_CONTEXT_MODE` | `shared` | `shared` or `minimal` (10.6) |
| `OPTIMIZER_REFLECTION_SOURCE_DOCS_ONLY` | `true` | Only the field's source document types |
| `OPTIMIZER_REFLECTION_MAX_EXAMPLES` | `3` | Failing submissions per reflection call |
| `OPTIMIZER_REFLECTION_INCLUDE_PASSING` | `1` | Passing examples per call |
| `OPTIMIZER_REFLECTION_MAX_TOKENS` | `150000` | Token guard |
| `OPTIMIZER_EXCERPT_WINDOW_CHARS` | `1500` | Excerpt mode only |
| `OPTIMIZER_REFLECTION_CONCURRENCY` | `8` | Reflection calls in flight |
| `OPTIMIZER_REPAIR_MINIBATCH_TRIAGED_SHARE` | `0.5` | Max share of a Part 3 minibatch taken by reproduced cases |
| `OPTIMIZER_REGRESSION_TOLERANCE` | `0` | Protected submissions a Part 3 candidate may break **[Decided: 0]** |

### 14.4 Prompt caching (Azure OpenAI)

| Variable | Default | Meaning |
|---|---|---|
| `OPTIMIZER_LLM_API` | `chat_completions` | `chat_completions` or `responses`, from the spike (10.14) |
| `OPTIMIZER_PROMPT_CACHE_RETENTION` | `in_memory` | `in_memory` or `24h`, if the spike confirms support |
| `OPTIMIZER_PROMPT_CACHE_SHARD_SIZE` | `10` | Calls per cache key in one burst (keep under ~15 per minute) |
| `OPTIMIZER_PROMPT_CACHE_WARMUP` | `true` | One call per shard first, then the rest |
| `VALIDATION_PROMPT_CACHE_KEY_PREFIX` | — | Prefix for validation cache keys |

### 14.5 Models and services

| Variable | Meaning |
|---|---|
| `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_API_VERSION` | Azure OpenAI resource for tester, reflection, and validation |
| `VALIDATION_LLM_DEPLOYMENT` | GPT-5.4 deployment for the validation agent |
| `ADI_ENDPOINT`, `ADI_MODEL_ID`, `ADI_API_VERSION` | Must match the extraction agent's ADI settings |
| `MONGO_URI`, `MONGO_DB_DESIGN` | Design-time database (inputs and all optimizer records) |
| `MONGO_DB_ONBOARDING_PROMPTS`, `MONGO_COLLECTION_ONBOARDING_PROMPTS` | Prompt store read by the onboarding extraction instance (Real Test Runner only) |
| `MONGO_DB_RUNTIME_PROMPTS`, `MONGO_COLLECTION_RUNTIME_PROMPTS` | Runtime prompt store (freeze only) |
| `BLOB_ACCOUNT_URL`, `BLOB_CONTAINER_WORKSPACES` | Prepared documents |

### 14.6 Real Test Runner

| Variable | Meaning |
|---|---|
| `KAFKA_BOOTSTRAP_SERVERS`, `KAFKA_API_KEY`, `KAFKA_API_SECRET` | Confluent non-prod cluster |
| `SCHEMA_REGISTRY_URL`, `SCHEMA_REGISTRY_KEY`, `SCHEMA_REGISTRY_SECRET` | Schema Registry |
| `KAFKA_TOPIC_REQUESTS`, `KAFKA_TOPIC_COMPLETED`, `KAFKA_TOPIC_DLQ` | `onboarding.extraction.*` |
| `KAFKA_CONSUMER_GROUP` | `onboarding-realtest` |
| `BLOB_CONTAINER_ONBOARDING_INPUT`, `BLOB_CONTAINER_ONBOARDING_OUTPUT` | Clone inputs and agent outputs |
| `REALTEST_TIMEOUT_SECONDS` | Wait for one real test (default `1800`) |
| `REALTEST_CLONE_RETENTION_DAYS` | Delete clone inputs and outputs after this (default `7`) |

The **optimizer has no Kafka or onboarding-container settings**. If any are present in its environment, it refuses to start.

**Startup guard:** every service checks that each endpoint, cluster, database, and container is on a **non-prod allow-list**, and refuses to start otherwise.

## 15. Data stores

### 15.1 Blob layout

```
workspaces/                                  (container: BLOB_CONTAINER_WORKSPACES)
  {workspace_id}/
    submissions/{submission_id}/
      raw/{document_id}.{ext}                 uploaded by the Portal
      markdown/{document_id}.md               written once by the Preparation Service
      adi/{document_id}.json                  raw ADI result, for audit

onboarding-input/                            (container: BLOB_CONTAINER_ONBOARDING_INPUT)
  {clone_id}/...                              byte-identical copy of raw/ for a real test, deleted after retention

onboarding-output/                           (container: BLOB_CONTAINER_ONBOARDING_OUTPUT)
  {clone_id}/...json                          written by the extraction agent, deleted after retention
```

The optimizer reads only `markdown/`. The `onboarding-input` layout must match where the extraction agent looks for a submission's documents (Q5).

### 15.2 MongoDB collections

| Collection | Key | Content | Writer |
|---|---|---|---|
| `workspaces` | ws | LOB, region, metadata, status | Portal |
| `document_types` | ws, type | name, classification hint | Portal |
| `fields` | ws, field | type, sources, extraction hint, seed prompt | Portal |
| `submissions` | ws, sub | broker, document list, upload status | Portal |
| `document_manifest` | ws, sub, doc | content hash, ADI model and version, markdown path, pages, token estimate, document type, status | Preparation Service |
| `ground_truth` | ws, sub, field | value, origin (`USER`, `OVERRIDE`, `TRIAGE_CORRECTION`), validation status, evidence location, version | Portal, Validation Agent |
| `knowledge_nodes` | ws, field, version | knowledge text | Validation Agent |
| `prompt_versions` | ws, field, version | text, status (13.1), parent, origin run, accuracy on all N, real-test history, approver, times | Optimizer, Portal |
| Optimizer records | see 10.13 | `optimization_runs`, `field_runs`, `candidates`, `tester_answers`, `reflections`, `prompt_prefixes`, `stage_screens`, `pareto_snapshots`, `gepa_state`, `run_events` | Optimizer |
| `real_tests` | ws, test | approved versions used, submissions, status, timings, fidelity agreement per field | Real Test Runner |
| `real_test_results` | test, sub, field | agent value, agent reasoning, expected, pass or fail, clone ID | Real Test Runner |
| `triage_cases` | test, sub, field | verdict, note, reviewer, routed to, repair request ID | Portal |
| `repair_requests` | ws, request | fields, triaged cases, approved versions, Part 3 run ID, result | Portal, Optimizer |
| Onboarding prompt store | LOB, field | approved prompt under real test | Real Test Runner |
| Runtime prompt store | LOB, field | frozen prompt | Freeze only |

## 16. State machines

### 16.1 Optimization run (Part 1 or Part 3)

```mermaid
stateDiagram-v2
    [*] --> PREFLIGHT
    PREFLIGHT --> BLOCKED: preflight fails
    BLOCKED --> PREFLIGHT: user fixes inputs
    PREFLIGHT --> SETUP: user starts run
    SETUP --> BASELINE
    BASELINE --> OPTIMIZING
    OPTIMIZING --> OPTIMIZING: GEPA instances iterate
    OPTIMIZING --> COMPLETED: every field stopped
    OPTIMIZING --> FAILED: pipeline failure
    OPTIMIZING --> CANCELLED: user cancels
    COMPLETED --> [*]
    FAILED --> [*]
    CANCELLED --> [*]
```

### 16.2 Field in a Part 1 run

```mermaid
stateDiagram-v2
    [*] --> ACTIVE
    ACTIVE --> ACTIVE: child rejected or accepted
    ACTIVE --> DONE: a candidate reaches target on all N
    ACTIVE --> STALLED: no accepted candidate for PATIENCE iterations
    ACTIVE --> BUDGET: budget share used
    DONE --> [*]
    STALLED --> [*]
    BUDGET --> [*]
```

`DONE` produces a `DRAFT` version that met the target. `STALLED` and `BUDGET` produce a `DRAFT` with its best score, flagged as below target (Q1).

### 16.3 Field in a Part 3 run

```mermaid
stateDiagram-v2
    [*] --> PROTECTING: baseline on all N
    PROTECTING --> REPRODUCING: protected set saved
    REPRODUCING --> REPAIRING: some cases reproduced
    REPRODUCING --> GAP_ONLY: no case reproduced
    REPAIRING --> REPAIRED: all reproduced fixed, regression clean
    REPAIRING --> PARTIAL: some fixed, plateau or budget
    REPAIRING --> NOT_REPAIRED: nothing accepted
    GAP_ONLY --> [*]
    REPAIRED --> [*]
    PARTIAL --> [*]
    NOT_REPAIRED --> [*]
```

### 16.4 Prompt version

```mermaid
stateDiagram-v2
    [*] --> DRAFT: Part 1 result
    [*] --> CANDIDATE: Part 3 result
    DRAFT --> APPROVED: user approves
    CANDIDATE --> APPROVED: user approves
    DRAFT --> REJECTED: user rejects
    CANDIDATE --> REJECTED: user rejects
    APPROVED --> SUPERSEDED: newer version approved
    APPROVED --> FROZEN: user freezes after a real test
    FROZEN --> [*]
    REJECTED --> [*]
    SUPERSEDED --> [*]
```

### 16.5 Triage case

```mermaid
stateDiagram-v2
    [*] --> OPEN: real-test failure
    OPEN --> PROMPT: verdict
    OPEN --> CLASSIFICATION: verdict
    OPEN --> CHUNKING: verdict
    OPEN --> GT_WRONG: verdict
    OPEN --> OTHER: verdict
    PROMPT --> IN_REPAIR: added to repair request
    IN_REPAIR --> FIXED: Part 3 fixed and real test passed
    IN_REPAIR --> VERIFY_IN_PART_2: tester gap, fix not yet proven
    VERIFY_IN_PART_2 --> FIXED: real test passed
    VERIFY_IN_PART_2 --> OPEN: real test failed again
    IN_REPAIR --> OPEN: not repaired
    GT_WRONG --> CLOSED: GT corrected
    CLASSIFICATION --> CLOSED: reported to agent owners
    CHUNKING --> CLOSED: reported to agent owners
    OTHER --> CLOSED: reported to agent owners
    FIXED --> [*]
    CLOSED --> [*]
```

### 16.6 Ground-truth value

```mermaid
stateDiagram-v2
    [*] --> ENTERED
    ENTERED --> CONFIRMED: validation agent agrees
    ENTERED --> FLAGGED: validation agent disagrees
    FLAGGED --> CONFIRMED: user confirms original
    FLAGGED --> OVERRIDDEN: user enters new value
    CONFIRMED --> OVERRIDDEN: triage GT_WRONG correction
    CONFIRMED --> [*]
    OVERRIDDEN --> [*]
```

Only `CONFIRMED` and `OVERRIDDEN` values are used for scoring.

## 17. Failure handling

| Situation | Detected by | Action | Effect |
|---|---|---|---|
| Tester call error or rate limit | Tester | Retry with exponential backoff, once more after that. Then a miss, not cached. | Miss for that pair |
| Tester answer not in the expected format | Tester | One repair request to the LLM, then a miss | Miss |
| Tester error rate > `OPTIMIZER_MAX_FAILURE_RATE` | Optimizer | Stop the run with `PIPELINE_FAILURE` | Run stops |
| Reflection error or rate limit | Reflection Gateway | Retry with backoff. If it still fails, GEPA skips proposing in that iteration. | None |
| Reflection input too large | Adapter | Token guard (10.6) | None |
| New prompt fails code checks after one repair | Adapter | Discarded before any tester call; recorded as `discarded_by_checks` | None |
| One field's GEPA instance fails | Optimizer | That field becomes `FAILED` with the reason. Other fields continue. | That field only |
| Optimizer restarts during a run | Optimizer | Restore each field's latest `gepa_state` and the `tester_answers` cache from MongoDB, and resume | None |
| MongoDB write fails | Optimizer | Retry with backoff. If it still fails, pause the run: no step continues without its record. | Run paused |
| Preparation (ADI) fails for a document | Preparation Service | Retry, then `FAILED`. Preflight blocks the run. | Run blocked |
| Real-test event problems | Real Test Runner | See 11.5 | Pipeline failures shown apart from prompt failures |
| A triaged case's submission has no markdown | Optimizer | Prepare it first (Phase A). Until then, the Part 3 run is blocked. | Run blocked |

## 18. Observability

**Correlation:** every log line and trace carries `workspace_id`, `run_id` (or `test_id`), `part`, `field`, `iteration`, and, where relevant, `submission_id`, `prompt_hash`, or `clone_id`.

| Metric | Why |
|---|---|
| Per-field best score on all N, by iteration | Progress, plateau detection |
| Acceptance rate per field; screen outcomes per stage | Is reflection useful? How much does the screen save? |
| Tester calls and reflection calls used vs budget | Cost control |
| **Prompt cache hit rate** (`cached_tokens` ÷ input tokens) per run, field, caller, shard | Confirms caching works (S10) |
| Uncached input tokens per run | The real LLM cost driver |
| Tester answers served from the cache | Savings from 10.7 |
| Wall-clock per field iteration, split by step | Finds the slowest step (S9) |
| ADI calls by the optimizer, extraction-agent calls by the optimizer | Must always be **0** (S3, S4) |
| **Tester–agent agreement** per field (9.5) | Is Part 1's 95% a good predictor of real behaviour? |
| Tester gaps per Part 3 run | Where the tester cannot see real failures |
| Triage verdicts by cause, per LOB | How many failures are prompt problems vs agent problems |
| Part 3 outcomes: repaired, partial, not repaired, gap only | Repair effectiveness |
| Iterations, calls, and cost to reach the target, per field | The main efficiency measure across LOBs |

**Portal progress view (Part 1 and Part 3):** per field, current, best, and baseline score, a score history line, status, accepted candidates, and cost so far. Part 3 adds fixed, still failing, gap, and protected cases broken (must be 0).

## 19. Preflight check

**Part 1** (Optimize enabled only when all pass)

| Check | Fails when |
|---|---|
| GT complete | A GT value is not `CONFIRMED` or `OVERRIDDEN` |
| Documents prepared | A document's manifest status is not `READY` |
| Field coverage | A field is present in fewer than `OPTIMIZER_MIN_FIELD_PRESENCE` of the N submissions |
| Seed prompts | A field has no seed prompt (Q3) |
| Knowledge nodes | A field has no knowledge node |
| GEPA hooks | The pinned GEPA version lacks a hook listed in 10.2 (Q18) |
| Non-prod guard | A configured resource is not on the non-prod allow-list, or Kafka settings are present in the optimizer |
| Connectivity | MongoDB, Blob, or Azure OpenAI is unreachable |
| No active run | The workspace already has a run in `SETUP`, `BASELINE`, or `OPTIMIZING` |
| **Tester canary** | One tester call on one submission fails, or its answer does not parse |
| Reflection fit (full mode) | The largest single example exceeds `OPTIMIZER_REFLECTION_MAX_TOKENS`. A warning, not a block. |

**Part 3** adds: every field in the repair request has an `APPROVED` version; every case has verdict `PROMPT`; every case's submission has prepared markdown.

**Real test** checks: every selected field has an `APPROVED` version; no other real test for the LOB is running; one canary submission completes the round trip (11.2).

`OPTIMIZER_DRY_RUN=true` runs preflight and setup with no LLM calls.

## 20. Acceptance scenarios

Use these as end-to-end tests.

**Optimizer boundaries**
1. **No agent, no Kafka.** Given a complete Part 1 and Part 3 run, then the optimizer made **0** extraction-agent triggers, published **0** Kafka messages, and made **0** ADI calls.
2. **Markdown once.** Given a run, then every markdown file was read from Blob once at setup and never again.
3. **Nothing on local disk.** Given a completed run, then every candidate (discarded and rejected included), tester answer, reflection, stage result, Pareto snapshot, GEPA state, and event is in MongoDB, and no run file remains on local disk.
4. **Restart from MongoDB.** Given the optimizer is killed mid-run, when it restarts on a fresh machine, then every field's GEPA instance resumes from its latest `gepa_state` with the same evaluation order and frontier.
5. **Non-prod guard.** Given a production endpoint, or Kafka settings in the optimizer's environment, then the optimizer refuses to start.

**Part 1**
6. **Target on all N.** Given N = 100 and a target of 95%, then a field is `DONE` only when a candidate has ≥ 95 correct tester answers on all 100.
7. **Fields independent and parallel.** Given 2 fields, then 2 GEPA instances run at the same time, and a field that reaches its target stops while the other continues.
8. **Stepped screen, nested.** Given a child that passes stage 1 (25), when it moves to stage 2, then only submissions 26–50 of the evaluation order, minus cached ones, are tested.
9. **Early reject.** Given a child that trails its parent on the stage-1 set, then it is rejected and no stage-2 submission is tested.
10. **Native full evaluation is free.** Given a child that passes stage 4, when GEPA runs its own full evaluation, then every answer comes from the cache and no tester call is made.
11. **Real budget.** Given `OPTIMIZER_MAX_TESTER_CALLS=500`, then the run stops after 500 tester calls sent to Azure OpenAI, whatever GEPA's own counter says.
12. **Best, not last.** Given a field whose last accepted candidate scores lower on all N than an earlier one, then the `DRAFT` version holds the earlier, better prompt.

**Tester and caching**
13. **Tester mirrors the agent.** Given `OPTIMIZER_TESTER_DOC_SCOPE=source_types`, then a tester call for a field contains only documents of that field's source types, whole, in the fixed order.
14. **Stable prefix.** Given two candidates for the same field and submission, then their tester calls share a byte-identical L1+L2, and no run ID, timestamp, or candidate text appears in it.
15. **Cache hits.** Given a shard of 10 tester calls on one submission with warm-up, then calls 2–10 report `cached_tokens` covering at least the L1+L2 length (allowing for the provider's granularity).
16. **Full markdown flag.** Given `OPTIMIZER_USE_FULL_MARKDOWNS=true`, then reflection input contains the complete markdown of the failing submissions' documents; given `false`, excerpts, falling back to full source documents when the GT value is not found.
17. **Token guard.** Given examples larger than the limit, then examples are dropped whole and no document is cut.

**Part 2 and triage**
18. **Approved only.** Given a `DRAFT` version, then the user cannot start a real test with it.
19. **User-selected only.** Given a real test on 5 selected submissions, then exactly 5 triggers are published.
20. **Value and reasoning stored.** Given a real test, then every field result has the agent's value, reasoning, expected value, and pass or fail.
21. **Fidelity check.** Given a real test, then the tester runs the same approved prompts on the same submissions and the agreement per field is saved.
22. **Only prompt problems repaired.** Given triage verdicts `PROMPT`, `CLASSIFICATION`, and `GT_WRONG`, then the repair request contains only the `PROMPT` case, and the `GT_WRONG` case updates the ground truth.

**Part 3**
23. **Starts from approved.** Given a repair request, then each affected field's GEPA instance is seeded with its current `APPROVED` version, and unaffected fields have no instance.
24. **Protected set.** Given the approved prompt gets 97 of 100 right with the tester, then those 97 submissions are protected, and any candidate that breaks one of them is rejected at the stage where the break appears.
25. **Reproduce and gap.** Given 3 triaged cases of which the tester gets 1 right, then 2 are `REPRODUCED` and 1 is a `TESTER_GAP`, and the gap case is listed as "verify in Part 2" in the report.
26. **Agent reasoning in reflection.** Given triaged cases, then every reflection call for that field includes the agent's value and reasoning for all of them.
27. **Minibatch includes reproduced cases.** Given 2 reproduced cases and a minibatch of 10, then every Part 3 minibatch for that field contains both.
28. **Candidate needs approval.** Given a successful Part 3 run, then the result is a `CANDIDATE` version, and the onboarding prompt store is unchanged until the user approves it.

**Freeze**
29. **Freeze rules.** Given an `APPROVED` set with at least one completed real test, when the user freezes it, then a new versioned record exists in the runtime prompt store with scores, real-test history, approver, and time, and earlier frozen sets are kept.

## 21. Left to the builder

- Language, framework, and service structure of each component.
- Exact MongoDB schemas and indexes; exact Kafka message schemas (fields are listed above).
- Normalization rules per field type (dates, money, names, numbers, empty values). One shared library for the tester and the Real Test Runner.
- The reflection prompt template. It must use the inputs in 10.6.
- The tester wrapper, as close to the agent's as can be learned (Q20).
- The triage screen and the optional triage assistant.
- The portal UI design.
- Retention jobs, dashboards, and alert routing.
- How the Portal triggers the Preparation Service and the Validation Agent (direct call, queue, or Kafka).

## 22. Open questions

| # | Question | Blocks |
|---|---|---|
| D1 | Real tests on a dedicated onboarding extraction instance (assumed) or on the shared non-prod instance? | Real-test isolation from QA |
| Q1 | When a field stays below 95% in Part 1 after the budget: add GT and rerun, accept a lower score, or escalate? | End of Part 1, the "no engineer" goal |
| Q3 | Where do seed prompts come from: generated from the hint and knowledge node, or a template? | Part 1 setup |
| Q4 | `OPTIMIZER_MIN_FIELD_PRESENCE`: how many of the N submissions must contain a field for 95% to be meaningful? | Preflight |
| Q5 | Exact Blob layout the extraction agent reads and writes. Does the output path contain the submission ID? | Real tests |
| Q6 | Does the agent need intake data from outside Blob, or check the submission ID format? | Clone IDs |
| Q7 | Are the input topic, prompt store target, and output container configurable in the agent? | Dedicated onboarding instance |
| Q8 | Are prompt records keyed by LOB and field? | Parallel real tests for different LOBs |
| Q9 | Does the agent cache prompts in memory? For how long? | A real test must use the approved prompts it wrote |
| Q11 | Are fields fully independent in the agent, or does post-processing combine them? | Per-field optimization |
| Q13 | Part 1 minibatch sampling: uniform, or weighted toward current failures? | 10.4 |
| Q14 | Spike results (10.14): which API caches on GPT-5.4, is 24h retention supported, what shard size holds the hit rate? | Tester and reflection clients |
| Q15 | GPT-5.4 deployment type: Standard or Provisioned? | Cache discount, rate limits, concurrency |
| Q16 | Do a minibatch's documents fit in the context window for `shared` reflection mode, for typical LOBs? | 10.6 |
| Q17 | Stage rule in Part 1: `not_worse` (keeps ties for the Pareto frontier) or `strictly_better`? | 10.5 |
| Q18 | Does the pinned GEPA version support every hook in 10.2: adapter with `propose_new_texts`, `acceptance_criterion`, `stop_callbacks`, `callbacks`, custom `batch_sampler`? | The native design |
| Q19 | Can the pinned GEPA version resume from state restored from MongoDB, or does it need a temporary directory rebuilt from MongoDB? | Restart |
| Q20 | What model, settings, wrapper, and prompt order does the agent use for field extraction? | Tester fidelity (9.2, 9.3) |
| Q21 | The exact JSON shape of the agent's output: where are each field's value and reasoning? | Real Test Runner parser |
| Q22 | Can real tests include submissions outside the N (new uploads)? If yes, do they need ground truth before the test? | Part 2 selection, Part 3 reproduction |
