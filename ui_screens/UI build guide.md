# Extraction Studio: UI build guide for a coding agent

This guide and the PDF `Extraction Studio UI screens.pdf` are one package. The PDF has one screen per page. This guide tells the story of every screen: what it is for, where the user clicks and what happens. References like **PDF p. 15** point to a page of the PDF. Build exactly what the screens show, in Angular, with the rules below. Where this guide and a screenshot disagree on behaviour, this guide wins. Where they disagree on look, the screenshot wins.

The live prototype the screenshots come from is the "Extraction studio prototype" design artifact. Its frame names (for example `WsSubmissions.dc.html`) are given on each PDF page and in the coverage table at the end.

---

## 0. How to use this package

1. Read sections 1 to 5 once. They hold the rules every screen depends on: gating, statuses, colours, levels of detail and the data model.
2. Build in the order of section 9. Each milestone lists the screens (PDF pages) it covers and the checks that prove it works.
3. For each screen, open its PDF page next to its section in 6. The section lists every control, top to bottom, and what it does.
4. Use mock data first (section 8). Every screen must work against the mock services before a real API is connected.
5. Tick the acceptance checklist in section 10 before calling a milestone done.

---

## 1. The product in one page

**Who.** Underwriters, the business users, configure how a field is extracted from insurance submissions and prove it works. They are not engineers. The portal must feel like a guided journey, show only what is needed at a glance and reveal detail on request.

**Why.** The company is moving off a vendor (Bold Penguin) to an in-house extraction engine. Each line of business gets a **workspace**. In it, underwriters define what to extract, provide correct answers on real submissions and let agents check those answers. An optimizer then improves each field's extraction prompt until it is right on at least 90% of submissions. Approved prompts go to QA.

**The journey: four steps, shown at the top of every workspace page (PDF p. 33).**

| Step | Name | Done when |
|---|---|---|
| 1 | Define ontology | The ontology (document types and fields) is approved as version 1 |
| 2 | Build ground truth | 50 submissions each have approved ground truth that the GT validator has checked |
| 3 | Optimize prompts | Each field's prompt is right on 90% of submissions and approved |
| 4 | Hand off to QA | Approved prompts are available to QA |

**The left menu groups the same work by intent (PDF p. 32).**

| Menu group | Items | What happens there |
|---|---|---|
| 1 · Set up | Define ontology, Establish ground truth | Define fields; upload submissions; add, edit and delete ground truth values |
| 2 · Agentic validations and improvements | Workbench | The single place where an underwriter **starts** GT validation and prompt optimization |
| Runs and results dashboards *(view only)* | Validation, Optimization | Everything about runs (live, previous, metrics, details), with no actions except links back to the Workbench |
| 3 · Hand off | Approved prompts | The approval record of every prompt, for QA |

**Two agentic systems produce the results shown in the dashboards.**

- **GT validator.** For each submission and each field, agents check the underwriter's value. A validator (an LLM acting as a senior underwriter) reads every document. Code checks every quote. An independent Decision Model scores the claims. A challenger (an LLM taking the opposite side) argues against the result. Then either it is settled, or a person decides. Results per field: **Confirmed**, **Needs you**, **Checking**, **Waiting**.
- **Optimizer (GEPA).** For one field at a time, rounds of: pick a version and a batch of cases → run → reflect on misses → code check → test → keep only if strictly better → score on all cases. The run stops at the 90% target or when the budget is spent. The winner is confirmed on every case, then checked on held-out cases and on harder versions made by code. A person approves it.

---

## 2. Stack and conventions

- **Angular 17+**, standalone components, **signals** for state (`signal`, `computed`, `input`, `output`), the new control flow (`@if`, `@for`), `OnPush` everywhere.
- **Angular Material 3** with the theme on PDF p. 34: Inter as plain and brand family, density −1, weights 400/500/600. Add `font-variant-numeric: tabular-nums` on `html`.
- **Fonts:** Inter for text, JetBrains Mono for field codes, IDs, values and prompts (class `.mono`).
- **Icons:** Lucide (`@lucide/angular`), one stroke weight, 14 to 16 px in controls.
- **No chart library.** The one chart (accuracy by round) is a small custom SVG component (section 7).
- **Routing:** one route per screen (section 3). Filters, the open row and the selected tab live in **query parameters**, so every state can be linked to. (The prototype fakes this with a short-lived hand-off between pages; the real app uses the URL.)
- **Text:** sentence case everywhere. Labels name things the way an underwriter would. No internal codes in the UI except field codes, submission IDs (`SUB-1044`), run IDs (`VR-0118`, `OR-0231`) and prompt versions (`v3`).
- **Accessibility:** every icon-only button has an `aria-label`. Status is never colour alone: always a word in a chip. Expandable rows use `aria-expanded`. Tables are real tables (`mat-table`). Keyboard: Enter opens, Escape closes drawers and dialogs, Tab moves between controls.

### Colour tokens (use these, nothing else)

| Token | Hex | Use |
|---|---|---|
| ink | `#17191C` | text, primary buttons |
| bg | `#F6F6F3` | page background |
| surface | `#FFFFFF` | cards, tables |
| border | `#E4E4DF`, divider `#EEEEEA` | lines |
| muted text | `#5B6068`, `#6B7078` | secondary text |
| green | fill `#3C8A55`, text `#22663A`, soft `#E5F2E8` | done, confirmed, approved, validated |
| amber | fill `#E9A93A`, text `#7A4E00`, soft `#FBEFD6` | needs you, in review, waiting for approval, changed |
| blue | fill `#2F6FBE`, text `#164A84`, soft `#E6EFFA` | running, checking, ready, links `#1D5FA8` |
| red | fill `#C0453A`, text `#A12B2B`, soft `#FBE7E7` | failed, dropped, still disagreeing, delete |
| neutral | `#F1F1EE` with text `#5B6068` | locked, not started, waiting |

### Button kinds (PDF p. 15, last column)

| Kind | Look | Use |
|---|---|---|
| primary | ink fill, white text | the one main action: Approve ground truth, Approve prompt, Start optimizing |
| outline | white, border | run something: Run validation, Optimize, Classify, Enter N values |
| warn | amber soft | something needs the user: Review N values, Decide in the editor |
| quiet | text only | Details, Cancel, Stop, Full audit |

### Three levels of detail, the same on every list (PDF p. 34)

1. **Row:** the answer only (status, number, one next action).
2. **Show details:** expands under the row and says *why*, in one sentence plus the evidence.
3. **Open / Full audit:** a drawer, dialog or page with the whole trail.

Never show level 3 content at level 1.

---

## 3. Routes and the app shell

| Route | Screen | PDF |
|---|---|---|
| `/workspaces` | Workspaces | p. 2 |
| `/workspaces/new` | Create workspace | p. 3 |
| `/w/:ws/overview` | Workspace overview | p. 4–7 |
| `/w/:ws/ontology` | Define ontology | p. 8–9 |
| `/w/:ws/ground-truth` | Establish ground truth | p. 10–12 |
| `/w/:ws/ground-truth/:sub` (`?review=1`) | Ground truth editor | p. 13–14 |
| `/w/:ws/workbench?view=submission\|field&filter=&expand=&pivot=` | Workbench | p. 15–22 |
| `/w/:ws/runs/validation?submission=SUB-1044&field=fein&audit=steps` | Validation dashboard | p. 23–26 |
| `/w/:ws/runs/optimization?field=requested_liability_limit` | Optimization dashboard | p. 27–30 |
| `/w/:ws/prompts?field=` | Approved prompts | p. 31 |

**Shell for every `/w/:ws/...` page (any workspace page, for example PDF p. 15):**

- Left column, 264 px, white, right border: `PhaseNav` (section 7 and PDF p. 32).
- Main column: padding 30 px 40 px. At the top, a **sticky** white header holding `JourneyBar` (PDF p. 33) with a bottom border and a soft shadow.
- The overview page (PDF p. 4–7) shows the journey inside the page instead of the sticky header.
- The workspaces page and the create page (PDF p. 2–3) have a top bar instead of the left menu: product name, Workspaces and Guides tabs, search and the user.

---

## 4. Rules every screen depends on

### 4.1 Gating (what is locked and why)

1. **Ontology first.** Until the ontology is approved, every other menu item shows a grey lock and "Locked". The menu group explains: "Unlocks when the ontology is approved" (PDF p. 32, draft). The overview says "Approve your ontology to begin" (PDF p. 4).
2. **A submission can be validated only after its ground truth is approved.** Approval needs every document classified and all 17 values entered. Until then, the row's checkbox becomes a grey lock with the tooltip "Validation opens after ground truth is approved" (PDF p. 15, Pioneer Movers).
3. **A field can be optimized only once it is validated on all 50 submissions**, with no values of that field still in review. Until then the field shows a lock with the reason, for example "Locked · values in review" (PDF p. 19, p. 27).
4. **A prompt can be approved only once it reached the 90% target.** Approval always happens in the Workbench, after the evidence dialog (PDF p. 22).
5. **Editing ground truth after validation** marks the submission "Changed since validation". The next action becomes "Re-run validation" (PDF p. 15, Coastal Couriers).
6. **Concurrency.** Up to 2 validations and up to 3 optimizations run at once per workspace; the rest wait in line ("Waiting in line"). A submission is never validated twice at once.
7. **Dashboards are view only.** Validation and Optimization never start, stop, cancel or approve anything. Every action there is a link to the Workbench or to the editor.

### 4.2 Workspace stage (drives the menu, the journey and the overview)

| Stage | Meaning | Screens showing it |
|---|---|---|
| `draft` | Ontology not approved | p. 4, p. 8, p. 32 (first column) |
| `fresh` | Ontology approved, no submissions yet | p. 5, p. 11 |
| `mid` | Building ground truth (22 of 50 validated) | p. 6, p. 10, p. 15–17 |
| `late` | All validated, optimizing | p. 7, p. 18–22, p. 27–30 |

The stage is derived from data, never stored.

### 4.3 Status vocabularies (use these words and colours exactly)

**Submission, ground truth (Establish ground truth page, PDF p. 10).**
`notstarted` Not started (neutral) · `entering` Entering values (blue) · `waiting` Waiting for approval (amber) · `approved` Approved (green).

**Submission, GT validator (Workbench by submission, PDF p. 15).**
`locked` Locked · `ready` Ready · `queued` Waiting in line · `running` Checking n/17 · `review` N to review · `done` Validated · `changed` Changed since run.

**Field result inside one submission (Validation, PDF p. 24).**
`confirmed` Confirmed (green) · `needs` Needs you (amber) · `checking` Checking (blue, pulsing dot) · `waiting` Waiting (neutral).

**Field, optimizer (Workbench by field, PDF p. 19; Optimization, PDF p. 27).**
`locked` Locked · `ready` Ready / Ready to optimize · `queued` Queued · `running` Optimizing · `target` Reached 90% (waiting for approval) · `approved` Approved · `below` Below target · `stale` Out of date.

**Agents' confidence** (from the Decision Model score): High at 90% and above, Medium from 70%, Low below 70%. Always show the word and the percent, for example "High · 93%".

### 4.4 The 5-step progress of a submission (PDF p. 15, column Progress)

Five segments of 16 × 6 px, in this order: **Classify, Ground truth, Approve, Validate, Review**. After them, the first step that is not done, with its state, for example "Step 2 Ground truth · 14 of 17 entered".

| Segment | ok (green) | warn (amber) | run (blue, pulsing) | idle (grey) | lock (dashed) | na (light) |
|---|---|---|---|---|---|---|
| Classify | all documents classified | N unclassified | | | | |
| Ground truth | 17 of 17 entered | | n of 17 entered | not started | | |
| Approve | approved | waiting for your approval | | before all 17 values | | |
| Validate | checked | changed since last run | agents checking / waiting in line | ready to run | locked until approved | |
| Review | clear | N values need you | | | | after validation |

The whole bar has an `aria-label` that reads every segment.

---

## 5. Data model (TypeScript)

```ts
export type Stage = 'draft' | 'fresh' | 'mid' | 'late';

export interface Workspace {
  id: string; name: string;                 // "Commercial auto"
  lineOfBusiness: string; region: string; product: string;   // fixed after creation
  origin: 'new' | 'copy' | 'samples' | 'migration';          // "New product", "Migration · prefilled"
  members: Member[];
  ontology: OntologyVersion[];              // v1 approved, maybe a v2 draft
}
export interface Member { id: string; name: string; email: string; role: 'owner' | 'editor' | 'viewer'; initials: string; }

export interface OntologyVersion {
  version: number; status: 'draft' | 'approved'; approvedBy?: string; approvedAt?: string;
  documentTypes: DocumentType[]; fields: FieldDef[];
}
export interface DocumentType { id: string; name: string; hint: string; }        // "ACORD 125 application"
export interface FieldDef {
  code: string;                 // "requested_liability_limit"
  group: 'Producer' | 'Insured' | 'Policy' | 'Vehicles and drivers' | 'Loss history';
  dataType: 'Text' | 'Identifier' | 'Email' | 'Address' | 'Integer' | 'Choice' | 'Date' | 'Currency';
  required: boolean;
  hint: string;                 // in underwriting language; becomes the field's first prompt
  correctWhen?: 'exact' | 'normalized' | 'same_date';   // "Counts as correct when"
  sources: string[];            // document type ids, in priority order
}

export interface Submission {
  id: string;                   // "SUB-1044"
  name: string; broker: string; owner: string; addedAt: string;
  documents: SubmissionDocument[];
  values: Record<string, GtValue>;          // by field code
  gtApproved: boolean; gtApprovedBy?: string;
  validator: { status: 'locked' | 'ready' | 'queued' | 'running' | 'review' | 'done' | 'changed';
               progress?: number;           // fields checked, 0..17, while running
               lastRunAt?: string; inReview: string[] };   // field codes the agents disagree on
}
export interface SubmissionDocument { id: string; file: string; type?: string; pages?: string; }
export interface GtValue {
  value: string | null; status: 'empty' | 'entered' | 'suggested' | 'imported' | 'notpresent' | 'review' | 'resolved';
  documentId?: string; evidenceId?: string; provenance?: string;   // "Kept after review by Priya Kumar · just now"
}

// One field in one validation run (the GT validator's record, simplified for the UI)
export interface FieldValidation {
  submissionId: string; field: string; runId: string;
  result: 'confirmed' | 'needs' | 'checking' | 'waiting';
  confidence: number;                        // Decision Model, 0..1
  verdict: string;                           // one sentence, shown first in "Show details"
  agentsValue?: string;                      // only when it differs from the GT
  evidence: { quote: string; where: string };   // where = "ACORD 125 · page 4 · beside “FEIN (signed)”"
  lookAlikes: { value: string; why: string }[]; // at most 2 shown in details
  checks: Record<'validator' | 'code' | 'decisionModel' | 'challenger' | 'person', 'ok' | 'warn' | 'bad' | 'idle'>;
  checkLine: string;                         // "Validator, code checks, Decision Model and challenger agree. No person needed."
  stages: { name: string; who: string; did: string; state: 'ok' | 'warn' | 'bad' | 'idle' }[];   // audit tab 1
  valuesConsidered: { value: string; where: string; why: string; fits: boolean; isYours: boolean }[]; // tab 2
  challenge: { settled: boolean; sweep: string;
               points: { type: string; claim: string; answer: string; close: string; outcome: string; open: boolean }[] }; // tab 3
}
export interface ValidationRun { id: string; startedAt: string; startedBy: string; took?: string;
  items: { submissionId: string; disagreeing: string[] }[]; }

// Optimizer
export interface FieldOptimization {
  field: string; status: 'locked' | 'ready' | 'queued' | 'running' | 'target' | 'approved' | 'below' | 'stale';
  validatedOn: number;          // of 50
  inReview: number;             // values of this field still in review
  bestRight?: number;           // of 50
  promptVersion: string;        // "v1 seed", "v3"
  approvedBy?: string; approvedAt?: string;
}
export interface OptimizeRun {
  id: string; field: string; startedAt: string; startedBy: string;
  status: 'running' | 'target' | 'below' | 'stopped' | 'approved';
  cases: number; heldOut: number; target: number;            // 50, 5, 45
  budget: number; used: number;                              // extraction runs
  versions: { v: number; round: number; right: number; added: string[]; removed: string[]; fixed: string[] }[];
  rounds: { n: number; from: string; outcome: 'kept' | 'dropped' | 'live'; before: number; after: number;
            phase?: number; added: string[]; removed: string[]; why: string; fixed: string[]; broke: string[] }[];
  confirmation?: { right: number; of: number; heldOutRight: number; heldOutOf: number;
                   harder: { right: number; of: number; byKind: Record<string, string> } };
  prompt: string; promptWords: number;
}
export interface ApprovedPrompt { field: string; version: string; right: number; of: number;
  approvedBy: string; approvedAt: string; runId: string; qaStatus: 'available' | 'blind_test' | 'out_of_date';
  history: { version: string; note: string }[]; }
```

---

## 6. Screen by screen

Each screen lists its PDF pages, purpose and layout, then every control with **click → result**, then states and checks.

### 6.1 Workspaces (landing): PDF p. 2

**Purpose.** Start of the day: what needs me across all workspaces, then every workspace with its journey step.

**Layout, top to bottom.**
1. Top bar: product mark "Extraction Studio", tabs **Workspaces** (current) and **Guides**, **Search workspaces** box, user chip.
2. Title "Workspaces" with the line "3 workspaces need you today. Every workspace follows the same four steps…" and, on the right, the primary button **+ Create new workspace**.
3. Card **Needs you today, most important first**: numbered rows (amber 1, green 2, blue 3). Each row has a title (for example "Review 14 values the agents disagree with"), a sub line (workspace · step) and a link on the right (**Start review**, **Review prompts**, **Continue**).
4. **All workspaces**: filter chips **All · 6**, **Assigned to me · 3**, **In progress · 5**, **Ready for QA · 1**, and on the right "Showing 6 of 6 workspaces".
5. A grid of 3 workspace cards per row. Each card shows:
   - the name, plus a badge: "New product" (neutral) or "Migration · prefilled" (blue);
   - line of business · region · product;
   - a 4-segment journey (Ontology, Ground truth, Prompts, QA) with the current step in bold;
   - "Step N of 4 · <step>" and one status line;
   - a footer with an action chip (for example "14 values to review"), the time since the last change, and member avatars.

**Clicks.**
- **Create new workspace** → `/workspaces/new` (p. 3).
- A row's link in "Needs you today" → that workspace, on the page where the work is: review → Workbench filtered to values in review; prompts → Workbench by field; ontology → Define ontology.
- A filter chip → filters the cards; the count line updates. Only one chip is active (ink fill).
- Typing in search → filters cards by name, line of business or region, as you type.
- A card → `/w/:ws/overview`.

**Checks.** The counts on the chips match the cards. The empty filter shows "No workspaces match" with a "Show all" link.

### 6.2 Create a new workspace: PDF p. 3

**Purpose.** One page, three decisions, then straight into the workspace.

**Left column, top to bottom.**
1. **What this workspace covers.** Three selects: **Line of business**, **Region**, **Product** ("These three choices identify the workspace and can't change later"). **Workspace name** is filled in from the three choices and can be edited.
2. **How do you want to start?** Four option cards, one selectable (ink border when selected):
   - **Start blank**: you define every document type and field yourself.
   - **Copy an ontology**: shows a select of existing workspaces when chosen.
   - **Suggest from sample documents**: agents propose document types and fields from 3 to 5 real submissions; you keep or remove each one.
   - **Migration product**: values from the legacy vendor are prefilled as suggestions to confirm.
   Every option leads to the same screens; prefilled values arrive as suggestions.
3. **Team.** The current user is listed as Owner. Others are added by email with **Add as editor**. Editors enter ground truth, run validation and optimization, and approve prompts. Viewers can only look.
4. **Cancel** (back to p. 2) and **Create workspace** (primary).

**Right column.** "Your journey after this": the 4 steps, each with one line. This is static explanation.

**Clicks.**
- Changing a select updates the suggested name, unless the user has edited the name.
- **Create workspace** is disabled until all three selects are chosen. On click it shows a success state with **Open workspace** (→ overview, stage `draft`) and **Back to all workspaces**.

### 6.3 Workspace overview: PDF p. 4–7

**Purpose.** "Where am I, what's next, what needs me." The content changes with the stage. It is the landing page of a workspace (menu item **Overview**, with a badge such as "3 need you").

**Layout (all stages).**
- A top line: workspace path and "All changes saved" (or "Draft saved 2 min ago").
- A title and a sub line that answer "where am I", plus one primary and one secondary button.
- Card **Your journey to production-ready prompts**: the 4 steps with circles (done = green check, current = ink ring with "You are here", in progress = orange ring, locked = grey lock). Each step has one sub line and a link (**View**, **Open**, **Open Workbench**). On the right: "Step N of 4 · M milestones reached".
- Stage-specific cards below (see the table).

| Stage | PDF | Title | Buttons | Cards below |
|---|---|---|---|---|
| draft | p. 4 | "Approve your ontology to begin" | **Review and approve ontology**, **Open the ontology** | **Before you approve**: checks with a progress bar, "3 of 4 checks passed"; a failing check has a fix button such as **Use exact match**; "What you've defined" counts and **Review every field in detail**. **Your work is safe** (3 bullets). **Opens after you approve** (locked steps 2 and 3) |
| fresh | p. 5 | Version 1 approved; next is uploading 50 submissions | **Upload submissions**, **Import ground truth from a spreadsheet** (→ Establish ground truth) | What happens next |
| mid | p. 6 | "22 of 50 submissions validated" | **Review 14 values** (→ Workbench filtered to values in review), **See what's running** (→ Validation) | **Needs you, most important first** (3 numbered items with links), **Milestones** (done / next / later), **Where things stand**: a stacked bar of every submission state with counts (each row clickable → Workbench filtered) and "0 of 17 fields open for optimization" |
| late | p. 7 | "11 of 17 fields reach 90%" | **Review 14 values to unlock 5 fields**, **See what's running** | Needs you (review values, approve 2 prompts, check on the running field), Milestones, two stacked bars: submissions and fields |

**Clicks.**
- **Review and approve ontology** → a confirmation dialog: "Approve and save" / "Not yet". Approving saves version 1 and moves to `fresh`. It is enabled only when every check passes; otherwise it scrolls to the failing check.
- A fix button on a check (for example **Use exact match**) applies the fix and re-scores the checks.
- A stacked-bar segment or legend row → the Workbench with that filter (`?filter=review` and so on).
- A journey step link → that step's page.

**Checks.** Every number on the overview equals the same number on its target page.

### 6.4 Define ontology: PDF p. 8 (draft), p. 9 (approved)

**Purpose.** Say which documents arrive and which fields to extract, in underwriting language. Approving it opens everything else.

**Layout.**
1. Eyebrow "Step 1 of 4 · Define ontology"; title "Your ontology is a draft: 7 document types, 17 fields" (draft) or "Version 1 is approved and in use" (approved).
2. **Draft:** a check card with the "Draft · not approved yet" chip, "3 of 4 checks passed", a progress bar, the failing check with a fix button, and the primary **Approve ontology** button.
   **Approved:** a green banner: "Version 1 is approved and saved to the database. Approved by Priya Kumar on Dec 12. You can still edit: changes go into a version 2 draft and we show what they affect before anything is saved."
3. Jump chips: **Document types · 7**, **Fields · 17 in 5 groups**.
4. **Document types** table (document type, hint for classification, feeds N fields) with **+ Add document type**.
5. **Fields**: "Click a field to see its details. Double-click, or press Enter, to edit it." One table per group (Producer 3, Insured 5, Policy 4, Vehicles and drivers 2, Loss history 3) with columns Field (mono), Type, Required, Status. Draft statuses: Not started, or "Needs a rule" (amber). Approved statuses are the field's prompt status: Approved, At target, Below target, Optimizing, Not started.
6. **Inspector** (right, sticky) for the selected field: group, code, hint, data type, required, "Counts as correct when", prompt status, sources in priority order, an **Edit field** button "or double-click the row", and × to close.

**Clicks.**
- Single click on a row → selects it (left ink bar, tinted row) and fills the inspector. This is the glance → inspector → open pattern.
- Double-click or Enter → the **edit field** dialog: Data type (select), Required (toggle), "Hint for extraction" (textarea, helper "Say what the value is and what it is not, as you would to a new underwriter"), "Counts as correct when" (Exact match / Same after normalizing / Same date), and sources (add a source, move up or down, remove). Then **Save field**.
- In the approved state, saving an edit starts a version 2 draft. A dialog shows what the change affects (fields, ground truth entered, prompts) before saving; **Discard draft** is available.
- **Approve ontology** (draft) → confirmation dialog → version 1 saved; menu, journey and overview move to `fresh`.

**Checks.** Approve is disabled while any check fails. Field status chips follow 4.3.

### 6.5 Establish ground truth: PDF p. 10 (building), p. 11 (empty), p. 12 (all approved)

**Purpose.** Upload the 50 submissions and get correct values for every field into them: add, edit, delete, approve. It is reached from the menu (**1 · Set up → Establish ground truth**) and from the editor's breadcrumb.

**Layout.**
1. Eyebrow "Set up · establish ground truth: upload submissions, then add, edit or delete their values". Title "38 of 50 submissions have approved ground truth" and a sub line.
2. Right: a "Prototype state" switch (prototype only; do not build), **Import ground truth from spreadsheet** (outline) and **Upload submissions** (primary).
3. **Upload panel** (toggled by Upload): a dashed drop zone, "Drop folders or zip files here. Each folder or zip becomes one submission with its own ID. Documents are classified automatically; you check the types and enter the 17 values."
4. **Import panel** (toggled by Import): "Drop a spreadsheet (.xlsx or .csv). One row per submission ID, one column per field. Imported values are filled in as drafts; you still check and approve each submission." Includes a **Download the template** link.
5. Status card: "38 of 50 approved", a stacked bar (Approved, Waiting for approval, Entering values, Not started) and a legend with counts. Clicking a segment filters the table; clicking it again clears the filter; other segments dim.
6. Filter chips (All, Not started · n, Entering values · n, Waiting for approval · n, Approved · n) and a search box "Search by name or SUB ID".
7. Table:
   - **Submission:** name, and below it SUB ID · broker · added date.
   - **Documents:** "N documents", plus "· N unclassified" in amber.
   - **Values entered:** a bar out of 17 with "n/17" and a sub line ("3 still to enter", "12 imported, not checked yet", "all values entered").
   - **Ground truth:** a status chip, with a sub line ("Validation locked", "Approve to validate", or the validator status for approved ones).
   - **Owner.**
   - **Next action:** one button, plus a trash icon.

**Next action rules (top match wins).**

| Condition | Button | Kind | Click → |
|---|---|---|---|
| has unclassified documents | Classify N documents | outline | editor, on the first unclassified document |
| nothing entered, nothing imported | Start entering | primary | editor |
| imported values not checked | Check N imported values | outline | editor |
| some values entered | Enter N values | outline | editor |
| 17 entered, not approved | Approve ground truth | primary | approves in place; toast "Ground truth approved for X (SUB-…). It can be validated now. **Run validation in the Workbench**" |
| approved, agents disagree | Review values | warn | editor in review mode (p. 14) |
| approved | Edit | quiet | editor |

**Delete.** The trash icon → an inline red confirmation bar: "Remove X (SUB-…) from this workspace? Its documents and N entered values are deleted, and its validation results no longer count toward optimization." with **Keep it** / **Remove submission**. After removal, a toast: "X was removed. Upload another to keep 50."

**Empty state (p. 11).** The upload zone is open, with the card "No submissions yet" and **Upload submissions**.

**Checks.**
- Counts across the bar, the chips and the menu sub line ("38 of 50 approved") agree.
- Search matches the name or the SUB ID, case-insensitive.
- When a filter leaves no rows, show "No submissions match. **Show all**".

### 6.6 Ground truth editor: PDF p. 13 (entering), p. 14 (reviewing)

**Purpose.** One submission at a time: classify its documents, enter or confirm each of the 17 values against the document, approve it, and later resolve values the agents disagree with. It is the only place where a ground truth value changes.

**Header.**
- Breadcrumb **Establish ground truth** / submission name · **Ground truth editor**.
- On the right: "All changes saved" (autosave), the pager "Submission 4 of 50" with ‹ ›, and a "James is viewing" presence chip.
- Title row: the submission name, a status chip (Entering ground truth / Needs review / Validated), "broker · N documents · owner", and a "15 of 17 values ready" progress bar.
- Buttons:
  - **Validate ground truth**: shown locked until the submission is approved. After approval it is replaced by the link **Run validation in the Workbench**.
  - **Approve ground truth** (primary).
  - When everything is resolved: **Back to Establish ground truth**.

**Message banner** (one at a time), for example "15 values matched. 2 need your review: the agent found different values, with evidence. Your choice changes the ground truth, so it is made here."

**Document tabs.** One tab per file (file name and type) in a horizontal scroller. An unclassified document shows a type select in the viewer; choosing a type classifies it.

**Three panes.**
1. **Fields** (left): "15 / 17 ready", groups with "n / m", and each field with an icon:
   - grey ring: empty;
   - green check: confirmed;
   - blue dot: selected;
   - amber "!": needs review;
   - a "Suggested" style for imported values.
   Click a field to select it.
2. **Document viewer** (middle): the file name and the hint "Click a highlighted value to select its field, or select text to capture a value". Values that belong to fields are highlighted. The selected field's value has a blue frame and "Your value"; the agents' evidence has an amber frame and "Agent evidence". Clicking a highlight selects that field; selecting text captures it into the value box.
3. **Field panel** (right):
   - group and code, status chip, hint, sources and type;
   - **Entry mode:** the "Ground truth value" input, provenance ("Suggested by import · not yet confirmed"), **Confirm · Enter** (primary) and **Not in submission**. Keyboard help: "Confirming moves you to the next field that needs attention. Keyboard: Enter confirms, Tab moves between controls."
   - **Review mode (p. 14):**
     - two tiles, **Your ground truth** (blue) and **Agent found** (amber);
     - a line of four dots (validator, code checks, Decision Model, challenger) followed by "High confidence, 93%. Validator, code and challenger agree.";
     - **Values the agent considered**: each value with ✓ or ×, where it is printed, and why;
     - the buttons below.

**Review decisions (p. 14).**

| Control | Result |
|---|---|
| **Use agent value** (primary) | The value becomes the agents' value; the field is resolved; provenance "Agent value accepted by <user> · just now"; moves to the next field in review |
| **Keep my value** | Asks **Why keep your value?** with four one-tap reasons: "The agents picked a look-alike value", "A higher-priority document supports my value", "The agents used the wrong period or version", "Another reason". **Keep my value** stays disabled until a reason is chosen; **Back** returns. Saves the reason with the evidence (it feeds the optimizer) |
| **Enter a different value** | Switches the panel to entry mode for this field |
| **The documents can't settle this** | Resolves as "not settled by the documents"; a senior underwriter is told |

When the last value in review is resolved, the banner says "All values resolved. <Submission> is validated; its fields count toward optimization in the Workbench."

**Approve ground truth.** It fails with an error banner if any document is unclassified ("Classify X first. Every document needs a type before ground truth can be approved.") or any value is empty. On success, the status becomes Approved.

### 6.7 Workbench: PDF p. 15–22

**Purpose.** The single entry point for agent work. From here the user starts and cancels GT validation per submission, and starts, stops and approves optimization per field. Two views: **By submission** (default) and **By field**.

**Header (all views).**
- Eyebrow "Workbench · start every validation and optimization here. Upload and edit ground truth under Set up."
- A title that changes with the view: "22 of 50 submissions validated" or "11 of 17 fields reach 90%", plus a sub line.
- Right: **Upload or edit ground truth** (→ Establish ground truth). (The "Prototype state" switch is prototype only.)
- A segmented control **By submission · 50 | By field · 17**, with the description on the right ("Each row is one submission · the GT validator runs per submission", or "Each row is one field · the optimizer runs per field").
- A **status card**: a stacked bar plus filter chips with counts.
  - By submission: Validated, Changed since validation, Values to review, Agents checking, Ready to validate, Entering ground truth, Not started.
  - By field: Approved for QA, Reached 90%, Optimizing, Ready, Locked.
  Clicking a chip or a segment filters the table.
- A **selection bar**.
  - Nothing selected: "Select submissions to validate several at once. **Select all ready (4)**" and, on the right, "Up to 2 validations run at once" (by field: "Select fields to optimize or approve together. **Select all ready or at 90% (2)**" and "Up to 3 optimizations run at once").
  - Some selected: "N selected", the bulk buttons and **Clear**.
- A **toast** after any action, with a link where it makes sense: "GT validation started for 1 submission… **Follow it in Validation**" (→ Validation filtered to that submission), "Prompt approved… **See approved prompts**".

**By submission table (p. 15, mid; p. 18, late).**

- **Columns:**
  - select (checkbox, or a grey lock when it can't be selected);
  - **Submission** (name, and below it SUB ID · broker · owner);
  - **Progress** (the 5 segments plus step text, see 4.4);
  - **GT validator** (status chip, and "Last run 14 min ago" / "Never run" / "Approve ground truth first");
  - **Next action**.
- **Next action rules (top match wins):**

| Condition | Button | Click → |
|---|---|---|
| validation running or queued | Cancel (quiet ×) | stops; the row returns to Ready; toast with **See it in Validation** |
| GT not approved, not mine | Details | expands the row |
| GT not approved, unclassified docs | Classify N document | the editor |
| GT not approved, values missing | Enter N values | the editor |
| GT complete, not approved | Approve ground truth (primary) | approves in place; toast "…It can be validated now." |
| values in review | Review N values (warn) | the editor in review mode (p. 14) |
| changed since validation | Re-run validation (outline, redo icon) | starts validation |
| ready | Run validation (outline, play icon) | starts validation; the row shows "Checking n/17"; at most 2 run, others "Waiting in line" |
| validated | Details | expands the row |

- **Row details (p. 16).** Clicking the name or **Details** expands the row (tinted, ink left edge). Four columns:
  - **Ground truth:** "17 of 17 values · approved", "N documents · all classified".
  - **Last validation run:** "2 values disagree", time and who.
  - **Fields with values in review:** each field code is a link; clicking it switches to **By field** with that field expanded.
  - Links: **Open in Ground truth editor**, **See this submission's validation runs** (→ Validation `?submission=SUB-…`), **Hide details**.
- **Bulk:** **Run validation (N)** for the selected ready rows.
- **Pivot banner.** Arriving from By field's "Review N values" shows "Showing submissions with <field> values in review… **Show all**".

**By field table (p. 17, mid; p. 19, late).**

- **Columns:**
  - select or lock;
  - **Field** (code mono, group below);
  - **Validated on** ("47 of 50", with "3 in review" in amber, or "all validated");
  - **Correct now** (a bar with a black tick at 90% and "46/50 · 92%", or "Scored once validated on all 50");
  - **Optimizer** (status chip plus a sub line: "80% → 92% in 3 iterations", "Iteration 4 · from 78%", "Opens at 50 of 50 validated", or the approver and date);
  - **Prompt** (v1 seed, v3…);
  - **Next action**.
- **Next action rules:**

| Condition | Button | Click → |
|---|---|---|
| reached 90% | Approve prompt (primary) | **Approve dialog** (p. 22) |
| optimizing | Stop (quiet ×) | stops after the round; best version kept; status Ready; toast **See the run** |
| ready | Optimize (outline, play) | **Optimize dialog** (p. 21) |
| locked, values in review | Review N values (warn) | switches to By submission, pivoted to the submissions holding this field back |
| locked, not yet validated everywhere (mid) | See N to validate | By submission filtered to "open" (ready, running, entering, not started) |
| approved | Details | expands the row |

- **Row details (p. 20):** "Where it stands" (one paragraph), "Submissions holding it back" (names, plus **Show them in By submission**), and links **See this field's optimization runs** (→ Optimization `?field=`), **See approved prompt versions** (→ Approved prompts) and **Hide details**.
- **Bulk:** **Optimize (N)** opens the Optimize dialog for N fields; **Approve prompts (N)** opens the Approve dialog listing each field.

**Optimize dialog (p. 21).** Title "Optimize <field>" (or "Optimize N fields") and an intro.
- **Start from:** radio cards. "The field's description" (a new run from the one-line ontology description); "The last winning prompt" (only when one exists; starts from the best version so far and scores it on every case first).
- **Cases:** "All 50 validated submissions. 5 of them are held back and never used for tuning, so the result can be checked on cases the prompt has not seen."
- **Budget:** a toggle group: 60 runs · about 20 min, 120 runs · about 40 min (default), 200 runs · about 70 min.
- Footer: "Stops at 90% or when the budget is spent (for several fields: up to 3 fields run at once and the rest wait in line). You can leave; the run shows in Optimization. Nothing is used until you approve it."
- **Cancel** / **Start optimizing**. Starting sets the field(s) to Optimizing (or Queued beyond 3) and shows a toast with **Follow it in Optimization**.

**Approve prompt dialog (p. 22).** Title "Approve the prompt for <field>" (or "Approve N prompts"), with "Check how far to trust each score before you approve. The held-out cases were never used for tuning." One card per field:
- the code and "saved as v2 · you can go back to the previous prompt at any time";
- three tiles: **All 50 cases** "47 of 50 · 94%", **Held-out cases** "5 of 5" (green), **Harder versions** "11 of 12";
- **What it added:** one sentence;
- **Regressions:** "none. Nothing that was right before is now wrong." (When there are regressions, list them in red; approval is still allowed.)
- **Show the prompt** / **Hide the prompt** toggles the prompt in a mono block.
- Footer note: "Recorded as approved by <user>, with the date and the optimization run. QA can use it right away."
- **Cancel** / **Approve and save**. On approval: status Approved, prompt version +1, toast "Prompt approved for X and saved for QA. **See approved prompts**".

### 6.8 Validation dashboard (view only): PDF p. 23–26

**Purpose.** Everything about GT validation runs, with no actions. It answers "what did the agents find, and why?" for the workspace or for one submission.

**Common header.**
- Tabs **Validation | Optimization** (links between the two dashboards) and "View only" on the right.
- The **Submission** filter: a select with "All submissions (50)", then "SUB-1041 · Acme Logistics" and so on. Build it as `mat-select` with type-ahead (`mat-autocomplete`) because there are 50. When filtered, a chip shows "Filtered to SUB-1044 ×" (× clears) and the right side says "Showing only SUB-1044". The filter is applied automatically when arriving from the Workbench (see 6.7 links).
- Eyebrow, title and sub line, plus **Take action in the Workbench** (→ the Workbench with that submission's row expanded).

**All submissions (p. 23).**
- **KPI tiles:**
  - Submissions validated (22 / 50 on the latest ground truth);
  - Values agents agree with (96%, 360 of 374);
  - Values to review (14 across 8 submissions);
  - Running now (n);
  - Average run time (1 m 50 s per submission).
  Each tile links to the Workbench.
- **Running now:** the run ID with progress "1 of 4 done · about 4 min left" and a progress bar. One row per submission: SUB ID, name (click → filters to it), n/17 with a bar, and a chip (Checking, pulsing / Waiting in line / Matched / N to review). Footer: "To cancel a run, use the submission's row in the Workbench."
- **Previous runs:** a table (Run, Started by, Submissions, Matched, Disagreements, Took). Expanding a run lists each submission (SUB ID and name, click → filter) with its result ("All 17 matched" in green, or "2 values disagree" in amber).
- **Where agents disagree, by field:** the field code, a bar, a count, and **Review in Workbench**. The most common reason is shown below.
- Right column: **Tell me when runs finish** (checkboxes: In the app, Email for runs longer than 10 minutes, Teams channel), and **How runs are scheduled** (3 bullets from 4.1).

**One submission (p. 24).** The right column and an idle "Running now" card are hidden, so the results get the full width.
- **KPI tiles:** Status ("2 values to review" in amber), Values matched (15 / 17), Values to review (2, with the field codes), Validation runs (n).
- **Field by field, latest run:** summary chips ("15 confirmed", "2 need you"); then one row per field, fields that need you first.

  | Column | Content |
  |---|---|
  | Field | chevron plus field code (mono); click toggles details |
  | Your value | mono, ellipsis |
  | Result | chip from 4.3 |
  | Agents' confidence | a 64 px bar plus "High · 93%" |
  | (action) | **Show details** / **Hide details** |

  **Show details (level 2)**, inside the expanded row:
  - one bold sentence, the verdict, for example "Agents read 84-2917753, printed on the signed page and in the broker email. Your value has two digits swapped.";
  - **Where your value is printed** (or **Where the agents' value is printed** when they differ): the quote in a yellow mono tag, and the document · page · "beside" label;
  - **Your value and the agents'** (only when they differ): two lines, You / Agents, with the agents' value in amber bold;
  - **Look-alikes ruled out** (at most 2): the value, and why;
  - a footer: five check dots (validator, code checks, Decision Model, challenger, person; green / amber / red / grey) and one sentence, for example "Validator, code checks, Decision Model and challenger agree. No person needed.";
  - **Decide in the editor** (warn, only for Needs you → editor review mode) and **Full audit** (quiet).
- **Validation runs for this submission:** Run, When, Started by, Result for this submission ("2 values disagreed: total_incurred_losses, fein"), Took.
- A notice when the ground truth changed after the run: "Ground truth was edited after this run, so these results may be out of date. Re-run validation from the Workbench."
- **Locked or never run:** one sentence instead of the rows ("Validation is locked until this submission's ground truth is approved." / "This submission has not been validated yet. Start it from its row in the Workbench.").

**Full audit drawer (level 3, p. 25).** A right drawer, 560 px, over a dimmed page, closed by ×, the scrim or Escape.
- Header: "Full audit · SUB-1044 · Granite Transport", the field code, the result chip, and "Agents' confidence High, 93%".
- Tabs:
  1. **How it was checked:** "Each step checks the one before it. A person is asked only when the agents and code cannot settle it." Then six stages, each with a state mark (✓ / ! / –), its name, who it is and one sentence:
     - Validator (agent, senior underwriter);
     - Code checks (code);
     - Decision Model (independent check);
     - Challenger (agent, opposite side);
     - Person (you);
     - Evidence ledger (code, cannot be changed).
  2. **Values considered:** every value of this kind the agents found. Each card has the value (mono), a "fits" or "ruled out" chip, a "your value" chip when it is yours, where it is printed, and why.
  3. **Challenge:** a banner ("Ground truth confirmed. Both agents ended on the same value and source…" in green, or "A person decides. The agents did not end on your value…" in amber); the independent sweep sentence; then **Points the challenger raised**, each card with its type, outcome chip (validator was right / fixed in the report / still disagree), the claim, and "Validator: … · Challenger: …". With no points: "The challenger found nothing worth raising."
- Deliberately **not** shown (kept in the backend record): the Decision Model's claim-by-claim scores, model calls and tokens, intake details, and the drafter's approach note.

**A submission being validated (p. 26).** Rows that are already checked show their result. The field being checked shows **Checking** with a pulsing dot. The rest show **Waiting**; their details say "Not checked yet. It waits for the fields before it in this run." Summary chips: "8 confirmed · 1 checking · 8 waiting". Results update live (poll or server events, section 8).

### 6.9 Optimization dashboard (view only): PDF p. 27–30

**Common header.** Tabs, "View only", the **Field** filter ("All fields (17)", then "Group · field_code") with the chip "Filtered to <code> ×", eyebrow "Runs and results dashboards · optimization · <group>", the title and **Take action in the Workbench** (→ Workbench By field with that field expanded).

**All fields (p. 27).**
- Title "N of 17 fields are right on at least 90% of submissions" and a sub line (waiting for approval, locked).
- A bar: "Click a field to filter to it. To optimize or approve, use the Workbench (By field)." On the right: "n running" and a sort toggle **Needs attention first | Ontology order**.
- Table:
  - lock icon for locked fields;
  - **Field** (code link, group): click → filters to that field;
  - **Validated on** (amber when values are in review);
  - **Correct (best so far)**: a bar with a 90% tick and "45 of 50 · 90%";
  - **Status** chip.
  Note under it: "The black tick on each bar marks the 90% target…"
- **Recent optimization runs:** Run, Field (link → filter), When, Started by, Iterations, Best, Outcome (Optimizing / Reached target / Stopped below target / Approved · v2 / Approved, then reopened).

**One field (p. 28 live; p. 29 every section open; p. 30 reached target).**
1. **Run summary card:**
   - "Run OR-0231 · started Today, 9:05 AM by Priya Kumar" and a status chip (Optimizing · round 4, pulsing / Reached target · waiting for approval / Approved · v4 / Stopped below target).
   - Left: a big number "43 of 50 right", "86% · target 45 of 50 (90%)" (green when met), "Budget: 64 of 120 extraction runs" with a thin bar, and "4 rounds · 2 kept · 1 dropped".
   - Right: the **accuracy chart** (section 7).
   - Live only: a blue line "Round 4 · testing the new version on the same 8 cases. Best so far stays 43 of 50 until a version beats it."
   - Finished: a line with the next step. At target: "Reached the target. Approve the prompt in the Workbench, where the evidence is shown first. **Go to the Workbench**".
2. **What each kept version added:** one row per version: a tag (v0 grey, kept versions blue, the version that reached the target green), "41 of 50 right", and the one-sentence change. v0 is "Start: the field's one-line description."
3. Four **collapsed** sections (accordion; each header shows a one-line summary):
   - **Every round** ("4 rounds · what changed, what it achieved and why"). One card per round, newest first. Header: "Round 3 · from v1", the score "41 → 43 right" / "no gain" / "testing on 8 cases", and a chip (Kept as v2 / Dropped · not better / In progress). Expanding a card shows:
     - the 7 phase pills (Pick, Run, Reflect, Check, Test, Gate, Score all; green when done, blue now, red when failed);
     - **What changed in the prompt**: green lines with "+", red struck lines with "−";
     - **Why**: one sentence;
     - "Now right: …" / "Now wrong: …" (for a dropped round: "Fixed in its batch / Broke in its batch").
     The **Start** card is last.
   - **Case by case** ("4 cases fixed · 7 still wrong"): only the cases that changed or are still wrong, with a column per kept version (✗ red, ✓ green, solid green ✓ on the version that fixed it). Note: "Only the cases that changed or are still wrong. The other 39 are right under every version."
   - **How far to trust the score.** Before confirmation: "Shown once the winning version is confirmed on every case." After, three tiles:
     - Confirmation run, every case "47 of 50 right" ("Tuned on these cases, so this number flatters the prompt a little.");
     - Held-out cases "5 of 5 right" (green: "Never seen while tuning. The best guide to the next submission.");
     - Harder versions made by code "11 of 12 right" ("Value removed 4 of 4 · documents reversed 4 of 4 · supporting documents removed 3 of 4").
   - **Final prompt** ("v2 · 74 words" or "best so far · v2"): the prompt in a mono block, with a note ("A candidate until it is approved in the Workbench." / "The best version so far. It can still change." / "Approved as v4 by Priya Kumar.").
4. **Optimization runs for <field>:** the same columns as Recent runs.

**Locked field.** One card: "Not optimized yet. This field opens once it is validated on all 50 submissions; 4 of its values are still in review. **See the submissions holding it back**".

**Prompt standard** (all prompts have these four blocks, in this order): ROLE, TASK, RULES, OUTPUT ("Return the value only, or NOT_FOUND when it is not printed.").

### 6.10 Approved prompts (hand-off to QA): PDF p. 31

**Purpose.** The record QA relies on. Every approval is immutable.

- Eyebrow "Step 4 of 4 · Hand off to QA"; title "9 of 17 prompts are with QA"; sub line "Every approval is a record that can't be edited: who approved, when, against which ground truth, and the evidence. QA runs end-to-end and blind tests from here." Plus **Export for QA**.
- Table: Field (link), Version, Correct ("48 of 50 · 96%"), Approved (who and when), QA status (Available to QA / In QA blind test / Out of date: hint changed, in red).
- Right panel for the selected row, "Approval record · can't be edited":
  - Approved by, When, Evidence, Ground truth (version and how many submissions), Ontology version, Optimization run, Regressions, QA status;
  - **History** (v4 approved and in use, v3 replaced…);
  - **Go back to v3**, with the note "Reverting creates a new record; this one stays in history".
- Footer: "Select a field to open its approval record. N more fields are still being optimized or waiting for approval…"

**Clicks.**
- A row → selects it and fills the record (glance → inspector).
- **Go back to vN** → a confirmation, then a new record (the reverted version becomes current; history keeps both).
- **Export for QA** → downloads a file of approved prompts with their records.

### 6.11 Components seen on every page: PDF p. 32–34

- **PhaseNav (p. 32).**
  - The workspace header: ← All workspaces, the name, LOB · region · product, and tags.
  - **Overview** with a badge.
  - Groups and items from section 1. Each item has an icon (green check = done, progress ring with percent, amber dot = needs approval, grey lock = locked), a label, a one-line sub ("38 of 50 approved") and a right badge ("12 to finish", "14 to review", "1 running", "Start here", "Approve").
  - A locked item shows "Locked" or a short reason ("No runs yet") and a tooltip with the full reason.
  - The group tag "view only" never wraps.
  - The active item has a grey fill and semibold text.
  - At the bottom: Members and settings, and the user.
- **JourneyBar (p. 33).** Four steps joined by a track: green when complete, orange when in progress, grey when not started. Each step shows its number or icon, its name, one sub line and "You are here" on the current step. Each step is a link (step 1 → ontology, step 2 → Workbench or Establish ground truth when nothing is uploaded, step 3 → Workbench By field, step 4 → Approved prompts). No counts and no actions in the header.
- **Design system (p. 34):** type scale, tabular numbers, Lucide icons, the three levels of detail, the theme file, and the component table reproduced in section 7.

---

## 7. Shared components (Angular)

| Component | Used on | Angular Material / implementation |
|---|---|---|
| `app-phase-nav` | every workspace page | `mat-nav-list`; inputs: `stage`, `active`, counts; lock tooltips with `matTooltip` |
| `app-journey-bar` | every workspace page | plain flex with links; inputs: `stage`, `here` |
| `app-status-chip` | everywhere | `mat-chip` without ripple; input `status` maps to the words and colours of 4.3 |
| `app-progress-segments` | Workbench | 5 spans; input: the five segment states; `aria-label` |
| `app-score-bar` | Workbench, Optimization | div bar with a 90% tick; or `mat-progress-bar` plus an absolutely positioned tick |
| `app-check-dots` | Validation, editor | 4 or 5 dots with `matTooltip` |
| Field results table | Validation | `mat-table` with `multiTemplateDataRows`; the detail row animates open |
| Full audit | Validation | `MatSidenav` `mode="over"` `position="end"`, or a CDK overlay side sheet; `mat-tab-group` |
| Filters | Validation, Optimization | `mat-select` plus `mat-autocomplete`; the value is synced to the query parameter |
| Status card | Workbench, Establish ground truth | stacked bar (flex) plus `mat-chip-listbox` (single select) |
| Expandable rows | Workbench, Establish ground truth | `mat-table` detail rows; one row open at a time |
| Optimize dialog | Workbench | `MatDialog`; `mat-radio-group` (cards); `mat-button-toggle-group` (budget) |
| Approve dialog | Workbench | `MatDialog`; trust tiles; show/hide prompt |
| Toasts | everywhere | `MatSnackBar` with an action link |
| Accordion | Optimization | `mat-accordion` with `mat-expansion-panel`; rounds are nested panels |
| `app-accuracy-chart` | Optimization | custom SVG (spec below) |
| Inspector | Ontology, Approved prompts | sticky `mat-card` beside the table |
| Confirm bar | Establish ground truth | inline red bar, not a dialog |

**`app-accuracy-chart` spec (p. 28–30).**
- Input: `OptimizeRun`.
- An SVG `viewBox="0 0 600 180"` with `preserveAspectRatio="none"` and strokes using `vector-effect: non-scaling-stroke`. Markers are HTML `span`s positioned in percent over the SVG, so they never stretch.
- x: rounds from "start" to `max(5, lastRound + 1)`; axis labels "start, R1, R2…".
- y: from `min(v0Right, target) − 4` to 50.
- Draw:
  - three faint grid lines;
  - a dashed ink target line labelled "target 45";
  - a blue staircase of the best-so-far (it rises only at kept rounds).
- Markers:
  - "v0" (grey ring);
  - "vN" at kept rounds (blue ring, solid green when at or above the target);
  - "×" at dropped rounds (grey, at the current level);
  - a pulsing blue dot at the live round.
- Each marker has a tooltip, for example "Round 3: kept as v2, 43 of 50 right".
- The whole chart has an `aria-label` that summarises it.

---

## 8. Services and mock data

Build these services with signal-based stores. Start with mocks that return the data shown in the PDF, then swap in HTTP.

| Service | Methods | Notes |
|---|---|---|
| `WorkspaceService` | `list()`, `get(id)`, `create(dto)`, `needsYou()` | `needsYou` powers p. 2 and the overview |
| `OntologyService` | `get(ws)`, `saveField(ws, field)`, `approve(ws)`, `startDraft(ws)`, `impact(ws, change)` | approve fails while any check fails |
| `SubmissionService` | `list(ws)`, `upload(ws, files)`, `importSheet(ws, file)`, `remove(ws, sub)`, `classify(sub, doc, type)`, `setValue(sub, field, value, provenance)`, `approveGt(sub)` | upload returns new submissions with IDs |
| `ValidationService` | `run(ws, subIds)`, `cancel(sub)`, `fieldResults(sub, runId?)`, `runs(ws)`, `live(ws)` | `live` is a stream (SSE or 2 s polling) of `{submissionId, progress, status}`; never more than 2 running |
| `ReviewService` | `decide(sub, field, {choice, reason?, value?})` | choice: `use_agent`, `keep_mine` (reason required), `another_value`, `cannot_settle` |
| `OptimizeService` | `start(ws, fields, {startFrom, budget})`, `stop(field)`, `run(field, runId?)`, `runs(ws)`, `live(field)` | never more than 3 running; `live` streams round events |
| `PromptService` | `approve(field, runId)`, `list(ws)`, `record(field)`, `revert(field, version)`, `export(ws)` | approval records are immutable |

**Mock dataset (from the PDF).**
- Workspace "Commercial auto · US · Middle market", members Priya Kumar (owner), James Miller, Ana Lopez.
- Ontology: the 7 document types and 17 fields of p. 8.
- Submissions SUB-1041 … SUB-1066; Granite Transport is SUB-1044, with fein and total_incurred_losses in review (p. 24).
- Runs VR-0114 … VR-0119 and OR-0209 … OR-0231.
- requested_liability_limit is optimizing (p. 28), producer_email and years_in_business have reached the target (p. 30), five fields are locked, and nine are approved.

**Backend record to UI mapping (from the existing GT validator).**

| Backend (validator record) | UI |
|---|---|
| final verdict `confirmed` / settlement `SETTLED_GT_CONFIRMED` | result **Confirmed** |
| `NEEDS_HUMAN_REVIEW`, or a verdict of `does_not_fit` / `not_printed` / `lower_priority_source` / `ambiguous` | result **Needs you** |
| item state `validating` | **Checking** |
| `decision_model.score` | Agents' confidence |
| candidates with `is_gt`, `fit`, `fit_reason`, quotes | Values considered; the first two non-fitting ones are the look-alikes |
| `challenge.exchanges[]` with `outcome` | Challenge points; outcomes `conceded` → fixed in the report, `maintained_accepted` → validator was right, `maintained_open` → still disagree |
| the review choices `keep_gt`, `accept_suggestion`, `another_value`, `documents_cannot_settle` | Keep my value, Use agent value, Enter a different value, The documents can't settle this |

**Optimizer journey to UI mapping (GEPA).**

| Journey event | UI |
|---|---|
| `baseline` | v0 and Start card |
| `round_started`, `parent_run`, `reflecting`, `check_failed`, `proposed`, `child_run` | the phase pills of the live round |
| `kept` | a new version row, a chart marker and a round card "Kept as vN" |
| `discarded` | "×" on the chart and a round card "Dropped · not better" |
| `budget` | the budget meter |
| `confirmed`, `holdout`, `variants` | the trust tiles |
| report `final_prompt`, `words` | Final prompt |
| approve | Approve dialog in the Workbench → `PromptService.approve` |

---

## 9. Build order

| # | Milestone | Screens (PDF) | Done when |
|---|---|---|---|
| 1 | Theme, shell, PhaseNav, JourneyBar, routes | p. 32–34 | all four stages render the menu and the journey exactly as p. 32–33; locks show reasons |
| 2 | Workspaces and Create | p. 2–3 | filters, search and create work against mocks |
| 3 | Define ontology | p. 8–9 | inspector, edit dialog, checks, approve → stage `fresh` |
| 4 | Establish ground truth | p. 10–12 | upload and import panels, status bar filter, search, every next action, delete with confirm |
| 5 | Ground truth editor | p. 13–14 | classify, enter, confirm with Enter, approve rules; review mode with all four decisions and the reason step |
| 6 | Workbench by submission | p. 15–16, p. 18 | progress segments, next action rules, run/cancel with the concurrency limit, bulk run, row details, toasts with links |
| 7 | Workbench by field and dialogs | p. 17, p. 19–22 | pivot both ways, stop, Optimize dialog, Approve dialog, bulk |
| 8 | Validation dashboard | p. 23–26 | filter via URL, three levels of detail, full audit tabs, live progress |
| 9 | Optimization dashboard | p. 27–30 | filter via URL, run summary, chart, accordion sections, locked state, live updates |
| 10 | Overview and Approved prompts | p. 4–7, p. 31 | numbers equal their target pages; revert creates a new record |

---

## 10. Acceptance checklist

- [ ] Every screen in the coverage table renders against mocks and matches its PDF page.
- [ ] Gating rules 4.1 (1–7) hold. Try to break each: validate an unapproved submission, optimize a locked field, approve a field below target. Each must be impossible in the UI, with the reason shown.
- [ ] The dashboards have no buttons that change data; every action is a link to the Workbench or the editor.
- [ ] Every Workbench action shows a toast; toasts that start runs link to the matching dashboard, already filtered.
- [ ] The URL reproduces every state: view, filter, expanded row, selected submission or field, open audit tab.
- [ ] Status words and colours match 4.3 everywhere; no colour-only status.
- [ ] Three levels of detail: rows never show level 2 content; Show details never shows level 3 content.
- [ ] Keyboard: Enter confirms a value in the editor; Enter and Space open rows; Escape closes the drawer and dialogs; focus returns to the trigger.
- [ ] Live data: a running validation and a running optimization update without a page reload, and the concurrency limits (2 and 3) are enforced.
- [ ] Approval records cannot be edited; reverting creates a new record.
- [ ] Numbers agree across pages (overview, menu sub lines, status bars, dashboards).

---

## 11. Coverage: every frame of the prototype

| Prototype frame | What it is | PDF pages | Guide section |
|---|---|---|---|
| `Main.dc.html` | Workspaces | 2 | 6.1 |
| `CreateWorkspace.dc.html` | Create workspace | 3 | 6.2 |
| `WsOverview.dc.html` | Overview (4 stages) | 4, 5, 6, 7 | 6.3 |
| `WsOntology.dc.html` | Define ontology (draft, approved) | 8, 9 | 6.4 |
| `WsGroundTruth.dc.html` | Establish ground truth (3 states) | 10, 11, 12 | 6.5 |
| `WsWorkbench.dc.html` | Ground truth editor (entry) | 13 | 6.6 |
| `WsEditorReview.dc.html` | Ground truth editor (review) | 14 | 6.6 |
| `WsSubmissions.dc.html` | Workbench (both views, details, dialogs) | 15, 16, 17, 18, 20, 21, 22 | 6.7 |
| `WsWorkbenchFields.dc.html` | Workbench by field (late) | 19 | 6.7 |
| `WsValidation.dc.html` | Validation dashboard | 23, 25, 26 | 6.8 |
| `WsValidationSub.dc.html` | Validation, one submission | 24 | 6.8 |
| `WsOptimize.dc.html` | Optimization dashboard | 27, 29, 30 | 6.9 |
| `WsOptimizeField.dc.html` | Optimization, one field | 28 | 6.9 |
| `WsPrompts.dc.html` | Approved prompts | 31 | 6.10 |
| `PhaseNav.dc.html` | Left menu | 32 | 6.11, 7 |
| `JourneyBar.dc.html` | Journey header | 33 | 6.11, 7 |
| `DesignSystem.dc.html` | Design system and Angular mapping | 34 | 2, 7 |

All 17 frames of the prototype are covered.

---

## 12. Not in scope, and things to confirm

- **Prototype-only controls:** the "Prototype state" switches on the overview, Establish ground truth and the Workbench, and the "Tweaks" of the canvas. Do not build them; stage and state come from data.
- **The mock numbers** (22 of 50, 96%, OR-0231…) illustrate states. Real values come from the services.
- **Notifications:** the settings card (p. 23) is UI only until a notification service exists.
- **Guides tab** (p. 2): links to documentation; content not specified.
- **To confirm with the product owner:**
  - whether approving below the 90% target with a recorded exception is allowed (the backend supports it; the UI currently does not offer it);
  - the default budget per field;
  - whether viewers may open the Full audit.
