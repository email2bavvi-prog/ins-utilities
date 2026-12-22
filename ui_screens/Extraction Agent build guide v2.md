# Extraction Agent: build guide, version 2

This guide and the PDF **Extraction Agent screens v2** describe one Angular application. Together they hold everything needed to build it as designed. Nothing has to be downloaded, installed or looked up: colours, icons, templates, sample data and rules are all in these two files, and there are no links to follow.

## 0. How to use this guide

**“PDF p. N” means page N of the PDF.** Codes such as A14 or S18 are printed at the top right of that page.

- **A1 to A30** follow the underwriter through a migration product, from the vendor’s files to an approved prompt.
- **B1 to B10** show what is different for a new product.
- **S1 to S56** show every screen and state. The orange numbers on those pages match the measurement tables here.

**Working order**

1. Read sections 1 to 4: the user, the journey, the structure and the navigation.
2. Create the shared pieces: styles (Appendix A), icons (Appendix B), base class (Appendix C), sample data and rules (Appendix D).
3. Build one component at a time from Appendix E. Each has its template, its styles and its logic.
4. After each component, open the PDF pages named in section 6 and compare them with your own screen at 1440 pixels wide.
5. Finish with the checks in section 9.

**Rules**

- Do not install or add packages for this interface. It needs only Angular itself: standalone components, signals, and the built-in `@if` and `@for` blocks (Angular 17.1 or later).
- Do not load anything from another site: no web fonts, icon sets, style sheets or scripts.
- Do not redesign. The PDF decides how it looks. This guide decides how it behaves.
- Do not show system names to the user. The independent check is called **Decision Model**.
- Leave out the orange frames and numbers in the PDF. They are not part of the design.

**What was checked.** The templates and logic in Appendix E were converted from the working design by a script. Every template parses with Angular’s block syntax, every logic file runs, and every name a template uses exists. They have not been compiled inside an Angular project, so expect small typing fixes.

**Where things are in this file**

| Line | Section |
|---|---|
| 78 | 1. Who it is for, and the words used |
| 95 | 2. The underwriter’s journey |
| 165 | 3. Structure of the app |
| 201 | 4. Navigation: every click and where it goes |
| 282 | 5. Look |
| 357 | 6. Screens |
| 361 | · 6.1 Header, sub header and Home |
| 398 | · 6.2 New workspace |
| 495 | · 6.3 Overview |
| 532 | · 6.4 Ontology |
| 610 | · 6.5 Submission workbench |
| 701 | · 6.6 Work tab: add submissions |
| 789 | · 6.7 Work tab: edit ground truth |
| 864 | · 6.8 Work tab: review |
| 938 | · 6.9 Work tab: approve prompt |
| 948 | · 6.10 Validation |
| 994 | · 6.11 Optimization |
| 1069 | 7. Statuses, milestones and gates |
| 1137 | 8. Data in and out |
| 1188 | 9. Checks before you call it done |
| 1203 | Appendix A. Shared styles |
| 1412 | Appendix B. Icons |
| 1518 | Appendix C. Base class |
| 1577 | Appendix D. Sample data and shared rules |
| 1579 | · D1. data.ts: fields, sample submissions, statuses, optimization, prompts |
| 2106 | · D2. view.ts: base for views inside a workspace |
| 2161 | · D3. intake.ts: the two choices and the vendor file area |
| 2256 | Appendix E. Components |
| 2260 | · E1. AppComponent |
| 2636 | · E2. WorkspacesComponent |
| 2827 | · E3. CreateWorkspaceComponent |
| 3256 | · E4. OverviewComponent |
| 3621 | · E5. OntologyComponent |
| 4400 | · E6. WorkbenchComponent |
| 6339 | · E7. AddSubmissionsComponent |
| 7191 | · E8. EditGroundTruthComponent |
| 8708 | · E9. ReviewValuesComponent |
| 10531 | · E10. OptimizeRunComponent |
| 11310 | · E11. ValidationComponent |
| 11650 | · E12. SubmissionResultsComponent |
| 11928 | · E13. OptimizationComponent |
| 12272 | · E14. PromptsComponent |

## 1. Who it is for, and the words used

**Priya Kumar is an underwriter.** She is not technical. The portal is self-service: she sets up a product, loads real broker submissions, checks the correct values, lets agents verify them, settles what they question, and approves the prompt for each field. She never needs an engineer. Every screen answers three questions: where am I, what needs me, and what do I click next.

| Word | Meaning |
|---|---|
| Workspace | One product being set up, such as Commercial auto, US, Middle market. |
| Ontology | The sections, fields and document types to extract, with a rule for when an answer counts as right. |
| Submission | One broker email with its attachments. |
| Ground truth | The correct value of every field for a submission, and the type of every document. |
| Agentic validation | Agents read the documents and confirm or question each ground truth value. |
| Review | A person decides when the agents question a value. |
| Optimization | The prompt for one field is improved until it is right on at least 90% of the submissions. |
| Hand-off to QA | An approved prompt goes to QA. |
| New product | No earlier data. Everything is entered by hand. |
| Migration product | A vendor already has fields and values. They come in as files. |

## 2. The underwriter’s journey

Build it so that a person can do exactly this, in this order, without leaving the page. Journey A was captured as one continuous session in one workspace.

### Journey A: migration product

| Step | PDF | What the underwriter does | Clicks next | What the portal does |
|---|---|---|---|---|
| A1 | p. 3 | **Open the portal.** Priya, an underwriter, signs in and lands on Home. Her team has a new product to bring over from the current vendor, so she starts a workspace for it. | New workspace | Lists every workspace with its milestone and how many things need someone. |
| A2 | p. 4 | **Say what is being set up.** She picks Migration product, because the vendor already has fields and values for it. | Migration product | Shows only the two choices. Nothing else appears until one is picked. |
| A3 | p. 5 | **Drop the vendor’s files.** She drops the files the vendor gave her: a product profile, a field list and the document types. | Choose files (or drop them on the area) | Reads them. This takes a few seconds. |
| A4 | p. 6 | **Check the details and create the workspace.** She checks line of business, region, product and name, changes what is wrong, and creates the workspace. | Create workspace | Fills in section 1 and section 2 from the files. Create ontology stays off until the workspace exists. |
| A5 | p. 7 | **Create the ontology.** She sees what was found and creates the ontology from it. | Create ontology | Stays on the same page, folds section 1 to one line and turns Create ontology on. The workspace is now on Home too. |
| A6 | p. 8 | **Read through the ontology.** She reads the fields the way she would explain them to a new underwriter, and opens one to change it. | Total incurred | Opens the Ontology screen as a draft, already filled in. A bar names the fields that don’t say when an answer counts as right. |
| A7 | p. 9 | **Change a field.** She makes the description of Total incurred clearer and saves. | Save | Edits in a panel beside the list, so she keeps her place. |
| A8 | p. 10 | **Fix the open rules and approve.** She accepts Exact match for the two open fields, then approves. | Approve ontology | Turns Approve ontology on as soon as every field has a rule. |
| A9 | p. 11 | **Go to the workbench.** She moves on to submissions. | Go to the workbench | Marks the ontology as version 1, approved, and offers the next step. |
| A10 | p. 12 | **Start adding submissions.** The workbench is empty, so there is one thing to do. | Add submissions | Explains the next step in one sentence. |
| A11 | p. 13 | **Drop the emails and the expected values.** She drops ten broker emails and the .jsonl file with the values the vendor expected. | Choose emails, then Choose file | Opens a work tab. Migration product is already chosen, because of how the workspace was made. |
| A12 | p. 14 | **Wait for the batch.** She waits. Save and close stays off until every email is done. | – | Uploads each email, takes out the attachments and saves the documents, five at a time. Each row says which step it is on. |
| A13 | p. 15 | **Save the batch.** All ten are done, so she saves. | Save and close | Matches each line of the .jsonl to an email by file name and shows how many values it found. |
| A14 | p. 16 | **See what needs her.** Every row says the same thing: the values came from a file and nobody has reviewed them. She opens the first. | Review ground truth | Adds ten rows. Validation can’t start on a row until its values have been reviewed once. |
| A15 | p. 17 | **Review the values once.** She compares the values with the documents, then marks them as reviewed. | Mark as reviewed | Opens the submission in a work tab: documents on the left, the page in the middle, the fields on the right. |
| A16 | p. 18 | **Save the review.** She saves and goes back to the list. | Save and close | Offers validation straight away, now that the ground truth is complete and reviewed. |
| A17 | p. 19 | **Fill the gaps the file left.** Twin Rivers Towing is missing two values. She takes each one from the document with one click. | Use (the value found in the document) | Jumps to the first empty field and shows the page it is printed on. |
| A18 | p. 20 | **Send all ten to the agents.** After reviewing the other eight, she selects every row and starts validation. | Trigger validation for 10 | Shows a bar with one action for everything selected. |
| A19 | p. 21 | **Keep working while the agents check.** She can stay here or do something else. She looks at the progress. | View progress | Stays on the grid. Each row counts the fields the agents have confirmed. |
| A20 | p. 22 | **Watch the validation.** She checks how far the agents are. | Back to workbench | Opens Validation, filtered to the runs in progress, with a way back to the workbench. |
| A21 | p. 23 | **See where the agents disagree.** Eight submissions are validated. Two have one value each that needs her decision. | Review 1 value | Moves finished rows to Validated and names the exact field that needs her. |
| A22 | p. 24 | **Compare the two values.** She compares her value with the agents’ value, each shown on the page where it is printed. | Agents suggest | Puts documents, page and decision side by side. The two digits that differ are marked. The Audit trail tab holds the agents’ evidence. |
| A23 | p. 25 | **Decide.** The signed page is right, so she takes the agents’ value and saves. | Save and close | Fills in the reason, which she can change, and turns Save and close on. |
| A24 | p. 26 | **Everything is validated.** After settling the second one, all ten are validated. The portal points her to the fields. | Go to By field | Opens a field for optimization once its value is settled on every submission. |
| A25 | p. 27 | **Choose the fields to optimize.** She selects every field and starts optimization. | Optimize 17 fields | Turns the grid around: one row per field, with how many submissions its prompt gets right. |
| A26 | p. 28 | **Let the prompts improve.** Nothing to do here. She can leave. | – | Tries a better prompt each round and keeps it only if more submissions come out right. |
| A27 | p. 29 | **See which prompts reached the target.** The prompts have reached 9 of 10 or better. She opens one to approve it. | Approve prompt | Stops by itself at the target and asks for her approval. |
| A28 | p. 30 | **Read the prompt and approve it.** She sees what changed from round to round, reads the final prompt and approves it. | Approve prompt | Shows the climb, the final prompt as text, what each round changed and which submissions it got right. |
| A29 | p. 31 | **The prompt is with QA.** She approves the rest the same way. | Overview | Marks the field as handed off and returns to the grid. |
| A30 | p. 32 | **Look at the whole workspace.** Overview tells her what is left: the prompts still waiting for approval. | – | Shows the five steps, what needs her, what the agents are doing, and progress by section. |

### Journey B: new product, where it differs

B1 to B4 set up a new workspace by hand. B5 to B10 add submissions with no expected values, shown in a workspace that already has work in every state. After B10 everything is the same as from A19 on.

| Step | PDF | What the underwriter does | Clicks next | What the portal does |
|---|---|---|---|---|
| B1 | p. 33 | **Start a new product by hand.** This product has never been extracted before, so Priya picks New product and enters the details herself. | Create workspace | Shows one section. There are no files to summarize. |
| B2 | p. 34 | **Start the ontology from nothing.** She adds the first section. | Add section | Goes straight to the Ontology screen, empty, as a draft. |
| B3 | p. 35 | **Add a field.** She describes the field, chooses its type, when an answer counts as right, and the documents to trust. She repeats this for every field. | Save | Offers the standard document types and adds them as they are used. |
| B4 | p. 36 | **Approve it.** Once her fields are in, she approves. | Approve ontology | From here the ontology works the same as in the main journey. |
| B5 | p. 37 | **Drop the emails.** In a workspace that is already running, she adds four more broker emails. There is no file with expected values. | Choose emails | Asks for emails only. |
| B6 | p. 38 | **Handle an email that won’t open.** One email couldn’t be opened. She tries it again. | Try again | Finishes the batch, says what went wrong and lets her retry or save the rest. |
| B7 | p. 39 | **See rows with no ground truth.** The new rows have documents but no values. She starts with the first. | Enter ground truth | Adds the rows with milestone Ground truth, Not started, and the next action Enter ground truth. |
| B8 | p. 40 | **Accept the document types.** The suggested types are right, so she accepts all five. | Accept all 5 suggested types | Suggests a type for every document. Values can be used once a document has a type. |
| B9 | p. 41 | **Enter the values.** She clicks each value on the page, or types it. The next field opens by itself. | Use (the value found in the document) | Fills the field and moves on to the next empty one. |
| B10 | p. 42 | **Finish and start validation.** Every field is ready, so she saves and starts validation in one click. From here it is the same as step A19. | Save and trigger validation | Turns on Save and trigger validation when everything is filled in. |

### The same journey as states

```text
Workspace:   Create workspace -> Ontology draft -> Ontology approved -> Add submissions

Submission:  No ground truth yet -> values entered ---+
             From your file      -> reviewed once ----+-> Ready to validate -> Agents checking -> Validated
                                                                                    |                ^
                                                                                    +-> Review values+

Field:       Waiting for validation -> Ready to optimize -> Optimizing -> Reached the target -> Prompt approved (with QA)
             (opens when its value is settled on every submission)
```

## 3. Structure of the app

It is a **single-page app**. The two bars at the top stay in place and only the area below them changes. No action opens a browser tab or window.

| Area | Height | Contents |
|---|---|---|
| Header, sticky at 0 | 56 with its bottom line | Logo and “Extraction Agent” on the left, then Home. Name, role and initials on the right. |
| Sub header, sticky under it, only inside a workspace | 49 with its bottom line | Workspace name and details, then Overview, Ontology, Submission workbench. Validation and Optimization sit at the right end. |
| Work tab strip, only in the workbench while a work tab is open | 42 | The tab of the grid, then **one** work tab with a close button. |
| Page area | The rest | One view, on #F6F6F3. |

Headers inside a work tab stick at 103 pixels, just under both bars.

### Components

| Class | Selector | What it shows | Used by | Uses | Code |
|---|---|---|---|---|---|
| AppComponent | `app-root` | The two bars, which view is showing, all workspaces, the filters, one timer | – | WorkspacesComponent, CreateWorkspaceComponent, OverviewComponent, OntologyComponent, WorkbenchComponent, ValidationComponent, OptimizationComponent | Appendix E1 |
| WorkspacesComponent | `app-workspaces` | Home | AppComponent | – | Appendix E2 |
| CreateWorkspaceComponent | `app-create-workspace` | New workspace | AppComponent | – | Appendix E3 |
| OverviewComponent | `app-overview` | Overview | AppComponent | – | Appendix E4 |
| OntologyComponent | `app-ontology` | Ontology | AppComponent | – | Appendix E5 |
| WorkbenchComponent | `app-workbench` | The grid, by submission and by field, and the work tab | AppComponent | AddSubmissionsComponent, EditGroundTruthComponent, ReviewValuesComponent, OptimizeRunComponent | Appendix E6 |
| AddSubmissionsComponent | `app-add-submissions` | Work tab: add submissions | WorkbenchComponent | – | Appendix E7 |
| EditGroundTruthComponent | `app-edit-ground-truth` | Work tab: enter or review ground truth | WorkbenchComponent | – | Appendix E8 |
| ReviewValuesComponent | `app-review-values` | Work tab: decide, and the audit trail | WorkbenchComponent, ValidationComponent | – | Appendix E9 |
| OptimizeRunComponent | `app-optimize-run` | The optimization run of one field | WorkbenchComponent, OptimizationComponent | – | Appendix E10 |
| ValidationComponent | `app-validation` | Validation | AppComponent | ReviewValuesComponent, SubmissionResultsComponent | Appendix E11 |
| SubmissionResultsComponent | `app-submission-results` | The results of one submission | ValidationComponent | – | Appendix E12 |
| OptimizationComponent | `app-optimization` | Optimization | AppComponent | OptimizeRunComponent, PromptsComponent | Appendix E13 |
| PromptsComponent | `app-prompts` | Approved prompts | OptimizationComponent | – | Appendix E14 |

**Who holds what.** AppComponent holds the list of workspaces, the current view and the filters. Each view gets the current workspace (`world`) and a function that changes it (`put`). A view keeps only its own screen state, such as an open row or a search text. The workbench stays alive while another view is showing, so an open work tab and its unsaved entries are never lost.

**Addresses.** The design switches views in state. If you also want addresses, use these and keep the filters in the query string: `/`, `/new`, `/w/:id/overview`, `/w/:id/ontology`, `/w/:id/workbench`, `/w/:id/validation?sub=&field=&show=`, `/w/:id/optimization?field=&sub=&show=`.

## 4. Navigation: every click and where it goes

Every move starts the new view at the top. The one exception is going back to the workbench, which restores the earlier scroll position.

### Header and sub header

| Click | Goes to | Filters |
|---|---|---|
| Home | Workspaces | – |
| Overview, Ontology | That view | – |
| Submission workbench | The workbench as it was left, with its open work tab and scroll position | Kept |
| Validation | Validation, **all data** | Cleared |
| Optimization | Optimization, **all data** | Cleared |

### Home and New workspace

| Click | Result | PDF |
|---|---|---|
| New workspace | New workspace, with nothing chosen | PDF p. 4 |
| The name of a workspace, or Open | Its Overview | PDF p. 51 |
| Workspaces (back link) or Cancel | Home | – |
| Create workspace, new product | The workspace is created, then its empty Ontology opens | PDF p. 34 |
| Create workspace, migration product | Stays on the page. Section 1 folds to one line and Create ontology turns on | PDF p. 7 |
| Create ontology | Ontology opens as a draft, filled in from the files | PDF p. 8 |
| Leaving after Create workspace | The workspace is on Home. Its Overview asks for the ontology to be approved | – |

### Overview and Ontology

| Click | Result |
|---|---|
| A step card | The view for that step |
| A row under What needs you | The workbench, by submission or by field, with that filter on |
| A row under Agents working now | Validation for that submission, or Optimization for that field |
| Approve ontology | Version 1 is approved. A bar offers **Go to the workbench** |
| Approve version 2 | Version 2 is in use. Submissions with changed fields are marked “Edited since last run” |

### Workbench: next actions

| Next action | What happens | Stays on the grid | PDF |
|---|---|---|---|
| Enter ground truth, Enter n fields, Classify n documents | Opens the work tab **Edit ground truth** | No | PDF p. 74 |
| Review ground truth | Opens **Edit ground truth** with the review bar | No | PDF p. 75 |
| Trigger validation, Validate again, Retry n checks | Starts the agents. A message bar offers View progress | Yes | PDF p. 62 |
| Review n values | Opens the work tab **Review** | No | PDF p. 79 |
| Watch or View results, on a submission | Validation, filtered to that submission, with Back to workbench | No | PDF p. 87 |
| Optimize, Optimize again | Starts the rounds. A message bar offers View progress | Yes | PDF p. 28 |
| Watch or View results, on a field | Optimization, filtered to that field, with Back to workbench | No | PDF p. 93 |
| Approve prompt | Opens the work tab **Approve prompt** | No | PDF p. 85 |
| See what’s left, on a field | Validation, filtered to that field | No | – |

| Other clicks in the grid | What happens |
|---|---|
| Milestone link | Agentic validation opens Validation, Optimization and Hand-off to QA open Optimization, filtered to that row. Ground truth is plain text, not a link |
| A field name under Fields that need you | The same work tab as the next action, opened **on that field** |
| “+n more” | The same as the next action |
| Select rows, then the bar at the bottom | One action for all selected rows |
| Row menu | Edit ground truth, See validation results, Delete submission (with Undo), or Stop validation while it runs |
| A filter pill | Shows only rows with that next action. When the last one is handled, the filter goes back to All |
| Add submissions | Opens the work tab **Add submissions**. The choice made for the workspace is preselected |

### Work tabs

- Only **one** work tab can be open. Opening another replaces it. If the open one has unsaved work, it asks first (PDF p. 77).
- Opening the same submission again returns to its tab, on the field that was clicked.
- The first tab, Submissions or Fields, goes back to the grid without closing the work tab.
- Saving closes the tab, returns to the grid, highlights the row (#FFF9E8) and says what happened in the message bar.
- If Review was opened from Validation, saving returns to Validation with the same filters.

### Validation and Optimization

| Click | Result |
|---|---|
| Back to workbench | Shown only when the page was opened from the grid. Returns to the grid at its earlier scroll position |
| The × on the filter chip, or All submissions / All fields | Shows all data |
| Submission or Field select | Filters without leaving the page |
| Open, or the name of a submission | The results of that submission |
| The audit icon on a field | The evidence for that value, on the same page (PDF p. 90) |
| Review n values | The Review work tab in the workbench |
| Approve prompt | Approves, shows a message, stays on the page |
| Approved pill | The list of approved prompts with their history (PDF p. 97) |

## 5. Look

All sizes are CSS pixels in a window 1440 pixels wide. In the measurement tables x and y start at the top left of the page, padding is top right bottom left, gap is the space between the parts inside, and text is size/line height, weight, colour. Tables show whole-pixel borders: the choice tiles, radio dots and drop areas are 1.5 in the templates, and that is the value to use.

### Fonts

- Interface: `Inter, system-ui, sans-serif`, with `font-variant-numeric: tabular-nums` everywhere.
- Values read from documents, prompts and the sample line: `'JetBrains Mono', ui-monospace, Menlo, monospace`.
- The PDF was captured with Inter and JetBrains Mono. If your project already holds these font files, use them from there. If not, keep the two lists above: the fallbacks work, and only the letter shapes change. Do not load fonts from another site.

### Colours

| Use | Value |
|---|---|
| Page background | #F6F6F3 |
| Cards, bars, fields | #FFFFFF |
| Work tab strip | #E4E4DE |
| Around a document page | #E9E9E4 |
| Main text, primary button, selected pill | #17191C |
| Primary button, hover | #2E3238 |
| Second text | #3E434A |
| Quiet text | #5B6068 |
| Turned-off text | #6B7078 |
| Border of cards and bars | #E4E4DF |
| Lines between table rows | #F1F1ED |
| Lines between list rows | #ECECE7 |
| Border of buttons and fields | #D4D4CE |
| Border of chips and tiles | #DEDED8 |
| Border of a drop area | #A9A9A2, dashed, 1.5 |
| Link | #1D5FA8, hover #164A84 |
| Focus outline | #1D5FA8, 2 wide, 1 away |
| Blue: agents and information | text #164A84, fill #E6EFFA, text in a bar #123D6E, strong #2F6FBE |
| Green: done and right | text #22663A, fill #E5F2E8, text in a bar #1C5530, strong #3C8A55 |
| Amber: needs a person | text #7A4E00, fill #FBEFD6, text in a bar #5C3B00, strong #E9A93A |
| Red: failed and wrong | text #A12B2B, fill #FBE7E7, strong #C0453A |
| Teal: the value from the agents | text #0E5752, fill #DDF1EF, strong #1C7F7A |
| Selected row | #F1F5FB |
| Row just worked on | #FFF9E8 |
| Characters that differ | #FFDF8A |

Colour never carries meaning alone. It always comes with an icon and words.

### Type, spacing and shape

| Role | Size and weight |
|---|---|
| Page title | 24, 600, letter spacing −0.02em |
| Title in a work tab | 20, 600, letter spacing −0.02em |
| Card heading | 15 to 18, 600 |
| Body, table cells, buttons | 14, 400 or 500 |
| Pills, small buttons, tabs | 13.5, 500 |
| Second line in a cell, notes | 12.5 to 13, 400 |
| Column heading | 12.5, 600 |
| Big score on a run | 44, 600 |

| Shape | Value |
|---|---|
| Card | radius 14, border 1 #E4E4DF, no shadow |
| Button | height 40, radius 9, padding 0 15, gap 8 |
| Small button | height 34, radius 8, padding 0 12, text 13.5. In the two document work tabs it is 32 high |
| Next action button | height 38, radius 10, icon tile 28 × 28 with radius 7 |
| Icon button | 34 × 34, radius 8 |
| Pill | height 34, radius 999, padding 0 13, gap 7 |
| Tag | height 24, radius 7, padding 0 9, text 12.5, 600 |
| Field | height 40, radius 9, padding 0 12 |
| Search box | height 40 (38 on Home), radius 9 |
| Row menu | radius 11, shadow 0 8 24 rgba(23,25,28,.14) |
| Grid pages | padding 22 26 36, full width |
| Pages with a maximum width | New workspace 980, Add submissions 1040, Home 1200, Approve prompt 1160, all centred |
| Working animation | the icon fades to 35% and back every 1.3 s. Off when the person prefers reduced motion |

### Icons

Icons are line drawings on a 24 × 24 grid with a stroke of about 2 and round ends. Their drawing data is in Appendix B, so no icon package is needed. In tables they are 14 to 17 pixels, in buttons 16 to 18.

## 6. Screens

Each screen lists its PDF pages, how it behaves, and its exact measurements. The code is in Appendix E.

### 6.1 Header, sub header and Home

**Component:** AppComponent (Appendix E1) and WorkspacesComponent (Appendix E2). **In the journey:** A1.

| Code | PDF | State | How to get there |
|---|---|---|---|
| S1 | p. 43 | List of workspaces | Open the app, or click Home |

- Home has a grey fill (#ECECE7) and weight 600 while Home or New workspace is showing.
- The current sub header link has weight 600 and a 2 pixel line at its bottom edge, drawn as an inner shadow.
- The list shows workspace, milestone, status, last change and Open. The status line says how many things need someone, in amber, or “Nothing needs you”, in green.
- Pills: All, Need you, Mine. The search box filters by name and details while typing.

**Measurements, S1 (PDF p. 43)**

| # | Part | x, y | Width × height | Padding | Gap | Look | Text |
|---|---|---|---|---|---|---|---|
| 1 | Header bar | 0, 0 | 1440 × 56 | 0 24 | 6 | bottom border 1 solid #E4E4DF | 14 400 #17191C |
| 2 | Logo tile | 24, 13.5 | 28 × 28 | 0 | – | – | – |
| 3 | Product name | 62, 17.5 | 125.5 × 20 | 0 | – | – | 16 600 #17191C, spacing -0.24 |
| 4 | Home button | 211.5, 9.5 | 90.9 × 36 | 0 13 | 8 | fill #ECECE7; radius 9 | 14 600 #17191C |
| 5 | User name | 1292.5, 11.3 | 79.5 × 16.9 | 0 | – | – | 13.5/16.9 600 #17191C |
| 6 | User role | 1292.5, 28.1 | 79.5 × 15.6 | 0 | – | – | 12.5/15.6 400 #5B6068 |
| 7 | Avatar | 1382, 10.5 | 34 × 34 | 0 | – | fill #DCE8F7; radius 50% | 12.5 600 #164A84 |
| 8 | Page area | 120, 56 | 1200 × 411 | 28 24 48 24 | – | – | 14 400 #17191C |
| 9 | Page title | 144, 89.5 | 140.2 × 29 | 0 | – | – | 24 600 #17191C, spacing -0.48 |
| 10 | Search box | 895.2, 84 | 220 × 40 | 0 12 | 8 | fill #FFFFFF; border 1 solid #D4D4CE; radius 9 | – |
| 11 | Primary button | 1131.2, 84 | 164.8 × 40 | 0 15 | 8 | fill #17191C; border 1 solid #17191C; radius 9 | 14 500 #FFFFFF |
| 12 | Pill, selected | 144, 142 | 60.1 × 34 | 0 13 | 7 | fill #17191C; border 1 solid #17191C; radius 999 | 13.5 500 #FFFFFF |
| 13 | Pill | 212.1, 142 | 105.6 × 34 | 0 13 | 7 | fill #FFFFFF; border 1 solid #D4D4CE; radius 999 | 13.5 500 #17191C |
| 14 | Table card | 144, 188 | 1152 × 231 | 0 | – | fill #FFFFFF; border 1 solid #E4E4DF; radius 14 | 14 400 #17191C |
| 15 | Column heading | 145, 189 | 310.5 × 38 | 11 10 11 20 | – | bottom border 1 solid #E4E4DF | 12.5 600 #5B6068 |
| 16 | Workspace name (link) | 165, 241 | 114.8 × 17 | 0 | – | – | 14 600 #1D5FA8 |
| 17 | Second line | 165, 260 | 280.5 × 16 | 0 | – | – | 13 400 #5B6068 |
| 18 | Row | 145, 227 | 1150 × 64 | 0 | – | – | 14 400 #17191C |
| 19 | Small button | 1218.3, 241.5 | 60.8 × 34 | 0 12 | 8 | fill #FFFFFF; border 1 solid #D4D4CE; radius 8 | 13.5 500 #17191C |

### 6.2 New workspace

**Component:** CreateWorkspaceComponent (Appendix E3). **In the journey:** A2 to A5, B1.

| Code | PDF | State | How to get there |
|---|---|---|---|
| S2 | p. 44 | Nothing chosen yet | New workspace on Home |
| S3 | p. 45 | New product | Choose New product |
| S4 | p. 46 | Choices missing | Create workspace with a choice missing |
| S5 | p. 47 | Migration product, before the files | Choose Migration product |
| S6 | p. 48 | Migration product, reading the files | Drop files, for about 1.5 seconds |
| S7 | p. 49 | Migration product, filled in | The files have been read |
| S8 | p. 50 | Workspace created, ontology next | Create workspace |

- At first there are only the two choices. The rest appears when one is picked.
- **New product:** one card, Workspace details, without a number. Create workspace opens the empty Ontology.
- **Migration product:** drop area, then the list of files with what was found in each, then card **1 Workspace details** (filled in) and card **2 Ontology** (a summary only). Fields are added and edited on the Ontology screen, never here.
- Under each filled-in field: “Filled in from your files”, in green. It becomes “Edited by you”, in grey, after a change.
- Line of business, region and product are required. Workspace name is optional and falls back to the line of business.
- Number circles: black for the current step, grey for the waiting one, green when done.
- After Create workspace, the two choices and the files disappear, card 1 shows one line and a green tag, and Create ontology turns on.

**Measurements, S2 (PDF p. 44)**

| # | Part | x, y | Width × height | Padding | Gap | Look | Text |
|---|---|---|---|---|---|---|---|
| 1 | Page area | 230, 56 | 980 × 280 | 28 24 48 24 | – | – | 14 400 #17191C |
| 2 | Back link | 254, 84 | 104.4 × 17 | 0 | 5 | – | 14 500 #1D5FA8 |
| 3 | Page title | 254, 115.5 | 932 × 29 | 0 | – | – | 24 600 #17191C, spacing -0.48 |
| 4 | Intro text | 254, 150.5 | 932 × 22.5 | 0 | – | – | 14.5/22.5 400 #3E434A |
| 5 | Choice tile | 254, 193 | 460 × 95 | 15 16 | 13 | fill #FFFFFF; border 1 solid #DEDED8; radius 13 | 14 400 #17191C |
| 6 | Tile icon | 271, 209 | 40 × 40 | 0 | – | fill #F1F1EE; radius 11 | – |
| 7 | Tile title | 324, 209 | 342 × 19 | 0 | – | – | 15 600 #17191C |
| 8 | Radio dot | 679, 211 | 18 × 18 | 0 | – | border 1 solid #8D9199; radius 50% | – |

**Measurements, S3 (PDF p. 45)**

| # | Part | x, y | Width × height | Padding | Gap | Look | Text |
|---|---|---|---|---|---|---|---|
| 1 | Choice tile, selected | 254, 193 | 460 × 95 | 15 16 | 13 | fill #FFFFFF; border 1 solid #17191C; radius 13 | 14 400 #17191C |
| 2 | Section card | 254, 304 | 932 × 200 | 20 22 22 22 | – | fill #FFFFFF; border 1 solid #E4E4DF; radius 14 | 14 400 #17191C |
| 3 | Section heading | 277, 325 | 886 × 20 | 0 | – | – | 17 600 #17191C |
| 4 | Field label | 277, 361 | 201 × 62 | 0 | – | – | 13.5 500 #17191C |
| 5 | Select | 277, 383 | 201 × 40 | 0 12 | – | fill #FFFFFF; border 1 solid #D4D4CE; radius 9 | 14 500 #17191C |
| 6 | Text field | 922, 383 | 241 × 40 | 0 12 | – | fill #FFFFFF; border 1 solid #D4D4CE; radius 9 | 14 500 #17191C |
| 7 | Primary button | 277, 441 | 154.2 × 40 | 0 15 | 8 | fill #17191C; border 1 solid #17191C; radius 9 | 14 500 #FFFFFF |
| 8 | Outline button | 441.2, 441 | 78.5 × 40 | 0 15 | 8 | fill #FFFFFF; border 1 solid #D4D4CE; radius 9 | 14 500 #17191C |
| 9 | Hint | 533.7, 452.5 | 188.7 × 17 | 0 | – | – | 14 400 #5B6068 |

**Measurements, S4 (PDF p. 46)**

| # | Part | x, y | Width × height | Padding | Gap | Look | Text |
|---|---|---|---|---|---|---|---|
| 1 | Select, missing | 492, 383 | 201 × 40 | 0 12 | – | fill #FFFFFF; border 1 solid #C0453A; radius 9 | 14 500 #17191C |
| 2 | Error text | 277, 435 | 886 × 17 | 0 | – | – | 14 400 #A12B2B |

**Measurements, S5 (PDF p. 47)**

| # | Part | x, y | Width × height | Padding | Gap | Look | Text |
|---|---|---|---|---|---|---|---|
| 1 | Files card | 254, 304 | 932 × 297 | 20 22 22 22 | – | fill #FFFFFF; border 1 solid #E4E4DF; radius 14 | 14 400 #17191C |
| 2 | Drop area | 277, 359 | 886 × 219 | 30 24 28 24 | 4 | fill #FAFAF8; border 1 dashed #A9A9A2; radius 12 | 14 400 #17191C |
| 3 | Drop icon | 706, 390 | 28 × 28 | 0 | – | – | – |
| 4 | Choose files | 571.2, 509 | 139.3 × 40 | 0 15 | 8 | fill #FFFFFF; border 1 solid #D4D4CE; radius 9 | 14 500 #17191C |
| 5 | Use example files | 718.5, 509 | 150.3 × 40 | 0 15 | 8 | fill #FFFFFF; border 1 solid #D4D4CE; radius 9 | 14 500 #17191C |

**Measurements, S6 (PDF p. 48)**

| # | Part | x, y | Width × height | Padding | Gap | Look | Text |
|---|---|---|---|---|---|---|---|
| 1 | File row, reading | 277, 359 | 886 × 53 | 9 0 | 12 | bottom border 1 solid #F1F1ED | 14 400 #17191C |

**Measurements, S7 (PDF p. 49)**

| # | Part | x, y | Width × height | Padding | Gap | Look | Text |
|---|---|---|---|---|---|---|---|
| 1 | File row | 277, 359 | 886 × 53 | 9 0 | 12 | bottom border 1 solid #F1F1ED | 14 400 #17191C |
| 2 | File icon tile | 277, 368 | 34 × 34 | 0 | – | fill #EEEEEA; radius 9 | – |
| 3 | Success line | 277, 532 | 886 × 42.3 | 11 14 | 10 | fill #E5F2E8; radius 10 | 14/20.3 500 #1C5530 |
| 4 | Section 1 card | 254, 613.3 | 932 × 226 | 20 22 22 22 | – | fill #FFFFFF; border 1 solid #E4E4DF; radius 14 | 14 400 #17191C |
| 5 | Section number, on | 277, 634.3 | 26 × 26 | 0 | – | fill #17191C; radius 50% | 13.5 600 #FFFFFF |
| 6 | Filled-in note | 277, 743.3 | 201 × 15 | 0 | – | – | 12.5 400 #22663A |
| 7 | Create workspace | 277, 776.3 | 154.2 × 40 | 0 15 | 8 | fill #17191C; border 1 solid #17191C; radius 9 | 14 500 #FFFFFF |
| 8 | Section 2 card | 254, 855.3 | 932 × 295.9 | 20 22 22 22 | – | fill #FFFFFF; border 1 solid #E4E4DF; radius 14 | 14 400 #17191C |
| 9 | Section number, waiting | 277, 876.3 | 26 × 26 | 0 | – | fill #E4E4DF; radius 50% | 13.5 600 #3E434A |
| 10 | Summary row | 277, 948 | 886 × 49.4 | 13 0 | 20 | top border 1 solid #ECECE7 | 14 400 #17191C |
| 11 | Create ontology, off | 277, 1088.1 | 139 × 40 | 0 15 | 8 | fill #F1F1EE; border 1 solid #E4E4DF; radius 9 | 14 500 #6B7078 |

**Measurements, S8 (PDF p. 50)**

| # | Part | x, y | Width × height | Padding | Gap | Look | Text |
|---|---|---|---|---|---|---|---|
| 1 | Section 1, done | 254, 193 | 932 × 101 | 20 22 22 22 | – | fill #FFFFFF; border 1 solid #E4E4DF; radius 14 | 14 400 #17191C |
| 2 | Section number, done | 277, 214 | 26 × 26 | 0 | – | fill #3C8A55; radius 50% | 13.5 600 #FFFFFF |
| 3 | Created tag | 1006.8, 215 | 156.2 × 24 | 0 9 | 6 | fill #E5F2E8; radius 7 | 12.5 600 #22663A |
| 4 | Create ontology, on | 277, 542.8 | 139 × 40 | 0 15 | 8 | fill #17191C; border 1 solid #17191C; radius 9 | 14 500 #FFFFFF |

### 6.3 Overview

**Component:** OverviewComponent (Appendix E4). **In the journey:** A30.

| Code | PDF | State | How to get there |
|---|---|---|---|
| S9 | p. 51 | Building ground truth | Open a workspace |
| S10 | p. 52 | Optimizing | A workspace where every submission is validated |
| S11 | p. 53 | A new workspace | A workspace whose ontology is not approved |

- The sentence under the title counts what needs the person.
- Five step cards: Ontology, Ground truth, Agentic validation, Optimization, Hand-off to QA. Each shows Done, In progress or Not started, with one line of detail, and is a button.
- What needs you lists one row per kind of work, most urgent first: review values, approve prompts, retry failed checks, optimize fields, review ground truth from a file, enter ground truth, trigger validation. Each names up to two or three examples.
- Agents working now lists live work. By section shows settled values and approved prompts per ontology section.

**Measurements, S9 (PDF p. 51)**

| # | Part | x, y | Width × height | Padding | Gap | Look | Text |
|---|---|---|---|---|---|---|---|
| 1 | Sub header bar | 0, 56 | 1440 × 49 | 0 24 | – | bottom border 1 solid #E4E4DF | 14 400 #17191C |
| 2 | Workspace name | 24, 71.5 | 114.8 × 17 | 0 | – | – | 14 600 #17191C |
| 3 | Sub header link, active | 305, 56 | 115.5 × 48 | 0 13 | 8 | shadow 0 -2 0 0 inset #17191C | 14 600 #17191C |
| 4 | Sub header link | 420.5, 56 | 112 × 48 | 0 13 | 8 | – | 14 500 #3E434A |
| 5 | First link on the right (Validation) | 1163.5, 56 | 117 × 48 | 0 13 | 8 | – | 14 500 #3E434A |
| 6 | Page area | 0, 105 | 1440 × 784.4 | 22 26 40 26 | – | – | 14 400 #17191C |
| 7 | Page title | 26, 127 | 1388 × 29 | 0 | – | – | 24 600 #17191C, spacing -0.48 |
| 8 | Subtitle | 26, 162 | 1388 × 21.8 | 0 | – | – | 14.5/21.8 400 #3E434A |
| 9 | Steps card | 26, 201.8 | 1388 × 134.6 | 0 | – | fill #FFFFFF; border 1 solid #E4E4DF; radius 14 | 14 400 #17191C |
| 10 | One step | 27, 202.8 | 277.2 × 132.6 | 18 20 20 20 | – | fill #FFFFFF; right border 1 solid #E4E4DF | 14 400 #17191C |
| 11 | Step state | 47, 220.8 | 61 × 19 | 0 | 9 | – | 14 400 #22663A |
| 12 | Needs-you card | 26, 352.3 | 839.2 × 371.2 | 0 | – | fill #FFFFFF; border 1 solid #E4E4DF; radius 14 | 14 400 #17191C |
| 13 | Card heading | 27, 353.3 | 837.2 × 50 | 16 18 14 18 | – | – | 16 600 #17191C |
| 14 | Needs-you row | 27, 403.3 | 837.2 × 63.8 | 13 16 13 18 | 14 | fill #FFFFFF; top border 1 solid #F1F1ED | 14 400 #17191C |
| 15 | Row icon tile | 45, 417.8 | 36 × 36 | 0 | – | fill #FBEFD6; radius 10 | – |
| 16 | Agents working card | 881.2, 352.3 | 532.8 × 164 | 16 18 | – | fill #FFFFFF; border 1 solid #E4E4DF; radius 14 | 14 400 #17191C |
| 17 | By section card | 881.2, 532.3 | 532.8 × 317 | 16 18 8 18 | – | fill #FFFFFF; border 1 solid #E4E4DF; radius 14 | 14 400 #17191C |

### 6.4 Ontology

**Component:** OntologyComponent (Appendix E5). **In the journey:** A6 to A9, B2 to B4.

| Code | PDF | State | How to get there |
|---|---|---|---|
| S12 | p. 54 | Approved | Ontology in the sub header |
| S13 | p. 55 | Editing a field | Click a field |
| S14 | p. 56 | Draft filled in from the vendor files | After Create ontology |
| B2 | p. 34 | A new product, nothing in it yet | After Create workspace for a new product |
| A9 | p. 11 | Just approved | After Approve ontology |
| S15 | p. 57 | Changes waiting in version 2 | Change a field after version 1 |
| S16 | p. 58 | Document types | Document types |
| S17 | p. 59 | Adding a field | Add field, then Save with nothing filled in |

- Left: fields grouped by section. Section headings fold and unfold. Pills filter by section.
- Right: the details panel, sticky. It edits the field that is selected in the list. Nothing opens on top of the page.
- A field has a name, a section, a description, a type, a rule (“Counts as right when”), the documents to trust in order, and whether every submission must have it. A name and at least one document are required.
- Types: Text, Number, Money, Date, Code, Choice, Address, Email. Rules: Exact match, Same after formatting, Same date, Within $1.
- Add a document offers the standard document types too, and adds a type to the ontology when it is first used.
- Tag: “Draft, not approved” (amber), “Version 1, approved” (green), “Version 1 in use, version 2 draft” (amber).
- Changes after approval go into a draft of the next version. A card lists every change with its effect, and the person can discard or approve the draft.

**Measurements, S12 (PDF p. 54)**

| # | Part | x, y | Width × height | Padding | Gap | Look | Text |
|---|---|---|---|---|---|---|---|
| 1 | Page title | 26, 127 | 102.2 × 29 | 0 | – | – | 24 600 #17191C, spacing -0.48 |
| 2 | Version tag | 142.2, 129.5 | 139.4 × 24 | 0 9 | 6 | fill #E5F2E8; radius 7 | 12.5 600 #22663A |
| 3 | Lead text | 26, 164 | 760 × 43.5 | 0 | – | – | 14.5/21.8 400 #3E434A |
| 4 | Segmented control | 26, 223.5 | 257.2 × 40 | 3 | – | fill #E9E9E4; radius 11 | 14 400 #17191C |
| 5 | Segment, selected | 29, 226.5 | 94.4 × 34 | 0 14 | 8 | fill #FFFFFF; radius 8; shadow 0 1 3 0 #17191C at 0.16 | 14 600 #17191C |
| 6 | Outline button | 1141.9, 223.5 | 136.9 × 40 | 0 15 | 8 | fill #FFFFFF; border 1 solid #D4D4CE; radius 9 | 14 500 #17191C |
| 7 | Section pills | 26, 277.5 | 849.2 × 34 | 0 | 8 | – | 14 400 #17191C |
| 8 | Fields card | 26, 323.5 | 849.2 × 1164.4 | 0 | – | fill #FFFFFF; border 1 solid #E4E4DF; radius 14 | 14 400 #17191C |
| 9 | Section row | 27, 324.5 | 847.2 × 43 | 13 18 | 10 | fill #FAFAF8 | 14 400 #17191C |
| 10 | Field row | 27, 367.5 | 847.2 × 63.6 | 11 18 11 45 | 16 | fill #FFFFFF; top border 1 solid #F1F1ED | 14 400 #17191C |
| 11 | Details panel | 891.2, 277.5 | 522.8 × 108.4 | 18 20 20 20 | – | fill #FFFFFF; border 1 solid #E4E4DF; radius 14 | 14 400 #17191C |

**Measurements, S13 (PDF p. 55)**

| # | Part | x, y | Width × height | Padding | Gap | Look | Text |
|---|---|---|---|---|---|---|---|
| 1 | Field row, open | 27, 625.3 | 847.2 × 43.3 | 11 18 11 45 | 16 | fill #F1F5FB; top border 1 solid #F1F1ED | 14 400 #17191C |
| 2 | Details panel | 891.2, 277.5 | 522.8 × 734.5 | 18 20 20 20 | – | fill #FFFFFF; border 1 solid #E4E4DF; radius 14 | 14 400 #17191C |
| 3 | Panel heading | 912.2, 303.5 | 446.8 × 20 | 0 | – | – | 17 600 #17191C |
| 4 | Close button | 1359, 296.5 | 34 × 34 | 0 | – | radius 8 | – |
| 5 | Label | 912.2, 344.5 | 480.8 × 62 | 0 | – | – | 13.5 500 #17191C |
| 6 | Text field | 912.2, 366.5 | 480.8 × 40 | 0 12 | – | fill #FFFFFF; border 1 solid #D4D4CE; radius 9 | 14 500 #17191C |
| 7 | Description field | 912.2, 518.5 | 480.8 × 104 | 9 12 | – | fill #FFFFFF; border 1 solid #D4D4CE; radius 9 | 14/21 500 #17191C |
| 8 | Type select | 912.2, 658.5 | 224.4 × 40 | 0 12 | – | fill #FFFFFF; border 1 solid #D4D4CE; radius 9 | 14 500 #17191C |
| 9 | Document row | 912.2, 734.5 | 480.8 × 42 | 3 4 3 12 | 6 | border 1 solid #E4E4DF; radius 9 | 14 400 #17191C |
| 10 | Required checkbox | 912.2, 884.5 | 17 × 17 | 0 | – | – | 14 500 #17191C |
| 11 | Save button | 912.2, 919.5 | 89.8 × 40 | 0 15 | 8 | fill #17191C; border 1 solid #17191C; radius 9 | 14 500 #FFFFFF |

**Measurements, S14 (PDF p. 56)**

| # | Part | x, y | Width × height | Padding | Gap | Look | Text |
|---|---|---|---|---|---|---|---|
| 1 | Draft tag | 142.2, 135 | 134.8 × 24 | 0 9 | 6 | fill #FBEFD6; radius 7 | 12.5 600 #7A4E00 |
| 2 | Approve, off | 1237, 127 | 177 × 40 | 0 15 | 8 | fill #F1F1EE; border 1 solid #E4E4DF; radius 9 | 14 500 #6B7078 |
| 3 | Warning bar | 26, 212.8 | 1388 × 56 | 11 12 11 16 | 12 | fill #FBEFD6; radius 10 | 14 400 #5C3B00 |
| 4 | Field that needs a rule | 27, 793.4 | 847.2 × 63.6 | 11 18 11 45 | 16 | fill #FFFFFF; top border 1 solid #F1F1ED | 14 400 #17191C |

**Measurements, PDF p. 34** (not numbered on that page)

| # | Part | x, y | Width × height | Padding | Gap | Look | Text |
|---|---|---|---|---|---|---|---|
| 1 | Empty card | 26, 301.8 | 849.2 × 219.4 | 44 24 | – | fill #FFFFFF; border 1 solid #E4E4DF; radius 14 | 14 400 #17191C |
| 2 | Add section | 382.1, 436.1 | 136.9 × 40 | 0 15 | 8 | fill #17191C; border 1 solid #17191C; radius 9 | 14 500 #FFFFFF |

**Measurements, PDF p. 11** (not numbered on that page)

| # | Part | x, y | Width × height | Padding | Gap | Look | Text |
|---|---|---|---|---|---|---|---|
| 1 | Approved bar | 26, 223.5 | 1388 × 56 | 11 12 11 16 | 12 | fill #E5F2E8; radius 10 | 14 400 #1C5530 |
| 2 | Approved tag | 142.2, 129.5 | 139.4 × 24 | 0 9 | 6 | fill #E5F2E8; radius 7 | 12.5 600 #22663A |

### 6.5 Submission workbench

**Component:** WorkbenchComponent (Appendix E6). **In the journey:** A10, A14, A18, A19, A21, A24 to A27, A29, B7.

| Code | PDF | State | How to get there |
|---|---|---|---|
| S18 | p. 60 | Workbench by submission | Submission workbench |
| S19 | p. 61 | Row menu, and rows selected | Select two rows, open a row menu |
| S20 | p. 62 | Validation just started | Trigger validation on a row |
| S21 | p. 63 | One filter on | Click the pill Enter ground truth |
| S22 | p. 64 | Ontology not approved yet | The ontology is not approved |
| A10 | p. 12 | No submissions yet | The ontology is approved, no submissions |
| S23 | p. 65 | Optimizing | By field |
| S24 | p. 66 | Still validating | By field, while submissions are still being validated |

- **By submission** columns: select, Submission, Milestone, **Ground truth source**, Status, Fields that need you, Next action, menu. Widths: 3, 14, 12, 14, 15, 22, 16, 4 percent.
- **By field** columns: select, Field, Milestone, Status, Submissions that need you, Prompt right on, Next action. Widths: 3, 14, 14, 17, 24, 11, 17 percent.
- Fields that need you shows at most two names, then “+n more”, however many fields the ontology has. A new submission shows one chip, “All 17 fields”. There are no progress bars and no coloured squares.
- Ground truth source tells where the values came from and whether a person has reviewed them. See section 7.
- Next action is the only large button in a row. Watch and View results are quiet: no border.
- Checkboxes appear only on rows that can start together. Selecting rows shows a bar at the bottom with one button.
- The black message bar confirms what just happened, sometimes with one button. The one about running work disappears by itself when the work ends.
- The blue notice bar links the two views: how many fields need the person in optimization, or how many submissions are left to validate.
- By field shows the fields that matter first, then “Show n more fields”.

**Measurements, S18 (PDF p. 60)**

| # | Part | x, y | Width × height | Padding | Gap | Look | Text |
|---|---|---|---|---|---|---|---|
| 1 | Page area | 0, 105 | 1440 × 928 | 22 26 36 26 | – | – | 14 400 #17191C |
| 2 | Page title | 26, 133.5 | 262.5 × 29 | 0 | – | – | 24 600 #17191C, spacing -0.48 |
| 3 | View switch | 306.5, 128 | 312 × 40 | 3 | – | fill #E9E9E4; radius 11 | 14 400 #17191C |
| 4 | View switch, selected | 309.5, 131 | 176.8 × 34 | 0 14 | 8 | fill #FFFFFF; radius 8; shadow 0 1 3 0 #17191C at 0.16 | 14 600 #17191C |
| 5 | Search box | 1004.5, 127 | 220 × 42 | 0 12 | 8 | fill #FFFFFF; border 1 solid #D4D4CE; radius 9 | – |
| 6 | Add submissions | 1242.5, 128 | 171.5 × 40 | 0 15 | 8 | fill #17191C; border 1 solid #17191C; radius 9 | 14 500 #FFFFFF |
| 7 | Pill, selected | 26, 185 | 68.8 × 34 | 0 13 | 7 | fill #17191C; border 1 solid #17191C; radius 999 | 13.5 500 #FFFFFF |
| 8 | Pill with icon | 102.8, 185 | 196 × 34 | 0 13 | 7 | fill #FFFFFF; border 1 solid #D4D4CE; radius 999 | 13.5 500 #17191C |
| 9 | Table card | 26, 231 | 1388 × 766 | 0 | – | fill #FFFFFF; border 1 solid #E4E4DF; radius 14 | 14 400 #17191C |
| 10 | Heading row | 27, 232 | 1386 × 38 | 0 | – | – | 14 400 #17191C |
| 11 | Row | 27, 270 | 1386 × 61 | 0 | – | – | 14 400 #17191C |
| 12 | Checkbox | 43, 591.5 | 17 × 17 | 0 | – | – | 14 400 #17191C |
| 13 | Submission name | 80, 282.5 | 173.7 × 17 | 0 | – | – | 14 600 #17191C |
| 14 | Submission ID and broker | 80, 301.5 | 173.7 × 16 | 0 | – | – | 13 400 #5B6068 |
| 15 | Milestone (link) | 273.7, 282.2 | 120 × 17 | 0 | – | – | 14 500 #1D5FA8 |
| 16 | Milestone state | 273.7, 302.8 | 86.3 × 15 | 0 | 5 | – | 12.5 500 #164A84 |
| 17 | Ground truth source | 439.9, 283.5 | 173.9 × 33 | 0 | 8 | – | 14 400 #5B6068 |
| 18 | Not reviewed yet | 464.9, 906.5 | 102.3 × 15 | 0 | – | – | 12.5 600 #7A4E00 |
| 19 | Status | 633.7, 283.5 | 187.6 × 33 | 0 | 8 | – | 14 400 #7A4E00 |
| 20 | Field name chip | 841.3, 285 | 69.9 × 30 | 0 10 0 8 | 6 | fill #FFFFFF; border 1 solid #DEDED8; radius 8 | 13 500 #17191C |
| 21 | Next action | 1145.8, 281 | 162.7 × 38 | 0 13 0 5 | 9 | fill #FFFFFF; border 1 solid #D4D4CE; radius 10 | 13.5 600 #17191C |
| 22 | Next action icon tile | 1151.8, 286 | 28 × 28 | 0 | – | fill #FBEFD6; radius 7 | – |
| 23 | Next action, quiet | 1145.8, 703 | 97.9 × 38 | 0 13 0 5 | 9 | border 1 solid ; radius 10 | 13.5 500 #3E434A |
| 24 | Row menu button | 1357.5, 283 | 34 × 34 | 0 | – | radius 8 | – |

**Measurements, S19 (PDF p. 61)**

| # | Part | x, y | Width × height | Padding | Gap | Look | Text |
|---|---|---|---|---|---|---|---|
| 1 | Row menu | 1189, 320 | 212 × 126 | 5 0 | – | fill #FFFFFF; border 1 solid #D4D4CE; radius 11; shadow 0 8 24 0 #17191C at 0.14 | 14 400 #17191C |
| 2 | Menu item | 1190, 326 | 210 × 38 | 0 12 | 9 | – | 13.5 400 #17191C |
| 3 | Menu item, delete | 1190, 402 | 210 × 38 | 0 12 | 9 | – | 13.5 400 #A12B2B |
| 4 | Selection bar | 26, 1013 | 1388 × 56 | 10 12 10 18 | 12 | fill #FFFFFF; border 1 solid #17191C; radius 12; shadow 0 8 24 0 #17191C at 0.16; sticky, top auto | 14 400 #17191C |
| 5 | Selected row | 27, 570 | 1386 × 61 | 0 | – | – | 14 400 #17191C |

**Measurements, S20 (PDF p. 62)**

| # | Part | x, y | Width × height | Padding | Gap | Look | Text |
|---|---|---|---|---|---|---|---|
| 1 | Message bar | 26, 185 | 1388 × 52 | 9 10 9 14 | 10 | fill #17191C; radius 10 | 14 400 #FFFFFF |
| 2 | Message button | 1241.2, 194 | 118.8 × 34 | 0 12 | 8 | fill #FFFFFF; border 1 solid #D4D4CE; radius 8 | 13.5 500 #17191C |
| 3 | Row just started | 27, 638 | 1386 × 61 | 0 | – | – | 14 400 #17191C |

**Measurements, S23 (PDF p. 65)**

| # | Part | x, y | Width × height | Padding | Gap | Look | Text |
|---|---|---|---|---|---|---|---|
| 1 | View switch, selected | 486.3, 131 | 129.3 × 34 | 0 14 | 8 | fill #FFFFFF; radius 8; shadow 0 1 3 0 #17191C at 0.16 | 14 600 #17191C |
| 2 | Table card | 26, 231 | 1388 × 449 | 0 | – | fill #FFFFFF; border 1 solid #E4E4DF; radius 14 | 14 400 #17191C |
| 3 | Row | 27, 270 | 1386 × 61 | 0 | – | – | 14 400 #17191C |
| 4 | Submission chip | 702.9, 285 | 150.1 × 30 | 0 10 0 8 | 6 | fill #FFFFFF; border 1 solid #DEDED8; radius 8 | 13 500 #17191C |
| 5 | Score | 1035.1, 344.5 | 132.4 × 17 | 0 | – | – | 14 600 #22663A |
| 6 | Score note | 1035.1, 344.5 | 48.7 × 17 | 0 | – | – | 14 600 #22663A |
| 7 | Show more fields | 27, 635 | 1386 × 44 | 1 6 | 8 | top border 1 solid #F1F1ED | 13.5 500 #1D5FA8 |

**Measurements, S24 (PDF p. 66)**

| # | Part | x, y | Width × height | Padding | Gap | Look | Text |
|---|---|---|---|---|---|---|---|
| 1 | Notice bar | 26, 185 | 1388 × 54 | 10 12 10 14 | 10 | fill #E6EFFA; radius 10 | 14 400 #123D6E |
| 2 | Notice button | 1281.8, 195 | 120.2 × 34 | 0 12 | 8 | fill #FFFFFF; border 1 solid #D4D4CE; radius 8 | 13.5 500 #17191C |

### 6.6 Work tab: add submissions

**Component:** AddSubmissionsComponent (Appendix E7). **In the journey:** A11 to A13, B5, B6.

| Code | PDF | State | How to get there |
|---|---|---|---|
| S25 | p. 67 | New product, before the emails | Add submissions, in a workspace for a new product |
| S26 | p. 68 | The batch is running | Drop emails |
| S27 | p. 69 | Closing while the batch runs | Cancel while the batch runs |
| S28 | p. 70 | One email couldn’t be opened | An email can’t be opened |
| S29 | p. 71 | Migration product, before the files | Choose Migration product, open the sample line |
| S30 | p. 72 | Migration product, batch done | All emails and the values file have been read |

- The two choices only decide whether a values file is asked for. Switching between them keeps the emails.
- The Emails card shows the drop area first, then one row per email. While it runs a row shows the file name and the step. When it is done the row shows submission name and broker, both editable, and the documents.
- Click “5 documents” to see the list. For a migration it shows the type of each document from the values file. For a new product it shows “Saved”.
- The message at the top of the card is blue while running, green when all are done, amber when one failed.
- **Save and close** stays off until the whole batch is done. The text beside it always says what is missing.
- After saving, new rows are at the top of the grid and the first is highlighted.
- All rules for files are in section 8.

**Measurements, S25 (PDF p. 67)**

| # | Part | x, y | Width × height | Padding | Gap | Look | Text |
|---|---|---|---|---|---|---|---|
| 1 | Page area | 200, 147 | 1040 × 613.5 | 26 24 48 24 | – | – | 14 400 #17191C |
| 2 | Page title | 224, 173 | 992 × 29 | 0 | – | – | 24 600 #17191C, spacing -0.48 |
| 3 | Choice tile, selected | 224, 250.5 | 490 × 95 | 15 16 | 13 | fill #FFFFFF; border 1 solid #17191C; radius 13 | 14 400 #17191C |
| 4 | Emails card | 224, 361.5 | 992 × 291 | 20 22 22 22 | – | fill #FFFFFF; border 1 solid #E4E4DF; radius 14 | 14 400 #17191C |
| 5 | Drop area | 247, 416.5 | 946 × 213 | 26 24 | 4 | fill #FAFAF8; border 1 dashed #A9A9A2; radius 12 | 14 400 #17191C |
| 6 | Choose emails | 563.7, 562.5 | 154.3 × 40 | 0 15 | 8 | fill #FFFFFF; border 1 solid #D4D4CE; radius 9 | 14 500 #17191C |
| 7 | Save and close, off | 224, 672.5 | 158.2 × 40 | 0 15 | 8 | fill #F1F1EE; border 1 solid #E4E4DF; radius 9 | 14 500 #6B7078 |
| 8 | Hint | 480.6, 684 | 139.7 × 17 | 0 | – | – | 14 400 #5B6068 |

**Measurements, S26 (PDF p. 68)**

| # | Part | x, y | Width × height | Padding | Gap | Look | Text |
|---|---|---|---|---|---|---|---|
| 1 | Count | 1144.7, 384 | 48.3 × 17 | 0 | – | – | 14 400 #5B6068 |
| 2 | Batch message, running | 247, 416.5 | 946 × 42.3 | 11 14 | 10 | fill #E6EFFA; radius 10 | 14/20.3 500 #123D6E |
| 3 | Column headings | 247, 474.8 | 946 × 24 | 0 | 14 | – | 14 400 #17191C |
| 4 | Email row, done | 247, 498.8 | 946 × 59 | 11 0 | – | top border 1 solid #ECECE7 | 14 400 #17191C |
| 5 | Email icon tile | 247, 511.8 | 34 × 34 | 0 | – | fill #E6EFFA; radius 9 | – |
| 6 | Submission name | 295, 510.8 | 335.5 × 36 | 0 12 | – | fill #FFFFFF; border 1 solid #D4D4CE; radius 9 | 14 400 #17191C |
| 7 | Broker | 644.5, 510.8 | 268.5 × 36 | 0 12 | – | fill #FFFFFF; border 1 solid #D4D4CE; radius 9 | 14 400 #17191C |
| 8 | Documents | 927, 512.8 | 140 × 32 | 0 | 6 | – | 14 500 #1D5FA8 |
| 9 | Email row, working | 247, 616.8 | 946 × 61.8 | 11 0 | – | top border 1 solid #ECECE7 | 14 400 #17191C |
| 10 | Step text | 295, 629.8 | 159.1 × 17 | 0 | – | – | 14/19.6 500 #17191C |
| 11 | Save and close, off | 224, 783.3 | 158.2 × 40 | 0 15 | 8 | fill #F1F1EE; border 1 solid #E4E4DF; radius 9 | 14 500 #6B7078 |

**Measurements, S27 (PDF p. 69)**

| # | Part | x, y | Width × height | Padding | Gap | Look | Text |
|---|---|---|---|---|---|---|---|
| 1 | Question bar | 0, 147 | 1440 × 58 | 12 24 | 12 | fill #FBEFD6 | 14 400 #5C3B00 |

**Measurements, S28 (PDF p. 70)**

| # | Part | x, y | Width × height | Padding | Gap | Look | Text |
|---|---|---|---|---|---|---|---|
| 1 | Batch message, one failed | 247, 430.5 | 946 × 42.3 | 11 14 | 10 | fill #FBEFD6; radius 10 | 14/20.3 500 #5C3B00 |
| 2 | Add more emails | 1034.9, 382.5 | 158.1 × 34 | 0 12 | 8 | fill #FFFFFF; border 1 solid #D4D4CE; radius 8 | 13.5 500 #17191C |
| 3 | Email row, failed | 247, 689.8 | 946 × 61.8 | 11 0 | – | top border 1 solid #ECECE7 | 14 400 #17191C |
| 4 | Try again | 1081, 704.2 | 86.1 × 34 | 0 12 | 8 | fill #FFFFFF; border 1 solid #D4D4CE; radius 8 | 13.5 500 #17191C |
| 5 | Save and close, on | 224, 794.5 | 158.2 × 40 | 0 15 | 8 | fill #17191C; border 1 solid #17191C; radius 9 | 14 500 #FFFFFF |

**Measurements, S29 (PDF p. 71)**

| # | Part | x, y | Width × height | Padding | Gap | Look | Text |
|---|---|---|---|---|---|---|---|
| 1 | Expected values card | 224, 668.5 | 992 × 460 | 20 22 22 22 | – | fill #FFFFFF; border 1 solid #E4E4DF; radius 14 | 14 400 #17191C |
| 2 | Drop area, one file | 247, 723.5 | 946 × 213 | 26 24 | 4 | fill #FAFAF8; border 1 dashed #A9A9A2; radius 12 | 14 400 #17191C |
| 3 | Sample line link | 247, 948.5 | 178.6 × 32 | 0 | 6 | – | 14 500 #1D5FA8 |
| 4 | Sample line | 247, 988.5 | 946 × 88 | 14 16 | – | fill #F6F6F3; radius 10 | 12.5/20 400 #17191C mono |

**Measurements, S30 (PDF p. 72)**

| # | Part | x, y | Width × height | Padding | Gap | Look | Text |
|---|---|---|---|---|---|---|---|
| 1 | Batch message, done | 247, 416.5 | 946 × 42.3 | 11 14 | 10 | fill #E5F2E8; radius 10 | 14/20.3 500 #1C5530 |
| 2 | Email row | 247, 498.8 | 946 × 234 | 11 0 | – | top border 1 solid #ECECE7 | 14 400 #17191C |
| 3 | Values filled in | 887, 519 | 180 × 19.6 | 0 | – | – | 14/19.6 400 #17191C |
| 4 | Document list | 295, 556.8 | 898 × 163 | 4 14 | – | fill #F6F6F3; radius 10 | 14 400 #17191C |
| 5 | Document row | 309, 560.8 | 870 × 31 | 7 0 | 10 | – | 14 400 #17191C |
| 6 | Values missing | 887, 744.8 | 180 × 54.6 | 0 | – | – | 14/19.6 400 #17191C |
| 7 | Values file row | 247, 1376.4 | 946 × 38.8 | 0 | 14 | – | 14 400 #17191C |
| 8 | Save and close, on | 224, 1502.1 | 158.2 × 40 | 0 15 | 8 | fill #17191C; border 1 solid #17191C; radius 9 | 14 500 #FFFFFF |

### 6.7 Work tab: edit ground truth

**Component:** EditGroundTruthComponent (Appendix E8). **In the journey:** A15 to A17, B8 to B10.

| Code | PDF | State | How to get there |
|---|---|---|---|
| S31 | p. 73 | Edit ground truth | Enter 3 fields on Summit Waste |
| S32 | p. 74 | A new submission, nothing entered | Enter ground truth on Northgate Produce |
| S33 | p. 75 | Values from a file, not reviewed yet | Review ground truth on Redwood Timber |
| A16 | p. 18 | Just marked as reviewed | Mark as reviewed |
| S34 | p. 76 | A document to classify | Classify 1 document on Pioneer Movers |
| S35 | p. 77 | Closing with unsaved changes | Change a value, then close the tab |
| S36 | p. 78 | Everything filled | Fill in every field |

- Three columns: documents, the page, the fields.
- Every document needs a type. Suggested types can be accepted one by one, or all together when there are two or more.
- On the page, amber values are not used yet, green ones are used, the blue one belongs to the open field. Clicking an amber value fills its field and opens the next empty one.
- Fields are grouped by section, with one section open at a time. An open field shows its help text, **Use …** with the value found, and **Not in the documents**.
- Formats are checked while typing: date MM/DD/YYYY, 9-digit FEIN, dollar amount, whole number, email address.
- **Values from a file** show an amber bar with **Mark as reviewed**. It turns green with Undo until it is saved. Save and trigger validation appears only when everything is filled in **and** reviewed.
- Save keeps the tab open. Save and close returns to the grid.

**Measurements, S31 (PDF p. 73)**

| # | Part | x, y | Width × height | Padding | Gap | Look | Text |
|---|---|---|---|---|---|---|---|
| 1 | Tab strip | 0, 105 | 1440 × 42 | 0 24 | 4 | fill #E4E4DE | 14 400 #17191C |
| 2 | Tab, grid | 24, 113 | 133.1 × 34 | 0 14 | 8 | fill #ECECE7; radius 9 9 0 0 | 13.5 500 #17191C |
| 3 | Tab, open work | 161.1, 113 | 285.4 × 34 | 0 6 0 0 | – | fill #FFFFFF; radius 9 9 0 0 | 14 400 #17191C |
| 4 | Close tab | 416.5, 118 | 24 × 24 | 0 | – | radius 6 | – |
| 5 | Work header | 0, 147 | 1440 × 72 | 14 24 | 28 | fill #FFFFFF; bottom border 1 solid #E4E4DF; sticky, top 103 | 14 400 #17191C |
| 6 | Work title | 24, 161 | 236.4 × 25 | 0 | – | – | 20/25 600 #17191C, spacing -0.40 |
| 7 | Progress ring | 317.4, 167.5 | 30 × 30 | 0 | – | – | – |
| 8 | Save | 1160.1, 162.5 | 89.8 × 40 | 0 15 | 8 | fill #F6F6F3; border 1 solid #E4E4DF; radius 9 | 14 500 #6B7078 |
| 9 | Save and close | 1257.8, 162.5 | 158.2 × 40 | 0 15 | 8 | fill #17191C; border 1 solid #17191C; radius 9 | 14 500 #FFFFFF |
| 10 | Documents column | 24, 235 | 273.9 × 568.1 | 0 | – | fill #FFFFFF; border 1 solid #E4E4DF; radius 14 | 14 400 #17191C |
| 11 | Document row | 25, 281 | 271.9 × 104.2 | 11 16 13 16 | – | fill #FFFFFF; top border 1 solid #F1F1ED | 14 400 #17191C |
| 12 | Document type select | 41, 336.2 | 239.9 × 36 | 0 32 0 10 | – | fill #FFFFFF; border 1 solid #D4D4CE; radius 8 | 13.5 400 #17191C |
| 13 | Preview column | 313.9, 235 | 681.9 × 802 | 0 | – | fill #E9E9E4; radius 14 | 14 400 #17191C |
| 14 | Page | 313.9, 283 | 681.9 × 754 | 4 20 22 20 | – | – | 14 400 #17191C |
| 15 | Fields column | 1011.7, 235 | 404.3 × 632.5 | 0 | – | fill #FFFFFF; border 1 solid #E4E4DF; radius 14 | 14 400 #17191C |
| 16 | Section row | 1012.7, 415 | 402.3 × 46 | 0 14 0 12 | 9 | – | 14 600 #17191C |
| 17 | Value field | 1180.7, 653 | 188.3 × 36 | 0 10 | – | fill #FFFFFF; border 1 solid #2F6FBE; radius 8 | 13 400 #17191C mono |
| 18 | Use button | 1028.7, 723.5 | 91.6 × 32 | 0 11 | 8 | fill #FFFFFF; border 1 solid #B5CDEB; radius 8 | 13/19.5 500 #164A84 |

**Measurements, S32 (PDF p. 74)**

| # | Part | x, y | Width × height | Padding | Gap | Look | Text |
|---|---|---|---|---|---|---|---|
| 1 | Accept all types | 41, 281 | 239.9 × 32 | 0 11 | 8 | fill #FFFFFF; border 1 solid #B5CDEB; radius 8 | 13 500 #164A84 |
| 2 | Document row, no type | 25, 326 | 271.9 × 165.6 | 11 16 13 16 | – | fill #F1F5FB; top border 1 solid #F1F1ED | 14 400 #17191C |
| 3 | Suggestion | 41, 426.2 | 239.9 × 52.4 | 8 8 8 10 | 8 | fill #E6EFFA; radius 9 | 13/18.2 400 #164A84 |
| 4 | Accept | 181.6, 436.4 | 91.2 × 32 | 0 11 | 8 | fill #FFFFFF; border 1 solid #B5CDEB; radius 8 | 13/18.2 500 #164A84 |
| 5 | Classify bar | 333.9, 287 | 641.9 × 52 | 10 12 | 10 | fill #FBEFD6; radius 10 | 13.5 400 #5C3B00 |

**Measurements, S33 (PDF p. 75)**

| # | Part | x, y | Width × height | Padding | Gap | Look | Text |
|---|---|---|---|---|---|---|---|
| 1 | Review bar | 0, 219 | 1440 × 54 | 11 24 | 12 | fill #FBEFD6 | 14 400 #5C3B00 |
| 2 | Mark as reviewed | 1282.3, 230 | 133.7 × 32 | 0 11 | 8 | fill #17191C; border 1 solid #17191C; radius 8 | 13 500 #FFFFFF |

**Measurements, PDF p. 18** (not numbered on that page)

| # | Part | x, y | Width × height | Padding | Gap | Look | Text |
|---|---|---|---|---|---|---|---|
| 1 | Reviewed bar | 0, 219 | 1440 × 54 | 11 24 | 12 | fill #E5F2E8 | 14 400 #1C5530 |
| 2 | Undo | 1358.7, 230 | 57.3 × 32 | 0 11 | 8 | fill #FFFFFF; border 1 solid #D4D4CE; radius 8 | 13 500 #17191C |

**Measurements, S35 (PDF p. 77)**

| # | Part | x, y | Width × height | Padding | Gap | Look | Text |
|---|---|---|---|---|---|---|---|
| 1 | Unsaved bar | 0, 219 | 1440 × 56 | 12 24 | 12 | fill #FBEFD6 | 14 400 #5C3B00 |

### 6.8 Work tab: review

**Component:** ReviewValuesComponent (Appendix E9). **In the journey:** A22, A23.

| Code | PDF | State | How to get there |
|---|---|---|---|
| S37 | p. 79 | Decide | Review 2 values on Granite Transport |
| S38 | p. 80 | Agents’ value chosen | Pick Agents suggest |
| S39 | p. 81 | Neither is right, entering another value | Total incurred, Neither is right, Enter a different value |
| S40 | p. 82 | Audit trail | Audit trail, with every step open |
| S41 | p. 83 | Closing with unsaved decisions | Decide, then close the tab |
| S42 | p. 84 | Review one field across submissions | By field, Review 1 value on FEIN |

- Three columns: the documents that matter for this value, the page with the value marked, and the decision.
- The person sees which value is the **Original** (blue) and which one **Agents suggest** (teal). Characters that differ are marked in yellow.
- The buttons above the page jump to each place where a value is printed.
- **Neither is right** opens other values the agents found, a field for another value, and “The documents can’t settle it”, which leaves the value out of scoring.
- Another value must be printed in the documents. The agents then check it once more.
- A reason is filled in and can be changed. Save and close turns on when every value has a decision.
- **Audit trail** shows what the validator, the code checks, the Decision Model and the challenger found, and why a person was asked. The first line of each step is visible, and the details open on click.
- Settled fields are listed at the bottom, folded.

**Measurements, S37 (PDF p. 79)**

| # | Part | x, y | Width × height | Padding | Gap | Look | Text |
|---|---|---|---|---|---|---|---|
| 1 | Work header | 0, 147 | 1440 × 72 | 14 24 | 28 | fill #FFFFFF; bottom border 1 solid #E4E4DF; sticky, top 103 | 14 400 #17191C |
| 2 | Save and close, off | 1257.8, 162.5 | 158.2 × 40 | 0 15 | 8 | fill #F1F1EE; border 1 solid #E4E4DF; radius 9 | 14 500 #6B7078 |
| 3 | Documents column | 24, 235 | 259.5 × 484.3 | 0 | – | fill #FFFFFF; border 1 solid #E4E4DF; radius 14 | 14 400 #17191C |
| 4 | Document row, open | 25, 360.2 | 257.5 × 81.2 | 10 14 | 10 | fill #F1F5FB; top border 1 solid #F1F1ED | 14 400 #17191C |
| 5 | Original tag | 83, 411.4 | 57.4 × 20 | 0 7 | 5 | fill #E6EFFA; radius 6 | 11.5 600 #164A84 |
| 6 | Agents tag | 83, 330.2 | 53.5 × 20 | 0 7 | 5 | fill #DDF1EF; radius 6 | 11.5 600 #0E5752 |
| 7 | Preview column | 299.5, 235 | 680.3 × 804.3 | 0 | – | fill #E9E9E4; radius 14 | 14 400 #17191C |
| 8 | Jump button | 315.5, 281 | 216.6 × 30 | 0 10 | 6 | fill #E6EFFA; border 1 solid #2F6FBE; radius 8 | 12.5 600 #164A84 |
| 9 | Page | 319.5, 321 | 640.3 × 696.3 | 32 36 40 36 | – | fill #FFFFFF; radius 4; shadow 0 1 3 0 #17191C at 0.12 | 14 400 #17191C |
| 10 | Highlighted value | 647.1, 648.5 | 94 × 24.8 | 2 7 | – | fill #EAF2FC; border 1 solid #2F6FBE; radius 5 | 13/18.9 400 #17191C mono |
| 11 | Values column | 995.7, 235 | 420.3 × 565.5 | 0 | – | fill #FFFFFF; border 1 solid #E4E4DF; radius 14 | 14 400 #17191C |
| 12 | Decide / Audit trail switch | 1010.7, 287 | 390.3 × 38 | 3 | – | fill #F1F1EE; radius 10 | 14 400 #17191C |
| 13 | Question | 1012.7, 339 | 386.3 × 21 | 0 | – | – | 15/21 600 #17191C |
| 14 | Value card | 1010.7, 372 | 390.3 × 105 | 0 | – | fill #FFFFFF; border 1 solid #DEDED8; radius 12 | 14 400 #17191C |
| 15 | Value | 1025.7, 415 | 360.3 × 27 | 0 | – | – | 21 500 #17191C, spacing -0.21 mono |
| 16 | Differing digit | 1075.3, 415 | 12.4 × 27 | 0 | – | radius 3 | 21 500 #17191C, spacing -0.21 mono |
| 17 | Reason text | 1012.7, 602 | 386.3 × 40.5 | 0 | – | – | 13.5/20.2 400 #3E434A |
| 18 | Neither is right | 1012.7, 648.5 | 111.7 × 32 | 0 | 5 | – | 13 500 #1D5FA8 |

**Measurements, S38 (PDF p. 80)**

| # | Part | x, y | Width × height | Padding | Gap | Look | Text |
|---|---|---|---|---|---|---|---|
| 1 | Value card, chosen | 1010.7, 485 | 390.3 × 105 | 0 | – | fill #FFFFFF; border 1 solid #17191C; radius 12 | 14 400 #17191C |
| 2 | Reason select | 1012.7, 716.5 | 386.3 × 40 | 0 10 | – | fill #FFFFFF; border 1 solid #D4D4CE; radius 9 | 13.5 500 #17191C |
| 3 | Next button | 1010.7, 770.5 | 390.3 × 40 | 0 15 | 8 | fill #FFFFFF; border 1 solid #D4D4CE; radius 9 | 14 500 #17191C |
| 4 | Save and close, on | 1257.8, 162.5 | 158.2 × 40 | 0 15 | 8 | fill #17191C; border 1 solid #17191C; radius 9 | 14 500 #FFFFFF |
| 5 | Agents’ value in the page | 647.1, 594 | 94 × 24.8 | 2 7 | – | fill #E3F4F2; border 1 solid #1C7F7A; radius 5 | 13/18.9 400 #17191C mono |

**Measurements, S39 (PDF p. 81)**

| # | Part | x, y | Width × height | Padding | Gap | Look | Text |
|---|---|---|---|---|---|---|---|
| 1 | Other choices box | 1010.7, 734.5 | 390.3 × 282 | 4 | – | border 1 solid #E4E4DF; radius 11 | 14 400 #17191C |
| 2 | Choice row | 1015.7, 739.5 | 380.3 × 54.4 | 9 10 | 10 | radius 8 | 13.5/18.9 400 #17191C |
| 3 | Correct value field | 1012.7, 1050.5 | 386.3 × 40 | 0 12 | – | fill #FFFFFF; border 1 solid #8D9199; radius 9 | 13.5 500 #17191C mono |
| 4 | Clickable value in the page | 363.5, 518 | 94 × 24.8 | 2 7 | – | fill #FFF8E3; border 1 solid #E3BE5C; radius 5 | 13/18.9 400 #17191C mono |

**Measurements, S40 (PDF p. 82)**

| # | Part | x, y | Width × height | Padding | Gap | Look | Text |
|---|---|---|---|---|---|---|---|
| 1 | Summary box | 1010.7, 339 | 390.3 × 60.5 | 10 12 | – | fill #FBEFD6; radius 10 | 13.5/20.2 400 #5C3B00 |
| 2 | Step row | 1010.7, 403.5 | 390.3 × 53.2 | 9 2 | 10 | – | 14 400 #17191C |
| 3 | Step icon tile | 1012.7, 415.1 | 30 × 30 | 0 | – | fill #FBEFD6; radius 9 | – |
| 4 | Considered value | 1050.7, 512.7 | 78 × 19.5 | 0 | – | – | 13/19.5 600 #17191C mono |
| 5 | Challenge point | 1050.7, 1353.4 | 348.3 × 124.8 | 10 12 | – | fill #F6F6F3; radius 10 | 13/19.5 400 #3E434A |

### 6.9 Work tab: approve prompt

**Component:** OptimizeRunComponent (Appendix E10). **In the journey:** A28.

| Code | PDF | State | How to get there |
|---|---|---|---|
| S43 | p. 85 | Approve prompt | Approve prompt on a field in the grid |

- The same run view as in Optimization, inside a work tab of the workbench. Approving closes the tab.

### 6.10 Validation

**Component:** ValidationComponent (Appendix E11) and SubmissionResultsComponent (Appendix E12). **In the journey:** A20.

| Code | PDF | State | How to get there |
|---|---|---|---|
| S44 | p. 86 | All submissions | Validation in the sub header |
| S45 | p. 87 | One submission, opened from the grid | View results or a milestone link in the grid |
| S46 | p. 88 | One field in every submission | Choose a field |
| S47 | p. 89 | Agents checking | View progress in the message bar, or Watch |
| S48 | p. 90 | Audit of a confirmed field | The audit icon on a confirmed field |
| S49 | p. 91 | No runs yet | No submissions yet |

- The page only shows results. Work is started from the workbench.
- With no filter: one row per submission. With a submission: its fields, grouped by section, with value, agents’ value, result and confidence. With a field: that field in every submission.
- Back to workbench and the filter chip are shown only when the page was opened from the grid.
- While a submission is being checked the count goes up by itself, and the person can leave.

**Measurements, S44 (PDF p. 86)**

| # | Part | x, y | Width × height | Padding | Gap | Look | Text |
|---|---|---|---|---|---|---|---|
| 1 | Filter bar | 26, 127 | 1388 × 40 | 0 | 20 | – | 14 400 #17191C |
| 2 | Filter label | 26, 127 | 296.6 × 40 | 0 | 9 | – | 14 500 #17191C |
| 3 | Filter select | 112.6, 127 | 210 × 40 | 0 12 | – | fill #FFFFFF; border 1 solid #D4D4CE; radius 9 | 14 500 #17191C |
| 4 | Page title | 26, 187 | 1388 × 29 | 0 | – | – | 24 600 #17191C, spacing -0.48 |
| 5 | Pills | 26, 259.8 | 1388 × 34 | 0 | 8 | – | 14 400 #17191C |
| 6 | Table card | 26, 305.8 | 1388 × 677 | 0 | – | fill #FFFFFF; border 1 solid #E4E4DF; radius 14 | 14 400 #17191C |
| 7 | Row | 27, 344.8 | 1386 × 58 | 0 | – | – | 14 400 #17191C |
| 8 | Open button | 1336.3, 356.3 | 60.8 × 34 | 0 12 | 8 | fill #FFFFFF; border 1 solid #D4D4CE; radius 8 | 13.5 500 #17191C |

**Measurements, S45 (PDF p. 87)**

| # | Part | x, y | Width × height | Padding | Gap | Look | Text |
|---|---|---|---|---|---|---|---|
| 1 | Back to workbench | 26, 127 | 184.8 × 40 | 0 15 | 8 | fill #FFFFFF; border 1 solid #D4D4CE; radius 9 | 14 500 #17191C |
| 2 | Filter chip | 818.5, 131 | 237.3 × 32 | 0 9 0 12 | 7 | fill #E6EFFA; radius 8 | 13.5 500 #123D6E |
| 3 | Review button | 1248.8, 187 | 165.2 × 40 | 0 15 | 8 | fill #17191C; border 1 solid #17191C; radius 9 | 14 500 #FFFFFF |
| 4 | Count line | 26, 261.8 | 159.6 × 19 | 0 | – | – | 15 600 #17191C |
| 5 | Results card | 26, 340.8 | 1388 × 715 | 0 | – | fill #FFFFFF; border 1 solid #E4E4DF; radius 14 | 14 400 #17191C |
| 6 | Heading row | 27, 341.8 | 1386 × 37 | 11 12 11 20 | 14 | – | 12.5 600 #5B6068 |
| 7 | Section row | 27, 379.8 | 1386 × 41 | 12 18 | 10 | fill #FAFAF8 | 14 400 #17191C |
| 8 | Field row | 27, 462.8 | 1386 × 53 | 9 12 9 20 | 14 | fill #FFFFFF; top border 1 solid #F1F1ED | 14 400 #17191C |
| 9 | Field row, needs you | 27, 515.8 | 1386 × 53 | 9 12 9 20 | 14 | fill #FFFBF0; top border 1 solid #F1F1ED | 14 400 #17191C |
| 10 | Audit button | 1361, 472.8 | 34 × 34 | 0 | – | radius 8 | – |

### 6.11 Optimization

**Component:** OptimizationComponent (Appendix E13), OptimizeRunComponent (Appendix E10) and PromptsComponent (Appendix E14). **In the journey:** A28.

| Code | PDF | State | How to get there |
|---|---|---|---|
| S50 | p. 92 | All fields | Optimization in the sub header |
| S51 | p. 93 | One field, target reached | View results on a field in the grid |
| S52 | p. 94 | Running | Watch, or choose a field that is running |
| S53 | p. 95 | A round that was not kept | Click a round marked ✕ |
| S54 | p. 96 | Every field for one submission | Choose a submission |
| S55 | p. 97 | Approved prompts | The pill Approved |
| S56 | p. 98 | A field that is not open yet | Choose a field that is not open yet |

- With no filter: one row per field. With a field: its run. With a submission: how every prompt does on it.
- **The chart drives the page.** Each marker is a round: v0, v1 and so on for prompts that were kept, ✕ for those that were not. Clicking one shows what changed in that round and which submissions it got right.
- The green line is the best score so far. The dashed line is the target.
- **Final prompt** is one piece of free text with XML tags: `<role>`, `<task>`, `<rules>`, `<output>`. Show it exactly as it is saved, with a Copy prompt button.
- “Will it hold up on new submissions?” shows the result on cases set aside before tuning and on harder copies.
- While running, the page shows which round is being tested and offers Stop and keep.
- Approved lists each prompt with who approved it, its history, and **Go back** to the version before, which asks first.

**Measurements, S51 (PDF p. 93)**

| # | Part | x, y | Width × height | Padding | Gap | Look | Text |
|---|---|---|---|---|---|---|---|
| 1 | Page title | 26, 187 | 1205.5 × 29 | 0 | – | – | 24 600 #17191C, spacing -0.48 |
| 2 | Approve prompt | 1247.5, 187 | 166.5 × 40 | 0 15 | 8 | fill #17191C; border 1 solid #17191C; radius 9 | 14 500 #FFFFFF |
| 3 | Score card | 26, 263.8 | 1388 × 305 | 18 22 16 22 | – | fill #FFFFFF; border 1 solid #E4E4DF; radius 14 | 14 400 #17191C |
| 4 | Score number | 49, 282.8 | 26.7 × 48.4 | 0 | – | – | 44/48.4 600 #17191C, spacing -1.76 |
| 5 | Budget bar | 49, 415.1 | 210.6 × 5 | 0 | – | fill #ECECE7; radius 3 | – |
| 6 | Chart area | 331.6, 282.8 | 1001.4 × 176 | 0 | – | – | 14 400 #17191C |
| 7 | Round marker, selected | 814.8, 312.8 | 35 × 28 | 0 8 | 3 | fill #17191C; border 2 solid #17191C; radius 14 | 12 700 #FFFFFF |
| 8 | Round marker | 314.2, 400.8 | 35 × 28 | 0 8 | 3 | fill #FFFFFF; border 2 solid #3E434A; radius 14 | 12 700 #3E434A |
| 9 | Final prompt card | 26, 584.8 | 1388 × 448.8 | 16 22 20 22 | – | fill #FFFFFF; border 1 solid #E4E4DF; radius 14 | 14 400 #17191C |
| 10 | Version tag | 167.8, 606.8 | 33.4 × 24 | 0 9 | 6 | fill #E5F2E8; radius 7 | 12.5 600 #22663A |
| 11 | Copy prompt | 1258.1, 601.8 | 132.9 × 34 | 0 12 | 8 | fill #FFFFFF; border 1 solid #D4D4CE; radius 8 | 13.5 500 #17191C |
| 12 | Prompt text | 49, 647.8 | 1342 × 364.8 | 16 18 | – | fill #F6F6F3; radius 10 | 13/20.8 400 #17191C mono |
| 13 | Round title | 26, 1064 | 71 × 21 | 0 | – | – | 18 600 #17191C, spacing -0.18 |
| 14 | Earlier | 1225.9, 1057.5 | 91.2 × 34 | 0 12 | 8 | fill #FFFFFF; border 1 solid #D4D4CE; radius 8 | 13.5 500 #17191C |
| 15 | Prompt changes card | 26, 1103.5 | 540.8 × 270.4 | 18 18 16 18 | – | fill #FFFFFF; border 1 solid #E4E4DF; radius 14 | 14 400 #17191C |
| 16 | New line in the prompt | 41, 1233.5 | 510.8 × 37 | 8 10 | 10 | fill #E5F2E8; radius 8 | 13.5/20.2 400 #1C5530 |
| 17 | Results card | 582.8, 1103.5 | 831.2 × 537 | 0 | – | fill #FFFFFF; border 1 solid #E4E4DF; radius 14 | 14 400 #17191C |
| 18 | Round column button | 1305, 1170 | 28 × 26 | 0 | – | radius 7 | 12 600 #5B6068 |
| 19 | Right / wrong mark | 1307, 1211.5 | 24 × 24 | 0 | – | fill #FBE7E7; radius 7 | – |

**Measurements, S52 (PDF p. 94)**

| # | Part | x, y | Width × height | Padding | Gap | Look | Text |
|---|---|---|---|---|---|---|---|
| 1 | Live line | 49, 502.8 | 1342 × 40.3 | 10 14 | 10 | fill #E6EFFA; radius 10 | 14/20.3 400 #123D6E |
| 2 | Stop button | 1202.9, 187 | 211.1 × 40 | 0 15 | 8 | fill #FFFFFF; border 1 solid #D4D4CE; radius 9 | 14 500 #17191C |
| 3 | Marker, being tested | 1065.7, 339.1 | 34 × 28 | 0 8 | 3 | fill #E6EFFA; border 2 solid #2F6FBE; radius 14 | 12 700 #164A84 |

**Measurements, S53 (PDF p. 95)**

| # | Part | x, y | Width × height | Padding | Gap | Look | Text |
|---|---|---|---|---|---|---|---|
| 1 | Marker, not kept and selected | 815.3, 400.8 | 34 × 28 | 0 8 | 3 | fill #17191C; border 2 solid #17191C; radius 14 | 12 700 #FFFFFF |
| 2 | Not kept tag | 111, 1041.7 | 89.3 × 24 | 0 9 | 6 | fill #F1F1EE; radius 7 | 12.5 600 #3E434A |
| 3 | Dropped line | 41, 1212.7 | 510.8 × 37 | 8 10 | 10 | fill #FBE7E7; radius 8 | 13.5/20.2 400 #8A2A2A |
| 4 | Optimize again | 1257.3, 187 | 156.8 × 40 | 0 15 | 8 | fill #17191C; border 1 solid #17191C; radius 9 | 14 500 #FFFFFF |

**Measurements, S55 (PDF p. 97)**

| # | Part | x, y | Width × height | Padding | Gap | Look | Text |
|---|---|---|---|---|---|---|---|
| 1 | Records table | 26, 340.8 | 843.2 × 755.1 | 0 | – | fill #FFFFFF; border 1 solid #E4E4DF; radius 14 | 14 400 #17191C |
| 2 | Row, open | 27, 499.1 | 841.2 × 59.7 | 0 | – | – | 14 400 #17191C |
| 3 | QA tag | 685.3, 397.1 | 98.1 × 24 | 0 9 | 6 | fill #E5F2E8; radius 7 | 12.5 600 #22663A |
| 4 | Record panel | 885.2, 340.8 | 528.8 × 645.1 | 18 20 20 20 | – | fill #FFFFFF; border 1 solid #E4E4DF; radius 14 | 14 400 #17191C |
| 5 | Prompt text | 906.2, 415.8 | 486.8 × 381.5 | 14 16 | – | fill #F6F6F3; radius 10 | 13/20.8 400 #17191C mono |
| 6 | History row | 906.2, 359.8 | 391.9 × 21 | 0 | – | – | 18 600 #17191C |
| 7 | Go back button | 1081, 930.9 | 115.7 × 34 | 0 12 | 8 | fill #FFFFFF; border 1 solid #D4D4CE; radius 8 | 13.5 500 #17191C |

## 7. Statuses, milestones and gates

**Milestone** is the big stage. **Status** says exactly what is happening inside it. Both are worked out from the data (Appendix D1: `subStage`, `fieldStage`, `statusOf`, `gtOf`). Do not store them separately.

### Submissions

| Code | Milestone | Status | Second line | Next action | Filter pill | Icon and colour |
|---|---|---|---|---|---|---|
| new | Ground truth, Not started | No ground truth yet | n documents saved | Enter ground truth | Enter ground truth | circle-dashed, grey |
| check | Ground truth, In progress | Waiting for your review | n of 17 filled in | Review ground truth | Review ground truth | triangle-alert, amber |
| classify | Ground truth, In progress | n documents to classify | n of 17 entered | Classify n documents | Enter ground truth | files, amber |
| enter | Ground truth, In progress | n fields to finish | n of 17 entered | Enter n fields | Enter ground truth | circle-dashed, amber |
| ready | Ground truth, Completed | Ready to validate | 17 of 17 entered | Trigger validation | Trigger validation | circle-check, blue |
| queued | Agentic validation, In progress | Next in line | Starts by itself | Watch | Agents working | clock, grey |
| running | Agentic validation, In progress | Agents checking | n of 17 confirmed | Watch | Agents working | loader-circle, blue, fading |
| review | Agentic validation, In progress | n values to review | n of 17 confirmed | Review n values | Review values | triangle-alert, amber |
| failed | Agentic validation, In progress | n checks failed | n of 17 confirmed | Retry n checks | Retry | circle-x, red |
| changed | Agentic validation, In progress | Edited since last run | n of 17 confirmed | Validate again | Trigger validation | square-pen, blue |
| done | Agentic validation, Completed | Validated | 17 of 17 confirmed | View results | Done | circle-check, green |

A validated submission moves to the milestone Optimization once any field has been optimized. That milestone is Completed when every prompt is approved. “Entered” reads “filled in” when the values came from a file.

### Ground truth source

| First line | Second line | When | Colour |
|---|---|---|---|
| None yet | Emails only | New product, nothing entered | Grey |
| None yet | No values entered | Opened and saved, still empty | Grey |
| From your file | **Not reviewed yet** | The values came from the .jsonl file and nobody has marked them as reviewed | Amber, 600 |
| From your file | Reviewed by Priya | Reviewed, nothing changed | Green |
| From your file | Reviewed, n changed | Changed while reviewing, or corrected after the agents | Green |
| Entered by hand | By James Miller | Typed, or taken from the documents | Grey |
| Entered by hand | n changed in review | A review of the agents’ findings changed values | Grey |

### Fields

| Code | Milestone | Status | Second line | Next action |
|---|---|---|---|---|
| locked | Agentic validation, In progress | Waiting for validation, or n values to review | n of N validated | See what’s left, or Review n values |
| ready | Agentic validation, Completed | Ready to optimize | All N validated | Optimize |
| running | Optimization, In progress | Optimizing | Round n | Watch |
| below | Optimization, In progress | Stopped below target | Needs n of N | Optimize again |
| target | Optimization, Completed | Reached the target | Waiting for your approval | Approve prompt |
| approved | Hand-off to QA, Completed | Prompt approved | With QA | View results |

### One value inside a submission

| Code | Meaning |
|---|---|
| empty | No value yet |
| has | Entered or filled in, not checked |
| chk | Being checked now |
| ok | Confirmed by the agents, or decided by a person |
| rev | The agents disagree. A person decides |
| bad | The check failed for a technical reason |
| skip | A person said the documents don’t settle it. Left out of scoring |

### Gates

- The workbench opens when the ontology is approved.
- Approve ontology is on when there is at least one field and every field says when an answer counts as right.
- Validation can start on a submission when every document has a type, every field has a value or is marked “Not in the documents”, and values from a file **have been reviewed once**.
- Only a person can change ground truth. The agents only suggest.
- A field can be optimized when its value is settled on every submission.
- The target is 90% of the submissions, rounded up: 9 of 10, 10 of 11.
- A new prompt is kept only if it gets more submissions right. A run stops at the target, or when there is nothing left to try.
- Approving a prompt hands it to QA. Going back to an earlier version tells QA.

## 8. Data in and out

The interface needs the following from the server. The names are suggestions. Keep the shapes.

| Need | Sends | Gets back | Used on |
|---|---|---|---|
| Read the files of the vendor | Files | Line of business, region, product, name, sections, fields, document types | New workspace |
| Create a workspace | Details, new or migration | Id | New workspace |
| Save or approve an ontology | Sections, fields, document types | Version | Ontology |
| Upload a batch | Up to 10 `.eml`, and one `.jsonl` for a migration | Batch id | Add submissions |
| Follow a batch | Batch id | For each email: step, then its documents, or an error | Add submissions |
| Save a batch | Names and brokers as edited | New submissions | Add submissions |
| Save ground truth | Values, document types, reviewed by | Submission | Edit ground truth |
| Start, stop or retry validation | Submission ids | Live result per field | Workbench, Validation |
| Save decisions | For each field: choice, value, reason | Submission | Review |
| Start or stop optimization | Field codes | Live rounds: prompt, score, kept or not | Workbench, Optimization |
| Approve or go back | Field code, version | Prompt record | Approve prompt, Optimization |

### The email batch

1. The person drops up to 10 `.eml` files. Extra emails, repeats and other file types are left out, with a sentence that says so.
2. For each email the server takes out the attachments and saves the email and every attachment in file storage. The row shows the step: Waiting, Uploading, Taking out the attachments, Saving the documents. Then it shows the number of documents.
3. The submission name starts as the subject, without “RE:” and words such as “renewal”. The broker starts as the company of the sender. Both can be edited before saving.
4. An email that can’t be opened shows “Couldn’t open this email” and **Try again**. The others can still be saved.
5. **Save and close** stays off until no email is in progress. A migration also needs the values file.
6. Closing while the batch runs asks: “The batch is still running. Stop it and close?”
7. Each saved email becomes one row at the top of the grid.

### The expected values file

One JSON object per line, one line per email. `email_file` is matched to the file name of the email, ignoring upper and lower case. **These key names are an assumption made for the design.** If the real file differs, change `readLines` in Appendix E7.

```json
{"email_file": "RE_Beacon renewal.eml", "values": {"insured_name": "Beacon Freight, Inc.", "vehicle_count": "18"}, "document_types": {"ACORD125_Beacon.pdf": "ACORD 125 application"}}
```

- A field missing from `values` stays empty and is named in the row, for example “15 of 17 filled in. Missing Vehicle count, Claim count”.
- An email with no line is added with no ground truth, like a new product.
- A line with no email is skipped, and a line that can’t be read is counted. Both numbers are shown.

### Live updates

In the design, one timer in AppComponent moves the sample work forward (`tickWorld`). In the real app replace it with events from the server that change the same data. Screens must not ask on their own.

### What is only sample behaviour

- **Use example files** loads made-up files so the screens can be tried. Keep it until real upload works, then remove it.
- The documents in Edit ground truth and Review are drawn from sample data. In the real app show the real page, and place the highlights with the positions from document reading.
- Adding, renaming or removing fields in the ontology does not change the 17 sample fields of the sample submissions. In the real app both come from the same place.
- Files dropped on New workspace are not read in the design. It shows sample values and says so.

## 9. Checks before you call it done

- [ ] Walk A1 to A30 in one session without reloading. Every step looks like its PDF page at 1440 pixels wide.
- [ ] Walk B1 to B10.
- [ ] Open a work tab, change something, then open another: the unsaved question appears, and nothing is lost if the person keeps editing.
- [ ] Open Validation from the grid, then use Back to workbench: same grid, same scroll position.
- [ ] Open Validation from the sub header: all submissions, no Back to workbench.
- [ ] A row filled in from a file can’t be validated until it is marked as reviewed. After saving, the column says who reviewed it.
- [ ] Drop 12 emails: 10 are taken, and the message says 2 were left out. Save and close is off until all are done.
- [ ] Start validation on several rows, go to Overview and come back: the count went up.
- [ ] With 50 fields, a row still shows at most two field names and “+n more”.
- [ ] Everything works with the keyboard, with a visible focus outline. Buttons that show only an icon have a label. Messages use `role="status"`, and errors use `role="alert"`.
- [ ] Below 1240 pixels the grid scrolls sideways inside its card, and the three columns of a document work tab wrap.
- [ ] No request goes to another site, and no package was added for the interface.

## Appendix A. Shared styles

Put this in the global style sheet. The styles in Appendix E hold only what a component adds.

```css
body {
  margin: 0;
  background: #f6f6f3;
}
a {
  color: #1d5fa8;
}
a:hover {
  color: #164a84;
}
button,
input,
select,
textarea {
  font: inherit;
  color: #17191c;
}
button:focus-visible,
input:focus-visible,
select:focus-visible,
textarea:focus-visible,
a:focus-visible {
  outline: 2px solid #1d5fa8;
  outline-offset: 1px;
}
.b {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  height: 40px;
  padding: 0 15px;
  border-radius: 9px;
  border: 1px solid #d4d4ce;
  background: #ffffff;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  white-space: nowrap;
  box-sizing: border-box;
  color: #17191c;
  text-decoration: none;
}
.b:hover {
  background: #f1f1ee;
  color: #17191c;
}
.b.pri {
  background: #17191c;
  border-color: #17191c;
  color: #ffffff;
}
.b.pri:hover {
  background: #2e3238;
  color: #ffffff;
}
.b.off {
  color: #6b7078;
  background: #f1f1ee;
  border-color: #e4e4df;
  cursor: default;
}
.b.sm {
  height: 34px;
  padding: 0 12px;
  font-size: 13.5px;
  border-radius: 8px;
}
.ib {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 34px;
  height: 34px;
  border-radius: 8px;
  border: none;
  background: transparent;
  cursor: pointer;
  color: #3e434a;
  padding: 0;
}
.ib:hover {
  background: #ecece7;
}
.pill {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  height: 34px;
  padding: 0 13px;
  border-radius: 999px;
  border: 1px solid;
  font-size: 13.5px;
  font-weight: 500;
  cursor: pointer;
  white-space: nowrap;
}
.card {
  background: #ffffff;
  border: 1px solid #e4e4df;
  border-radius: 14px;
  box-sizing: border-box;
}
.scroll {
  overflow-x: auto;
}
.g {
  width: 100%;
  border-collapse: separate;
  border-spacing: 0;
  font-size: 14px;
}
.g th {
  font-size: 12.5px;
  font-weight: 600;
  color: #5b6068;
  text-align: left;
  padding: 11px 10px;
  border-bottom: 1px solid #e4e4df;
  white-space: nowrap;
}
.g td {
  padding: 11px 10px;
  border-bottom: 1px solid #f1f1ed;
  vertical-align: middle;
}
.g tbody th {
  font-size: 14px;
  color: #17191c;
  border-bottom-color: #f1f1ed;
  white-space: normal;
}
.g tbody tr:last-child td,
.g tbody tr:last-child th {
  border-bottom: none;
}
.g th:first-child,
.g td:first-child {
  padding-left: 20px;
}
.lk {
  border: none;
  background: transparent;
  padding: 0;
  color: #1d5fa8;
  font-weight: 500;
  cursor: pointer;
  text-align: left;
  text-decoration: none;
}
.lk:hover {
  text-decoration: underline;
}
.mono {
  font-family: "JetBrains Mono", ui-monospace, Menlo, monospace;
  font-size: 13px;
}
.h1 {
  margin: 0;
  font-size: 24px;
  font-weight: 600;
  letter-spacing: -0.02em;
}
.h2 {
  margin: 0;
  font-size: 15px;
  font-weight: 600;
}
.tag {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  height: 24px;
  padding: 0 9px;
  border-radius: 7px;
  font-size: 12.5px;
  font-weight: 600;
  white-space: nowrap;
}
.in {
  box-sizing: border-box;
  width: 100%;
  height: 40px;
  padding: 0 12px;
  border: 1px solid #d4d4ce;
  border-radius: 9px;
  background: #ffffff;
  font-size: 14px;
}
.pulse {
  animation: pl 1.3s infinite;
}
@keyframes pl {
  50% {
    opacity: 0.35;
  }
}
@media (prefers-reduced-motion: reduce) {
  .pulse {
    animation: none;
  }
}
```

## Appendix B. Icons

One small component draws every icon. `ICONS` is also used by the logic in Appendix E, where an icon depends on a status. The drawings come from the open Lucide set (ISC licence). Every one that is needed is listed here.

```ts
import { Component, input } from '@angular/core';
import { ICONS } from './icons';

@Component({
  selector: 'app-icon',
  standalone: true,
  host: { style: 'display: inline-flex; flex: none' },
  template: `<svg [attr.width]="size()" [attr.height]="size()" viewBox="0 0 24 24" fill="none" [attr.stroke]="color()"
    stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path [attr.d]="icons[name()]"></path></svg>`,
})
export class IconComponent {
  readonly icons: Record<string, string> = ICONS;
  name = input.required<string>();
  size = input<number | string>(16);
  color = input<string>('currentColor');
}
```

```ts
export const ICONS: Record<string, string> = {
  'activity': 'M22 12h-2.48a2 2 0 0 0-1.93 1.46l-2.35 8.36a.25.25 0 0 1-.48 0L9.24 2.18a.25.25 0 0 0-.48 0l-2.35 8.36A2 2 0 0 1 4.49 12H2',
  'arrow-left': 'M12 19l-7-7 7-7M19 12H5',
  'arrow-right': 'M5 12h14M12 5l7 7-7 7',
  'arrow-up': 'M5 12l7-7 7 7M12 19V5',
  'badge-check': 'M3.85 8.62a4 4 0 0 1 4.78-4.77 4 4 0 0 1 6.74 0 4 4 0 0 1 4.78 4.78 4 4 0 0 1 0 6.74 4 4 0 0 1-4.77 4.78 4 4 0 0 1-6.75 0 4 4 0 0 1-4.78-4.77 4 4 0 0 1 0-6.76M16 9l-5.5 5.5L8 12',
  'ban': 'M2 12a10 10 0 1 0 20 0a10 10 0 1 0 -20 0M4.929 4.929 19.07 19.071',
  'book-lock': 'M18 6V4a2 2 0 1 0-4 0v2M20 15v6a1 1 0 0 1-1 1H6.5a1 1 0 0 1 0-5H20M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H10M13 6h6a1 1 0 0 1 1 1v3a1 1 0 0 1 -1 1h-6a1 1 0 0 1 -1 -1v-3a1 1 0 0 1 1 -1z',
  'bot': 'M12 8V4H8M6 8h12a2 2 0 0 1 2 2v8a2 2 0 0 1 -2 2h-12a2 2 0 0 1 -2 -2v-8a2 2 0 0 1 2 -2zM2 14h2M20 14h2M15 13v2M9 13v2',
  'check': 'M20 6 9 17l-5-5',
  'chevron-down': 'M6 9l6 6 6-6',
  'chevron-left': 'M15 18l-6-6 6-6',
  'chevron-right': 'M9 18l6-6-6-6',
  'chevrons-down-up': 'M7 20l5-5 5 5M7 4l5 5 5-5',
  'chevrons-up-down': 'M7 15l5 5 5-5M7 9l5-5 5 5',
  'circle-alert': 'M2 12a10 10 0 1 0 20 0a10 10 0 1 0 -20 0M12 8L12 12M12 16L12.01 16',
  'circle-check': 'M2 12a10 10 0 1 0 20 0a10 10 0 1 0 -20 0M16 9l-5.5 5.5L8 12',
  'circle-dashed': 'M10.1 2.182a10 10 0 0 1 3.8 0M13.9 21.818a10 10 0 0 1-3.8 0M17.609 3.721a10 10 0 0 1 2.69 2.7M2.182 13.9a10 10 0 0 1 0-3.8M20.279 17.609a10 10 0 0 1-2.7 2.69M21.818 10.1a10 10 0 0 1 0 3.8M3.721 6.391a10 10 0 0 1 2.7-2.69M6.391 20.279a10 10 0 0 1-2.69-2.7',
  'circle-dot': 'M11 12a1 1 0 1 0 2 0a1 1 0 1 0 -2 0M2 12a10 10 0 1 0 20 0a10 10 0 1 0 -20 0',
  'circle-stop': 'M2 12a10 10 0 1 0 20 0a10 10 0 1 0 -20 0M10 9h4a1 1 0 0 1 1 1v4a1 1 0 0 1 -1 1h-4a1 1 0 0 1 -1 -1v-4a1 1 0 0 1 1 -1z',
  'circle-x': 'M2 12a10 10 0 1 0 20 0a10 10 0 1 0 -20 0M15 9l-6 6M9 9l6 6',
  'clipboard-list': 'M9 2h6a1 1 0 0 1 1 1v2a1 1 0 0 1 -1 1h-6a1 1 0 0 1 -1 -1v-2a1 1 0 0 1 1 -1zM16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2M12 11h4M12 16h4M8 11h.01M8 16h.01',
  'clock': 'M2 12a10 10 0 1 0 20 0a10 10 0 1 0 -20 0M12 6v6l4 2',
  'copy': 'M10 8h10a2 2 0 0 1 2 2v10a2 2 0 0 1 -2 2h-10a2 2 0 0 1 -2 -2v-10a2 2 0 0 1 2 -2zM4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2',
  'ellipsis': 'M11 12a1 1 0 1 0 2 0a1 1 0 1 0 -2 0M18 12a1 1 0 1 0 2 0a1 1 0 1 0 -2 0M4 12a1 1 0 1 0 2 0a1 1 0 1 0 -2 0',
  'eye': 'M2.062 12.348a1 1 0 0 1 0-.696 10.75 10.75 0 0 1 19.876 0 1 1 0 0 1 0 .696 10.75 10.75 0 0 1-19.876 0M9 12a3 3 0 1 0 6 0a3 3 0 1 0 -6 0',
  'file-archive': 'M13.659 22H18a2 2 0 0 0 2-2V8a2.4 2.4 0 0 0-.706-1.706l-3.588-3.588A2.4 2.4 0 0 0 14 2H6a2 2 0 0 0-2 2v11.5M14 2v5a1 1 0 0 0 1 1h5M8 12v-1M8 18v-2M8 7V6M6 20a2 2 0 1 0 4 0a2 2 0 1 0 -4 0',
  'file-braces': 'M6 22a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h8a2.4 2.4 0 0 1 1.704.706l3.588 3.588A2.4 2.4 0 0 1 20 8v12a2 2 0 0 1-2 2zM14 2v5a1 1 0 0 0 1 1h5M10 12a1 1 0 0 0-1 1v1a1 1 0 0 1-1 1 1 1 0 0 1 1 1v1a1 1 0 0 0 1 1M14 18a1 1 0 0 0 1-1v-1a1 1 0 0 1 1-1 1 1 0 0 1-1-1v-1a1 1 0 0 0-1-1',
  'file-check': 'M6 22a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h8a2.4 2.4 0 0 1 1.704.706l3.588 3.588A2.4 2.4 0 0 1 20 8v12a2 2 0 0 1-2 2zM14 2v5a1 1 0 0 0 1 1h5M9 15l2 2 4-4',
  'file-plus': 'M6 22a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h8a2.4 2.4 0 0 1 1.704.706l3.588 3.588A2.4 2.4 0 0 1 20 8v12a2 2 0 0 1-2 2zM14 2v5a1 1 0 0 0 1 1h5M9 15h6M12 18v-6',
  'file-question-mark': 'M6 22a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h8a2.4 2.4 0 0 1 1.704.706l3.588 3.588A2.4 2.4 0 0 1 20 8v12a2 2 0 0 1-2 2zM9 9.5a3 2.5 0 0 1 6 0c0 2-2 2-3 3.5M12 17h.01',
  'file-spreadsheet': 'M6 22a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h8a2.4 2.4 0 0 1 1.704.706l3.588 3.588A2.4 2.4 0 0 1 20 8v12a2 2 0 0 1-2 2zM14 2v5a1 1 0 0 0 1 1h5M8 13h2M14 13h2M8 17h2M14 17h2',
  'file-text': 'M6 22a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h8a2.4 2.4 0 0 1 1.704.706l3.588 3.588A2.4 2.4 0 0 1 20 8v12a2 2 0 0 1-2 2zM14 2v5a1 1 0 0 0 1 1h5M10 9H8M16 13H8M16 17H8',
  'files': 'M15 2h-4a2 2 0 0 0-2 2v11a2 2 0 0 0 2 2h8a2 2 0 0 0 2-2V8M16.706 2.706A2.4 2.4 0 0 0 15 2v5a1 1 0 0 0 1 1h5a2.4 2.4 0 0 0-.706-1.706zM5 7a2 2 0 0 0-2 2v11a2 2 0 0 0 2 2h8a2 2 0 0 0 1.732-1',
  'flag': 'M4 22V4a1 1 0 0 1 .4-.8A6 6 0 0 1 8 2c3 0 5 2 7.333 2q2 0 3.067-.8A1 1 0 0 1 20 4v10a1 1 0 0 1-.4.8A6 6 0 0 1 16 16c-3 0-5-2-8-2a6 6 0 0 0-4 1.528',
  'folder-input': 'M2 13h8M2 9V5a2 2 0 0 1 2-2h3.9a2 2 0 0 1 1.69.9l.81 1.2a2 2 0 0 0 1.67.9H20a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2v-1M7 16l3-3-3-3',
  'folder-plus': 'M12 10v6M9 13h6M20 20a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.69-.9L9.6 3.9A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z',
  'folder-up': 'M20 20a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.69-.9L9.6 3.9A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2ZM12 10v6M9 13l3-3 3 3',
  'gauge': 'M12 14l4-4M3.34 19a10 10 0 1 1 17.32 0',
  'gavel': 'M14 13l-8.381 8.38a1 1 0 0 1-3.001-3l8.384-8.381M16 16l6-6M21.5 10.5l-8-8M8 8l6-6M8.5 7.5l8 8',
  'house': 'M15 21v-8a1 1 0 0 0-1-1h-4a1 1 0 0 0-1 1v8M3 10a2 2 0 0 1 .709-1.528l7-6a2 2 0 0 1 2.582 0l7 6A2 2 0 0 1 21 10v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z',
  'info': 'M2 12a10 10 0 1 0 20 0a10 10 0 1 0 -20 0M12 16v-4M12 8h.01',
  'layout-dashboard': 'M4 3h5a1 1 0 0 1 1 1v7a1 1 0 0 1 -1 1h-5a1 1 0 0 1 -1 -1v-7a1 1 0 0 1 1 -1zM15 3h5a1 1 0 0 1 1 1v3a1 1 0 0 1 -1 1h-5a1 1 0 0 1 -1 -1v-3a1 1 0 0 1 1 -1zM15 12h5a1 1 0 0 1 1 1v7a1 1 0 0 1 -1 1h-5a1 1 0 0 1 -1 -1v-7a1 1 0 0 1 1 -1zM4 16h5a1 1 0 0 1 1 1v3a1 1 0 0 1 -1 1h-5a1 1 0 0 1 -1 -1v-3a1 1 0 0 1 1 -1z',
  'list-checks': 'M13 5h8M13 12h8M13 19h8M3 17l2 2 4-4M3 7l2 2 4-4',
  'loader-circle': 'M21 12a9 9 0 1 1-6.219-8.56',
  'lock': 'M5 11h14a2 2 0 0 1 2 2v7a2 2 0 0 1 -2 2h-14a2 2 0 0 1 -2 -2v-7a2 2 0 0 1 2 -2zM7 11V7a5 5 0 0 1 10 0v4',
  'log-out': 'M16 17l5-5-5-5M21 12H9M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4',
  'mail': 'M22 7l-8.991 5.727a2 2 0 0 1-2.009 0L2 7M4 4h16a2 2 0 0 1 2 2v12a2 2 0 0 1 -2 2h-16a2 2 0 0 1 -2 -2v-12a2 2 0 0 1 2 -2z',
  'mails': 'M17 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2v-8a2 2 0 0 1 1-1.732M22 5.5l-6.419 4.179a2 2 0 0 1-2.162 0L7 5.5M9 3h11a2 2 0 0 1 2 2v8a2 2 0 0 1 -2 2h-11a2 2 0 0 1 -2 -2v-8a2 2 0 0 1 2 -2z',
  'mouse-pointer-click': 'M14 4.1 12 6M5.1 8l-2.9-.8M6 12l-1.9 2M7.2 2.2 8 5.1M9.037 9.69a.498.498 0 0 1 .653-.653l11 4.5a.5.5 0 0 1-.074.949l-4.349 1.041a1 1 0 0 0-.74.739l-1.04 4.35a.5.5 0 0 1-.95.074z',
  'network': 'M17 16h4a1 1 0 0 1 1 1v4a1 1 0 0 1 -1 1h-4a1 1 0 0 1 -1 -1v-4a1 1 0 0 1 1 -1zM3 16h4a1 1 0 0 1 1 1v4a1 1 0 0 1 -1 1h-4a1 1 0 0 1 -1 -1v-4a1 1 0 0 1 1 -1zM10 2h4a1 1 0 0 1 1 1v4a1 1 0 0 1 -1 1h-4a1 1 0 0 1 -1 -1v-4a1 1 0 0 1 1 -1zM5 16v-3a1 1 0 0 1 1-1h12a1 1 0 0 1 1 1v3M12 12V8',
  'pencil-line': 'M13 21h8M15 5l4 4M21.174 6.812a1 1 0 0 0-3.986-3.987L3.842 16.174a2 2 0 0 0-.5.83l-1.321 4.352a.5.5 0 0 0 .623.622l4.353-1.32a2 2 0 0 0 .83-.497z',
  'plus': 'M5 12h14M12 5v14',
  'refresh-cw': 'M3 12a9 9 0 0 1 9-9 9.75 9.75 0 0 1 6.74 2.74L21 8M21 3v5h-5M21 12a9 9 0 0 1-9 9 9.75 9.75 0 0 1-6.74-2.74L3 16M8 16H3v5',
  'rotate-cw': 'M21 12a9 9 0 1 1-9-9c2.52 0 4.93 1 6.74 2.74L21 8M21 3v5h-5',
  'route': 'M9 5h8.5a1 1 0 0 1 0 7h-11a1 1 0 0 0 0 7H15M15 19a3 3 0 1 0 6 0a3 3 0 1 0 -6 0M3 5a3 3 0 1 0 6 0a3 3 0 1 0 -6 0',
  'rows-3': 'M5 3h14a2 2 0 0 1 2 2v14a2 2 0 0 1 -2 2h-14a2 2 0 0 1 -2 -2v-14a2 2 0 0 1 2 -2zM21 9H3M21 15H3',
  'save': 'M15.2 3a2 2 0 0 1 1.4.6l3.8 3.8a2 2 0 0 1 .6 1.4V19a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2zM17 21v-7a1 1 0 0 0-1-1H8a1 1 0 0 0-1 1v7M7 3v4a1 1 0 0 0 1 1h7',
  'scale': 'M12 3v18M19 8l3 8a5 5 0 0 1-6 0zV7M3 7h1a17 17 0 0 0 8-2 17 17 0 0 0 8 2h1M5 8l3 8a5 5 0 0 1-6 0zV7M7 21h10',
  'scan-text': 'M3 7V5a2 2 0 0 1 2-2h2M17 3h2a2 2 0 0 1 2 2v2M21 17v2a2 2 0 0 1-2 2h-2M7 21H5a2 2 0 0 1-2-2v-2M7 8h8M7 12h10M7 16h6',
  'search': 'M21 21l-4.34-4.34M3 11a8 8 0 1 0 16 0a8 8 0 1 0 -16 0',
  'shield-alert': 'M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1zM12 8v4M12 16h.01',
  'shield-check': 'M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1zM9 12l2 2 4-4',
  'sparkles': 'M11.017 2.814a1 1 0 0 1 1.966 0l1.051 5.558a2 2 0 0 0 1.594 1.594l5.558 1.051a1 1 0 0 1 0 1.966l-5.558 1.051a2 2 0 0 0-1.594 1.594l-1.051 5.558a1 1 0 0 1-1.966 0l-1.051-5.558a2 2 0 0 0-1.594-1.594l-5.558-1.051a1 1 0 0 1 0-1.966l5.558-1.051a2 2 0 0 0 1.594-1.594zM20 2v4M22 4h-4M2 20a2 2 0 1 0 4 0a2 2 0 1 0 -4 0',
  'square-pen': 'M12 3H5a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7M18.375 2.625a1 1 0 0 1 3 3l-9.013 9.014a2 2 0 0 1-.853.505l-2.873.84a.5.5 0 0 1-.62-.62l.84-2.873a2 2 0 0 1 .506-.852z',
  'swords': 'M13 19l6-6M14.5 17.5 3.586 6.586A2 2 0 0 1 3 5.172V3h2.172a2 2 0 0 1 1.414.586L17.5 14.5M14.828 6.172l2.586-2.586A2 2 0 0 1 18.828 3H21v2.172a2 2 0 0 1-.586 1.414l-2.586 2.586M16 16l4 4M19 21l2-2M5 14l4 4M5 21l-2-2M7.5 16.5 4 20',
  'table-properties': 'M15 3v18M5 3h14a2 2 0 0 1 2 2v14a2 2 0 0 1 -2 2h-14a2 2 0 0 1 -2 -2v-14a2 2 0 0 1 2 -2zM21 9H3M21 15H3',
  'trash-2': 'M10 11v6M14 11v6M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6M3 6h18M8 6V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2',
  'trending-up': 'M16 7h6v6M22 7l-8.5 8.5-5-5L2 17',
  'triangle-alert': 'M21.73 18l-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3M12 9v4M12 17h.01',
  'truck': 'M14 18V6a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2v11a1 1 0 0 0 1 1h2M15 18H9M19 18h2a1 1 0 0 0 1-1v-3.65a1 1 0 0 0-.22-.624l-3.48-4.35A1 1 0 0 0 17.52 8H14M15 18a2 2 0 1 0 4 0a2 2 0 1 0 -4 0M5 18a2 2 0 1 0 4 0a2 2 0 1 0 -4 0',
  'undo-2': 'M9 14 4 9l5-5M4 9h10.5a5.5 5.5 0 0 1 5.5 5.5 5.5 5.5 0 0 1-5.5 5.5H11',
  'upload': 'M12 3v12M17 8l-5-5-5 5M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4',
  'user-round': 'M7 8a5 5 0 1 0 10 0a5 5 0 1 0 -10 0M20 21a8 8 0 0 0-16 0',
  'users': 'M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2M16 3.128a4 4 0 0 1 0 7.744M22 21v-2a4 4 0 0 0-3-3.87M5 7a4 4 0 1 0 8 0a4 4 0 1 0 -8 0',
  'wand-sparkles': 'M21.64 3.64l-1.28-1.28a1.21 1.21 0 0 0-1.72 0L2.36 18.64a1.21 1.21 0 0 0 0 1.72l1.28 1.28a1.2 1.2 0 0 0 1.72 0L21.64 5.36a1.2 1.2 0 0 0 0-1.72M14 7l3 3M5 6v4M19 14v4M10 2v2M7 8H3M21 16h-4M11 3H9',
  'x': 'M18 6 6 18M6 6l12 12',
  'zoom-in': 'M3 11a8 8 0 1 0 16 0a8 8 0 1 0 -16 0M21 21L16.65 16.65M11 8L11 14M8 11L14 11',
  'zoom-out': 'M3 11a8 8 0 1 0 16 0a8 8 0 1 0 -16 0M21 21L16.65 16.65M8 11L14 11',
};
```

## Appendix C. Base class

The logic in Appendix E was written with `state`, `setState`, `props` and `renderVals()`. This base class gives them the same meaning in Angular, so the logic can be used as it is. `renderVals()` returns everything a template needs, and templates read it as `vm()`.

```ts
import { AfterViewInit, Directive, Input, OnDestroy, OnInit, computed, signal } from '@angular/core';

@Directive()
export abstract class DesignView implements OnInit, AfterViewInit, OnDestroy {
  private readonly changed = signal(0);
  private given: any = {};
  private shown = false;
  state: any = {};

  // Every component takes one input: an object with its data and its callbacks.
  @Input() set props(value: any) {
    this.given = value ?? {};
    this.changed.update((n) => n + 1);
  }
  get props(): any {
    return this.given;
  }

  readonly vm = computed<any>(() => {
    this.changed();
    return this.renderVals();
  });

  abstract init(props: any): void; // sets the first state
  abstract renderVals(): any; // everything the template shows
  componentDidMount(): void {}
  componentDidUpdate(): void {}
  componentWillUnmount(): void {}

  setState(change: any): void {
    const next = typeof change === 'function' ? change(this.state) : change;
    this.state = { ...this.state, ...next };
    this.changed.update((n) => n + 1);
    if (this.shown) queueMicrotask(() => this.componentDidUpdate());
  }

  ngOnInit(): void {
    this.init(this.props);
    this.changed.update((n) => n + 1);
  }
  ngAfterViewInit(): void {
    queueMicrotask(() => {
      this.shown = true;
      this.componentDidMount();
    });
  }
  ngOnDestroy(): void {
    this.componentWillUnmount();
  }
}
```

The logic files are plain JavaScript. Start with type checking off for them, get the screens right, then add types. Lists use `track $index` on purpose: work tabs are marked as closed, never removed, so each keeps its place.

## Appendix D. Sample data and shared rules

### D1. data.ts: fields, sample submissions, statuses, optimization, prompts

Used by every component except Edit ground truth and Review, which carry their own sample documents. Export everything in it.

```js
// The 17 fields, in the ontology's order: code, label, section, a sample value
const F = [
  ['producer_name', 'Producer name', 'Producer'],
  ['producer_code', 'Producer code', 'Producer'],
  ['producer_email', 'Producer email', 'Producer'],
  ['insured_name', 'Insured name', 'Insured'],
  ['fein', 'FEIN', 'Insured'],
  ['mailing_address', 'Mailing address', 'Insured'],
  ['years_in_business', 'Years in business', 'Insured'],
  ['legal_entity_type', 'Entity type', 'Insured'],
  ['proposed_effective_date', 'Effective date', 'Underwriter'],
  ['proposed_expiration_date', 'Expiration date', 'Underwriter'],
  ['incumbent_carrier', 'Current carrier', 'Underwriter'],
  ['requested_liability_limit', 'Liability limit', 'Limits'],
  ['vehicle_count', 'Vehicle count', 'Vehicles and drivers'],
  ['driver_count', 'Driver count', 'Vehicles and drivers'],
  ['loss_valuation_date', 'Valuation date', 'Loss runs'],
  ['total_incurred_losses', 'Total incurred', 'Loss runs'],
  ['claim_count', 'Claim count', 'Loss runs'],
].map(([code, label, sec]) => ({ code, label, sec }));
const ALL = F.map((f) => f.code),
  LABEL = F.reduce((o, f) => {
    o[f.code] = f.label;
    return o;
  }, {});
const DISPUTE = {
  // submission + field: your value, where; agents' value, where; why; confidence
  'SUB-1044 fein': [
    '84-2917735',
    'ACORD 125, page 1, typed',
    '84-2917753',
    'ACORD 125, page 4, signed, and the broker email',
    'Two digits look swapped. The signed page and the broker email both print 84-2917753.',
    'High, 95%',
  ],
  'SUB-1044 total_incurred_losses': [
    '$1,036,200',
    'Progressive loss run, totals',
    '$1,284,600',
    'Progressive plus Travelers loss runs',
    'There is a second loss run. Travelers adds $248,400 for 2021, which your value leaves out.',
    'Medium, 76%',
  ],
  'SUB-1041 proposed_effective_date': [
    '02/15/2027',
    'ACORD 125, page 1',
    '03/01/2027',
    'Broker email, second paragraph',
    'The broker email asks to move the start date to 03/01/2027 and is newer than the application.',
    'High, 91%',
  ],
};
// In a workspace the person creates, the agents question one value in each of the first two submissions.
DISPUTE['SUB-1101 fein'] = DISPUTE['SUB-1044 fein'];
DISPUTE['SUB-1102 proposed_effective_date'] = DISPUTE['SUB-1041 proposed_effective_date'];
const disputesOf = (id) =>
  Object.keys(DISPUTE)
    .filter((k) => k.split(' ')[0] === id)
    .map((k) => k.split(' ')[1]);
const hash = (s) => {
  let h = 7;
  for (let i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) % 9973;
  return h;
};
const money = (n) => '$' + String(n).replace(/\B(?=(\d{3})+$)/g, ',');
function valueOf(x, code) {
  // what the person entered for this submission
  const d = DISPUTE[x.id + ' ' + code];
  if (d && !(x.fixed && x.fixed[code])) return d[0];
  if (x.fixed && x.fixed[code]) return x.fixed[code];
  const h = hash(x.id),
    n = x.name.split(' ')[0];
  return (
    {
      producer_name: x.broker + ' of Ohio',
      producer_code: x.broker.slice(0, 2).toUpperCase() + '-' + (20000 + h),
      producer_email: 'quotes@' + x.broker.split(' ')[0].toLowerCase() + '-example.com',
      insured_name: x.name + ', Inc.',
      fein: '31-447' + x.id.slice(-4),
      mailing_address: (h % 900) + 100 + ' Depot St, Dayton, OH',
      years_in_business: String((h % 30) + 4),
      legal_entity_type: h % 2 ? 'Corporation' : 'LLC',
      proposed_effective_date: '03/01/2027',
      proposed_expiration_date: '03/01/2028',
      incumbent_carrier: h % 2 ? 'Progressive Commercial' : 'Travelers',
      requested_liability_limit: h % 3 ? '$1,000,000' : '$2,000,000',
      vehicle_count: String((h % 60) + 9),
      driver_count: String((h % 60) + 12),
      loss_valuation_date: '11/20/2026',
      total_incurred_losses: money(h * 71),
      claim_count: String((h % 11) + 1),
    }[code] || n
  );
}
const fill = (s, over) =>
  ALL.reduce((o, c) => {
    o[c] = (over && over[c]) || s;
    return o;
  }, {});
function buildSubs(stage) {
  const S = (id, name, broker, owner, docs, st, vals, extra) => ({ id, name, broker, owner, docs, st, vals, ...(extra || {}) });
  if (stage === 'optimizing')
    return [
      ['SUB-1044', 'Granite Transport', 'WTW', 'James Miller', 8],
      ['SUB-1041', 'Acme Logistics', 'Marsh', 'Priya Kumar', 6],
      ['SUB-1045', 'Harbor Cold Chain', 'Marsh', 'Priya Kumar', 5],
      ['SUB-1046', 'Pioneer Movers', 'Brown & Brown', 'Ana Lopez', 5],
      ['SUB-1047', 'Lakeside Paving', 'Gallagher', 'Ana Lopez', 6],
      ['SUB-1048', 'Summit Waste', 'HUB', 'Priya Kumar', 5],
      ['SUB-1049', 'Coastal Couriers', 'Aon', 'James Miller', 4],
      ['SUB-1050', 'Redwood Timber', 'Lockton', 'Priya Kumar', 6],
      ['SUB-1058', 'Kestrel Roofing', 'Aon', 'James Miller', 5],
      ['SUB-1062', 'Cedar Point Rentals', 'Marsh', 'Ana Lopez', 4],
    ].map((a) =>
      S(
        a[0],
        a[1],
        a[2],
        a[3],
        a[4],
        a[0] === 'SUB-1044' ? 'review' : 'done',
        fill('ok', a[0] === 'SUB-1044' ? { total_incurred_losses: 'rev' } : null),
        a[0] === 'SUB-1044'
          ? { mod: ['fein'], fixed: { fein: '84-2917753' } }
          : { mod: a[0] === 'SUB-1041' ? ['proposed_effective_date'] : [], fixed: { proposed_effective_date: '03/01/2027' } },
      ),
    );
  const pio = [
    'fein',
    'incumbent_carrier',
    'requested_liability_limit',
    'vehicle_count',
    'driver_count',
    'loss_valuation_date',
    'total_incurred_losses',
    'claim_count',
  ].reduce((o, c) => {
    o[c] = 'empty';
    return o;
  }, {});
  return [
    S('SUB-1044', 'Granite Transport', 'WTW', 'James Miller', 8, 'review', fill('ok', { fein: 'rev', total_incurred_losses: 'rev' })),
    S('SUB-1058', 'Kestrel Roofing', 'Aon', 'James Miller', 5, 'failed', fill('ok', { claim_count: 'bad' })),
    S('SUB-1046', 'Pioneer Movers', 'Brown & Brown', 'Ana Lopez', 5, 'classify', fill('has', pio), { unclassified: 1, checks: ['fein'] }),
    S(
      'SUB-1048',
      'Summit Waste',
      'HUB',
      'Priya Kumar',
      5,
      'enter',
      fill('has', { vehicle_count: 'empty', total_incurred_losses: 'empty', claim_count: 'empty' }),
    ),
    S('SUB-1041', 'Acme Logistics', 'Marsh', 'Priya Kumar', 6, 'ready', fill('has'), { outcome: ['proposed_effective_date'] }),
    S('SUB-1049', 'Coastal Couriers', 'Aon', 'James Miller', 4, 'changed', fill('ok', { requested_liability_limit: 'has' })),
    S(
      'SUB-1047',
      'Lakeside Paving',
      'Gallagher',
      'Ana Lopez',
      6,
      'running',
      ALL.reduce((o, c, i) => {
        o[c] = i < 8 ? 'ok' : i < 11 ? 'chk' : 'has';
        return o;
      }, {}),
      { prog: 8 },
    ),
    S('SUB-1062', 'Cedar Point Rentals', 'Marsh', 'Ana Lopez', 4, 'queued', fill('has'), { after: 'SUB-1047' }),
    S('SUB-1063', 'Northgate Produce', 'HUB', 'Priya Kumar', 5, 'new', fill('empty'), { unclassified: 5, types: {} }),
    S('SUB-1050', 'Redwood Timber', 'Lockton', 'Priya Kumar', 5, 'check', fill('has', { claim_count: 'empty' }), {
      src: 'file',
      file: 'expected_values.jsonl',
    }),
    S('SUB-1045', 'Harbor Cold Chain', 'Marsh', 'Priya Kumar', 5, 'done', fill('ok'), {
      src: 'file',
      file: 'expected_values.jsonl',
      seen: 'Priya Kumar',
      mod: ['fein', 'claim_count'],
    }),
  ];
}
// One field per optimization status; the other 11 are already approved in the Optimizing stage.
const OPT = {
  total_incurred_losses: { st: 'locked', score: 0, rounds: [] },
  vehicle_count: { st: 'ready', score: 7, rounds: [] },
  driver_count: {
    st: 'below',
    score: 8,
    rounds: [
      [7, 'The description from your ontology', 1],
      [8, 'Count every driver list, not only the first', 1],
      [7, 'Skip drivers marked inactive', 0],
      [8, 'Read names from the vehicle schedule', 0],
    ],
  },
  requested_liability_limit: {
    st: 'running',
    score: 8,
    rounds: [
      [6, 'The description from your ontology', 1],
      [8, 'Ignore umbrella limits', 1],
      [7, 'Always use the ACORD 127', 0],
    ],
  },
  producer_email: {
    st: 'target',
    score: 9,
    rounds: [
      [7, 'The description from your ontology', 1],
      [8, 'Prefer the sender of the first email', 1],
      [9, 'Ignore shared mailboxes when a person is named', 1],
    ],
  },
  insured_name: {
    st: 'approved',
    score: 10,
    rounds: [
      [8, 'The description from your ontology', 1],
      [10, 'Keep the legal suffix, such as Inc. or LLC', 1],
    ],
  },
};
const NEXT = {
  total_incurred_losses: [
    [8, 'Add every loss run, not only the current carrier', 1],
    [8, 'Use subtotals by coverage', 0],
    [9, 'Use the totals row and skip subtotals', 1],
  ],
  vehicle_count: [
    [8, 'Leave trailers out of the count', 1],
    [8, 'Use the summary row when there is one', 0],
    [9, 'Count units, not rows, when a unit repeats', 1],
  ],
  driver_count: [
    [8, 'Combine lists that cover different depots', 0],
    [9, 'Remove drivers listed twice', 1],
  ],
  requested_liability_limit: [
    [8, 'Prefer the most recent document', 0],
    [9, 'If the broker email changes the limit, use the email', 1],
  ],
};
const PROMPT = {
  total_incurred_losses: 'Return paid plus reserve across all policy years.',
  vehicle_count: 'Count the power units on the vehicle schedule.',
  driver_count: 'Count the drivers listed for this submission.',
  requested_liability_limit: 'Return the combined single limit for auto liability.',
  producer_email:
    'Return the email address of the person who sent the submission. Prefer the sender of the first email. Ignore shared mailboxes when a person is named.',
  insured_name: 'Return the full legal name of the first named insured. Keep the legal suffix, such as Inc. or LLC.',
};
const SQ = {
  empty: ['#FFFFFF', '#17191C', 'inset 0 0 0 1.5px #C4C4BD', ''],
  has: ['#C9CDD3', '#17191C', 'none', ''],
  ok: ['#3C8A55', '#FFFFFF', 'none', ''],
  rev: ['#E9A93A', '#3D2700', 'none', '!'],
  chk: ['#8FB8EA', '#17191C', 'none', ''],
  bad: ['#C0453A', '#FFFFFF', 'none', '×'],
  skip: ['#E4E4DF', '#3E434A', 'none', '–'],
};
const SAY = {
  empty: 'no value yet',
  has: 'value entered, not checked',
  ok: 'confirmed by the agents',
  rev: 'needs your review',
  chk: 'being checked',
  bad: 'check failed',
  skip: 'left out of scoring',
};

const settledV = (k) => k === 'ok' || k === 'skip';
// ---------- one shared picture of the workspace, held by the shell ----------
const FIRST = (c) =>
  F.find((f) => f.code === c).sec === 'Loss runs'
    ? 'Read it from the most recent loss run'
    : 'Read it from the ACORD 125 first, then the broker email';
function freshWorld(stage) {
  const opt = {};
  ALL.forEach((c) => {
    const top = 9 + (hash(c) % 2);
    opt[c] =
      stage === 'optimizing'
        ? OPT[c]
          ? { ...OPT[c] }
          : {
              st: 'approved',
              score: top,
              rounds: [
                [8, 'The description from your ontology', 1],
                [top, FIRST(c), 1],
              ],
            }
        : { st: 'locked', score: 0, rounds: [] };
  });
  return { stage: stage, ont: stage === 'new' ? 'draft' : 'v1', subs: stage === 'new' ? [] : buildSubs(stage), opt: opt, live: [] };
}
const lower = (s) => (s === 'FEIN' ? s : s.charAt(0).toLowerCase() + s.slice(1));
const plural = (n, w) => n + ' ' + w + (n === 1 ? '' : 's');
const statusOf = (w, c) => {
  const o = w.opt[c];
  return o.st !== 'locked' ? o.st : w.subs.length && w.subs.every((x) => settledV(x.vals[c])) ? 'ready' : 'locked';
};
// Which submissions the prompt still gets wrong at a given score. The same ones stay hard, so a better score is a subset.
// Prompt scores are kept out of 10. This turns one into "right on n of N" for any number of submissions.
const onAll = (score, n) => (score >= 9 ? Math.ceil((score * n) / 10) : Math.floor((score * n) / 10));
function missOf(c, n, score) {
  const m = [];
  for (let k = 0; m.length < n - score && k < n; k++) m.push((hash(c) + k * 3) % n);
  return m;
}
const wrongOf = (v) =>
  /^\d+$/.test(v) ? String(+v + 4) : /^\$/.test(v) ? '$5,000,000' : /@/.test(v) ? v.replace(/^[^@]+/, 'renewals') : 'Not found';
const SEED = 'The description from your ontology';
const baseOf = (c) => ((PROMPT[c] || 'Return the ' + lower(LABEL[c]) + ' as printed.').match(/^.*?\.(?= |$)/) || [''])[0];
const promptOf = (c, o) => [baseOf(c)].concat(o.rounds.filter((r) => r[2] && r[1] !== SEED).map((r) => r[1] + '.')).join(' ');
// ---------- optimization ----------
function startOpt(opt, codes) {
  return codes.reduce(
    (o, c) => {
      const s = o[c].score || 7;
      o[c] = { ...o[c], st: 'running', step: 0, score: s, rounds: o[c].rounds.length ? o[c].rounds : [[s, SEED, 1]] };
      return o;
    },
    { ...opt },
  );
}
const stopOpt = (opt, c) => ({ ...opt, [c]: { ...opt[c], st: opt[c].score >= 9 ? 'target' : 'below' } });
const approveOpt = (opt, c) => ({ ...opt, [c]: { ...opt[c], st: 'approved', fresh: 1 } });
function stepOpt(opt, live) {
  // one more round for every field that is running
  let l = live.slice(),
    out = opt;
  live.forEach((k) => {
    const o = out[k];
    if (!o || o.st !== 'running') return;
    const plan = NEXT[k] || [[9, FIRST(k), 1]],
      i = o.step || 0,
      r = plan[i];
    if (!r) {
      l = l.filter((y) => y !== k);
      out = stopOpt(out, k);
      return;
    }
    const score = Math.max(o.score, r[0]),
      end = score >= 9 || i + 1 >= plan.length;
    out = { ...out, [k]: { ...o, step: i + 1, score: score, rounds: o.rounds.concat([r]), st: end ? (score >= 9 ? 'target' : 'below') : 'running' } };
    if (end) l = l.filter((y) => y !== k);
  });
  return { opt: out, live: l };
}
// ---------- review: what the review screen needs, and what its decisions change ----------
const whoOf = (x) => ({
  name: x.name,
  owner: x.owner,
  values: ALL.reduce((o, c) => {
    o[c] = valueOf(x, c);
    return o;
  }, {}),
});
const reviewWho = (x, focus) => ({
  title: x.name,
  sub: x.id + ' · ' + x.broker + ' · Owner ' + x.owner,
  subs: { [x.id]: whoOf(x) },
  items: ALL.filter((c) => x.vals[c] === 'rev').map((c) => [x.id, c]),
  settled: ALL.filter((c) => settledV(x.vals[c])),
  skipped: ALL.filter((c) => x.vals[c] === 'skip'),
  focus: focus,
});
function decide(subs, dec) {
  const keys = Object.keys(dec);
  return subs.map((x) => {
    const mine = keys.filter((k) => k.split(' ')[0] === x.id);
    if (!mine.length) return x;
    const vals = { ...x.vals },
      fixed = { ...(x.fixed || {}) };
    const mod = (x.mod || []).slice();
    mine.forEach((k) => {
      const c = k.split(' ')[1],
        d = dec[k];
      if (d.value !== valueOf(x, c) && mod.indexOf(c) < 0) mod.push(c);
      vals[c] = d.k === 'other' ? 'has' : d.k === 'none' || d.k === 'unclear' ? 'skip' : 'ok';
      fixed[c] = d.value;
    });
    return {
      ...x,
      vals: vals,
      fixed: fixed,
      mod: mod,
      outcome: [],
      st: ALL.some((c) => vals[c] === 'rev') ? 'review' : ALL.some((c) => vals[c] === 'has') ? 'changed' : 'done',
    };
  });
}
const confOf = (x, c) => {
  const k = x.vals[c],
    d = DISPUTE[x.id + ' ' + c];
  return k === 'ok' ? (d ? 'You decided' : 'High, ' + (91 + (hash(x.id + c) % 9)) + '%') : k === 'rev' && d ? d[5] : '–';
};
// ---------- the names that need attention: at most two, then a count. Works for 17 fields or 170 ----------
const namesOf = (codes, max) =>
  codes
    .slice(0, max || 2)
    .map((c) => LABEL[c])
    .join(', ') + (codes.length > (max || 2) ? ' and ' + (codes.length - (max || 2)) + ' more' : '');
// ---------- one step of whatever the agents are working on ----------
function tickWorld(w, n) {
  let live = w.live.slice(),
    opt = w.opt;
  let subs = w.subs.map((x) => {
    if (live.indexOf(x.id) < 0 || x.st !== 'running') return x;
    const vals = { ...x.vals },
      open = ALL.filter((c) => vals[c] === 'chk' || (vals[c] === 'has' && (!x.todo || x.todo.indexOf(c) >= 0)));
    if (open.length) {
      vals[open[0]] = (x.outcome || []).indexOf(open[0]) >= 0 ? 'rev' : 'ok';
      open.slice(1, 4).forEach((c) => {
        vals[c] = 'chk';
      });
    }
    if (open.length <= 1) {
      live = live.filter((k) => k !== x.id);
      return { ...x, vals: vals, prog: ALL.length, todo: null, st: ALL.some((c) => vals[c] === 'rev') ? 'review' : 'done' };
    }
    return { ...x, vals: vals, prog: ALL.length - open.length + 1 };
  });
  subs = subs.map((x) =>
    x.st === 'queued' && (subs.find((y) => y.id === x.after) || { st: 'done' }).st !== 'running'
      ? (live.push(x.id), { ...x, st: 'running', prog: 0 })
      : x,
  );
  if (n % 3 === 0) {
    const z = stepOpt(opt, live);
    opt = z.opt;
    live = z.live;
  }
  return { subs: subs, live: live, opt: opt };
}
const stopSub = (x) => ({
  ...x,
  st: x.was && ALL.some((c) => x.was[c] === 'ok') ? 'changed' : 'ready',
  prog: 0,
  vals: x.was
    ? ALL.reduce((o, c) => {
        o[c] = x.was[c] === 'bad' ? 'has' : x.was[c];
        return o;
      }, {})
    : fill('has'),
});
// ---------- milestones: the high-level stage of a row. Status says exactly what is happening inside it. ----------
const GT_OPEN = ['new', 'classify', 'enter', 'check']; // statuses where a person still has work to do on the ground truth
const STAGES = ['Ground truth', 'Agentic validation', 'Optimization', 'Hand-off to QA'];
function subStage(w, x) {
  // -> [stage, completed]
  if (GT_OPEN.indexOf(x.st) >= 0) return [0, false];
  if (x.st === 'ready') return [0, true];
  if (x.st !== 'done') return [1, false];
  const st = ALL.map((c) => statusOf(w, c));
  if (st.every((k) => k === 'approved')) return [2, true];
  return st.some((k) => ['running', 'below', 'target', 'approved'].indexOf(k) >= 0) ? [2, false] : [1, true];
}
const fieldStage = (k) =>
  ({ locked: [1, false], ready: [1, true], running: [2, false], below: [2, false], target: [2, true], approved: [3, true] })[k];
// ---------- the full prompt, as it is saved and sent to the extraction agent ----------
function fullPrompt(c, o) {
  const rules = o.rounds.filter((r) => r[2] && r[1] !== SEED).map((r) => r[1] + '.');
  const p = {
    role: 'You are a senior commercial underwriter reading a broker submission.',
    task: baseOf(c),
    rules: rules.length ? rules : ['Read the documents in the order your ontology trusts them.'],
    output: 'Return the value only, or NOT_FOUND when it is not printed.',
  };
  const tag = (n, body) => '<' + n + '>\n' + body + '\n</' + n + '>'; // free text with XML tags: one string, saved and sent as it is shown
  return (
    tag('role', p.role) +
    '\n\n' +
    tag('task', p.task) +
    '\n\n' +
    tag('rules', p.rules.map((r) => '- ' + r).join('\n')) +
    '\n\n' +
    tag('output', p.output)
  );
}
// ---------- where the ground truth came from, and whether a person has reviewed it ----------
function gtOf(x) {
  // -> [first line, second line, 'none' | 'warn' | 'ok']
  const m = (x.mod || []).length,
    chg = m ? m + ' changed' : '';
  if (x.st === 'new') return ['None yet', 'Emails only', 'none'];
  if (x.src !== 'file' && ALL.every((c) => x.vals[c] === 'empty')) return ['None yet', 'No values entered', 'none'];
  if (x.src === 'file')
    return x.seen
      ? ['From your file', 'Reviewed' + (chg ? ', ' + chg : ' by ' + x.seen.split(' ')[0]), 'ok']
      : ['From your file', 'Not reviewed yet', 'warn'];
  return ['Entered by hand', chg ? chg + ' in review' : 'By ' + x.owner, 'hand'];
}
// ---------- what needs a person, and the milestone of a whole workspace ----------
function countsOf(w) {
  const st = (k) => w.subs.filter((x) => k.indexOf(x.st) >= 0).length,
    f = (k) => ALL.filter((c) => k.indexOf(statusOf(w, c)) >= 0).length;
  return {
    n: w.subs.length,
    done: st(['done']),
    entered: w.subs.length - st(GT_OPEN),
    good: f(['target', 'approved']),
    approved: f(['approved']),
    todo:
      w.ont === 'draft' || !w.subs.length
        ? 1
        : [
            st(['review']),
            st(['failed']),
            st(['new', 'classify', 'enter']),
            st(['check']),
            st(['ready', 'changed']),
            f(['target']),
            f(['ready', 'below']),
          ].filter(Boolean).length,
  };
}
const nextId = (subs, k) => 'SUB-' + (Math.max.apply(null, [subs.length ? 1062 : 1100].concat(subs.map((x) => +x.id.slice(4)))) + 1 + (k || 0));
```

### D2. view.ts: base for views inside a workspace

```js
// ---------- one view inside the single-page shell. The shell owns the workspace; a view keeps only its own screen state. ----------
const WORLD = ['stage', 'ont', 'subs', 'opt', 'live', 'name', 'meta', 'o', 'kind', 'pre'];
class View extends DesignView {
  get S() {
    return { ...(this.props.world || (this.own = this.own || freshWorld(this.sample || 'building'))), ...this.state };
  } // on its own on the canvas, a view uses sample data
  up(p) {
    // like setState, but workspace data goes to the shell
    const get = (w, s) => (typeof p === 'function' ? p({ ...w, ...s }) : p) || {},
      keep = (r, inWorld) =>
        Object.keys(r)
          .filter((k) => WORLD.indexOf(k) >= 0 === inWorld)
          .reduce((o, k) => {
            o[k] = r[k];
            return o;
          }, {});
    const put = (w) => keep(get(w, this.state), true),
      w0 = this.S;
    if (this.props.put) {
      if (typeof p === 'function' || Object.keys(keep(p, true)).length) this.props.put(put);
    } else this.own = { ...this.own, ...put(this.own) };
    this.setState((s) => keep(get(w0, s), false));
  }
  nav(to, f) {
    return () => {
      if (this.props.go) this.props.go(to, f || {});
    };
  }
  start(ids) {
    this.up((s) => ({ live: s.live.concat(ids.filter((k) => s.live.indexOf(k) < 0)) }));
  } // the shell's timer moves these on
  get f() {
    return this.props.f || this.state.f || {};
  } // filters live in the shell, and in the web address in the real app
  setF(p) {
    if (this.props.setF) this.props.setF(p);
    else this.setState({ f: { ...this.f, ...p } });
  }
  pill(label, n, on, pick) {
    return {
      label: label,
      n: n,
      on: on ? 'true' : 'false',
      bg: on ? '#17191C' : '#FFFFFF',
      bd: on ? '#17191C' : '#D4D4CE',
      fg: on ? '#FFFFFF' : '#17191C',
      pick: pick,
    };
  }
}
```

### D3. intake.ts: the two choices and the vendor file area

`K` is the small icon map declared in the two components that extend this class.

```js
// ---------- the two ways in, shared by New workspace and Add submissions ----------
class Intake extends DesignView {
  begin(kind) {
    return { kind: kind === 'filled' ? 'move' : kind || '', files: [], read: '', over: false };
  } // read: '' | 'busy' | 'done'
  show() {
    if (this.props.startKind === 'filled') this.load(null);
  } // the canvas can open this screen already filled in
  componentWillUnmount() {
    if (this.t) clearTimeout(this.t);
  }
  kindsOf(newText, moveText) {
    return [
      ['new', 'New product', newText, K.fresh],
      ['move', 'Migration product', moveText, K.move],
    ].map(([k, t, d, icon]) => {
      const on = this.state.kind === k;
      return {
        t: t,
        d: d,
        icon: icon,
        on: on ? 'true' : 'false',
        bd: on ? '#17191C' : '#DEDED8',
        tile: on ? '#E6EFFA' : '#F1F1EE',
        ink: on ? '#164A84' : '#3E434A',
        dot: on ? '5px solid #17191C' : '1.5px solid #8D9199',
        pick: () => {
          if (this.t) clearTimeout(this.t);
          this.setState({ ...this.begin(k), ...this.blank(k) });
        },
      };
    });
  }
  load(names) {
    // names: the files dropped. Each shows what was found in it, then the form below is filled in.
    const sample = this.sample(),
      files = (names || sample.map((f) => f.name)).map((n, i) => ({ name: n, found: names ? 'Read' : sample[i].found }));
    this.setState({ files: files, read: 'busy', over: false });
    if (this.t) clearTimeout(this.t);
    this.t = setTimeout(() => this.setState({ read: 'done', real: !!names, ...this.filled() }), 1500);
  }
  dropOf(head, text) {
    const s = this.state,
      busy = s.read === 'busy',
      list = (l) => Array.from(l || []).map((f) => f.name),
      kind = (n) => (/\.(xlsx|csv|xls)$/i.test(n) ? K.sheet : /\.zip$/i.test(n) ? K.zip : /\.json$/i.test(n) ? K.json : K.doc);
    return {
      css: s.files.length ? 'none' : 'flex',
      bd: s.over ? '#2F6FBE' : '#A9A9A2',
      bg: s.over ? '#E6EFFA' : '#FAFAF8',
      head: head,
      text: text,
      any: s.files.length > 0,
      over: (e) => {
        e.preventDefault();
        if (!s.over) this.setState({ over: true });
      },
      out: () => this.setState({ over: false }),
      drop: (e) => {
        e.preventDefault();
        const n = list(e.dataTransfer && e.dataTransfer.files);
        this.load(n.length ? n : null);
      },
      choose: (e) => {
        const n = list(e.target.files);
        if (n.length) this.load(n);
      },
      example: () => this.load(null),
      files: s.files.map((f, i) => ({
        name: f.name,
        icon: kind(f.name),
        found: busy ? 'Reading' : f.found,
        mark: busy ? K.load : K.ok,
        cls: busy ? 'pulse' : '',
        fg: busy ? '#164A84' : '#22663A',
        cutLabel: 'Remove ' + f.name,
        cut: () => {
          const left = s.files.filter((_, k) => k !== i);
          if (left.length) this.setState({ files: left });
          else {
            if (this.t) clearTimeout(this.t);
            this.setState({ ...this.begin(s.kind), ...this.blank(s.kind) });
          }
        },
      })),
    };
  }
}
```

## Appendix E. Components

For every component: `standalone: true`, the selector shown, and `imports` with `IconComponent` and the components it uses. In templates, `vm()` is the object returned by `renderVals()`.

### E1. AppComponent

Selector `app-root`. The two bars, which view is showing, all workspaces, the filters, one timer. Uses WorkspacesComponent, CreateWorkspaceComponent, OverviewComponent, OntologyComponent, WorkbenchComponent, ValidationComponent, OptimizationComponent. Imports from the base class, icons, data.ts.

**Template**

```html
<div
  style="
    min-height: 100vh;
    display: flex;
    flex-direction: column;
    background: #f6f6f3;
    font-family: Inter, system-ui, sans-serif;
    color: #17191c;
    font-size: 14px;
    font-variant-numeric: tabular-nums;
  "
>
  <div style="position: sticky; top: 0; z-index: 20; background: #ffffff">
    <header style="display: flex; align-items: center; gap: 6px; height: 55px; padding: 0 24px; border-bottom: 1px solid #e4e4df">
      <span style="display: flex; align-items: center; gap: 10px; margin-right: 18px"
        ><svg width="28" height="28" viewBox="0 0 28 28" aria-hidden="true">
          <rect x="1" y="1" width="26" height="26" rx="7" fill="#17191C"></rect>
          <path d="M8 10h12M8 14h8M8 18h10" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round"></path></svg
        ><span style="font-size: 16px; font-weight: 600; letter-spacing: -0.015em; white-space: nowrap">Extraction Agent</span></span
      >
      <nav aria-label="Main">
        <button
          type="button"
          class="top"
          (click)="vm().home($event)"
          [attr.aria-current]="vm().homeCur"
          style="font-weight: {{ vm().homeFw }}; background: {{ vm().homeBg }}"
        >
          <app-icon name="house" [size]="17"></app-icon>Home
        </button>
      </nav>
      <span style="flex: 1"></span>
      <span style="display: flex; align-items: center; gap: 10px"
        ><span style="text-align: right; line-height: 1.25"
          ><span style="display: block; font-size: 13.5px; font-weight: 600">Priya Kumar</span
          ><span style="display: block; font-size: 12.5px; color: #5b6068">Underwriter</span></span
        ><span
          aria-hidden="true"
          style="
            width: 34px;
            height: 34px;
            border-radius: 50%;
            background: #dce8f7;
            color: #164a84;
            font-size: 12.5px;
            font-weight: 600;
            display: flex;
            align-items: center;
            justify-content: center;
          "
          >PK</span
        ></span
      >
    </header>

    @if (vm().inside) {
      <div style="display: flex; align-items: center; height: 48px; padding: 0 24px; border-bottom: 1px solid #e4e4df">
        <span style="margin-right: 14px; padding-right: 18px; border-right: 1px solid #e4e4df; white-space: nowrap"
          ><span style="font-weight: 600">{{ vm().name }}</span
          ><span style="margin-left: 8px; color: #5b6068">{{ vm().meta }}</span></span
        >
        <nav aria-label="Workspace" style="flex: 1; display: flex">
          @for (l of vm().links; track $index) {
            <button
              type="button"
              class="sub"
              (click)="l.go($event)"
              [attr.aria-current]="l.cur"
              style="margin-left: {{ l.ml }}; font-weight: {{ l.fw }}; color: {{ l.fg }}; box-shadow: {{ l.line }}"
            >
              <svg
                width="17"
                height="17"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
                stroke-linecap="round"
                stroke-linejoin="round"
                aria-hidden="true"
              >
                <path [attr.d]="l.icon"></path></svg
              >{{ l.label }}
            </button>
          }
        </nav>
      </div>
    }
  </div>

  <div style="flex: 1">
    @if (vm().isHome) {
      <app-workspaces [props]="{ list: vm().list, onOpen: vm().open, onCreate: vm().toCreate }"></app-workspaces>
    }

    @if (vm().isCreate) {
      <app-create-workspace [props]="{ startKind: vm().kind, onMake: vm().make, onFinish: vm().finish, onHome: vm().home }"></app-create-workspace>
    }

    @for (b of vm().benches; track $index) {
      @if (b.on) {
        <div style="display: {{ b.css }}">
          <app-workbench
            [props]="{ world: b.world, put: b.put, go: vm().go, start: b.start, register: b.reg, toTop: vm().toTop, top: '103px' }"
          ></app-workbench>
        </div>
      }
    }

    @if (vm().isOverview) {
      <app-overview [props]="{ world: vm().world, put: vm().put, go: vm().go }"></app-overview>
    }

    @if (vm().isOntology) {
      <app-ontology [props]="{ world: vm().world, put: vm().put, go: vm().go }"></app-ontology>
    }

    @if (vm().isValidation) {
      <app-validation [props]="{ world: vm().world, put: vm().put, go: vm().go, f: vm().f, setF: vm().setF, top: '103px' }"></app-validation>
    }

    @if (vm().isOptimization) {
      <app-optimization [props]="{ world: vm().world, put: vm().put, go: vm().go, f: vm().f, setF: vm().setF }"></app-optimization>
    }
  </div>

  @if (vm().inside) {}
</div>
```

**Styles**

```css
.top {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  height: 36px;
  padding: 0 13px;
  border: none;
  border-radius: 9px;
  background: transparent;
  font-size: 14px;
  cursor: pointer;
  white-space: nowrap;
}
.top:hover {
  background: #f1f1ee;
}
.sub {
  position: relative;
  display: inline-flex;
  align-items: center;
  gap: 8px;
  height: 48px;
  padding: 0 13px;
  border: none;
  background: transparent;
  font-size: 14px;
  color: #3e434a;
  cursor: pointer;
  white-space: nowrap;
}
.sub:hover {
  color: #17191c;
  background: #f6f6f3;
}
```

**Logic**

```js
const I = {
  overview: ICONS['layout-dashboard'],
  ontology: ICONS['network'],
  workbench: ICONS['table-properties'],
  validation: ICONS['shield-check'],
  optimization: ICONS['trending-up'],
};
const NOF = { sub: '', code: '', show: 'all', audit: '', from: 0, note: '' };
export class AppComponent extends DesignView {
  init(props) {
    const p = props || {},
      st = p.startStage || 'building',
      v = p.startView || 'home',
      at = v === 'home' || v === 'create' ? -1 : 0;
    this.benchOf = {};
    this.state = {
      kind: p.startKind === 'none' ? '' : p.startKind,
      view: v,
      at: at,
      benches: at < 0 ? [] : [{ ws: at, live: true }],
      f: { ...NOF, sub: p.startSub || '', code: p.startCode || '', from: p.startSub || p.startCode ? 1 : 0 },
      start: {
        view: p.startBy === 'field' ? 'field' : 'sub',
        open: p.startWork === 'none' ? '' : p.startWork,
        id: p.startSub || '',
        code: p.startCode || '',
        kind: p.startKind === 'none' ? '' : p.startKind,
      },
      list: [
        { name: 'Commercial auto', meta: 'US · Middle market', when: '12 minutes ago', mine: 1, world: freshWorld(at < 0 ? 'building' : st) },
        { name: 'General liability', meta: 'Canada · Small commercial', when: '1 hour ago', mine: 0, world: freshWorld('optimizing') },
        { name: 'Property', meta: 'US · E&S', when: 'Yesterday', mine: 1, world: freshWorld('new') },
      ].map((w) => ({ ...w, world: { ...w.world, name: w.name, meta: w.meta } })),
    };
    this.puts = {};
    this.putTo = (at) =>
      (this.puts[at] =
        this.puts[at] ||
        ((fn) => {
          this.setState((s) => ({ list: s.list.map((w, i) => (i === at ? { ...w, when: 'Just now', world: { ...w.world, ...fn(w.world) } } : w)) }));
          this.run();
        }));
    this.put = (fn) => this.putTo(this.state.at)(fn);
    this.setF = (x) => this.setState((s) => ({ f: { ...s.f, ...x } }));
    this.regs = {};
    this.regOf = (k) =>
      (this.regs[k] =
        this.regs[k] ||
        ((fn) => {
          this.benchOf[k] = fn;
        })); // how a view asks its workbench to open something
    this.toTop = () => {
      try {
        window.scrollTo(0, 0);
      } catch (e) {
        /* nothing to scroll */
      }
    };
    this.go = (to, f) => {
      const s = this.state,
        y = typeof window !== 'undefined' ? window.scrollY || 0 : 0;
      if (s.view === 'workbench' && to !== 'back') this.kept = y;
      if (to === 'back') {
        this.setState({ view: 'workbench' });
        setTimeout(() => {
          try {
            window.scrollTo(0, this.kept || 0);
          } catch (e) {
            /* same */
          }
        }, 0);
        return;
      }
      this.setState({ view: to, f: { ...NOF, sub: f.sub || '', code: f.code || '', show: f.show || 'all', from: f.from || 0, note: f.note || '' } });
      this.toTop();
      const k = this.cur(s),
        arrive = this.benchOf[k];
      if (to === 'workbench' && arrive && (f.open || f.view || f.filter)) arrive(f);
      const w = s.list[s.at] && s.list[s.at].world,
        x = w && f.sub && w.subs.find((q) => q.id === f.sub),
        more = x && x.st === 'running' ? [x.id] : x && x.st === 'queued' ? [x.after] : w && f.code && w.opt[f.code].st === 'running' ? [f.code] : [];
      if (more.length) this.put((z) => ({ live: z.live.concat(more.filter((k) => z.live.indexOf(k) < 0)) }));
    };
  }
  cur(s) {
    let k = -1;
    s.benches.forEach((b, i) => {
      if (b.live && b.ws === s.at) k = i;
    });
    return k;
  }
  componentDidMount() {
    this.run();
  }
  componentWillUnmount() {
    if (this.timer) clearInterval(this.timer);
  }
  run() {
    // one timer for whatever the agents are working on; in the real app these are events from the server
    if (this.timer) return;
    const calm = typeof window !== 'undefined' && window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    this.timer = setInterval(
      () => {
        if (!this.state.list.some((w) => w.world.live.length)) {
          clearInterval(this.timer);
          this.timer = null;
          return;
        }
        const n = (this.n = (this.n || 0) + 1);
        this.setState((s) => ({ list: s.list.map((x) => (x.world.live.length ? { ...x, world: { ...x.world, ...tickWorld(x.world, n) } } : x)) }));
      },
      calm ? 60 : 650,
    );
  }
  renderVals() {
    const s = this.state,
      w = s.list[s.at],
      inside = s.view !== 'home' && s.view !== 'create' && !!w,
      enter = (at, view) => {
        this.setState((z) => ({
          at: at,
          view: view,
          f: NOF,
          start: {},
          benches: z.benches.some((b) => b.live && b.ws === at) ? z.benches : z.benches.concat([{ ws: at, live: true }]),
        }));
        this.toTop();
      };
    const link = (k, label, ml) => {
      const on = s.view === k;
      return {
        label: label,
        icon: I[k],
        ml: ml || '0',
        cur: on ? 'page' : 'false',
        fw: on ? '600' : '500',
        fg: on ? '#17191C' : '#3E434A',
        line: on ? 'inset 0 -2px 0 #17191C' : 'none',
        go: () => (k === 'workbench' ? this.go('back') : this.go(k, {})),
      };
    };
    const out = {
      kind: s.kind || '',
      inside: inside,
      name: w ? w.name : '',
      meta: w ? w.meta : '',
      world: w ? w.world : s.list[0].world,
      list: s.list,
      f: s.f,
      setF: this.setF,
      put: this.put,
      go: this.go,
      toTop: this.toTop,
      home: () => {
        this.setState({ view: 'home' });
        this.toTop();
      },
      homeCur: inside ? 'false' : 'page',
      homeFw: inside ? '500' : '600',
      homeBg: inside ? 'transparent' : '#ECECE7',
      toCreate: () => {
        this.setState({ view: 'create', kind: '' });
        this.toTop();
      },
      open: (i) => {
        enter(i, 'overview');
        this.run();
      },
      make: (x) => {
        this.madeAt = s.list.length;
        this.setState((z) => ({ list: z.list.concat([{ name: x.name, meta: x.meta, when: 'Just now', mine: 1, world: x }]) }));
      }, // a migration stays on the page for section 2; a new product goes on to finish
      finish: () => enter(this.madeAt, 'ontology'),
      links: [
        link('overview', 'Overview'),
        link('ontology', 'Ontology'),
        link('workbench', 'Submission workbench'),
        link('validation', 'Validation', 'auto'),
        link('optimization', 'Optimization'),
      ],
      benches: s.benches.map((b, i) => ({
        on: b.live,
        css: s.view === 'workbench' && i === this.cur(s) ? 'block' : 'none',
        world: s.list[b.ws].world,
        put: this.putTo(b.ws),
        reg: this.regOf(i),
        start: i === 0 || b.start ? b.start || s.start : {},
      })),
    };
    ['home', 'create', 'overview', 'ontology', 'validation', 'optimization'].forEach((k) => {
      out['is' + k.charAt(0).toUpperCase() + k.slice(1)] = s.view === k;
    });
    return out;
  }
}
```

### E2. WorkspacesComponent

Selector `app-workspaces`. Home. Uses no other component. Imports from the base class, icons, data.ts.

Gets in `props`: `list`, `onOpen`, `onCreate`.

**Template**

```html
<div style="font-family: Inter, system-ui, sans-serif; color: #17191c; font-size: 14px; font-variant-numeric: tabular-nums">
  <main style="max-width: 1200px; margin: 0 auto; padding: 28px 24px 48px; box-sizing: border-box">
    <div style="display: flex; align-items: center; gap: 12px 16px; flex-wrap: wrap">
      <h1 class="h1">Workspaces</h1>
      <span style="flex: 1"></span
      ><label
        style="
          display: flex;
          align-items: center;
          gap: 8px;
          height: 38px;
          padding: 0 12px;
          border: 1px solid #d4d4ce;
          border-radius: 9px;
          background: #ffffff;
        "
        ><app-icon name="search" [size]="16" color="#5B6068"></app-icon
        ><input
          type="search"
          [value]="vm().q"
          (input)="vm().onQ($event)"
          aria-label="Find a workspace"
          placeholder="Find a workspace"
          style="border: none; outline: none; background: transparent; width: 170px; font-size: 14px" /></label
      ><button type="button" class="b pri" (click)="vm().create($event)"><app-icon name="plus" [size]="17"></app-icon>New workspace</button>
    </div>
    <div role="group" aria-label="Filter workspaces" style="display: flex; gap: 8px; flex-wrap: wrap; margin: 18px 0 12px">
      @for (p of vm().pills; track $index) {
        <button
          type="button"
          class="pill"
          (click)="p.pick($event)"
          [attr.aria-pressed]="p.on"
          style="background: {{ p.bg }}; border-color: {{ p.bd }}; color: {{ p.fg }}"
        >
          {{ p.label }}<span style="font-weight: 600">{{ p.n }}</span>
        </button>
      }
    </div>
    <div class="card scroll">
      <table class="g" style="min-width: 860px">
        <thead>
          <tr>
            <th scope="col" style="width: 27%">Workspace</th>
            <th scope="col" style="width: 20%">Milestone</th>
            <th scope="col" style="width: 25%">Status</th>
            <th scope="col" style="width: 16%">Updated</th>
            <th scope="col" style="width: 12%"><br /></th>
          </tr>
        </thead>
        <tbody>
          @for (r of vm().rows; track $index) {
            <tr>
              <th scope="row" style="padding-top: 14px; padding-bottom: 14px">
                <button type="button" class="lk" (click)="r.go($event)" style="font-weight: 600">{{ r.name }}</button
                ><span style="display: block; font-size: 13px; font-weight: 400; color: #5b6068; margin-top: 2px">{{ r.meta }}</span>
              </th>
              <td>
                <span style="display: block; font-weight: 500">{{ r.ms }}</span
                ><span
                  style="display: inline-flex; align-items: center; gap: 5px; margin-top: 2px; font-size: 12.5px; font-weight: 500; color: {{ r.fg }}"
                  ><svg
                    width="14"
                    height="14"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    stroke-width="2.2"
                    stroke-linecap="round"
                    stroke-linejoin="round"
                    aria-hidden="true"
                  >
                    <path [attr.d]="r.icon"></path></svg
                  >{{ r.say }}</span
                >
              </td>
              <td>
                <span style="display: block; font-weight: 500; color: {{ r.nfg }}">{{ r.need }}</span
                ><span style="display: block; font-size: 12.5px; color: #5b6068; margin-top: 2px">{{ r.count }}</span>
              </td>
              <td style="color: #3e434a">{{ r.when }}</td>
              <td style="text-align: right; padding-right: 16px"><button type="button" class="b sm" (click)="r.go($event)">Open</button></td>
            </tr>
          }
        </tbody>
      </table>
    </div>

    @if (vm().none) {
      <p style="padding: 20px 4px; color: #3e434a">No workspace matches. Clear the search or choose another filter.</p>
    }
  </main>
</div>
```

**Styles**

```css
.lb {
  display: block;
  font-size: 13.5px;
  font-weight: 500;
}
.lb .in {
  margin-top: 6px;
  display: block;
}
```

**Logic**

```js
const I = { ok: ICONS['circle-check'], now: ICONS['circle-dot'] };
const SAMPLE = () => [
  { name: 'Commercial auto', meta: 'US · Middle market', when: '12 minutes ago', mine: 1, world: freshWorld('building') },
  { name: 'General liability', meta: 'Canada · Small commercial', when: '1 hour ago', mine: 0, world: freshWorld('optimizing') },
  { name: 'Property', meta: 'US · E&S', when: 'Yesterday', mine: 1, world: freshWorld('new') },
];
export class WorkspacesComponent extends DesignView {
  init(props) {
    this.state = { q: '', f: 'all' };
  }
  renderVals() {
    const s = this.state,
      all = this.props.list || (this.list = this.list || SAMPLE()),
      q = s.q.trim().toLowerCase(),
      ok = (w, f) => f === 'all' || (f === 'mine' ? w.mine : countsOf(w.world).todo > 0),
      D = [
        ['all', 'All'],
        ['need', 'Need you'],
        ['mine', 'Mine'],
      ];
    const hit = all.map((w, i) => ({ ...w, i: i })).filter((w) => !q || (w.name + ' ' + w.meta).toLowerCase().indexOf(q) >= 0),
      rows = hit.filter((w) => ok(w, s.f)),
      T = ALL.length;
    return {
      q: s.q,
      onQ: (e) => this.setState({ q: e.target.value }),
      create: () => this.props.onCreate && this.props.onCreate(),
      none: !rows.length,
      pills: D.map(([k, l]) => {
        const on = s.f === k;
        return {
          label: l,
          n: hit.filter((w) => ok(w, k)).length,
          on: on ? 'true' : 'false',
          bg: on ? '#17191C' : '#FFFFFF',
          bd: on ? '#17191C' : '#D4D4CE',
          fg: on ? '#FFFFFF' : '#17191C',
          pick: () => this.setState({ f: k }),
        };
      }),
      rows: rows.map((w) => {
        const c = countsOf(w.world),
          draft = w.world.ont === 'draft',
          all = c.approved === T;
        const [ms, count] = draft
          ? ['Ontology', 'Waiting for approval']
          : c.good
            ? [all ? 'Hand-off to QA' : 'Optimization', all ? 'Every prompt is with QA' : c.good + ' of ' + T + ' fields reached the target']
            : c.n && c.entered
              ? ['Agentic validation', c.done + ' of ' + c.n + ' submissions validated']
              : ['Ground truth', c.n ? c.entered + ' of ' + c.n + ' submissions complete' : 'No submissions yet'];
        return {
          name: w.name,
          meta: w.meta,
          ms: ms,
          say: all ? 'Completed' : 'In progress',
          icon: all ? I.ok : I.now,
          fg: all ? '#22663A' : '#164A84',
          need: c.todo ? plural(c.todo, 'thing') + (c.todo === 1 ? ' needs' : ' need') + ' you' : 'Nothing needs you',
          nfg: c.todo ? '#7A4E00' : '#22663A',
          count: count,
          when: w.when,
          go: () => this.props.onOpen && this.props.onOpen(w.i),
        };
      }),
    };
  }
}
```

### E3. CreateWorkspaceComponent

Selector `app-create-workspace`. New workspace. Uses no other component. Imports from the base class, icons, data.ts, intake.ts.

Gets in `props`: `startKind`, `onMake`, `onFinish`, `onHome`.

**Template**

```html
<div style="font-family: Inter, system-ui, sans-serif; color: #17191c; font-size: 14px; font-variant-numeric: tabular-nums">
  <main style="max-width: 980px; margin: 0 auto; padding: 28px 24px 48px; box-sizing: border-box">
    <button type="button" class="lk" (click)="vm().home($event)" style="display: inline-flex; align-items: center; gap: 5px">
      <app-icon name="chevron-left" [size]="16"></app-icon>Workspaces
    </button>
    <h1 class="h1" style="margin-top: 12px">New workspace</h1>
    <p style="margin: 6px 0 20px; font-size: 14.5px; line-height: 1.55; color: #3e434a">{{ vm().lead }}</p>

    @if (vm().open) {
      <div role="radiogroup" [attr.aria-label]="vm().kindLabel" style="display: flex; gap: 12px; flex-wrap: wrap">
        @for (k of vm().kinds; track $index) {
          <button type="button" role="radio" [attr.aria-checked]="k.on" (click)="k.pick($event)" class="kd" style="border-color: {{ k.bd }}">
            <span
              aria-hidden="true"
              style="flex: none; width: 40px; height: 40px; border-radius: 11px; background: {{ k.tile }}; color: {{
                k.ink
              }}; display: flex; align-items: center; justify-content: center"
              ><svg
                width="21"
                height="21"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
                stroke-linecap="round"
                stroke-linejoin="round"
                aria-hidden="true"
              >
                <path [attr.d]="k.icon"></path></svg></span
            ><span style="flex: 1"
              ><span style="display: block; font-size: 15px; font-weight: 600">{{ k.t }}</span
              ><span style="display: block; margin-top: 2px; line-height: 1.5; color: #3e434a">{{ k.d }}</span></span
            ><span
              aria-hidden="true"
              style="flex: none; box-sizing: border-box; width: 18px; height: 18px; margin-top: 2px; border-radius: 50%; border: {{ k.dot }}"
            ></span>
          </button>
        }
      </div>
    }

    @if (vm().moving) {
      <section class="card" aria-label="Files from your vendor" style="margin-top: 16px; padding: 20px 22px 22px">
        <h2 class="h2" style="margin-bottom: 14px; font-size: 16px">Files from your vendor</h2>
        <div
          (dragover)="vm().drop.over($event)"
          (dragleave)="vm().drop.out($event)"
          (drop)="vm().drop.drop($event)"
          style="display: {{ vm().drop.css }}; flex-direction: column; align-items: center; gap: 4px; padding: 30px 24px 28px; border: 1.5px dashed {{
            vm().drop.bd
          }}; border-radius: 12px; background: {{ vm().drop.bg }}; text-align: center"
        >
          <app-icon name="folder-up" [size]="28" color="#164A84"></app-icon
          ><span style="margin-top: 6px; font-size: 15px; font-weight: 600">{{ vm().drop.head }}</span
          ><span style="max-width: 460px; line-height: 1.5; color: #3e434a">{{ vm().drop.text }}</span
          ><span style="display: flex; gap: 8px; flex-wrap: wrap; justify-content: center; margin-top: 12px"
            ><label class="b fl"
              ><app-icon name="upload" [size]="16"></app-icon>Choose files<input
                type="file"
                multiple
                (change)="vm().drop.choose($event)"
                style="position: absolute; width: 1px; height: 1px; opacity: 0" /></label
            ><button type="button" class="b" (click)="vm().drop.example($event)">Use example files</button></span
          >
        </div>

        @if (vm().drop.any) {
          @for (f of vm().drop.files; track $index) {
            <div style="display: flex; align-items: center; gap: 12px; padding: 9px 0; border-bottom: 1px solid #f1f1ed">
              <span
                style="
                  flex: none;
                  width: 34px;
                  height: 34px;
                  border-radius: 9px;
                  background: #eeeeea;
                  color: #3e434a;
                  display: flex;
                  align-items: center;
                  justify-content: center;
                "
                ><svg
                  width="18"
                  height="18"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="1.9"
                  stroke-linecap="round"
                  stroke-linejoin="round"
                  aria-hidden="true"
                >
                  <path [attr.d]="f.icon"></path></svg></span
              ><span style="flex: 1; min-width: 0"
                ><span style="display: block; font-weight: 500; overflow-wrap: anywhere">{{ f.name }}</span
                ><span style="display: flex; align-items: center; gap: 6px; margin-top: 1px; font-size: 13px; color: {{ f.fg }}"
                  ><span class="{{ f.cls }}" style="display: flex"
                    ><svg
                      width="14"
                      height="14"
                      viewBox="0 0 24 24"
                      fill="none"
                      stroke="currentColor"
                      stroke-width="2.3"
                      stroke-linecap="round"
                      stroke-linejoin="round"
                      aria-hidden="true"
                    >
                      <path [attr.d]="f.mark"></path></svg></span
                  >{{ f.found }}</span
                ></span
              ><button type="button" class="ib" (click)="f.cut($event)" [attr.aria-label]="f.cutLabel">
                <app-icon name="x" [size]="16" color="#3E434A"></app-icon>
              </button>
            </div>
          }
        }

        @if (vm().done) {
          <div
            role="status"
            style="
              display: flex;
              align-items: center;
              gap: 10px;
              margin-top: 14px;
              padding: 11px 14px;
              border-radius: 10px;
              background: #e5f2e8;
              color: #1c5530;
              font-weight: 500;
              line-height: 1.45;
            "
          >
            <app-icon name="circle-check" [size]="18" color="#22663A"></app-icon><span>{{ vm().doneText }}</span>
          </div>
        }
      </section>
    }

    @if (vm().form) {
      <section class="card" aria-label="Workspace details" style="margin-top: 16px; padding: 20px 22px 22px">
        <div style="display: flex; align-items: center; gap: 11px">
          @if (vm().two) {
            <span
              aria-hidden="true"
              style="flex: none; width: 26px; height: 26px; border-radius: 50%; background: {{ vm().n1.bg }}; color: {{
                vm().n1.fg
              }}; font-size: 13.5px; font-weight: 600; display: flex; align-items: center; justify-content: center"
              >1</span
            >
          }
          <h2 class="h2" style="flex: 1; font-size: 17px">Workspace details</h2>
          @if (vm().made) {
            <span class="tag" style="background: #e5f2e8; color: #22663a"
              ><app-icon name="circle-check" [size]="14"></app-icon>Workspace created</span
            >
          }
        </div>

        @if (vm().made) {
          <p style="margin: 10px 0 0; line-height: 1.5">
            <b style="font-weight: 600">{{ vm().madeName }}</b
            ><span style="margin-left: 10px; color: #3e434a">{{ vm().madeMeta }}</span>
          </p>
        }

        @if (vm().open) {
          <div style="display: flex; gap: 14px; flex-wrap: wrap; margin-top: 16px">
            <label class="lb" style="flex: 1 1 190px"
              >Line of business<select class="in" (change)="vm().lob.set($event)" style="border-color: {{ vm().lob.bd }}">
                @for (o of vm().lob.opts; track $index) {
                  <option [value]="o.v" [selected]="o.sel">{{ o.l }}</option>
                }
              </select>
              @if (vm().lob.src) {
                <span class="src" style="color: {{ vm().lob.srcFg }}">{{ vm().lob.src }}</span>
              }</label
            ><label class="lb" style="flex: 1 1 190px"
              >Region<select class="in" (change)="vm().reg.set($event)" style="border-color: {{ vm().reg.bd }}">
                @for (o of vm().reg.opts; track $index) {
                  <option [value]="o.v" [selected]="o.sel">{{ o.l }}</option>
                }
              </select>
              @if (vm().reg.src) {
                <span class="src" style="color: {{ vm().reg.srcFg }}">{{ vm().reg.src }}</span>
              }</label
            ><label class="lb" style="flex: 1 1 190px"
              >Product<select class="in" (change)="vm().prod.set($event)" style="border-color: {{ vm().prod.bd }}">
                @for (o of vm().prod.opts; track $index) {
                  <option [value]="o.v" [selected]="o.sel">{{ o.l }}</option>
                }
              </select>
              @if (vm().prod.src) {
                <span class="src" style="color: {{ vm().prod.srcFg }}">{{ vm().prod.src }}</span>
              }</label
            ><label class="lb" style="flex: 1 1 230px"
              >Workspace name<input class="in" [value]="vm().name.v" (input)="vm().name.set($event)" [placeholder]="vm().name.ph" />
              @if (vm().name.src) {
                <span class="src" style="color: {{ vm().name.srcFg }}">{{ vm().name.src }}</span>
              }
            </label>
          </div>

          @if (vm().err) {
            <p role="alert" style="margin: 12px 0 0; color: #a12b2b">{{ vm().err }}</p>
          }

          <div style="display: flex; gap: 10px; margin-top: 18px">
            <button type="button" class="b pri" (click)="vm().create($event)">Create workspace</button
            ><button type="button" class="b" (click)="vm().home($event)">Cancel</button>
            @if (vm().next) {
              <span style="align-self: center; margin-left: 4px; color: #5b6068">{{ vm().next }}</span>
            }
          </div>
        }
      </section>

      @if (vm().done) {
        <section class="card" aria-label="Ontology" style="margin-top: 16px; padding: 20px 22px 22px">
          <div style="display: flex; align-items: center; gap: 11px">
            <span
              aria-hidden="true"
              style="flex: none; width: 26px; height: 26px; border-radius: 50%; background: {{ vm().n2.bg }}; color: {{
                vm().n2.fg
              }}; font-size: 13.5px; font-weight: 600; display: flex; align-items: center; justify-content: center"
              >2</span
            >
            <h2 class="h2" style="flex: 1; font-size: 17px">Ontology</h2>
          </div>
          <p style="margin: 10px 0 14px; line-height: 1.55; color: #3e434a">
            This is what we found in your files. You add and edit on the Ontology screen.
          </p>
          <div style="display: flex; gap: 4px 20px; flex-wrap: wrap; padding: 13px 0; border-top: 1px solid #ecece7">
            <b style="flex: 0 0 190px; font-weight: 600; line-height: 1.6">{{ vm().secHead }}</b
            ><span style="flex: 1 1 420px; line-height: 1.6; color: #3e434a">{{ vm().secText }}</span>
          </div>
          <div style="display: flex; gap: 4px 20px; flex-wrap: wrap; padding: 13px 0; border-top: 1px solid #ecece7">
            <b style="flex: 0 0 190px; font-weight: 600; line-height: 1.6">{{ vm().docHead }}</b
            ><span style="flex: 1 1 420px; line-height: 1.6; color: #3e434a">{{ vm().docText }}</span>
          </div>
          <div style="display: flex; align-items: center; gap: 12px; flex-wrap: wrap; padding-top: 18px; border-top: 1px solid #ecece7">
            <button type="button" class="b {{ vm().ctCls }}" (click)="vm().created($event)">Create ontology</button
            ><span style="color: #5b6068">{{ vm().ctHint }}</span>
          </div>
        </section>
      }
    }
  </main>
</div>
```

**Styles**

```css
.lb {
  display: block;
  font-size: 13.5px;
  font-weight: 500;
}
.lb .in {
  margin-top: 6px;
  display: block;
}
.kd {
  flex: 1 1 300px;
  display: flex;
  align-items: flex-start;
  gap: 13px;
  padding: 15px 16px;
  border: 1.5px solid;
  border-radius: 13px;
  background: #ffffff;
  text-align: left;
  cursor: pointer;
}
.kd:hover {
  background: #fafaf8;
}
.fl {
  position: relative;
}
.fl:focus-within {
  outline: 2px solid #1d5fa8;
  outline-offset: 1px;
}
.src {
  display: block;
  margin-top: 5px;
  font-size: 12.5px;
  font-weight: 400;
  color: #22663a;
}
```

**Logic**

```js
const K = {
  fresh: ICONS['file-plus'],
  move: ICONS['folder-input'],
  sheet: ICONS['file-spreadsheet'],
  zip: ICONS['file-archive'],
  json: ICONS['file-braces'],
  doc: ICONS['file-text'],
  load: ICONS['loader-circle'],
  ok: ICONS['check'],
  chev: ICONS['chevron-right'],
};
const DOCS = ['Broker email', 'ACORD 125 application', 'ACORD 127 auto', 'Vehicle schedule', 'Driver list', 'Loss run', 'Supplemental application'];
export class CreateWorkspaceComponent extends Intake {
  init(props) {
    this.state = { ...this.begin(props && props.startKind), ...this.blank(props && props.startKind) };
  }
  componentDidMount() {
    this.show();
  }
  // The new workspace starts with a draft ontology: empty for a new product, filled in from the files for a migration.
  blank(kind) {
    return {
      lob: '',
      reg: '',
      prod: '',
      name: '',
      by: {},
      tried: false,
      made: false,
      w: { ...freshWorld('new'), kind: kind, ...(kind === 'new' ? { o: { ver: 0, secs: [], types: [], fields: [] } } : { pre: 1 }) },
    };
  }
  sample() {
    return [
      { name: 'Product_profile.pdf', found: 'Line of business, region and product' },
      { name: 'Vendor_field_list.xlsx', found: '17 fields in 6 sections, with types and descriptions' },
      { name: 'Vendor_document_types.xlsx', found: '7 document types' },
    ];
  }
  filled() {
    return { lob: 'Commercial auto', reg: 'Canada', prod: 'Middle market', name: 'Commercial auto Canada', by: {} };
  }
  renderVals() {
    const s = this.state,
      move = s.kind === 'move',
      done = move && s.read === 'done',
      form = s.kind === 'new' || done,
      edit = (k, v) => this.setState((z) => ({ [k]: v, by: { ...z.by, [k]: 1 } }));
    const src = (k) =>
      done ? { src: s.by[k] ? 'Edited by you' : 'Filled in from your files', srcFg: s.by[k] ? '#5B6068' : '#22663A' } : { src: '', srcFg: '' };
    const pick = (k, list) => ({
        ...src(k),
        set: (e) => edit(k, e.target.value),
        bd: s.tried && !s[k] ? '#C0453A' : '#D4D4CE',
        opts: [{ v: '', l: 'Choose', sel: !s[k] }].concat(list.map((v) => ({ v: v, l: v, sel: v === s[k] }))),
      }),
      ready = !!(s.lob && s.reg && s.prod);
    const num = (on, ok) => ({ bg: ok ? '#3C8A55' : on ? '#17191C' : '#E4E4DF', fg: on || ok ? '#FFFFFF' : '#3E434A' }),
      name = s.name.trim() || s.lob,
      meta = s.reg + ' · ' + s.prod,
      secs = F.map((f) => f.sec).filter((v, i, a) => a.indexOf(v) === i);
    return {
      lead: s.made
        ? 'One step left: create the ontology.'
        : s.kind
          ? move
            ? 'Create the workspace, then its ontology.'
            : 'Create the workspace, then build its ontology.'
          : 'Choose one to continue.',
      kindLabel: 'What are you setting up?',
      kinds: this.kindsOf(
        'You enter the details and build the ontology yourself.',
        'You drop files from your current vendor. We fill in the details and the ontology for you to check.',
      ),
      moving: move && !s.made,
      done: done,
      form: form,
      made: s.made,
      open: !s.made,
      madeName: name,
      madeMeta: meta,
      n1: num(true, s.made),
      n2: num(s.made, false),
      drop: this.dropOf(
        'Drop your files here',
        'Files that describe the product, its fields, types and document types. Excel, CSV, JSON, PDF or a zip.',
      ),
      doneText:
        'The details below are filled in from your files. Check them and change what you need.' +
        (s.real ? ' This prototype shows sample values, not the content of your own files.' : ''),
      lob: pick('lob', ['Commercial auto', 'General liability', 'Property', 'Workers compensation', 'Umbrella', 'Cyber']),
      reg: pick('reg', ['US', 'Canada', 'UK', 'EU']),
      prod: pick('prod', ['Small commercial', 'Middle market', 'Large accounts', 'E&S']),
      name: { v: s.name, ph: s.lob || 'Taken from the line of business', set: (e) => edit('name', e.target.value), ...src('name') },
      err: s.tried && !ready ? 'Choose a line of business, a region and a product.' : '',
      two: move,
      next: move ? '' : 'Next, you build the ontology.',
      secHead: F.length + ' fields in ' + secs.length + ' sections',
      secText: secs.map((v) => v + ' ' + F.filter((f) => f.sec === v).length).join(', '),
      docHead: DOCS.length + ' document types',
      docText: DOCS.join(', '),
      ctCls: s.made ? 'pri' : 'off',
      ctHint: s.made ? 'Opens the Ontology screen as a draft. You add, edit and approve it there.' : 'Create the workspace first.',
      create: () => {
        if (!ready) {
          this.setState({ tried: true });
          return;
        }
        const w = { ...s.w, name: name, meta: meta };
        this.setState({ made: true, w: w });
        if (this.props.onMake) this.props.onMake(w);
        if (!move && this.props.onFinish) this.props.onFinish();
      }, // a new product goes straight to its empty Ontology screen
      created: () => {
        if (s.made && this.props.onFinish) this.props.onFinish();
      },
      home: () => this.props.onHome && this.props.onHome(),
    };
  }
}
```

### E4. OverviewComponent

Selector `app-overview`. Overview. Uses no other component. Imports from the base class, icons, data.ts, view.ts.

Gets in `props`: `world`, `put`, `go`.

**Template**

```html
<div style="background: #f6f6f3; font-family: Inter, system-ui, sans-serif; color: #17191c; font-size: 14px; font-variant-numeric: tabular-nums">
  <main style="padding: 22px 26px 40px; box-sizing: border-box">
    <h1 class="h1">{{ vm().title }}</h1>
    <p style="margin: 6px 0 18px; font-size: 14.5px; line-height: 1.5; color: #3e434a">{{ vm().sub }}</p>
    <section
      class="card"
      aria-label="Your progress"
      style="display: grid; grid-template-columns: repeat(auto-fit, minmax(176px, 1fr)); overflow: hidden"
    >
      @for (s of vm().steps; track $index) {
        <button type="button" class="stp" (click)="s.go($event)">
          <span style="display: flex; align-items: center; gap: 9px; color: {{ s.fg }}"
            ><svg
              width="19"
              height="19"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="2.1"
              stroke-linecap="round"
              stroke-linejoin="round"
              aria-hidden="true"
            >
              <path [attr.d]="s.icon"></path></svg
            ><span style="font-size: 13px; font-weight: 600">{{ s.state }}</span></span
          ><span style="display: block; margin-top: 12px; font-size: 15px; font-weight: 600">{{ s.name }}</span
          ><span style="display: block; margin-top: 4px; line-height: 1.45; color: #3e434a">{{ s.line }}</span>
        </button>
      }
    </section>
    <div style="display: flex; gap: 16px; flex-wrap: wrap; align-items: flex-start; margin-top: 16px">
      <section class="card" aria-label="What needs you" style="flex: 3 1 520px; min-width: 0; overflow: hidden">
        <h2 style="margin: 0; padding: 16px 18px 14px; font-size: 16px; font-weight: 600">{{ vm().needHead }}</h2>

        @for (n of vm().needs; track $index) {
          <button type="button" class="need" (click)="n.go($event)">
            <span
              style="flex: none; width: 36px; height: 36px; border-radius: 10px; background: {{ n.bg }}; color: {{
                n.fg
              }}; display: flex; align-items: center; justify-content: center"
              ><svg
                width="19"
                height="19"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2.1"
                stroke-linecap="round"
                stroke-linejoin="round"
                aria-hidden="true"
              >
                <path [attr.d]="n.icon"></path></svg></span
            ><span style="flex: 1; min-width: 0"
              ><span style="display: block; font-weight: 600">{{ n.t }}</span
              ><span style="display: block; font-size: 13px; line-height: 1.45; color: #5b6068; margin-top: 1px">{{ n.d }}</span></span
            ><app-icon name="chevron-right" [size]="18" color="#5B6068"></app-icon>
          </button>
        }
      </section>
      <div style="flex: 2 1 320px; min-width: 0; display: flex; flex-direction: column; gap: 16px">
        <section class="card" aria-label="Agents working now" style="padding: 16px 18px">
          <h2 style="margin: 0 0 6px; font-size: 16px; font-weight: 600">Agents working now</h2>

          @if (vm().idle) {
            <p style="margin: 4px 0 2px; color: #5b6068">Nothing is running.</p>
          }

          @for (w of vm().work; track $index) {
            <button type="button" class="wk" (click)="w.go($event)" [title]="w.tip">
              <span class="{{ w.cls }}" style="flex: none; display: flex; padding-top: 1px; color: #164a84"
                ><svg
                  width="17"
                  height="17"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="2.1"
                  stroke-linecap="round"
                  stroke-linejoin="round"
                  aria-hidden="true"
                >
                  <path [attr.d]="w.icon"></path></svg></span
              ><span
                ><span style="display: block; font-weight: 500">{{ w.t }}</span
                ><span style="display: block; font-size: 13px; color: #5b6068">{{ w.d }}</span></span
              >
            </button>
          }
        </section>
        <section class="card" aria-label="By section" style="padding: 16px 18px 8px">
          <h2 style="margin: 0 0 8px; font-size: 16px; font-weight: 600">By section</h2>
          <table class="g" style="margin: 0 -10px; width: calc(100% + 20px)">
            <thead>
              <tr>
                <th scope="col" style="padding-left: 10px">Section</th>
                <th scope="col">Values settled</th>
                <th scope="col">Prompts approved</th>
              </tr>
            </thead>
            <tbody>
              @for (z of vm().secs; track $index) {
                <tr>
                  <th scope="row" style="padding: 9px 10px; font-weight: 500">{{ z.name }}</th>
                  <td style="padding: 9px 10px; color: {{ z.f1 }}">{{ z.v }}</td>
                  <td style="padding: 9px 10px; color: {{ z.f2 }}">{{ z.p }}</td>
                </tr>
              }
            </tbody>
          </table>
        </section>
      </div>
    </div>
  </main>
</div>
```

**Styles**

```css
.wk {
  display: flex;
  gap: 10px;
  width: calc(100% + 16px);
  margin: 0 -8px;
  padding: 9px 8px;
  border: none;
  border-top: 1px solid #f1f1ed;
  background: transparent;
  text-align: left;
  cursor: pointer;
}
.wk:hover {
  background: #fafaf8;
}
.need {
  display: flex;
  align-items: center;
  gap: 14px;
  width: 100%;
  box-sizing: border-box;
  text-align: left;
  background: #ffffff;
  border: none;
  cursor: pointer;
  padding: 13px 16px 13px 18px;
  border-top: 1px solid #f1f1ed;
  text-decoration: none;
  color: #17191c;
}
.need:hover {
  background: #fafaf8;
  color: #17191c;
}
.stp {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  text-align: left;
  background: #ffffff;
  border: none;
  cursor: pointer;
  padding: 18px 20px 20px;
  color: #17191c;
  border-right: 1px solid #e4e4df;
}
.stp:hover {
  background: #fafaf8;
  color: #17191c;
}
```

**Logic**

```js
const I = {
  seen: ICONS['file-check'],
  ok: ICONS['circle-check'],
  now: ICONS['circle-dot'],
  todo: ICONS['circle-dashed'],
  review: ICONS['scale'],
  badge: ICONS['badge-check'],
  retry: ICONS['rotate-cw'],
  opt: ICONS['wand-sparkles'],
  edit: ICONS['square-pen'],
  bot: ICONS['bot'],
  ont: ICONS['network'],
  plus: ICONS['plus'],
  load: ICONS['loader-circle'],
  wait: ICONS['clock'],
};
export class OverviewComponent extends View {
  init(props) {
    this.state = {};
  }
  renderVals() {
    const s = this.S,
      N = s.subs.length,
      T = F.length,
      draft = s.ont === 'draft',
      st = (k) => s.subs.filter((x) => k.indexOf(x.st) >= 0),
      by = (k) => F.filter((f) => statusOf(s, f.code) === k),
      revs = s.subs.reduce((n, x) => n + ALL.filter((c) => x.vals[c] === 'rev').length, 0);
    const done = st(['done']).length,
      entered = N - st(GT_OPEN).length,
      ap = by('approved').length,
      tg = by('target'),
      good = ap + tg.length,
      bench = 'workbench',
      nm = (xs) =>
        xs
          .slice(0, 2)
          .map((x) => x.name)
          .join(', ') + (xs.length > 2 ? ' and ' + (xs.length - 2) + ' more' : ''),
      nf = (fs) =>
        namesOf(
          fs.map((f) => f.code),
          3,
        );
    const am = ['#FBEFD6', '#7A4E00'],
      bl = ['#E6EFFA', '#164A84'],
      ink = ['#EEEEEA', '#17191C'],
      rd = ['#FBE7E7', '#A12B2B'],
      gr = ['#E5F2E8', '#22663A'];
    const row = (on, icon, tone, t, d, href, extra) => (on ? [{ icon: icon, bg: tone[0], fg: tone[1], t: t, d: d, go: this.nav(href, extra) }] : []),
      w = (filter, view) => ({ filter: filter, view: view || 'sub' });
    const R = st(['review']),
      X = st(['failed']),
      E = st(['new', 'classify', 'enter']),
      C = st(['check']),
      V = st(['ready', 'changed']),
      O = by('ready').concat(by('below'));
    const needs = draft
      ? row(true, I.ont, bl, 'Approve the ontology', 'It decides the document types and fields. Everything else opens after this.', 'ontology')
      : !N
        ? row(true, I.plus, bl, 'Add your first submissions', 'About 10 real submissions are enough to start.', bench)
        : [].concat(
            row(revs, I.review, am, 'Review ' + plural(revs, 'value'), nm(R), bench, w('review')),
            row(tg.length, I.badge, gr, 'Approve ' + plural(tg.length, 'prompt'), nf(tg), bench, w('approve', 'field')),
            row(X.length, I.retry, rd, 'Retry ' + plural(X.length, 'failed check'), nm(X), bench, w('retry')),
            row(O.length, I.opt, bl, 'Optimize ' + plural(O.length, 'field'), nf(O), bench, w('optimize', 'field')),
            row(C.length, I.seen, am, 'Review ground truth from your file for ' + plural(C.length, 'submission'), nm(C), bench, w('check')),
            row(E.length, I.edit, ink, 'Enter ground truth for ' + plural(E.length, 'submission'), nm(E), bench, w('edit')),
            row(V.length, I.bot, bl, 'Trigger validation for ' + plural(V.length, 'submission'), nm(V), bench, w('validate')),
          );
    const work = s.subs
      .filter((x) => ['running', 'queued'].indexOf(x.st) >= 0)
      .map((x) => ({
        go: this.nav('validation', { sub: x.id }),
        tip: 'Open ' + x.name,
        t: x.name,
        d: x.st === 'running' ? 'Validation, ' + (x.prog || 0) + ' of ' + T + ' fields checked' : 'Next in line for validation',
        icon: x.st === 'queued' ? I.wait : I.load,
        cls: x.st === 'queued' ? '' : 'pulse',
      }))
      .concat(
        by('running').map((f) => ({
          go: this.nav('optimization', { code: f.code }),
          tip: 'Open ' + f.label,
          t: f.label,
          d: 'Optimization, round ' + s.opt[f.code].rounds.length,
          icon: I.load,
          cls: 'pulse',
        })),
      );
    const step = (name, k, line, href, extra) => ({
      name: name,
      line: line,
      go: this.nav(href, extra),
      state: { done: 'Done', now: 'In progress', wait: 'Not started' }[k],
      icon: { done: I.ok, now: I.now, wait: I.todo }[k],
      fg: { done: '#22663A', now: '#164A84', wait: '#5B6068' }[k],
    });
    const people = needs.length;
    return {
     
      title: s.name || 'Commercial auto',
      sub: draft
        ? s.pre
          ? 'Check the ontology from your vendor\u2019s files, then approve it.'
          : 'Start with the ontology. Your team can then add submissions.'
        : !N
          ? 'The ontology is approved. Submissions come next.'
          : people
            ? plural(people, 'thing') + (people === 1 ? ' needs' : ' need') + ' you. The agents take care of the rest.'
            : 'Nothing needs you right now.',
      steps: [
        step(
          'Ontology',
          draft ? 'now' : 'done',
          draft
            ? 'Draft, waiting for your approval'
            : 'Version ' +
                ((s.o && s.o.ver) || 1) +
                ', ' +
                ((s.o && s.o.fields.length) || T) +
                ' fields in ' +
                ((s.o && s.o.secs.length) || 6) +
                ' sections',
          'ontology',
        ),
        step(
          'Ground truth',
          !N || draft ? 'wait' : entered === N ? 'done' : 'now',
          N && draft
            ? plural(N, 'submission') + ' filled in, waiting for the ontology'
            : N
              ? entered + ' of ' + N + ' submissions complete'
              : draft
                ? 'Opens after the ontology'
                : 'Add your first submissions',
          bench,
        ),
        step(
          'Agentic validation',
          !N || draft ? 'wait' : done === N ? 'done' : done || R.length ? 'now' : 'wait',
          N ? done + ' of ' + N + ' submissions validated' : 'Agents check every value you enter',
          'validation',
        ),
        step(
          'Optimization',
          good === T ? 'done' : good || by('ready').length ? 'now' : 'wait',
          good ? good + ' of ' + T + ' fields reached the target' : 'A field opens once every submission is validated',
          'optimization',
        ),
        step(
          'Hand-off to QA',
          ap === T ? 'done' : ap ? 'now' : 'wait',
          ap ? ap + ' of ' + T + ' prompts approved' : 'Starts with your first approved prompt',
          'optimization',
          { show: 'done' },
        ),
      ],
      needHead: needs.length ? 'What needs you' : 'Nothing needs you',
      needs: needs,
      work: work,
      idle: !work.length,
      secs: F.map((f) => f.sec)
        .filter((v, i, a) => a.indexOf(v) === i)
        .map((z) => {
          const fs = F.filter((f) => f.sec === z),
            v = s.subs.reduce((n, x) => n + fs.filter((f) => settledV(x.vals[f.code])).length, 0),
            t = fs.length * N,
            p = fs.filter((f) => s.opt[f.code].st === 'approved').length;
          return {
            name: z,
            v: t ? v + ' of ' + t : '–',
            p: p + ' of ' + fs.length,
            f1: t && v === t ? '#22663A' : '#3E434A',
            f2: p === fs.length ? '#22663A' : '#3E434A',
          };
        }),
    };
  }
}
```

### E5. OntologyComponent

Selector `app-ontology`. Ontology. Uses no other component. Imports from the base class, icons, data.ts, view.ts.

Gets in `props`: `world`, `put`, `go`.

**Template**

```html
<div style="background: #f6f6f3; font-family: Inter, system-ui, sans-serif; color: #17191c; font-size: 14px; font-variant-numeric: tabular-nums">
  <main style="padding: 22px 26px 40px; box-sizing: border-box">
    @if (vm().toast) {
      <div
        role="status"
        style="
          display: flex;
          align-items: center;
          gap: 10px;
          margin-bottom: 16px;
          padding: 9px 10px 9px 14px;
          border-radius: 10px;
          background: #17191c;
          color: #ffffff;
        "
      >
        <span style="flex: 1">{{ vm().toast }}</span
        ><button type="button" class="ib" (click)="vm().noToast($event)" aria-label="Dismiss" style="background: transparent">
          <app-icon name="x" [size]="16" color="#FFFFFF"></app-icon>
        </button>
      </div>
    }

    <div style="display: flex; align-items: center; gap: 12px 14px; flex-wrap: wrap">
      <h1 class="h1">Ontology</h1>
      <span class="tag" style="background: {{ vm().tagBg }}; color: {{ vm().tagFg }}">{{ vm().tag }}</span
      ><span style="flex: 1"></span>

      @if (vm().editing2) {
        <button type="button" class="b" (click)="vm().discard($event)">Discard changes</button>
      }

      @if (vm().canApprove) {
        <button type="button" class="b {{ vm().apCls }}" (click)="vm().approve($event)">
          <app-icon name="badge-check" [size]="18"></app-icon>{{ vm().apLabel }}
        </button>
      }
    </div>
    <p style="margin: 8px 0 16px; font-size: 14.5px; line-height: 1.5; color: #3e434a; max-width: 760px">{{ vm().lead }}</p>

    @if (vm().gap) {
      <div
        style="
          display: flex;
          align-items: center;
          gap: 12px;
          flex-wrap: wrap;
          margin-bottom: 16px;
          padding: 11px 12px 11px 16px;
          border-radius: 10px;
          background: #fbefd6;
          color: #5c3b00;
        "
      >
        <span style="display: flex"><app-icon name="triangle-alert" [size]="18" color="#7A4E00"></app-icon></span
        ><span style="flex: 1 1 320px">{{ vm().gap }}</span
        ><button type="button" class="b sm" (click)="vm().fixGap($event)">Use exact match</button>
      </div>
    }

    @if (vm().go2) {
      <div
        role="status"
        style="
          display: flex;
          align-items: center;
          gap: 12px;
          flex-wrap: wrap;
          margin-bottom: 16px;
          padding: 11px 12px 11px 16px;
          border-radius: 10px;
          background: #e5f2e8;
          color: #1c5530;
        "
      >
        <span style="flex: 1 1 320px; font-weight: 500">{{ vm().go2Text }}</span
        ><button type="button" class="b sm" (click)="vm().toBench($event)">Go to the workbench</button>
      </div>
    }

    @if (vm().editing2) {
      <section class="card" aria-label="Changes in this draft" style="margin-bottom: 16px; padding: 14px 18px 8px">
        <h2 class="h2">{{ vm().chHead }}</h2>
        @for (c of vm().changes; track $index) {
          <div style="display: flex; gap: 6px 16px; flex-wrap: wrap; padding: 9px 0; border-top: 1px solid #f1f1ed; margin-top: 6px">
            <span style="flex: 1 1 200px"
              ><b style="font-weight: 600">{{ c.name }}</b
              >: {{ c.what }}</span
            ><span style="flex: 2 1 300px; color: #3e434a">{{ c.effect }}</span>
          </div>
        }
      </section>
    }

    <div style="display: flex; align-items: center; gap: 12px 18px; flex-wrap: wrap; margin-bottom: 14px">
      <div role="group" aria-label="Show" style="display: flex; padding: 3px; border-radius: 11px; background: #e9e9e4">
        @for (v of vm().views; track $index) {
          <button
            type="button"
            (click)="v.pick($event)"
            [attr.aria-pressed]="v.on"
            style="display: flex; align-items: center; gap: 8px; height: 34px; padding: 0 14px; border: none; border-radius: 8px; background: {{
              v.bg
            }}; box-shadow: {{ v.sh }}; font-weight: 600; color: {{ v.fg }}; cursor: pointer"
          >
            {{ v.label }}<span style="font-weight: 500; color: #5b6068">{{ v.n }}</span>
          </button>
        }
      </div>
      <span style="flex: 1"></span>
      @if (vm().isFields) {
        <button type="button" class="b" (click)="vm().addSec($event)"><app-icon name="folder-plus" [size]="17"></app-icon>Add section</button>
      }
      <button type="button" class="b" (click)="vm().add($event)"><app-icon name="plus" [size]="17"></app-icon>{{ vm().addLabel }}</button>
    </div>

    <div style="display: flex; gap: 16px; flex-wrap: wrap; align-items: flex-start">
      <div style="flex: 3 1 560px; min-width: 0">
        @if (vm().isFields) {
          <div role="group" aria-label="Filter by section" style="display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 12px">
            @for (p of vm().pills; track $index) {
              <button
                type="button"
                class="pill"
                (click)="p.pick($event)"
                [attr.aria-pressed]="p.on"
                style="background: {{ p.bg }}; border-color: {{ p.bd }}; color: {{ p.fg }}"
              >
                {{ p.label }}<span style="font-weight: 600">{{ p.n }}</span>
              </button>
            }
          </div>

          @if (vm().noSecs) {
            <div class="card" style="padding: 44px 24px; text-align: center">
              <h2 style="margin: 0; font-size: 17px; font-weight: 600">Add your first section</h2>
              <p style="margin: 8px auto 18px; max-width: 400px; line-height: 1.55; color: #3e434a">
                Sections group fields everywhere: in the workbench, in the editor and in the results.
              </p>
              <button type="button" class="b pri" (click)="vm().addSec($event)">
                <app-icon name="folder-plus" [size]="17"></app-icon>Add section
              </button>
            </div>
          }

          <div class="card" style="overflow: hidden; display: {{ vm().listCss }}">
            <div class="scroll">
              <div style="min-width: 640px">
                @for (z of vm().secs; track $index) {
                  <div style="border-bottom: 1px solid #e4e4df">
                    <button type="button" class="sech" (click)="z.toggle($event)" [attr.aria-expanded]="z.exp">
                      <span style="display: flex; color: #5B6068; transform: rotate({{ z.turn }})"
                        ><app-icon name="chevron-right" [size]="17"></app-icon></span
                      ><span style="font-weight: 600">{{ z.name }}</span
                      ><span style="color: #5b6068">{{ z.n }}</span>
                    </button>

                    @if (z.open) {
                      @for (f of z.rows; track $index) {
                        <button type="button" class="fr" (click)="f.pick($event)" [attr.aria-pressed]="f.on" style="background: {{ f.bg }}">
                          <span style="font-weight: 600"
                            >{{ f.name }}
                            @if (f.flag) {
                              <span style="display: block; font-size: 12.5px; font-weight: 500; color: {{ f.ffg }}">{{ f.flag }}</span>
                            }</span
                          ><span style="line-height: 1.45; color: #3e434a">{{ f.hint }}</span
                          ><span>{{ f.type }}</span
                          ><span style="color: #5b6068">{{ f.req }}</span>
                        </button>
                      }

                      @if (z.bare) {
                        <p style="margin: 0; padding: 14px 18px 16px 45px; border-top: 1px solid #f1f1ed; color: #5b6068">
                          No fields yet. Use Add field to put the first one here.
                        </p>
                      }
                    }
                  </div>
                }
              </div>
            </div>
          </div>
        }

        @if (vm().isTypes) {
          <div class="card scroll">
            <table class="g" style="min-width: 640px">
              <thead>
                <tr>
                  <th scope="col" style="width: 27%">Document type</th>
                  <th scope="col" style="width: 53%">How to recognize it</th>
                  <th scope="col" style="width: 20%">Used by</th>
                </tr>
              </thead>
              <tbody>
                @for (d of vm().types; track $index) {
                  <tr>
                    <th scope="row" style="background: {{ d.bg }}">
                      <button type="button" class="lk" (click)="d.pick($event)" style="font-weight: 600">{{ d.name }}</button>
                    </th>
                    <td style="line-height: 1.45; color: #3E434A; background: {{ d.bg }}">{{ d.hint }}</td>
                    <td style="background: {{ d.bg }}">{{ d.n }}</td>
                  </tr>
                }
              </tbody>
            </table>
          </div>
        }
      </div>

      <aside class="card" aria-label="Details" style="flex: 2 1 330px; min-width: 0; padding: 18px 20px 20px">
        @if (vm().noneOpen) {
          <h2 class="h2">Choose a {{ vm().thing }} to edit it</h2>
          <p style="margin: 6px 0 0; line-height: 1.55; color: #3e434a">{{ vm().tip }}</p>
        }

        @if (vm().form) {
          <div style="display: flex; align-items: center">
            <h2 style="flex: 1; margin: 0; font-size: 17px; font-weight: 600">{{ vm().e.head }}</h2>
            <button type="button" class="ib" (click)="vm().cancel($event)" aria-label="Close">
              <app-icon name="x" [size]="17" color="#3E434A"></app-icon>
            </button>
          </div>
          <label class="lb"
            >{{ vm().e.nameLabel }}<input class="in" [value]="vm().e.name" (input)="vm().e.onName($event)" [placeholder]="vm().e.ph"
          /></label>

          @if (vm().e.isField) {
            <label class="lb"
              >Section<select class="in" (change)="vm().e.onSec($event)">
                @for (o of vm().e.secs; track $index) {
                  <option [value]="o.v" [selected]="o.sel">{{ o.v }}</option>
                }
              </select></label
            >
          }

          @if (vm().e.hasHint) {
            <label class="lb"
              >{{ vm().e.hintLabel
              }}<textarea
                class="in"
                rows="4"
                [value]="vm().e.hint"
                (input)="vm().e.onHint($event)"
                style="height: auto; padding: 9px 12px; line-height: 1.5; resize: vertical"
              ></textarea>
            </label>
          }

          @if (vm().e.isField) {
            <div style="display: flex; gap: 12px; flex-wrap: wrap">
              <label class="lb" style="flex: 1 1 130px"
                >Type<select class="in" (change)="vm().e.onType($event)">
                  @for (o of vm().e.types; track $index) {
                    <option [value]="o.v" [selected]="o.sel">{{ o.v }}</option>
                  }
                </select></label
              ><label class="lb" style="flex: 1 1 150px"
                >Counts as right when<select class="in" (change)="vm().e.onRule($event)" style="border-color: {{ vm().e.ruleBd }}">
                  @for (o of vm().e.rules; track $index) {
                    <option [value]="o.v" [selected]="o.sel">{{ o.l }}</option>
                  }
                </select></label
              >
            </div>
            <div class="lb">Documents to trust, in order</div>

            @for (d of vm().e.src; track $index) {
              <div
                style="
                  display: flex;
                  align-items: center;
                  gap: 6px;
                  margin-top: 6px;
                  padding: 3px 4px 3px 12px;
                  border: 1px solid #e4e4df;
                  border-radius: 9px;
                "
              >
                <span style="width: 18px; font-weight: 600; color: #5b6068">{{ d.n }}</span
                ><span style="flex: 1">{{ d.name }}</span
                ><button type="button" class="ib" (click)="d.up($event)" [attr.aria-label]="d.upLabel">
                  <app-icon name="arrow-up" [size]="16" color="#3E434A"></app-icon></button
                ><button type="button" class="ib" (click)="d.cut($event)" [attr.aria-label]="d.cutLabel">
                  <app-icon name="x" [size]="16" color="#3E434A"></app-icon>
                </button>
              </div>
            }

            <select class="in" aria-label="Add a document" (change)="vm().e.onSrc($event)" style="margin-top: 6px">
              @for (o of vm().e.more; track $index) {
                <option [value]="o.v" [selected]="o.sel">{{ o.l }}</option>
              }
            </select>
            <label style="display: flex; align-items: center; gap: 9px; margin-top: 14px; font-weight: 500"
              ><input
                type="checkbox"
                [checked]="vm().e.req"
                (change)="vm().e.onReq($event)"
                style="width: 17px; height: 17px; margin: 0; accent-color: #17191c"
              />Every submission must have it</label
            >
          }

          @if (vm().e.err) {
            <p role="alert" style="margin: 12px 0 0; color: #a12b2b">{{ vm().e.err }}</p>
          }

          <div style="display: flex; gap: 8px; margin-top: 18px">
            <button type="button" class="b pri" (click)="vm().save($event)"><app-icon name="save" [size]="17"></app-icon>Save</button
            ><button type="button" class="b" (click)="vm().cancel($event)">Cancel</button>
          </div>

          @if (vm().e.note) {
            <p style="margin: 12px 0 0; font-size: 13px; line-height: 1.5; color: #5b6068">{{ vm().e.note }}</p>
          }
        }
      </aside>
    </div>
  </main>
</div>
```

**Styles**

```css
.sech {
  display: flex;
  align-items: center;
  gap: 10px;
  width: 100%;
  box-sizing: border-box;
  padding: 13px 18px;
  border: none;
  background: #fafaf8;
  text-align: left;
  cursor: pointer;
}
.sech:hover {
  background: #f1f1ee;
}
.fr {
  display: grid;
  grid-template-columns: minmax(150px, 1.1fr) minmax(200px, 2.4fr) 92px 86px;
  gap: 4px 16px;
  align-items: center;
  width: 100%;
  box-sizing: border-box;
  padding: 11px 18px 11px 45px;
  border: none;
  border-top: 1px solid #f1f1ed;
  text-align: left;
  cursor: pointer;
}
.fr:hover {
  background: #fafaf8 !important;
}
.lb {
  display: block;
  margin-top: 14px;
  font-size: 13.5px;
  font-weight: 500;
}
.lb .in {
  margin-top: 6px;
  display: block;
}
```

**Logic**

```js
const EM = 'Broker email',
  A5 = 'ACORD 125 application',
  A7 = 'ACORD 127 auto',
  VS = 'Vehicle schedule',
  DL = 'Driver list',
  LR = 'Loss run',
  SU = 'Supplemental application';
const DOCT = [
  [EM, 'The covering email from the broker. Often gives the effective date, limits and contact.'],
  [A5, 'The commercial application, with applicant, agency and prior carrier blocks.'],
  [A7, 'The business auto section, with requested limits and vehicle and driver summaries.'],
  [VS, 'A list of power units and trailers, usually Excel, with VIN, year and garaging.'],
  [DL, 'Named drivers with license and hire date. May be a tab of the vehicle schedule.'],
  [LR, 'Claim history issued by a carrier, with a valuation date and incurred amounts.'],
  [SU, 'Extra questions from a carrier or broker. A second source for years in business and FEIN.'],
].map(([name, hint]) => ({ name, hint }));
const ONT = {
  producer_name: ['The agency or brokerage that sent the submission, not the individual agent.', 'Text', 'Same after formatting', [EM, A5], 1],
  producer_code: ['The agency code the carrier assigned, in the agency block of the ACORD 125.', 'Code', 'Exact match', [A5], 0],
  producer_email: ['Email of the person who sent the submission.', 'Email', 'Same after formatting', [EM, A5], 0],
  insured_name: ['Full legal name of the first named insured, with its suffix.', 'Text', 'Same after formatting', [A5, EM], 1],
  fein: ['Federal employer ID, 9 digits. Trust the signed page first.', 'Code', 'Exact match', [A5, SU], 1],
  mailing_address: ['Mailing address of the insured, not where vehicles are kept.', 'Address', 'Same after formatting', [A5], 1],
  years_in_business: ['Years in operation. Work it out from the start date if only that is given.', 'Number', '', [A5, SU], 0],
  legal_entity_type: ['Corporation, LLC, partnership, individual, joint venture or other.', 'Choice', 'Exact match', [A5], 1],
  proposed_effective_date: ['Requested start date of the policy, not the date signed.', 'Date', 'Same date', [EM, A5], 1],
  proposed_expiration_date: ['Requested end date, usually one year after the start.', 'Date', 'Same date', [A5], 1],
  incumbent_carrier: ['Current auto carrier, from prior coverage or the latest loss run.', 'Text', 'Same after formatting', [A5, LR], 0],
  requested_liability_limit: ['Combined single limit requested for auto liability.', 'Money', 'Within $1', [EM, A7], 1],
  vehicle_count: ['Power units on the schedule. Leave trailers out.', 'Number', 'Exact match', [VS, A7], 1],
  driver_count: ['Drivers listed across every driver list.', 'Number', '', [DL, A7], 1],
  loss_valuation_date: ['Valuation date on the most recent loss run.', 'Date', 'Same date', [LR], 1],
  total_incurred_losses: ['Paid plus reserve, across all policy years and every loss run.', 'Money', 'Within $1', [LR], 1],
  claim_count: ['All claims on every loss run, including those closed without payment.', 'Number', 'Exact match', [LR], 1],
};
const freshOnt = (draft) => ({
  ver: draft ? 0 : 1,
  secs: F.map((f) => f.sec).filter((v, i, a) => a.indexOf(v) === i),
  types: DOCT,
  fields: F.map((f) => {
    const a = ONT[f.code];
    return { code: f.code, label: f.label, sec: f.sec, hint: a[0], type: a[1], rule: a[2] || (draft ? '' : 'Exact match'), src: a[3], req: !!a[4] };
  }),
});
export class OntologyComponent extends View {
  init(props) {
    this.state = { toast: '', view: 'fields', sec: 'all', open: {}, e: null, err: '' };
  }
  edit(p, toast) {
    // the first edit after an approval starts a new draft; the approved version stays in use
    this.up((s) => {
      const o = s.o || freshOnt(s.ont === 'draft');
      return {
        o: { ...o, was: o.was || (o.ver ? { secs: o.secs, types: o.types, fields: o.fields } : null), ...p(o) },
        e: null,
        err: '',
        toast: toast || '',
      };
    });
  }
  diff(o) {
    if (!o.was) return [];
    const W = this.S,
      out = [],
      N = W.subs.length,
      sure = (c) => W.subs.filter((x) => x.vals[c] === 'ok').length;
    o.fields.forEach((f) => {
      const w = o.was.fields.find((y) => y.code === f.code);
      if (!w) {
        out.push({ name: f.label, what: 'new field', effect: N ? 'Every submission will need a value for it.' : 'New submissions will ask for it.' });
        return;
      }
      const d = [
        w.label !== f.label && 'renamed',
        w.sec !== f.sec && 'moved to ' + f.sec,
        w.hint !== f.hint && 'new description',
        w.type !== f.type && 'type is now ' + f.type.toLowerCase(),
        w.rule !== f.rule && 'new rule for a right answer',
        w.src.join() !== f.src.join() && 'new document order',
        w.req !== f.req && (f.req ? 'now required' : 'now optional'),
      ].filter(Boolean);
      const redo = w.type !== f.type || w.rule !== f.rule || w.src.join() !== f.src.join(),
        n = sure(f.code);
      if (d.length)
        out.push({
          name: f.label,
          code: f.code,
          redo: redo && n > 0,
          what: d.join(', '),
          effect:
            redo && n
              ? plural(n, 'confirmed value') + ' will be marked for another check.'
              : w.hint !== f.hint
                ? 'Confirmed values stay. The next optimization starts from the new description.'
                : 'Nothing already entered changes.',
        });
    });
    o.secs
      .filter((z) => o.was.secs.indexOf(z) < 0)
      .forEach((z) => out.push({ name: z, what: 'new section', effect: 'It appears in every submission once it has a field.' }));
    o.types.forEach((d) => {
      const w = o.was.types.find((y) => y.name === d.name);
      if (!w || w.hint !== d.hint)
        out.push({ name: d.name, what: w ? 'new way to recognize it' : 'new document type', effect: 'Used for documents added from now on.' });
    });
    return out;
  }
  renderVals() {
    const s = this.S,
      o = s.o || freshOnt(s.ont === 'draft'),
      first = !o.ver,
      ch = this.diff(o),
      draft2 = ch.length > 0,
      gaps = o.fields.filter((f) => !f.rule),
      fld = s.view === 'fields',
      e = s.e,
      set = (p) => this.up({ e: { ...s.e, ...p }, err: '' }),
      nV = 'version ' + (o.ver + 1);
    const opt = (list, cur) => list.map((v) => ({ v: v, sel: v === cur })),
      secs = o.secs.filter((z) => s.sec === 'all' || z === s.sec),
      chCodes = ch.map((c) => c.code);
    const known = o.types
        .map((d) => d.name)
        .concat(DOCT.map((d) => d.name))
        .filter((v, i, a) => a.indexOf(v) === i),
      free = e && e.kind === 'field' ? known.filter((d) => e.src.indexOf(d) < 0) : [];
    return {
      toast: s.toast,
      noToast: () => this.up({ toast: '' }),
      go2: !first && !draft2 && (!s.subs.length || (!!s.pre && !s.subs.some((x) => x.st === 'done' || x.st === 'review' || x.st === 'running'))),
      go2Text:
        'The ontology is approved. ' +
        (s.subs.length
          ? plural(s.subs.length, 'submission') + ' with values filled in ' + (s.subs.length === 1 ? 'is' : 'are') + ' ready in the workbench.'
          : 'Submissions come next.'),
      toBench: this.nav('workbench'),
      tag: first ? 'Draft, not approved' : draft2 ? 'Version ' + o.ver + ' in use, ' + nV + ' draft' : 'Version ' + o.ver + ', approved',
      tagBg: first || draft2 ? '#FBEFD6' : '#E5F2E8',
      tagFg: first || draft2 ? '#7A4E00' : '#22663A',
      lead:
        first && s.pre
          ? 'Filled in from your vendor\u2019s files. Add or edit what you need, then approve it to open the workbench.'
          : !o.fields.length
            ? 'Start with a section, such as Producer or Insured. Then add document types and the fields to read from them.'
            : first
              ? 'Check what you want to extract, then approve it. Approving opens the workbench for submissions.'
              : 'What the agents extract from every submission. Your edits go into a new draft, so nothing in use changes until you approve it.',
      canApprove: (first || draft2) && o.fields.length > 0,
      apCls: gaps.length ? 'off' : 'pri',
      apLabel: first ? 'Approve ontology' : 'Approve ' + nV,
      editing2: draft2,
      chHead: plural(ch.length, 'change') + ' in ' + nV,
      changes: ch.map((c) => ({ name: c.name, what: c.what, effect: c.effect })),
      gap: gaps.length
        ? gaps.map((f) => f.label).join(' and ') +
          (gaps.length === 1 ? ' doesn\u2019t' : ' don\u2019t') +
          ' say when an answer counts as right. Set that before you approve.'
        : '',
      fixGap: () => this.edit((x) => ({ fields: x.fields.map((f) => (f.rule ? f : { ...f, rule: 'Exact match' })) })),
      discard: () => this.up({ o: { ver: o.ver, ...o.was }, e: null, toast: 'Draft discarded. Version ' + o.ver + ' is unchanged.' }),
      approve: () => {
        if (gaps.length) return;
        const redo = ch.filter((c) => c.redo).map((c) => c.code);
        this.up((z) => ({
          ont: 'v1',
          o: { ver: o.ver + 1, secs: o.secs, types: o.types, fields: o.fields },
          e: null,
          toast: first
            ? ''
            : 'Version ' + (o.ver + 1) + ' is approved and in use.' + (redo.length ? ' Affected submissions are marked for another check.' : ''),
          subs: redo.length
            ? z.subs.map((x) => {
                const hit = redo.filter((c) => x.vals[c] === 'ok');
                return hit.length
                  ? {
                      ...x,
                      vals: {
                        ...x.vals,
                        ...hit.reduce((m, c) => {
                          m[c] = 'has';
                          return m;
                        }, {}),
                      },
                      st: x.st === 'done' ? 'changed' : x.st,
                    }
                  : x;
              })
            : z.subs,
          opt: redo.length
            ? redo.reduce(
                (m, c) => {
                  m[c] = { ...m[c], st: 'locked' };
                  return m;
                },
                { ...z.opt },
              )
            : z.opt,
        }));
      },
      views: [
        ['fields', 'Fields', o.fields.length],
        ['types', 'Document types', o.types.length],
      ].map(([k, label, n]) => {
        const on = s.view === k;
        return {
          label: label,
          n: n,
          on: on ? 'true' : 'false',
          bg: on ? '#FFFFFF' : 'transparent',
          sh: on ? '0 1px 3px rgba(23,25,28,.16)' : 'none',
          fg: on ? '#17191C' : '#3E434A',
          pick: () => this.up({ view: k, e: null, err: '' }),
        };
      }),
      isFields: fld,
      isTypes: !fld,
      addLabel: fld ? 'Add field' : 'Add document type',
      add: () =>
        this.up({
          err: '',
          e:
            fld && !o.secs.length
              ? { kind: 'sec', label: '' }
              : fld
                ? {
                    kind: 'field',
                    label: '',
                    sec: s.sec === 'all' ? o.secs[0] : s.sec,
                    hint: '',
                    type: 'Text',
                    rule: 'Same after formatting',
                    src: [],
                    req: true,
                  }
                : { kind: 'type', label: '', hint: '' },
        }),
      addSec: () => this.up({ err: '', e: { kind: 'sec', label: '' } }),
      pills: [this.pill('All', o.fields.length, s.sec === 'all', () => this.up({ sec: 'all' }))].concat(
        o.secs.map((z) =>
          this.pill(z, o.fields.filter((f) => f.sec === z).length, s.sec === z, () => this.up({ sec: z, open: { ...s.open, [z]: true } })),
        ),
      ),
      secs: secs.map((z) => {
        const fs = o.fields.filter((f) => f.sec === z),
          open = s.open[z] !== false;
        return {
          name: z,
          n: fs.length,
          open: open,
          bare: !fs.length,
          exp: open ? 'true' : 'false',
          turn: open ? '90deg' : '0deg',
          toggle: () => this.up({ open: { ...s.open, [z]: !open } }),
          rows: fs.map((f) => {
            const on = e && e.code === f.code;
            return {
              name: f.label,
              hint: f.hint,
              type: f.type,
              req: f.req ? 'Required' : 'Optional',
              flag: !f.rule
                ? 'Needs a rule'
                : chCodes.indexOf(f.code) >= 0 || (o.was && !o.was.fields.some((y) => y.code === f.code))
                  ? 'Changed'
                  : '',
              ffg: !f.rule ? '#7A4E00' : '#164A84',
              on: on ? 'true' : 'false',
              bg: on ? '#F1F5FB' : '#FFFFFF',
              pick: () => this.up({ e: { kind: 'field', ...f }, err: '' }),
            };
          }),
        };
      }),
      types: o.types.map((d) => {
        const n = o.fields.filter((f) => f.src.indexOf(d.name) >= 0).length;
        return {
          name: d.name,
          hint: d.hint,
          n: plural(n, 'field'),
          bg: e && e.was === d.name ? '#F1F5FB' : '#FFFFFF',
          pick: () => this.up({ e: { kind: 'type', was: d.name, label: d.name, hint: d.hint }, err: '' }),
        };
      }),
      noSecs: !o.secs.length,
      listCss: o.secs.length ? 'block' : 'none',
      noneOpen: !e,
      form: !!e,
      thing: fld ? 'field' : 'document type',
      tip: fld
        ? 'Write descriptions the way you would explain them to a new underwriter. Each one becomes the field\u2019s first prompt.'
        : 'Agents use the description to classify each document when a submission is added.',
      cancel: () => this.up({ e: null, err: '' }),
      e: e
        ? {
            head: {
              field: e.code ? 'Edit ' + lower(e.label || 'field') : 'New field',
              type: e.was ? 'Edit document type' : 'New document type',
              sec: 'New section',
            }[e.kind],
            nameLabel: { field: 'Field name', type: 'Document type', sec: 'Section name' }[e.kind],
            ph: { field: 'For example, garaging ZIP code', type: 'For example, driver MVR report', sec: 'For example, safety program' }[e.kind],
            name: e.label,
            onName: (v) => set({ label: v.target.value }),
            isField: e.kind === 'field',
            hasHint: e.kind !== 'sec',
            hintLabel: e.kind === 'field' ? 'Description' : 'How to recognize it',
            hint: e.hint || '',
            onHint: (v) => set({ hint: v.target.value }),
            secs: opt(o.secs, e.sec),
            onSec: (v) => set({ sec: v.target.value }),
            types: opt(['Text', 'Number', 'Money', 'Date', 'Code', 'Choice', 'Address', 'Email'], e.type),
            onType: (v) => set({ type: v.target.value }),
            ruleBd: e.kind === 'field' && !e.rule ? '#E9A93A' : '#D4D4CE',
            rules: (e.rule ? [] : [{ v: '', l: 'Choose a rule', sel: true }]).concat(
              ['Exact match', 'Same after formatting', 'Same date', 'Within $1'].map((v) => ({ v: v, l: v, sel: v === e.rule })),
            ),
            onRule: (v) => set({ rule: v.target.value }),
            src: (e.src || []).map((d, i) => ({
              n: i + 1,
              name: d,
              upLabel: 'Move ' + d + ' up',
              cutLabel: 'Remove ' + d,
              up: () => {
                if (!i) return;
                const a = e.src.slice();
                a.splice(i - 1, 0, a.splice(i, 1)[0]);
                set({ src: a });
              },
              cut: () => set({ src: e.src.filter((y) => y !== d) }),
            })),
            more: [{ v: '', l: free.length ? 'Add a document' : 'All documents added', sel: true }].concat(
              free.map((d) => ({ v: d, l: d, sel: false })),
            ),
            onSrc: (v) => {
              const d = v.target.value;
              v.target.selectedIndex = 0;
              if (d) set({ src: e.src.concat([d]) });
            },
            req: !!e.req,
            onReq: (v) => set({ req: v.target.checked }),
            err: s.err,
            note: first ? '' : 'Saving adds this to ' + nV + '. Version ' + o.ver + ' stays in use until you approve.',
          }
        : { secs: [], types: [], rules: [], src: [], more: [] },
      save: () => {
        const name = (e.label || '').trim();
        if (!name) {
          this.up({ err: 'Give it a name.' });
          return;
        }
        if (e.kind !== 'sec' && !(e.hint || '').trim()) {
          this.up({ err: 'Add a short description. The agents rely on it.' });
          return;
        }
        if (e.kind === 'sec') {
          if (o.secs.some((z) => z.toLowerCase() === name.toLowerCase())) {
            this.up({ err: 'There is already a section with this name.' });
            return;
          }
          this.edit((x) => ({ secs: x.secs.concat([name]) }), 'Section added. Give it its first field next.');
          return;
        }
        if (e.kind === 'type') {
          this.edit((x) => ({
            types: e.was ? x.types.map((d) => (d.name === e.was ? { name: name, hint: e.hint } : d)) : x.types.concat([{ name: name, hint: e.hint }]),
            fields: e.was && e.was !== name ? x.fields.map((f) => ({ ...f, src: f.src.map((d) => (d === e.was ? name : d)) })) : x.fields,
          }));
          return;
        }
        if (!e.src.length) {
          this.up({ err: 'Choose at least one document to read it from.' });
          return;
        }
        const f = {
          code: e.code || name.toLowerCase().replace(/[^a-z0-9]+/g, '_'),
          label: name,
          sec: e.sec,
          hint: e.hint.trim(),
          type: e.type,
          rule: e.rule,
          src: e.src,
          req: !!e.req,
        };
        if (!e.code && o.fields.some((y) => y.code === f.code)) {
          this.up({ err: 'There is already a field with this name.' });
          return;
        }
        this.edit((x) => ({
          types: x.types.concat(DOCT.filter((d) => e.src.indexOf(d.name) >= 0 && !x.types.some((y) => y.name === d.name))),
          fields: e.code ? x.fields.map((y) => (y.code === e.code ? f : y)) : x.fields.concat([f]),
        })); // a standard document type is added with the first field that reads it
      },
    };
  }
}
```

### E6. WorkbenchComponent

Selector `app-workbench`. The grid, by submission and by field, and the work tab. Uses AddSubmissionsComponent, EditGroundTruthComponent, ReviewValuesComponent, OptimizeRunComponent. Imports from the base class, icons, data.ts, view.ts.

Gets in `props`: `world`, `put`, `go`, `start`, `register`, `toTop`, `top`.

**Template**

```html
<div style="background: #f6f6f3; font-family: Inter, system-ui, sans-serif; color: #17191c; font-size: 14px; font-variant-numeric: tabular-nums">
  @if (vm().hasTask) {
    <div aria-label="Open work" style="display: flex; align-items: flex-end; gap: 4px; height: 42px; padding: 0 24px; background: #e4e4de">
      <button
        type="button"
        (click)="vm().home($event)"
        [attr.aria-pressed]="vm().homeOn"
        style="display: flex; align-items: center; gap: 8px; height: 34px; padding: 0 14px; border: none; border-radius: 9px 9px 0 0; background: {{
          vm().homeBg
        }}; font-size: 13.5px; font-weight: 500; cursor: pointer; white-space: nowrap"
      >
        <app-icon name="table-properties" [size]="15" color="#164A84"></app-icon>{{ vm().homeName }}
      </button>

      @for (t of vm().tabs; track $index) {
        @if (t.open) {
          <span style="display: flex; align-items: center; height: 34px; padding-right: 6px; border-radius: 9px 9px 0 0; background: {{ t.bg }}"
            ><button
              type="button"
              (click)="t.show($event)"
              style="
                display: flex;
                align-items: center;
                gap: 8px;
                height: 34px;
                padding: 0 6px 0 14px;
                border: none;
                background: transparent;
                font-size: 13.5px;
                font-weight: 500;
                cursor: pointer;
                white-space: nowrap;
              "
            >
              <svg
                width="15"
                height="15"
                viewBox="0 0 24 24"
                fill="none"
                stroke="#164A84"
                stroke-width="2"
                stroke-linecap="round"
                stroke-linejoin="round"
                aria-hidden="true"
              >
                <path [attr.d]="t.icon"></path></svg
              >{{ t.title }}</button
            ><button
              type="button"
              class="ib"
              (click)="t.close($event)"
              [attr.aria-label]="t.closeLabel"
              style="width: 24px; height: 24px; border-radius: 6px"
            >
              <app-icon name="x" [size]="14" color="#3E434A"></app-icon></button
          ></span>
        }
      }
    </div>
  }

  <div style="display: {{ vm().gridCss }}">
    <main style="padding: 22px 26px 36px; box-sizing: border-box">
      <div style="display: flex; align-items: center; gap: 12px 18px; flex-wrap: wrap">
        <h1 style="margin: 0; font-size: 24px; font-weight: 600; letter-spacing: -0.02em">Submission workbench</h1>
        <div role="group" aria-label="View" style="display: flex; padding: 3px; border-radius: 11px; background: #e9e9e4">
          @for (v of vm().views; track $index) {
            <button
              type="button"
              (click)="v.pick($event)"
              [attr.aria-pressed]="v.on"
              style="display: flex; align-items: center; gap: 8px; height: 34px; padding: 0 14px; border: none; border-radius: 8px; background: {{
                v.bg
              }}; box-shadow: {{ v.sh }}; font-size: 14px; font-weight: 600; color: {{ v.fg }}; cursor: pointer"
            >
              <svg
                width="16"
                height="16"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
                stroke-linecap="round"
                stroke-linejoin="round"
                aria-hidden="true"
              >
                <path [attr.d]="v.icon"></path></svg
              >{{ v.label }}<span style="font-weight: 500; color: #5b6068">{{ v.n }}</span>
            </button>
          }
        </div>
        <span style="flex: 1"></span>
        <label
          style="
            display: flex;
            align-items: center;
            gap: 8px;
            height: 40px;
            padding: 0 12px;
            border: 1px solid #d4d4ce;
            border-radius: 9px;
            background: #ffffff;
          "
          ><app-icon name="search" [size]="16" color="#5B6068"></app-icon
          ><input
            type="search"
            [value]="vm().q"
            (input)="vm().onQ($event)"
            [attr.aria-label]="vm().qLabel"
            [placeholder]="vm().qLabel"
            style="border: none; outline: none; background: transparent; width: 170px; font-size: 14px"
        /></label>

        @if (vm().canAdd) {
          <button type="button" class="b pri" (click)="vm().toggleAdd($event)"><app-icon name="plus" [size]="17"></app-icon>Add submissions</button>
        }
      </div>

      @if (vm().hasToast) {
        <div
          role="status"
          style="
            display: flex;
            align-items: center;
            gap: 10px;
            flex-wrap: wrap;
            margin-top: 16px;
            padding: 9px 10px 9px 14px;
            border-radius: 10px;
            background: #17191c;
            color: #ffffff;
          "
        >
          <span style="flex: 1 1 260px">{{ vm().toast.text }}</span>

          @if (vm().toast.act) {
            <button type="button" class="b sm" (click)="vm().toast.go($event)">{{ vm().toast.act }}</button>
          }

          <button type="button" class="ib" (click)="vm().toast.x($event)" aria-label="Dismiss" style="color: #ffffff; background: transparent">
            <app-icon name="x" [size]="16" color="#FFFFFF"></app-icon>
          </button>
        </div>
      }

      @if (vm().hasNudge) {
        <div
          style="
            display: flex;
            align-items: center;
            gap: 10px;
            flex-wrap: wrap;
            margin-top: 16px;
            padding: 10px 12px 10px 14px;
            border-radius: 10px;
            background: #e6effa;
            color: #123d6e;
          "
        >
          <span style="flex: none; display: flex"
            ><svg
              width="18"
              height="18"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="2"
              stroke-linecap="round"
              stroke-linejoin="round"
              aria-hidden="true"
            >
              <path [attr.d]="vm().nudge.icon"></path></svg></span
          ><span style="flex: 1 1 300px">{{ vm().nudge.text }}</span
          ><button type="button" class="b sm" (click)="vm().nudge.go($event)">{{ vm().nudge.act }}</button>
        </div>
      }

      @if (vm().blank) {
        <div class="card" style="margin-top: 20px; padding: 56px 24px; text-align: center">
          @if (vm().draftOnt) {
            <h2 style="margin: 0; font-size: 19px; font-weight: 600">Approve the ontology first</h2>
            <p style="margin: 8px auto 20px; max-width: 460px; line-height: 1.55; color: #3e434a">
              It decides which document types and fields every submission needs. {{ vm().waiting }}
            </p>
            <button type="button" class="b pri" (click)="vm().toOnt($event)">Go to the ontology</button>
          }

          @if (vm().readyOnt) {
            <h2 style="margin: 0; font-size: 19px; font-weight: 600">Add your first submissions</h2>
            <p style="margin: 8px auto 20px; max-width: 460px; line-height: 1.55; color: #3e434a">
              Drop up to 10 emails at a time. Each one becomes a row that tells you what to do next.
            </p>
            <button type="button" class="b pri" (click)="vm().toggleAdd($event)"><app-icon name="plus" [size]="17"></app-icon>Add submissions</button>
          }
        </div>
      }

      @if (vm().notBlank) {
        <div role="group" aria-label="Filter by next action" style="display: flex; gap: 8px; flex-wrap: wrap; margin: 16px 0 12px">
          @for (p of vm().pills; track $index) {
            <button
              type="button"
              class="pill"
              (click)="p.pick($event)"
              [attr.aria-pressed]="p.on"
              style="background: {{ p.bg }}; border-color: {{ p.bd }}; color: {{ p.fg }}"
            >
              @if (p.icon) {
                <svg
                  width="15"
                  height="15"
                  viewBox="0 0 24 24"
                  fill="none"
                  [attr.stroke]="p.ink"
                  stroke-width="2.1"
                  stroke-linecap="round"
                  stroke-linejoin="round"
                  aria-hidden="true"
                >
                  <path [attr.d]="p.icon"></path>
                </svg>
              }
              {{ p.label }}<span style="font-weight: 600; color: {{ p.nFg }}">{{ p.n }}</span>
            </button>
          }
        </div>

        <div class="card scroll">
          @if (vm().bySub) {
            <table class="g">
              <thead>
                <tr>
                  <th scope="col" style="width: 3%; padding-left: 16px">
                    <span style="position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%)">Select</span>
                  </th>
                  <th scope="col" style="width: 14%">Submission</th>
                  <th scope="col" style="width: 12%">Milestone</th>
                  <th scope="col" style="width: 14%">Ground truth source</th>
                  <th scope="col" style="width: 15%">Status</th>
                  <th scope="col" style="width: 22%">Fields that need you</th>
                  <th scope="col" style="width: 16%">Next action</th>
                  <th scope="col" style="width: 4%"><br /></th>
                </tr>
              </thead>
              <tbody>
                @for (r of vm().rows; track $index) {
                  <tr>
                    <td style="padding-left: 16px; background: {{ r.bg }}">
                      @if (r.canSel) {
                        <input
                          type="checkbox"
                          [checked]="r.sel"
                          (change)="r.toggle($event)"
                          [attr.aria-label]="r.selLabel"
                          style="width: 17px; height: 17px; margin: 0; accent-color: #17191c; display: block"
                        />
                      }
                    </td>
                    <th
                      scope="row"
                      style="font-size: 14px; color: #17191C; border-bottom-color: #F1F1ED; background: {{ r.bg }}; white-space: normal"
                    >
                      <span style="display: block; font-weight: 600">{{ r.name }}</span
                      ><span style="display: block; font-size: 13px; font-weight: 400; color: #5b6068; margin-top: 2px">{{ r.sub }}</span>
                    </th>
                    <td style="background: {{ r.bg }}">
                      @if (r.msGo) {
                        <button type="button" class="ml" (click)="r.msGo($event)" [title]="r.msTip">{{ r.ms }}</button>
                      }

                      @if (r.msFlat) {
                        <span style="display: block; font-weight: 500">{{ r.ms }}</span>
                      }
                      <span
                        style="display: inline-flex; align-items: center; gap: 5px; margin-top: 2px; font-size: 12.5px; font-weight: 500; color: {{
                          r.msFg
                        }}"
                        ><svg
                          width="14"
                          height="14"
                          viewBox="0 0 24 24"
                          fill="none"
                          stroke="currentColor"
                          stroke-width="2.4"
                          stroke-linecap="round"
                          stroke-linejoin="round"
                          aria-hidden="true"
                        >
                          <path [attr.d]="r.msIcon"></path></svg
                        >{{ r.msSay }}</span
                      >
                    </td>
                    <td style="background: {{ r.bg }}">
                      <span style="display: flex; gap: 8px; color: {{ r.gtFg }}"
                        ><svg
                          width="17"
                          height="17"
                          viewBox="0 0 24 24"
                          fill="none"
                          stroke="currentColor"
                          stroke-width="2.1"
                          stroke-linecap="round"
                          stroke-linejoin="round"
                          aria-hidden="true"
                          style="flex: none; margin-top: 1px"
                        >
                          <path [attr.d]="r.gtIcon"></path></svg
                        ><span
                          ><span style="display: block; font-weight: 500; color: #17191c">{{ r.gt }}</span
                          ><span style="display: block; font-size: 12.5px; margin-top: 1px; font-weight: {{ r.gtFw }}">{{ r.gt2 }}</span></span
                        ></span
                      >
                    </td>
                    <td style="background: {{ r.bg }}">
                      <span style="display: flex; gap: 8px; color: {{ r.stFg }}"
                        ><svg
                          class="{{ r.stCls }}"
                          width="17"
                          height="17"
                          viewBox="0 0 24 24"
                          fill="none"
                          stroke="currentColor"
                          stroke-width="2.1"
                          stroke-linecap="round"
                          stroke-linejoin="round"
                          aria-hidden="true"
                          style="flex: none; margin-top: 1px"
                        >
                          <path [attr.d]="r.stIcon"></path></svg
                        ><span
                          ><span style="display: block; font-weight: 500">{{ r.st }}</span
                          ><span style="display: block; font-size: 12.5px; color: #5b6068; margin-top: 1px">{{ r.st2 }}</span></span
                        ></span
                      >
                    </td>
                    <td style="background: {{ r.bg }}">
                      <span style="display: flex; gap: 6px; flex-wrap: wrap">
                        @for (q of r.chips; track $index) {
                          <button type="button" class="ch" (click)="q.go($event)" [title]="q.tip" [attr.aria-label]="q.tip">
                            <span style="display: flex; color: {{ q.fg }}"
                              ><svg
                                width="15"
                                height="15"
                                viewBox="0 0 24 24"
                                fill="none"
                                stroke="currentColor"
                                stroke-width="2.2"
                                stroke-linecap="round"
                                stroke-linejoin="round"
                                aria-hidden="true"
                              >
                                <path [attr.d]="q.icon"></path></svg></span
                            >{{ q.name }}
                          </button>
                        }

                        @if (r.moreN) {
                          <button type="button" class="ch" (click)="r.go($event)" style="color: #3e434a">{{ r.moreN }}</button>
                        }

                        @if (r.calm) {
                          <span style="color: #5b6068">None</span>
                        }
                      </span>
                    </td>
                    <td style="background: {{ r.bg }}">
                      @if (r.act) {
                        <button type="button" class="go {{ r.actCls }}" (click)="r.go($event)" [title]="r.actTip">
                          <span class="t" style="background: {{ r.tile }}; color: {{ r.ink }}"
                            ><svg
                              width="17"
                              height="17"
                              viewBox="0 0 24 24"
                              fill="none"
                              stroke="currentColor"
                              stroke-width="2"
                              stroke-linecap="round"
                              stroke-linejoin="round"
                              aria-hidden="true"
                            >
                              <path [attr.d]="r.actIcon"></path></svg></span
                          >{{ r.act }}
                        </button>
                      }

                      @if (r.noAct) {
                        <span style="padding-left: 12px; font-size: 13.5px; color: #5b6068">{{ r.noAct }}</span>
                      }
                    </td>
                    <td style="background: {{ r.bg }}; position: relative; padding-left: 0">
                      <button type="button" class="ib" (click)="r.menu($event)" [attr.aria-label]="r.menuLabel" [attr.aria-expanded]="r.menuExp">
                        <app-icon name="ellipsis" [size]="18" color="#3E434A"></app-icon>
                      </button>

                      @if (r.menuOn) {
                        <div
                          style="
                            position: absolute;
                            right: 12px;
                            top: 50px;
                            z-index: 20;
                            min-width: 210px;
                            padding: 5px 0;
                            background: #ffffff;
                            border: 1px solid #d4d4ce;
                            border-radius: 11px;
                            box-shadow: 0 8px 24px rgba(23, 25, 28, 0.14);
                          "
                        >
                          @for (m of r.items; track $index) {
                            <button type="button" class="mi" (click)="m.go($event)" style="color: {{ m.fg }}">
                              <svg
                                width="16"
                                height="16"
                                viewBox="0 0 24 24"
                                fill="none"
                                stroke="currentColor"
                                stroke-width="2"
                                stroke-linecap="round"
                                stroke-linejoin="round"
                                aria-hidden="true"
                              >
                                <path [attr.d]="m.icon"></path></svg
                              >{{ m.label }}
                            </button>
                          }
                        </div>
                      }
                    </td>
                  </tr>
                }
              </tbody>
            </table>
          }

          @if (vm().byField) {
            <table class="g">
              <thead>
                <tr>
                  <th scope="col" style="width: 3%; padding-left: 16px">
                    <span style="position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%)">Select</span>
                  </th>
                  <th scope="col" style="width: 14%">Field</th>
                  <th scope="col" style="width: 14%">Milestone</th>
                  <th scope="col" style="width: 17%">Status</th>
                  <th scope="col" style="width: 24%">Submissions that need you</th>
                  <th scope="col" style="width: 11%">Prompt right on</th>
                  <th scope="col" style="width: 17%">Next action</th>
                </tr>
              </thead>
              <tbody>
                @for (r of vm().frows; track $index) {
                  <tr>
                    <td style="padding-left: 16px; background: {{ r.bg }}">
                      @if (r.canSel) {
                        <input
                          type="checkbox"
                          [checked]="r.sel"
                          (change)="r.toggle($event)"
                          [attr.aria-label]="r.selLabel"
                          style="width: 17px; height: 17px; margin: 0; accent-color: #17191c; display: block"
                        />
                      }
                    </td>
                    <th
                      scope="row"
                      style="font-size: 14px; color: #17191C; border-bottom-color: #F1F1ED; background: {{ r.bg }}; white-space: normal"
                    >
                      <span style="display: block; font-weight: 600">{{ r.name }}</span
                      ><span style="display: block; font-size: 13px; font-weight: 400; color: #5b6068; margin-top: 2px">{{ r.sec }}</span>
                    </th>
                    <td style="background: {{ r.bg }}">
                      @if (r.msGo) {
                        <button type="button" class="ml" (click)="r.msGo($event)" [title]="r.msTip">{{ r.ms }}</button>
                      }

                      @if (r.msFlat) {
                        <span style="display: block; font-weight: 500">{{ r.ms }}</span>
                      }
                      <span
                        style="display: inline-flex; align-items: center; gap: 5px; margin-top: 2px; font-size: 12.5px; font-weight: 500; color: {{
                          r.msFg
                        }}"
                        ><svg
                          width="14"
                          height="14"
                          viewBox="0 0 24 24"
                          fill="none"
                          stroke="currentColor"
                          stroke-width="2.4"
                          stroke-linecap="round"
                          stroke-linejoin="round"
                          aria-hidden="true"
                        >
                          <path [attr.d]="r.msIcon"></path></svg
                        >{{ r.msSay }}</span
                      >
                    </td>
                    <td style="background: {{ r.bg }}">
                      <span style="display: flex; gap: 8px; color: {{ r.stFg }}"
                        ><svg
                          class="{{ r.stCls }}"
                          width="17"
                          height="17"
                          viewBox="0 0 24 24"
                          fill="none"
                          stroke="currentColor"
                          stroke-width="2.1"
                          stroke-linecap="round"
                          stroke-linejoin="round"
                          aria-hidden="true"
                          style="flex: none; margin-top: 1px"
                        >
                          <path [attr.d]="r.stIcon"></path></svg
                        ><span
                          ><span style="display: block; font-weight: 500">{{ r.st }}</span
                          ><span style="display: block; font-size: 12.5px; color: #5b6068; margin-top: 1px">{{ r.st2 }}</span></span
                        ></span
                      >
                    </td>
                    <td style="background: {{ r.bg }}">
                      <span style="display: flex; gap: 6px; flex-wrap: wrap">
                        @for (q of r.chips; track $index) {
                          <button type="button" class="ch" (click)="q.go($event)" [title]="q.tip" [attr.aria-label]="q.tip">
                            <span style="display: flex; color: {{ q.fg }}"
                              ><svg
                                width="15"
                                height="15"
                                viewBox="0 0 24 24"
                                fill="none"
                                stroke="currentColor"
                                stroke-width="2.2"
                                stroke-linecap="round"
                                stroke-linejoin="round"
                                aria-hidden="true"
                              >
                                <path [attr.d]="q.icon"></path></svg></span
                            >{{ q.name }}
                          </button>
                        }

                        @if (r.moreN) {
                          <button type="button" class="ch" (click)="r.go($event)" style="color: #3e434a">{{ r.moreN }}</button>
                        }

                        @if (r.calm) {
                          <span style="color: #5b6068">None</span>
                        }
                      </span>
                    </td>
                    <td style="background: {{ r.bg }}">
                      @if (r.hasScore) {
                        <span style="display: block; font-weight: 600; color: {{ r.scFg }}">{{ r.score }}</span
                        ><span style="display: block; font-size: 12.5px; color: #5b6068; margin-top: 1px">{{ r.scNote }}</span>
                      }

                      @if (r.noScore) {
                        <span style="display: inline-flex; align-items: center; gap: 7px; font-size: 13px; color: #5b6068"
                          ><app-icon name="lock" [size]="14" color="#5B6068"></app-icon><span>Not open yet</span></span
                        >
                      }
                    </td>
                    <td style="background: {{ r.bg }}">
                      <button type="button" class="go {{ r.actCls }}" (click)="r.go($event)">
                        <span class="t" style="background: {{ r.tile }}; color: {{ r.ink }}"
                          ><svg
                            width="17"
                            height="17"
                            viewBox="0 0 24 24"
                            fill="none"
                            stroke="currentColor"
                            stroke-width="2"
                            stroke-linecap="round"
                            stroke-linejoin="round"
                            aria-hidden="true"
                          >
                            <path [attr.d]="r.actIcon"></path></svg></span
                        >{{ r.act }}
                      </button>
                    </td>
                  </tr>
                }
              </tbody>
            </table>

            @if (vm().moreText) {
              <button
                type="button"
                (click)="vm().toggleMore($event)"
                style="
                  display: flex;
                  align-items: center;
                  justify-content: center;
                  gap: 8px;
                  width: 100%;
                  height: 44px;
                  border: none;
                  border-top: 1px solid #f1f1ed;
                  background: transparent;
                  font-size: 13.5px;
                  font-weight: 500;
                  cursor: pointer;
                  color: #1d5fa8;
                "
              >
                {{ vm().moreText }}
              </button>
            }
          }

          @if (vm().empty) {
            <div style="padding: 36px; text-align: center; color: #5b6068">Nothing matches this filter.</div>
          }
        </div>
      }

      @if (vm().hasSel) {
        <div
          role="region"
          aria-label="Selected"
          style="
            position: sticky;
            bottom: 16px;
            display: flex;
            align-items: center;
            gap: 12px;
            margin-top: 16px;
            padding: 10px 12px 10px 18px;
            border-radius: 12px;
            background: #ffffff;
            border: 1px solid #17191c;
            box-shadow: 0 8px 24px rgba(23, 25, 28, 0.16);
          "
        >
          <span style="flex: 1; font-weight: 500">{{ vm().selText }}</span
          ><button type="button" class="b sm" (click)="vm().selClear($event)">Clear</button
          ><button type="button" class="b sm pri" (click)="vm().selGo($event)">
            <svg
              width="16"
              height="16"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="2"
              stroke-linecap="round"
              stroke-linejoin="round"
              aria-hidden="true"
            >
              <path [attr.d]="vm().selIcon"></path></svg
            >{{ vm().selAct }}
          </button>
        </div>
      }
    </main>
  </div>

  @for (t of vm().tabs; track $index) {
    @if (t.open) {
      <div style="display: {{ t.disp }}">
        @if (t.isEdit) {
          <app-edit-ground-truth
            [props]="{ who: t.who, onDone: t.done, register: t.register, onStay: t.stay, top: vm().top }"
          ></app-edit-ground-truth>
        }

        @if (t.isAdd) {
          <app-add-submissions [props]="{ startKind: t.start, onDone: t.done, register: t.register, onStay: t.stay }"></app-add-submissions>
        }

        @if (t.isReview) {
          <app-review-values [props]="{ who: t.who, onDone: t.done, register: t.register, onStay: t.stay, top: vm().top }"></app-review-values>
        }

        @if (t.isOpt) {
          <main style="max-width: 1160px; margin: 0 auto; padding: 24px 24px 40px">
            <app-optimize-run [props]="{ code: t.code, opt: t.opt, subs: t.subs, onAct: t.act }"></app-optimize-run>
          </main>
        }
      </div>
    }
  }
</div>
```

**Styles**

```css
button,
input,
select {
  font: inherit;
  color: #17191c;
}
button:focus-visible,
input:focus-visible,
select:focus-visible {
  outline: 2px solid #1d5fa8;
  outline-offset: 1px;
}
.b {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  height: 40px;
  padding: 0 15px;
  border-radius: 9px;
  border: 1px solid #d4d4ce;
  background: #ffffff;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  white-space: nowrap;
}
.b:hover {
  background: #f1f1ee;
}
.b.pri {
  background: #17191c;
  border-color: #17191c;
  color: #ffffff;
}
.b.pri:hover {
  background: #2e3238;
}
.g tbody tr:last-child td:first-child {
  border-bottom-left-radius: 13px;
}
.g tbody tr:last-child td:last-child {
  border-bottom-right-radius: 13px;
}
.g td > span {
  vertical-align: middle;
}
.ch {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  height: 30px;
  padding: 0 10px 0 8px;
  border: 1px solid #deded8;
  border-radius: 8px;
  background: #ffffff;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  white-space: nowrap;
}
.ch:hover {
  border-color: #8d9199;
  background: #fafaf8;
}
.ml {
  display: block;
  border: none;
  background: transparent;
  padding: 0;
  font-size: 14px;
  font-weight: 500;
  color: #1d5fa8;
  cursor: pointer;
  text-align: left;
}
.ml:hover {
  text-decoration: underline;
}
.go {
  display: inline-flex;
  align-items: center;
  gap: 9px;
  height: 38px;
  padding: 0 13px 0 5px;
  border-radius: 10px;
  border: 1px solid #d4d4ce;
  background: #ffffff;
  font-size: 13.5px;
  font-weight: 600;
  cursor: pointer;
  white-space: nowrap;
}
.go:hover {
  border-color: #8d9199;
  background: #fafaf8;
}
.go .t {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 28px;
  border-radius: 7px;
}
.go.quiet {
  border-color: transparent;
  background: transparent;
  font-weight: 500;
  color: #3e434a;
}
.go.quiet:hover {
  background: #f1f1ee;
}
.card {
  background: #ffffff;
  border: 1px solid #e4e4df;
  border-radius: 14px;
}
.mi {
  display: flex;
  align-items: center;
  gap: 9px;
  width: 100%;
  height: 38px;
  padding: 0 12px;
  border: none;
  background: transparent;
  font-size: 13.5px;
  text-align: left;
  cursor: pointer;
  white-space: nowrap;
}
.mi:hover {
  background: #f1f1ee;
}
.opt {
  display: flex;
  gap: 11px;
  width: 100%;
  box-sizing: border-box;
  padding: 11px 13px;
  border-radius: 10px;
  border: 1px solid;
  background: #ffffff;
  text-align: left;
  cursor: pointer;
  align-items: flex-start;
}
@media (max-width: 1240px) {
  .scroll {
    overflow-x: auto;
  }
  .g {
    min-width: 1180px;
  }
}
```

**Logic**

```js
const I = {
  plus: ICONS['plus'],
  edit: ICONS['square-pen'],
  bot: ICONS['bot'],
  again: ICONS['refresh-cw'],
  review: ICONS['scale'],
  retry: ICONS['rotate-cw'],
  watch: ICONS['activity'],
  view: ICONS['eye'],
  opt: ICONS['wand-sparkles'],
  approve: ICONS['badge-check'],
  now: ICONS['circle-dot'],
  ok: ICONS['circle-check'],
  todo: ICONS['circle-dashed'],
  warn: ICONS['triangle-alert'],
  bad: ICONS['circle-x'],
  wait: ICONS['clock'],
  load: ICONS['loader-circle'],
  lock: ICONS['lock'],
  files: ICONS['files'],
  rows: ICONS['rows-3'],
  fields: ICONS['list-checks'],
  trash: ICONS['trash-2'],
  list: ICONS['list-checks'],
  file: ICONS['file-braces'],
  hand: ICONS['pencil-line'],
  seen: ICONS['file-check'],
};
const open0 = (x) => ALL.some((c) => x.vals[c] === 'empty');
export class WorkbenchComponent extends View {
  init(props) {
    const p = props || {},
      f = p.start || {}; // what another view, or the canvas, asked this one to open with
    this.sample = 'building';
    this.state = {
      view: f.view || 'sub',
      filter: f.filter || 'all',
      q: '',
      sel: [],
      menu: null,
      toast: null,
      more: false,
      tabs: [],
      at: -1,
      hot: null,
    };
  }
  componentDidMount() {
    if (this.props.register) this.props.register((f) => this.arrive(f));
    if (this.props.start) this.arrive(this.props.start);
  }
  arrive(f) {
    // the shell calls this when another view sends the person here
    if (f.view || f.filter) this.up({ view: f.view || 'sub', filter: f.filter || 'all', q: '', sel: [], at: -1 });
    const x = f.id && this.sub(f.id);
    if (f.open === 'review' && x) this.reviewSub(x, f.code, f.mode, f.ret);
    if (f.open === 'edit' && x) this.edit(x, f.code);
    if (f.open === 'add') this.addTab(f.kind);
    if (f.open === 'approve' && f.code) this.approve(f.code);
  }
  componentDidUpdate() {
    if (this.spent) {
      this.spent = false;
      this.setState({ filter: 'all' });
    }
  } // an emptied filter stays off
  sub(id) {
    return this.S.subs.find((x) => x.id === id);
  }
  patch(id, fn) {
    this.up((s) => ({ subs: s.subs.map((x) => (x.id === id ? { ...x, ...fn(x) } : x)) }));
  }

  // ---------- one work tab at a time. A second action replaces it, and asks first when something is unsaved. ----------
  openTab(make) {
    const tab = make(),
      s = this.S,
      i = s.tabs.findIndex((t) => t.open);
    if (i >= 0 && s.tabs[i].key === tab.key) {
      this.setTab(i, { ret: tab.ret });
      this.up({ at: i, menu: null });
      if (tab.focus && this.focusers && this.focusers[i]) this.focusers[i](tab.focus, tab.mode);
      this.top();
      return;
    }
    if (i >= 0 && this.closers && this.closers[i]) {
      this.next = make;
      this.up({ at: i, menu: null });
      this.closers[i]();
      return;
    } // closes at once, or shows its own "unsaved" question
    this.put1(tab);
  }
  setTab(i, p) {
    this.up((s) => ({ tabs: s.tabs.map((t, k) => (k === i ? { ...t, ...p } : t)) }));
  }
  put1(tab) {
    this.up((s) => ({
      tabs: s.tabs.map((t) => ({ ...t, open: false })).concat([{ ...tab, open: true }]),
      at: s.tabs.length,
      menu: null,
      sel: [],
      toast: null,
    }));
    this.top();
  }
  shut(i, hot, toast) {
    const s0 = this.S,
      ret = s0.tabs[i] && s0.at === i && !this.next && s0.tabs[i].ret; // opened from Validation: go back there, with the same filters
    this.up((s) => ({ tabs: s.tabs.map((t, k) => (k === i ? { ...t, open: false } : t)), at: -1, hot: hot || null, toast: toast || null }));
    this.top();
    const make = this.next;
    this.next = null;
    if (make) this.put1(make());
    else if (ret) {
      this.up({ toast: null });
      this.nav(ret.to, { ...ret.f, note: toast ? toast.text : '' })();
    }
  }
  top() {
    if (this.props.toTop) this.props.toTop();
  }

  // ---------- validation, one submission across all fields ----------
  validate(ids, only) {
    this.up((s) => ({
      subs: s.subs.map((x) =>
        ids.indexOf(x.id) < 0
          ? x
          : {
              ...x,
              st: 'running',
              was: x.vals,
              todo: ALL.filter((c) => !only || x.vals[c] === only),
              prog: only ? ALL.filter((c) => x.vals[c] !== only).length : 0,
              vals: ALL.reduce((o, c) => {
                o[c] = only && x.vals[c] !== only ? x.vals[c] : 'has';
                return o;
              }, {}),
            },
      ),
    }));
    this.start(ids);
    const one = ids.length === 1 && this.sub(ids[0]); // the grid stays; the row shows the progress
    this.up({
      sel: [],
      hot: one ? one.id : null,
      toast: {
        run: ids,
        text: 'The agents are checking ' + (one ? one.name : ids.length + ' submissions') + '. You can start something else.',
        act: 'View progress',
        go: this.nav('validation', one ? { sub: one.id, from: 1 } : { show: 'run', from: 1 }),
      },
    });
  }
  watch(x) {
    this.nav('validation', { sub: x.id, from: 1 })();
  }

  // ---------- optimization, one field across all submissions ----------
  optimize(codes) {
    this.up((s) => ({ opt: startOpt(s.opt, codes) }));
    this.start(codes);
    this.up({
      sel: [],
      hot: codes[0],
      toast: {
        run: codes,
        text: 'Optimizing ' + (codes.length === 1 ? lower(LABEL[codes[0]]) : codes.length + ' fields') + '. You can start something else.',
        act: 'View progress',
        go: this.nav('optimization', codes.length === 1 ? { code: codes[0], from: 1 } : { show: 'run', from: 1 }),
      },
    });
  }
  showField(code) {
    this.nav('optimization', { code: code, from: 1 })();
  }
  approve(code) {
    this.openTab(() => ({ key: 'opt ' + code, kind: 'opt', cur: code }));
  }
  reviewTab(x, focus, mode, ret) {
    return {
      focus: focus ? x.id + ' ' + focus : '',
      mode: mode,
      ret: ret,
      key: 'review ' + x.id,
      kind: 'review',
      id: x.id,
      title: x.name,
      who: { ...reviewWho(x, focus), mode: mode },
    };
  }
  reviewSub(x, focus, mode, ret) {
    this.openTab(() => this.reviewTab(this.sub(x.id), focus, mode, ret));
  }
  reviewField(code, id) {
    const xs = this.S.subs.filter((x) => x.vals[code] === 'rev');
    this.openTab(() => ({
      focus: id ? id + ' ' + code : '',
      key: 'review ' + code,
      kind: 'review',
      id: code,
      title: LABEL[code],
      who: {
        title: LABEL[code],
        sub: 'One field, across ' + plural(xs.length, 'submission'),
        byField: true,
        at: id ? id + ' ' + code : '',
        subs: xs.reduce((o, x) => {
          o[x.id] = whoOf(x);
          return o;
        }, {}),
        items: xs.map((x) => [x.id, code]),
      },
    }));
  }
  reviewDone(i, dec) {
    const t = this.S.tabs[i];
    if (!dec) {
      this.shut(i, t.id);
      return;
    }
    const keys = Object.keys(dec);
    const left = t.who.items.length - keys.length,
      again = keys.some((k) => dec[k].k === 'other');
    this.up((s) => ({ subs: decide(s.subs, dec) }));
    this.shut(i, t.id, {
      text:
        t.title +
        ': ' +
        plural(keys.length, 'decision') +
        ' saved to the ground truth. ' +
        (left ? left + ' still to review.' : again ? 'Your new value needs one more check.' : 'Nothing left to review.'),
    });
  }

  addTab(kind) {
    const S = this.S;
    this.openTab(() => ({ key: 'add', kind: 'add', start: kind || (S.kind === 'move' ? 'move' : 'new') }));
  }
  addDone(i, r) {
    if (!r) {
      this.shut(i, null);
      return;
    }
    // Each saved email is a new row. With a file, its values and document types are filled in and wait for one review.
    const S = this.S,
      made = r.list.map((x, k) => ({
        id: nextId(S.subs, k),
        name: x.name,
        broker: x.broker,
        owner: 'Priya Kumar',
        docs: x.docs,
        ...(x.file ? { src: 'file', file: x.file, st: 'check' } : { st: 'new', unclassified: 5, types: {} }),
        fixed: x.values || {},
        outcome: disputesOf(nextId(S.subs, k)),
        vals: ALL.reduce((o, c) => {
          o[c] = x.gap.indexOf(c) >= 0 ? 'empty' : 'has';
          return o;
        }, {}),
      }));
    const one = made.length === 1,
      filled = made.filter((x) => x.src === 'file').length;
    this.up({ subs: made.concat(S.subs), view: 'sub', filter: 'all', q: '' });
    this.shut(i, made[0].id, {
      text:
        plural(made.length, 'submission') +
        (one ? ' was' : ' were') +
        ' added. ' +
        (filled
          ? (filled === 1 && one
              ? 'Its values are'
              : filled === made.length
                ? 'Their values are'
                : filled + (filled === 1 ? ' has' : ' have') + ' values') + ' filled in from your file. Review them once before validation.'
          : 'Next, enter the ground truth.'),
    });
  }

  edit(x0, focus) {
    this.openTab(() => {
      const x = this.sub(x0.id);
      return {
        focus: focus,
        key: 'edit ' + x.id,
        kind: 'edit',
        id: x.id,
        who: {
          focus: focus,
          values: ALL.reduce((o, c) => {
            const v = valueOf(x, c);
            o[c] = v === 'Not in the documents' || (x.id === 'SUB-1046' && c === 'driver_count' && x.vals[c] === 'empty') ? '' : v;
            return o;
          }, {}),
          name: x.name,
          id: x.id,
          broker: x.broker,
          owner: x.owner,
          scan: x.unclassified ? '' : 'Loss run',
          types: x.types,
          file: x.src === 'file' ? x.file : '',
          seen: x.seen || '',
          checks: x.checks || [],
          missing: ALL.filter((c) => x.vals[c] === 'empty' && (x.checks || []).indexOf(c) < 0),
        },
      };
    });
  }
  editDone(i, id, r) {
    const x = this.sub(id),
      left = ALL.length - r.ready.length,
      was = x.st;
    const vals = ALL.reduce((o, c) => {
      const v = x.vals[c];
      o[c] = r.ready.indexOf(c) < 0 ? 'empty' : v === 'empty' || r.changed.indexOf(c) >= 0 ? 'has' : v;
      return o;
    }, {});
    const full = !r.unclassified && !left,
      checked = ALL.some((c) => settledV(vals[c]));
    const open = x.src === 'file' && !r.seen,
      mod = x.src === 'file' || checked ? (x.mod || []).concat(r.changed.filter((c) => (x.mod || []).indexOf(c) < 0)) : x.mod;
    const st = open
      ? 'check'
      : was === 'new' && !r.changed.length && r.unclassified === x.unclassified
        ? 'new'
        : r.unclassified
          ? 'classify'
          : left
            ? 'enter'
            : !r.changed.length && !r.run && GT_OPEN.indexOf(was) < 0
              ? was
              : checked
                ? 'changed'
                : 'ready';
    this.patch(id, () => ({
      vals: vals,
      unclassified: r.unclassified,
      types: r.types,
      seen: r.seen,
      mod: mod,
      checks: [],
      st: st,
      fixed: { ...(x.fixed || {}), ...(r.values || {}) },
    }));
    if (r.run && full) {
      this.next = null;
      this.shut(i, id);
      this.validate([id]);
      return;
    }
    this.shut(
      i,
      id,
      r.changed.length || st !== was || r.unclassified !== (x.unclassified || 0)
        ? open
          ? { text: x.name + ' is saved. Its values from your file still need your review.' }
          : full
            ? { text: x.name + ' is saved. Its ground truth is ready for the agents.', act: 'Trigger validation', go: () => this.validate([id]) }
            : {
                text:
                  x.name +
                  ' is saved. ' +
                  (r.unclassified
                    ? r.unclassified + ' document still needs a type.'
                    : left + (left === 1 ? ' field' : ' fields') + ' still to finish.'),
              }
        : null,
    );
  }

  view(x) {
    // status -> what the row says and its one next action
    const n = (k) => ALL.filter((c) => x.vals[c] === k).length,
      pl = (k, w) => k + ' ' + w + (k === 1 ? '' : 's');
    const amber = ['#FBEFD6', '#7A4E00'],
      blue = ['#E6EFFA', '#164A84'],
      ink = ['#EEEEEA', '#17191C'],
      red = ['#FBE7E7', '#A12B2B'],
      none = ['transparent', '#3E434A'];
    const T = ALL.length,
      open = n('empty'),
      sure = n('ok') + n('skip') + ' of ' + T + ' confirmed',
      filled = T - open + ' of ' + T + (x.src === 'file' ? ' filled in' : ' entered');
    return {
      new: {
        cat: 'edit',
        st: 'No ground truth yet',
        st2: plural(x.docs, 'document') + ' saved',
        icon: I.todo,
        fg: '#3E434A',
        act: 'Enter ground truth',
        ai: I.edit,
        tone: ink,
        go: () => this.edit(x),
      },
      check: {
        cat: 'check',
        st: 'Waiting for your review',
        st2: filled,
        icon: I.warn,
        fg: '#7A4E00',
        act: 'Review ground truth',
        ai: I.seen,
        tone: amber,
        go: () => this.edit(x),
      },
      classify: {
        cat: 'edit',
        st: pl(x.unclassified || 1, 'document') + ' to classify',
        st2: filled,
        icon: I.files,
        fg: '#7A4E00',
        act: 'Classify ' + pl(x.unclassified || 1, 'document'),
        ai: I.edit,
        tone: ink,
        go: () => this.edit(x),
      },
      enter: {
        cat: 'edit',
        st: pl(open, 'field') + ' to finish',
        st2: filled,
        icon: I.todo,
        fg: '#7A4E00',
        act: 'Enter ' + pl(open, 'field'),
        ai: I.edit,
        tone: ink,
        go: () => this.edit(x),
      },
      ready: {
        cat: 'validate',
        st: 'Ready to validate',
        st2: filled,
        icon: I.ok,
        fg: '#164A84',
        act: 'Trigger validation',
        ai: I.bot,
        tone: blue,
        go: () => this.validate([x.id]),
      },
      changed: {
        cat: 'validate',
        st: 'Edited since last run',
        st2: sure,
        icon: I.edit,
        fg: '#164A84',
        act: 'Validate again',
        ai: I.again,
        tone: blue,
        go: () => this.validate([x.id], 'has'),
      },
      queued: {
        cat: 'working',
        st: 'Next in line',
        st2: 'Starts by itself',
        icon: I.wait,
        fg: '#3E434A',
        act: 'Watch',
        ai: I.watch,
        tone: none,
        quiet: 1,
        go: () => this.watch(x),
      },
      running: {
        cat: 'working',
        st: 'Agents checking',
        st2: sure,
        icon: I.load,
        fg: '#164A84',
        act: 'Watch',
        ai: I.watch,
        tone: none,
        quiet: 1,
        go: () => this.watch(x),
      },
      review: {
        cat: 'review',
        st: pl(n('rev'), 'value') + ' to review',
        st2: sure,
        icon: I.warn,
        fg: '#7A4E00',
        act: 'Review ' + pl(n('rev'), 'value'),
        ai: I.review,
        tone: amber,
        go: () => this.reviewSub(x),
      },
      failed: {
        cat: 'retry',
        st: pl(n('bad'), 'check') + ' failed',
        st2: sure,
        icon: I.bad,
        fg: '#A12B2B',
        act: 'Retry ' + pl(n('bad'), 'check'),
        ai: I.retry,
        tone: red,
        go: () => this.validate([x.id], 'bad'),
      },
      done: {
        cat: 'done',
        st: 'Validated',
        st2: sure,
        icon: I.ok,
        fg: '#22663A',
        act: 'View results',
        ai: I.view,
        tone: none,
        quiet: 1,
        go: () => this.watch(x),
      },
    }[x.st];
  }

  milestone(i, done, f) {
    return {
      msGo: i ? this.nav(i === 1 ? 'validation' : 'optimization', f) : null,
      msFlat: !i,
      msTip: i === 1 ? 'See its validation results' : 'See its optimization results',
      ms: STAGES[i],
      msSay: done ? 'Completed' : 'In progress',
      msIcon: done ? I.ok : I.now,
      msFg: done ? '#22663A' : '#164A84',
    };
  }
  gt(x) {
    const g = gtOf(x);
    return {
      gt: g[0],
      gt2: g[1],
      gtIcon: { none: I.todo, warn: I.file, ok: I.seen, hand: I.hand }[g[2]],
      gtFg: { none: '#5B6068', warn: '#7A4E00', ok: '#22663A', hand: '#5B6068' }[g[2]],
      gtFw: g[2] === 'warn' ? '600' : '400',
    };
  } // how the ground truth got its values
  // Up to two names, worst first, then "+ n more". The list stays short however many fields the ontology has.
  get CH() {
    return {
      rev: [I.review, '#7A4E00', 'review', 0],
      bad: [I.retry, '#A12B2B', 'retry', 1],
      empty: [I.todo, '#5B6068', 'enter a value', 2],
      check: [I.seen, '#7A4E00', 'review once', 3],
    };
  }
  chips(list) {
    const a = list.slice().sort((p, q) => this.CH[p.k][3] - this.CH[q.k][3]);
    return {
      chips: a.slice(0, 2).map((p) => ({ name: p.name, icon: this.CH[p.k][0], fg: this.CH[p.k][1], tip: p.name + ': ' + this.CH[p.k][2], go: p.go })),
      moreN: a.length > 2 ? '+' + (a.length - 2) + ' more' : '',
      calm: !a.length,
    };
  }

  renderVals() {
    const s = this.S,
      N = s.subs.length,
      bySub = s.view === 'sub',
      q = s.q.trim().toLowerCase();
    const pillLook = (on) => ({
      on: on ? 'true' : 'false',
      bg: on ? '#17191C' : '#FFFFFF',
      bd: on ? '#17191C' : '#D4D4CE',
      fg: on ? '#FFFFFF' : '#17191C',
      nFg: on ? '#FFFFFF' : '#5B6068',
    });
    const mkPills = (defs, cats) =>
      defs
        .map(([k, label, icon, ink]) => {
          const on = s.filter === k;
          return {
            ...pillLook(on),
            label: label,
            icon: icon,
            ink: on ? '#FFFFFF' : ink,
            n: k === 'all' ? cats.length : cats.filter((c) => c === k).length,
            pick: () => this.up({ filter: k, sel: [], menu: null }),
          };
        })
        .filter((p, i) => i === 0 || p.n > 0);

    // ---------- by submission ----------
    const V = s.subs.map((x) => ({ x: x, v: this.view(x) }));
    if (bySub && !V.some((z) => z.v.cat === s.filter)) {
      s.filter = 'all';
      this.spent = this.state.filter !== 'all';
    } // the last row of a filter was just handled
    const rows = V.filter(
      ({ x, v }) => (s.filter === 'all' || v.cat === s.filter) && (!q || (x.name + ' ' + x.id + ' ' + x.broker).toLowerCase().indexOf(q) >= 0),
    ).map(({ x, v }) => {
      const sel = s.sel.indexOf(x.id) >= 0,
        menuOn = s.menu === x.id,
        busy = v.cat === 'working';
      return {
        name: x.name,
        sub: x.id + ' · ' + x.broker,
        bg: sel ? '#F1F5FB' : s.hot === x.id ? '#FFF9E8' : '#FFFFFF',
        ...this.chips(
          x.st === 'new'
            ? [{ name: 'All ' + ALL.length + ' fields', k: 'empty', go: () => this.edit(x) }]
            : x.st === 'check' && !open0(x)
              ? [{ name: 'All ' + ALL.length + ' values', k: 'check', go: () => this.edit(x) }]
              : ALL.filter((c) => this.CH[x.vals[c]]).map((c) => ({
                  name: LABEL[c],
                  k: x.vals[c],
                  go:
                    x.vals[c] === 'rev'
                      ? () => this.reviewSub(x, c)
                      : x.vals[c] === 'bad'
                        ? () => this.validate([x.id], 'bad')
                        : () => this.edit(x, c),
                })),
        ),
        ...this.milestone(...subStage(s, x), { sub: x.id, from: 1 }),
        ...(x.st === 'new' ? { msSay: 'Not started', msIcon: I.todo, msFg: '#5B6068' } : {}),
        ...this.gt(x),
        st: v.st,
        st2: v.st2,
        stIcon: v.icon,
        stFg: v.fg,
        stCls: x.st === 'running' ? 'pulse' : '',
        act: v.act || '',
        noAct: '',
        actCls: v.quiet ? 'quiet' : '',
        actIcon: v.ai || '',
        tile: v.tone ? v.tone[0] : '',
        ink: v.tone ? v.tone[1] : '',
        go: v.go || (() => {}),
        actTip: '',
        canSel: v.cat === 'validate',
        sel: sel,
        selLabel: 'Select ' + x.name,
        toggle: () => this.up({ sel: sel ? s.sel.filter((k) => k !== x.id) : s.sel.concat([x.id]) }),
        menu: () => this.up({ menu: menuOn ? null : x.id }),
        menuOn: menuOn,
        menuExp: menuOn ? 'true' : 'false',
        menuLabel: 'More for ' + x.name,
        items: (busy ? [] : [{ label: 'Edit ground truth', icon: I.edit, fg: '#17191C', go: () => this.edit(x) }])
          .concat(
            ALL.some((c) => ['ok', 'rev', 'bad'].indexOf(x.vals[c]) >= 0)
              ? [
                  {
                    label: 'See validation results',
                    icon: I.view,
                    fg: '#17191C',
                    go: () => {
                      this.up({ menu: null });
                      this.watch(x);
                    },
                  },
                ]
              : [],
          )
          .concat(
            busy
              ? [{ label: 'Stop validation', icon: I.bad, fg: '#17191C', go: () => this.stop(x.id) }]
              : [
                  {
                    label: 'Delete submission',
                    icon: I.trash,
                    fg: '#A12B2B',
                    go: () =>
                      this.up({
                        subs: s.subs.filter((y) => y.id !== x.id),
                        menu: null,
                        toast: { text: x.name + ' was deleted.', act: 'Undo', go: () => this.up({ subs: s.subs, toast: null }) },
                      }),
                  },
                ],
          ),
      };
    });
    const subPills = mkPills(
      [
        ['all', 'All', '', ''],
        ['check', 'Review ground truth', I.seen, '#7A4E00'],
        ['edit', 'Enter ground truth', I.edit, '#17191C'],
        ['validate', 'Trigger validation', I.bot, '#164A84'],
        ['review', 'Review values', I.review, '#7A4E00'],
        ['retry', 'Retry', I.retry, '#A12B2B'],
        ['working', 'Agents working', I.watch, '#3E434A'],
        ['done', 'Done', I.ok, '#22663A'],
      ],
      V.map((z) => z.v.cat),
    );

    // ---------- by field ----------
    const need = Math.ceil(N * 0.9),
      okN = (c) => s.subs.filter((x) => settledV(x.vals[c])).length,
      revN = (c) => s.subs.filter((x) => x.vals[c] === 'rev').length;
    const stOf = (c) => statusOf(s, c);
    const amber = ['#FBEFD6', '#7A4E00'],
      blue = ['#E6EFFA', '#164A84'],
      green = ['#E5F2E8', '#22663A'],
      none = ['transparent', '#3E434A'];
    const fv = (f) => {
      const c = f.code,
        o = s.opt[c],
        k = stOf(c),
        r = revN(c),
        left = N - okN(c),
        best = o.score || 7;
      return {
        locked: r
          ? {
              cat: 'review',
              st: r + (r === 1 ? ' value' : ' values') + ' to review',
              st2: okN(c) + ' of ' + N + ' validated',
              icon: I.warn,
              fg: '#7A4E00',
              act: 'Review ' + r + (r === 1 ? ' value' : ' values'),
              ai: I.review,
              tone: amber,
              go: () => this.reviewField(c),
            }
          : {
              cat: 'locked',
              st: 'Waiting for validation',
              st2: okN(c) + ' of ' + N + ' validated',
              icon: I.lock,
              fg: '#3E434A',
              act: 'See what\u2019s left',
              ai: I.list,
              tone: none,
              quiet: 1,
              go: this.nav('validation', { code: c, from: 1 }),
            },
        ready: {
          cat: 'optimize',
          st: 'Ready to optimize',
          st2: 'All ' + N + ' validated',
          icon: I.ok,
          fg: '#164A84',
          act: 'Optimize',
          ai: I.opt,
          tone: blue,
          go: () => this.optimize([c]),
        },
        below: {
          cat: 'optimize',
          st: 'Stopped below target',
          st2: 'Needs ' + need + ' of ' + N,
          icon: I.warn,
          fg: '#7A4E00',
          act: 'Optimize again',
          ai: I.opt,
          tone: blue,
          go: () => this.optimize([c]),
        },
        running: {
          cat: 'working',
          st: 'Optimizing',
          st2: 'Round ' + (o.rounds.length + 1),
          icon: I.load,
          fg: '#164A84',
          act: 'Watch',
          ai: I.watch,
          tone: none,
          quiet: 1,
          go: () => this.showField(c),
        },
        target: {
          cat: 'approve',
          st: 'Reached the target',
          st2: 'Waiting for your approval',
          icon: I.ok,
          fg: '#22663A',
          act: 'Approve prompt',
          ai: I.approve,
          tone: green,
          go: () => this.approve(c),
        },
        approved: {
          cat: 'done',
          st: 'Prompt approved',
          st2: 'With QA',
          icon: I.approve,
          fg: '#22663A',
          act: 'View results',
          ai: I.view,
          tone: none,
          quiet: 1,
          go: () => this.showField(c),
        },
      }[k];
    };
    const main =
      s.stage === 'optimizing'
        ? ['total_incurred_losses', 'producer_email', 'vehicle_count', 'driver_count', 'requested_liability_limit', 'insured_name']
        : F.map((f) => f.code)
            .filter((c) => revN(c))
            .concat(['vehicle_count', 'requested_liability_limit', 'insured_name'])
            .filter((c, i, a) => a.indexOf(c) === i);
    const FV = main.concat(ALL.filter((c) => main.indexOf(c) < 0)).map((c) => {
      const f = F.find((y) => y.code === c);
      return { f: f, v: fv(f) };
    });
    if (!bySub && !FV.some((z) => z.v.cat === s.filter)) {
      s.filter = 'all';
      this.spent = this.state.filter !== 'all';
    }
    const narrowed = s.filter !== 'all' || !!q;
    const hit = FV.filter(({ f, v }) => (s.filter === 'all' || v.cat === s.filter) && (!q || (f.label + ' ' + f.sec).toLowerCase().indexOf(q) >= 0));
    const frows = hit
      .filter(({ f }) => narrowed || s.more || main.indexOf(f.code) >= 0)
      .map(({ f, v }) => {
        const c = f.code,
          k = stOf(c),
          sel = s.sel.indexOf(c) >= 0,
          score = k === 'locked' ? 0 : onAll(s.opt[c].score || 7, N);
        return {
          name: f.label,
          sec: f.sec,
          bg: sel ? '#F1F5FB' : s.hot === c ? '#FFF9E8' : '#FFFFFF',
          of: N + ' of ' + N,
          valid: okN(c) + ' of ' + N,
          ...this.chips(
            s.subs
              .filter((x) => this.CH[x.vals[c]] && x.st !== 'new')
              .map((x) => ({
                name: x.name,
                k: x.vals[c],
                go:
                  x.vals[c] === 'rev'
                    ? () => this.reviewField(c, x.id)
                    : x.vals[c] === 'bad'
                      ? () => this.validate([x.id], 'bad')
                      : () => this.edit(x, c),
              })),
          ),
          scFg: score >= need ? '#22663A' : '#17191C',
          scNote: score >= need ? 'Target reached' : 'Target: ' + need,
          hasScore: k !== 'locked',
          noScore: k === 'locked',
          score: score + ' of ' + N,
          pct: (score / N) * 100 + '%',
          bar: score >= need ? '#3C8A55' : '#2F6FBE',
          ...this.milestone(...fieldStage(k), { code: c, from: 1 }),
          st: v.st,
          st2: v.st2,
          stIcon: v.icon,
          stFg: v.fg,
          stCls: k === 'running' ? 'pulse' : '',
          act: v.act,
          actIcon: v.ai,
          actCls: v.quiet ? 'quiet' : '',
          tile: v.tone[0],
          ink: v.tone[1],
          go: v.go,
          canSel: v.cat === 'optimize',
          sel: sel,
          selLabel: 'Select ' + f.label,
          toggle: () => this.up({ sel: sel ? s.sel.filter((y) => y !== c) : s.sel.concat([c]) }),
        };
      });
    const fieldPills = mkPills(
      [
        ['all', 'All', '', ''],
        ['review', 'Review', I.review, '#7A4E00'],
        ['optimize', 'Optimize', I.opt, '#164A84'],
        ['approve', 'Approve prompt', I.approve, '#22663A'],
        ['working', 'Agents working', I.watch, '#3E434A'],
        ['locked', 'Waiting', I.lock, '#5B6068'],
        ['done', 'Done', I.ok, '#22663A'],
      ],
      FV.map((z) => z.v.cat),
    );
    const rest = ALL.length - main.length,
      restK = ALL.filter((c) => main.indexOf(c) < 0).map(stOf);

    // ---------- the nudge between the two views ----------
    const openF = ALL.filter((c) => ['ready', 'below', 'target'].indexOf(stOf(c)) >= 0).length,
      doneSubs = s.subs.filter((x) => x.st === 'done').length;
    const nudge =
      !N || s.ont === 'draft'
        ? null
        : bySub && openF
          ? {
              icon: I.opt,
              text: openF + (openF === 1 ? ' field needs' : ' fields need') + ' you in optimization.',
              act: 'Go to By field',
              go: () => this.up({ view: 'field', filter: 'all', sel: [] }),
            }
          : !bySub && s.stage !== 'optimizing' && doneSubs < N
            ? {
                icon: I.lock,
                text: 'A field opens for optimization once all ' + N + ' submissions are validated. ' + doneSubs + ' of ' + N + ' so far.',
                act: 'See who is left',
                go: this.nav('validation', { from: 1 }),
              }
            : null;

    const tabs = s.tabs.map((t, i) => this.tabView(t, i));
    const n = s.sel.length;
    return {
      blank: !s.subs.length || s.ont === 'draft',
      notBlank: s.subs.length > 0 && s.ont !== 'draft',
      waiting: s.subs.length
        ? plural(s.subs.length, 'submission') + ' with values filled in ' + (s.subs.length === 1 ? 'is' : 'are') + ' waiting here.'
        : 'Once it\u2019s approved, you can add submissions here.',
      draftOnt: s.ont === 'draft',
      readyOnt: s.ont !== 'draft',
      toOnt: this.nav('ontology'),
      hasTask: s.tabs.some((y) => y.open),
      gridCss: s.at < 0 ? 'block' : 'none',
      homeName: bySub ? 'Submissions' : 'Fields',
      homeOn: s.at < 0 ? 'true' : 'false',
      top: this.props.top || '0px',
      home: () => {
        this.up({ at: -1 });
        this.top();
      },
      homeBg: s.at < 0 ? '#F6F6F3' : '#ECECE7',
      tabs: tabs,
      views: [
        ['sub', 'By submission', I.rows, N],
        ['field', 'By field', I.fields, ALL.length],
      ].map(([k, label, icon, c]) => {
        const on = s.view === k;
        return {
          label: label,
          icon: icon,
          n: c,
          on: on ? 'true' : 'false',
          bg: on ? '#FFFFFF' : 'transparent',
          sh: on ? '0 1px 3px rgba(23,25,28,.16)' : 'none',
          fg: on ? '#17191C' : '#3E434A',
          pick: () => this.up({ view: k, filter: 'all', sel: [], q: '', menu: null, toast: null }),
        };
      }),
      q: s.q,
      onQ: (e) => this.up({ q: e.target.value }),
      qLabel: bySub ? 'Name or SUB ID' : 'Find a field',
      bySub: bySub,
      canAdd: bySub && s.ont !== 'draft',
      byField: !bySub,
      toggleAdd: () => this.addTab(),
      hasToast: !!s.toast && (!s.toast.run || s.toast.run.some((k) => s.live.indexOf(k) >= 0)),
      toast: s.toast
        ? { text: s.toast.text, act: s.toast.act || '', go: s.toast.go || (() => {}), x: () => this.up({ toast: null }) }
        : { text: '', act: '' },
      hasNudge: !!nudge,
      nudge: nudge || { text: '', act: '', icon: '' },
      pills: bySub ? subPills : fieldPills,
      rows: bySub ? rows : [],
      frows: bySub ? [] : frows,
      empty: bySub ? !rows.length : !frows.length,
      moreText: narrowed
        ? ''
        : s.more
          ? 'Show fewer fields'
          : 'Show ' +
            rest +
            ' more fields' +
            (restK.every((k) => k === 'approved') ? ', all approved' : restK.every((k) => k === 'locked') ? ', all waiting for validation' : ''),
      toggleMore: () => this.up({ more: !s.more }),
      hasSel: n > 0,
      selText: n + (bySub ? (n === 1 ? ' submission' : ' submissions') : n === 1 ? ' field' : ' fields') + ' selected',
      selClear: () => this.up({ sel: [] }),
      selIcon: bySub ? I.bot : I.opt,
      selAct: bySub ? 'Trigger validation for ' + n : 'Optimize ' + n + (n === 1 ? ' field' : ' fields'),
      selGo: () => (bySub ? this.validate(s.sel) : this.optimize(s.sel)),
    };
  }
  stop(id) {
    this.up((s) => ({ live: s.live.filter((k) => k !== id), menu: null, subs: s.subs.map((x) => (x.id === id ? stopSub(x) : x)) }));
  }

  tabView(t, i) {
    const s = this.S,
      on = s.at === i;
    const base = {
      open: t.open,
      bg: on ? '#FFFFFF' : '#ECECE7',
      stay: () => {
        this.next = null;
      },
      disp: on ? 'block' : 'none',
      show: () => this.up({ at: i }),
      close: () => this.shut(i, t.id || t.cur || t.of),
      isEdit: false,
      isReview: false,
      isAdd: false,
      isOpt: false,
    };
    if (!t.open) return base;
    const done = (o) => ({ ...base, ...o, closeLabel: 'Close ' + o.title });
    if (t.kind === 'edit') {
      this.closers = this.closers || {};
      this.regs = this.regs || {};
      this.dones = this.dones || {};
      this.regs[i] =
        this.regs[i] ||
        ((fn, focus) => {
          this.closers[i] = fn;
          (this.focusers = this.focusers || {})[i] = focus;
        });
      this.dones[i] = this.dones[i] || ((r) => this.editDone(i, t.id, r));
      return done({
        isEdit: true,
        title: t.who.name + ' · Edit ground truth',
        icon: I.edit,
        who: t.who,
        register: this.regs[i],
        done: this.dones[i],
        close: () => {
          this.up({ at: i });
          if (this.closers[i]) this.closers[i]();
          else this.shut(i, t.id);
        },
      });
    }
    if (t.kind === 'add') {
      this.closers = this.closers || {};
      this.regs = this.regs || {};
      this.dones = this.dones || {};
      this.regs[i] =
        this.regs[i] ||
        ((fn) => {
          this.closers[i] = fn;
        });
      this.dones[i] = this.dones[i] || ((x) => this.addDone(i, x));
      return done({
        isAdd: true,
        title: 'Add submissions',
        icon: I.plus,
        start: t.start,
        register: this.regs[i],
        done: this.dones[i],
        close: () => {
          this.up({ at: i });
          if (this.closers[i]) this.closers[i]();
          else this.shut(i, null);
        },
      });
    }
    if (t.kind === 'review') {
      this.closers = this.closers || {};
      this.regs = this.regs || {};
      this.dones = this.dones || {};
      this.regs[i] =
        this.regs[i] ||
        ((fn, focus) => {
          this.closers[i] = fn;
          (this.focusers = this.focusers || {})[i] = focus;
        });
      this.dones[i] = this.dones[i] || ((d) => this.reviewDone(i, d));
      return done({
        isReview: true,
        title: t.title + (t.who.items.length ? ' · Review' : ' · Audit'),
        icon: I.review,
        who: t.who,
        register: this.regs[i],
        done: this.dones[i],
        close: () => {
          this.up({ at: i });
          if (this.closers[i]) this.closers[i]();
          else this.shut(i, t.id);
        },
      });
    }
    const c = t.cur,
      L = LABEL[c];
    return done({
      isOpt: true,
      title: L + ' · Approve prompt',
      icon: I.approve,
      code: c,
      opt: s.opt[c],
      subs: s.subs,
      act: (what) => {
        if (what === 'approve') {
          this.up((z) => ({ opt: approveOpt(z.opt, c) }));
          this.shut(i, c, { text: 'The prompt for ' + lower(L) + ' is approved and with QA.' });
        }
        if (what === 'start') {
          this.shut(i, c);
          this.optimize([c]);
        }
      },
    });
  }
}
```

### E7. AddSubmissionsComponent

Selector `app-add-submissions`. Work tab: add submissions. Uses no other component. Imports from the base class, icons, data.ts, intake.ts.

Gets in `props`: `startKind`, `onDone`, `register`, `onStay`.

**Template**

```html
<div style="background: #f6f6f3; font-family: Inter, system-ui, sans-serif; color: #17191c; font-size: 14px; font-variant-numeric: tabular-nums">
  @if (vm().ask) {
    <div
      role="alertdialog"
      aria-label="Submissions not saved yet"
      style="display: flex; align-items: center; gap: 12px; flex-wrap: wrap; padding: 12px 24px; background: #fbefd6; color: #5c3b00"
    >
      <app-icon name="circle-alert" [size]="18" color="#7A4E00"></app-icon><span style="flex: 1 1 240px; font-weight: 500">{{ vm().askText }}</span
      ><button type="button" class="b sm" (click)="vm().leave($event)">{{ vm().askYes }}</button
      ><button type="button" class="b sm" (click)="vm().stay($event)">Keep going</button>
    </div>
  }

  <main style="max-width: 1040px; margin: 0 auto; padding: 26px 24px 48px; box-sizing: border-box">
    <h1 class="h1">Add submissions</h1>
    <p style="margin: 6px 0 20px; font-size: 14.5px; line-height: 1.55; color: #3e434a">
      Each email becomes one submission. Its attachments are taken out and saved for you.
    </p>
    <div role="radiogroup" [attr.aria-label]="vm().kindLabel" style="display: flex; gap: 12px; flex-wrap: wrap">
      @for (k of vm().kinds; track $index) {
        <button type="button" role="radio" [attr.aria-checked]="k.on" (click)="k.pick($event)" class="kd" style="border-color: {{ k.bd }}">
          <span
            aria-hidden="true"
            style="flex: none; width: 40px; height: 40px; border-radius: 11px; background: {{ k.tile }}; color: {{
              k.ink
            }}; display: flex; align-items: center; justify-content: center"
            ><svg
              width="21"
              height="21"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="2"
              stroke-linecap="round"
              stroke-linejoin="round"
              aria-hidden="true"
            >
              <path [attr.d]="k.icon"></path></svg></span
          ><span style="flex: 1"
            ><span style="display: block; font-size: 15px; font-weight: 600">{{ k.t }}</span
            ><span style="display: block; margin-top: 2px; line-height: 1.5; color: #3e434a">{{ k.d }}</span></span
          ><span
            aria-hidden="true"
            style="flex: none; box-sizing: border-box; width: 18px; height: 18px; margin-top: 2px; border-radius: 50%; border: {{ k.dot }}"
          ></span>
        </button>
      }
    </div>
    <section class="card" aria-label="Emails" style="margin-top: 16px; padding: 20px 22px 22px">
      <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 14px">
        <h2 class="h2" style="flex: 1; font-size: 16px">Emails</h2>
        @if (vm().any) {
          <span style="color: #5b6068">{{ vm().count }}</span>
        }

        @if (vm().canMore) {
          <label class="b sm fl"
            ><app-icon name="plus" [size]="16"></app-icon>Add more emails<input
              type="file"
              accept=".eml"
              multiple
              (change)="vm().mz.choose($event)"
              style="position: absolute; width: 1px; height: 1px; opacity: 0"
          /></label>
        }
      </div>

      @if (vm().none) {
        <div
          (dragover)="vm().mz.over($event)"
          (dragleave)="vm().mz.out($event)"
          (drop)="vm().mz.drop($event)"
          style="display: flex; flex-direction: column; align-items: center; gap: 4px; padding: 26px 24px; border: 1.5px dashed {{
            vm().mz.bd
          }}; border-radius: 12px; background: {{ vm().mz.bg }}; text-align: center"
        >
          <app-icon name="mails" [size]="28" color="#164A84"></app-icon
          ><span style="margin-top: 6px; font-size: 15px; font-weight: 600">{{ vm().mz.head }}</span
          ><span style="max-width: 480px; line-height: 1.5; color: #3e434a">{{ vm().mz.text }}</span
          ><span style="display: flex; gap: 8px; flex-wrap: wrap; justify-content: center; margin-top: 12px"
            ><label class="b fl"
              ><app-icon name="upload" [size]="16"></app-icon>Choose emails<input
                type="file"
                accept=".eml"
                multiple
                (change)="vm().mz.choose($event)"
                style="position: absolute; width: 1px; height: 1px; opacity: 0" /></label
            ><button type="button" class="b" (click)="vm().example($event)">Use example files</button></span
          >
        </div>
      }

      @if (vm().any) {
        <div
          role="status"
          style="display: flex; align-items: center; gap: 10px; margin-bottom: 16px; padding: 11px 14px; border-radius: 10px; background: {{
            vm().say.bg
          }}; color: {{ vm().say.fg }}; font-weight: 500; line-height: 1.45"
        >
          <span class="{{ vm().say.cls }}" style="flex: none; display: flex"
            ><svg
              width="18"
              height="18"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="2"
              stroke-linecap="round"
              stroke-linejoin="round"
              aria-hidden="true"
            >
              <path [attr.d]="vm().say.icon"></path></svg></span
          ><span>{{ vm().say.text }}</span>
        </div>
        <div class="er" style="grid-template-columns: {{ vm().cols }}">
          <span></span><span class="eh">Submission name</span><span class="eh">Broker</span><span class="eh">Documents</span>
          @if (vm().move) {
            <span class="eh">Expected values</span>
          }
          <span></span>
        </div>

        @for (m of vm().emails; track $index) {
          <div style="border-top: 1px solid #ecece7; padding: 11px 0">
            <div class="er" style="grid-template-columns: {{ vm().cols }}">
              <span
                style="width: 34px; height: 34px; border-radius: 9px; background: {{ m.tile }}; color: {{
                  m.ink
                }}; display: flex; align-items: center; justify-content: center"
                ><svg
                  width="18"
                  height="18"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="1.9"
                  stroke-linecap="round"
                  stroke-linejoin="round"
                  aria-hidden="true"
                >
                  <path [attr.d]="m.icon"></path></svg
              ></span>

              @if (m.ready) {
                <input class="in" [value]="m.name" (input)="m.onName($event)" [attr.aria-label]="m.nameLabel" style="height: 36px" />
              }

              @if (m.ready) {
                <input class="in" [value]="m.broker" (input)="m.onBroker($event)" [attr.aria-label]="m.brokerLabel" style="height: 36px" />
              }

              @if (m.ready) {
                <button type="button" class="dl" (click)="m.flip($event)" [attr.aria-expanded]="m.exp">
                  <span style="display: flex; color: #22663a"><app-icon name="check" [size]="15"></app-icon></span>{{ m.docs
                  }}<span style="display: flex; transform: rotate({{ m.turn }})"><app-icon name="chevron-right" [size]="15"></app-icon></span>
                </button>
              }

              @if (m.showGt) {
                <span style="line-height: 1.4"
                  ><span style="display: block; font-weight: 500; color: {{ m.gtFg }}">{{ m.gt }}</span>
                  @if (m.gt2) {
                    <span style="display: block; font-size: 12.5px; color: #5b6068">{{ m.gt2 }}</span>
                  }
                </span>
              }

              @if (m.notReady) {
                <span style="grid-column: {{ m.span }}; min-width: 0; line-height: 1.4"
                  ><span style="display: block; font-weight: 500; overflow-wrap: anywhere">{{ m.file }}</span
                  ><span style="display: flex; align-items: center; gap: 8px; margin-top: 1px; font-size: 13px; color: {{ m.fg }}"
                    ><span class="{{ m.cls }}" style="display: flex"
                      ><svg
                        width="14"
                        height="14"
                        viewBox="0 0 24 24"
                        fill="none"
                        stroke="currentColor"
                        stroke-width="2.3"
                        stroke-linecap="round"
                        stroke-linejoin="round"
                        aria-hidden="true"
                      >
                        <path [attr.d]="m.mark"></path></svg></span
                    >{{ m.step }}</span
                  ></span
                >
              }

              <span style="display: flex; justify-content: flex-end; gap: 4px">
                @if (m.bad) {
                  <button type="button" class="b sm" (click)="m.again($event)">Try again</button>
                }

                @if (m.canCut) {
                  <button type="button" class="ib" (click)="m.cut($event)" [attr.aria-label]="m.cutLabel">
                    <app-icon name="x" [size]="16" color="#3E434A"></app-icon>
                  </button>
                }
              </span>
            </div>

            @if (m.open) {
              <div style="margin: 10px 0 2px 48px; padding: 4px 14px; border-radius: 10px; background: #f6f6f3">
                @for (d of m.files; track $index) {
                  <div style="display: flex; align-items: center; gap: 10px; padding: 7px 0">
                    <span style="display: flex; color: #3e434a"
                      ><svg
                        width="16"
                        height="16"
                        viewBox="0 0 24 24"
                        fill="none"
                        stroke="currentColor"
                        stroke-width="2"
                        stroke-linecap="round"
                        stroke-linejoin="round"
                        aria-hidden="true"
                      >
                        <path [attr.d]="d.icon"></path></svg></span
                    ><span style="flex: 1; min-width: 0; overflow-wrap: anywhere">{{ d.name }}</span
                    ><span style="color: #5b6068">{{ d.type }}</span>
                  </div>
                }
              </div>
            }
          </div>
        }
      }

      @if (vm().left) {
        <p role="alert" style="margin: 12px 0 0; line-height: 1.5; color: #7a4e00">{{ vm().left }}</p>
      }
    </section>

    @if (vm().move) {
      <section class="card" aria-label="Expected values" style="margin-top: 16px; padding: 20px 22px 22px">
        <h2 class="h2" style="margin-bottom: 14px; font-size: 16px">Expected values</h2>

        @if (vm().noVals) {
          <div
            (dragover)="vm().vz.over($event)"
            (dragleave)="vm().vz.out($event)"
            (drop)="vm().vz.drop($event)"
            style="display: flex; flex-direction: column; align-items: center; gap: 4px; padding: 26px 24px; border: 1.5px dashed {{
              vm().vz.bd
            }}; border-radius: 12px; background: {{ vm().vz.bg }}; text-align: center"
          >
            <app-icon name="file-braces" [size]="28" color="#164A84"></app-icon
            ><span style="margin-top: 6px; font-size: 15px; font-weight: 600">{{ vm().vz.head }}</span
            ><span style="max-width: 480px; line-height: 1.5; color: #3e434a">{{ vm().vz.text }}</span
            ><span style="display: flex; gap: 8px; flex-wrap: wrap; justify-content: center; margin-top: 12px"
              ><label class="b fl"
                ><app-icon name="upload" [size]="16"></app-icon>Choose file<input
                  type="file"
                  accept=".jsonl"
                  (change)="vm().vz.choose($event)"
                  style="position: absolute; width: 1px; height: 1px; opacity: 0" /></label
            ></span>
          </div>
        }

        @if (vm().hasVals) {
          <div style="display: flex; align-items: center; gap: 14px">
            <span
              style="
                flex: none;
                width: 34px;
                height: 34px;
                border-radius: 9px;
                background: #eeeeea;
                color: #3e434a;
                display: flex;
                align-items: center;
                justify-content: center;
              "
              ><app-icon name="file-braces" [size]="18"></app-icon></span
            ><span style="flex: 1; min-width: 0; line-height: 1.4"
              ><span style="display: block; font-weight: 500; overflow-wrap: anywhere">{{ vm().vf.file }}</span
              ><span style="display: flex; align-items: center; gap: 8px; margin-top: 1px; font-size: 13px; color: {{ vm().vf.fg }}"
                ><span class="{{ vm().vf.cls }}" style="display: flex"
                  ><svg
                    width="14"
                    height="14"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    stroke-width="2.3"
                    stroke-linecap="round"
                    stroke-linejoin="round"
                    aria-hidden="true"
                  >
                    <path [attr.d]="vm().vf.mark"></path></svg></span
                >{{ vm().vf.text }}</span
              ></span
            >
            @if (vm().idle) {
              <button type="button" class="ib" (click)="vm().vf.cut($event)" aria-label="Remove the expected values file">
                <app-icon name="x" [size]="16" color="#3E434A"></app-icon>
              </button>
            }
          </div>
        }

        <button type="button" class="dl" (click)="vm().flipLine($event)" [attr.aria-expanded]="vm().lineExp" style="margin-top: 12px">
          <span style="display: flex; transform: rotate({{ vm().lineTurn }})"><app-icon name="chevron-right" [size]="15"></app-icon></span>What one
          line looks like
        </button>

        @if (vm().lineOn) {
          <pre
            style="
              margin: 8px 0 0;
              padding: 14px 16px;
              border-radius: 10px;
              background: #f6f6f3;
              font-family: &quot;JetBrains Mono&quot;, ui-monospace, Menlo, monospace;
              font-size: 12.5px;
              line-height: 1.6;
              white-space: pre-wrap;
              overflow-wrap: anywhere;
            "
            >{{ vm().line }}</pre
          >
          <p style="margin: 8px 0 0; line-height: 1.5; color: #5b6068">One line per email. We match them by the email’s file name.</p>
        }
      </section>
    }

    <div style="display: flex; gap: 10px; align-items: center; flex-wrap: wrap; margin-top: 20px">
      <button type="button" class="b {{ vm().saveCls }}" (click)="vm().save($event)">
        <app-icon name="save" [size]="17"></app-icon>Save and close</button
      ><button type="button" class="b" (click)="vm().cancel($event)">Cancel</button><span style="color: #5b6068">{{ vm().hint }}</span>
    </div>
  </main>
</div>
```

**Styles**

```css
.lb {
  display: block;
  font-size: 13.5px;
  font-weight: 500;
}
.lb .in {
  margin-top: 6px;
  display: block;
}
.kd {
  flex: 1 1 300px;
  display: flex;
  align-items: flex-start;
  gap: 13px;
  padding: 15px 16px;
  border: 1.5px solid;
  border-radius: 13px;
  background: #ffffff;
  text-align: left;
  cursor: pointer;
}
.kd:hover {
  background: #fafaf8;
}
.fl {
  position: relative;
}
.fl:focus-within {
  outline: 2px solid #1d5fa8;
  outline-offset: 1px;
}
.er {
  display: grid;
  gap: 0 14px;
  align-items: center;
}
.eh {
  font-size: 12.5px;
  font-weight: 600;
  color: #5b6068;
  padding: 0 0 9px;
}
.dl {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  height: 32px;
  padding: 0;
  border: none;
  background: transparent;
  font-size: 14px;
  font-weight: 500;
  color: #1d5fa8;
  cursor: pointer;
  white-space: nowrap;
}
.dl:hover {
  text-decoration: underline;
}
```

**Logic**

```js
const K = {
  fresh: ICONS['file-plus'],
  move: ICONS['folder-input'],
  mail: ICONS['mail'],
  sheet: ICONS['file-spreadsheet'],
  zip: ICONS['file-archive'],
  json: ICONS['file-braces'],
  doc: ICONS['file-text'],
  load: ICONS['loader-circle'],
  wait: ICONS['clock'],
  ok: ICONS['check'],
  done: ICONS['circle-check'],
  bad: ICONS['circle-x'],
  warn: ICONS['triangle-alert'],
};
const MAX = 10,
  STEPS = ['Waiting', 'Uploading', 'Taking out the attachments', 'Saving the documents'];
// Example emails. Each one unpacks into the email itself and its attachments.
const mailOf = (name, broker, more) => {
  const n = name.split(' ')[0];
  return {
    file: 'RE_' + n + ' renewal.eml',
    name: name,
    broker: broker,
    atts: ['ACORD125_' + n + '.pdf', 'ACORD127_' + n + '.pdf', n + '_fleet_2026.xlsx', 'Scan_0412.pdf'],
    ...(more || {}),
  };
};
const EX = {
  new: () => [
    mailOf('Orchard Farms', 'HUB'),
    mailOf('Bluebird Catering', 'Marsh'),
    mailOf('Canyon Rentals', 'WTW'),
    mailOf('Ridgeway Lumber', 'Aon', { fail: 1 }),
  ],
  move: () => [
    mailOf('Beacon Freight', 'Aon'),
    mailOf('Twin Rivers Towing', 'Gallagher'),
    mailOf('Maple Ridge Dairy', 'Lockton'),
    mailOf('Ironwood Paving', 'HUB'),
    mailOf('Cascade Couriers', 'Marsh'),
    mailOf('Prairie Haulage', 'WTW'),
    mailOf('Silver Lake Foods', 'Aon'),
    mailOf('Falcon Roofing', 'Gallagher'),
    mailOf('Stonegate Movers', 'Lockton'),
    mailOf('Juniper Landscaping', 'HUB'),
  ],
};
const EXV = {
  file: 'expected_values.jsonl',
  lines: ['Beacon', 'Twin', 'Maple', 'Ironwood', 'Cascade', 'Prairie', 'Silver', 'Falcon', 'Stonegate', 'Juniper'].map((n) => ({
    email: 'RE_' + n + ' renewal.eml',
    gap: n === 'Twin' ? ['vehicle_count', 'claim_count'] : [],
  })),
  broken: 0,
};
const typeOf = (n) =>
  /\.eml$/i.test(n)
    ? 'Broker email'
    : /125/.test(n)
      ? 'ACORD 125 application'
      : /127/.test(n)
        ? 'ACORD 127 auto'
        : /fleet|vehicle|schedule/i.test(n)
          ? 'Vehicle schedule'
          : /driver/i.test(n)
            ? 'Driver list'
            : /loss|scan/i.test(n)
              ? 'Loss run'
              : 'Supplemental application';
const LINE =
  '{"email_file": "RE_Beacon renewal.eml",\n "values": {"insured_name": "Beacon Freight, Inc.", "vehicle_count": "18", ...},\n "document_types": {"ACORD125_Beacon.pdf": "ACORD 125 application", ...}}';
// In the real app the backend does both of these. Here they read a dropped file well enough to show its own subject, sender and attachments.
function readEml(file, text) {
  const cut = text.replace(/\r/g, ''),
    head = cut.split('\n\n')[0].replace(/\n[ \t]+/g, ' '),
    h = (k) => ((head.match(new RegExp('^' + k + ':\\s*(.+)$', 'im')) || [])[1] || '').trim();
  if (!/^(from|subject|received|mime-version):/im.test(head)) return { file: file, atts: [], broken: 1 };
  const atts = [];
  cut.replace(/filename="?([^"\n;]+)"?/gi, (_, n) => {
    if (atts.indexOf(n.trim()) < 0) atts.push(n.trim());
    return _;
  });
  const subj = /=\?/.test(h('Subject'))
      ? ''
      : h('Subject')
          .replace(/^((re|fw|fwd):\s*)+/i, '')
          .replace(/[\s,:–-]*\b(renewal|submission|new business|commercial auto|quote)\b.*$/i, ''),
    dom = (h('From').match(/@([^.>\s]+)/) || [])[1] || '';
  return {
    file: file,
    name: subj || file.replace(/\.eml$/i, '').replace(/_/g, ' '),
    broker: dom ? dom[0].toUpperCase() + dom.slice(1) : '',
    atts: atts,
  };
}
function readLines(file, text) {
  let broken = 0;
  const lines = [];
  text
    .split('\n')
    .map((l) => l.trim())
    .filter(Boolean)
    .forEach((l) => {
      try {
        const j = JSON.parse(l),
          v = {};
        ALL.forEach((c) => {
          const x = (j.values || {})[c];
          if (x !== undefined && x !== null && x !== '') v[c] = String(x);
        });
        if (!j.email_file) throw 0;
        lines.push({ email: String(j.email_file), values: v, types: j.document_types || {}, gap: ALL.filter((c) => !v[c]) });
      } catch (e) {
        broken++;
      }
    });
  return { file: file, lines: lines, broken: broken };
}
export class AddSubmissionsComponent extends Intake {
  init(props) {
    const k = (props && props.startKind) || 'new';
    this.state = { ...this.begin(k === 'batch' ? 'new' : k), emails: [], vals: null, valsBusy: false, left: '', over: '', line: false, ask: false };
  }
  componentDidMount() {
    if (this.props.register)
      this.props.register(() => {
        if (this.state.emails.length || this.state.vals) this.setState({ ask: true });
        else this.leave();
      });
    if (this.props.startKind === 'batch') this.setState({ emails: EX.new().map((m, i) => ({ ...m, step: [4, 4, 2, 1][i] })) }); // the canvas shows a batch that is still running
    if (this.props.startKind === 'filled') this.setState({ emails: EX.move().map((m) => ({ ...m, step: 4 })), vals: EXV });
  }
  leave() {
    if (this.t) clearTimeout(this.t);
    if (this.props.onDone) this.props.onDone(null);
  }
  // ---------- the batch: every email goes through the same steps, up to five at a time ----------
  busy(s) {
    return s.valsBusy || s.emails.some((m) => m.step < 4 && !m.bad);
  }
  run() {
    if (this.t) clearTimeout(this.t);
    this.t = setTimeout(() => {
      this.setState((s) => {
        let n = 0;
        return {
          emails: s.emails.map((m) =>
            m.step >= 4 || m.bad || n++ >= 5 ? m : m.broken || (m.fail && m.step === 2) ? { ...m, bad: 1 } : { ...m, step: m.step + 1 },
          ),
        };
      });
      this.setState((s) => {
        if (s.emails.some((m) => m.step < 4 && !m.bad)) this.run();
        return {};
      });
    }, 550);
  }
  addMails(list) {
    // list: emails that were read. Keeps the first ten, without repeats.
    this.setState((s) => {
      const seen = s.emails.map((m) => m.file),
        fresh = list.filter((m) => seen.indexOf(m.file) < 0 && seen.push(m.file)),
        room = MAX - s.emails.length,
        take = fresh.slice(0, room),
        over = fresh.length - take.length,
        twice = list.length - fresh.length;
      return {
        emails: s.emails.concat(take.map((m) => ({ ...m, step: 0 }))),
        left: [
          over ? 'You can add up to ' + MAX + ' emails at a time. ' + plural(over, 'email') + (over === 1 ? ' was' : ' were') + ' left out.' : '',
          twice ? plural(twice, 'email') + (twice === 1 ? ' is' : ' are') + ' already in the list.' : '',
          s.left,
        ]
          .filter(Boolean)
          .join(' '),
      };
    });
    this.run();
  }
  setVals(v) {
    this.setState({ vals: v, valsBusy: true });
    setTimeout(() => this.setState({ valsBusy: false }), 1200);
  }
  take(files) {
    // whatever was dropped or chosen, in either area
    const all = Array.from(files || []),
      eml = all.filter((f) => /\.eml$/i.test(f.name)),
      jl = this.state.kind === 'move' ? all.filter((f) => /\.jsonl$/i.test(f.name)) : [],
      other = all.length - eml.length - jl.length;
    if (!all.length) return;
    this.setState({
      over: '',
      left: other
        ? plural(other, 'file') +
          (other === 1 ? ' is' : ' are') +
          ' not an .eml ' +
          (this.state.kind === 'move' ? 'or .jsonl ' : '') +
          'file and ' +
          (other === 1 ? 'was' : 'were') +
          ' left out.'
        : '',
    });
    if (eml.length)
      Promise.all(
        eml.map((f) =>
          f.text().then(
            (x) => readEml(f.name, x),
            () => ({ file: f.name, atts: [], broken: 1 }),
          ),
        ),
      ).then((l) => this.addMails(l));
    if (jl.length) jl[0].text().then((x) => this.setVals(readLines(jl[0].name, x)));
  }
  zone(k, head, text) {
    const on = this.state.over === k;
    return {
      head: head,
      text: text,
      bd: on ? '#2F6FBE' : '#A9A9A2',
      bg: on ? '#E6EFFA' : '#FAFAF8',
      over: (e) => {
        e.preventDefault();
        if (!on) this.setState({ over: k });
      },
      out: () => this.setState({ over: '' }),
      drop: (e) => {
        e.preventDefault();
        this.setState({ over: '' });
        this.take(e.dataTransfer && e.dataTransfer.files);
      },
      choose: (e) => {
        this.take(e.target.files);
        e.target.value = '';
      },
    };
  }
  renderVals() {
    const s = this.state,
      move = s.kind === 'move',
      busy = this.busy(s),
      N = s.emails.length,
      T = ALL.length,
      good = s.emails.filter((m) => m.step >= 4),
      failed = s.emails.filter((m) => m.bad),
      can = !busy && good.length > 0 && (!move || !!s.vals);
    const set = (i, p) => this.setState((z) => ({ emails: z.emails.map((m, k) => (k === i ? { ...m, ...p } : m)) })),
      lineOf = (m) => (s.vals && !s.valsBusy ? s.vals.lines.find((l) => l.email.toLowerCase() === m.file.toLowerCase()) : null);
    const docs = good.reduce((n, m) => n + m.atts.length + 1, 0),
      extra = s.vals ? s.vals.lines.filter((l) => !s.emails.some((m) => m.file.toLowerCase() === l.email.toLowerCase())).length : 0,
      hit = s.vals ? s.vals.lines.length - extra : 0;
    const icon = (n) => (/\.eml$/i.test(n) ? K.mail : /\.(xlsx|xls|csv)$/i.test(n) ? K.sheet : /\.zip$/i.test(n) ? K.zip : K.doc);
    const flat = !N
      ? null
      : busy && s.emails.some((m) => m.step < 4 && !m.bad)
        ? {
            bg: '#E6EFFA',
            fg: '#123D6E',
            icon: K.load,
            cls: 'pulse',
            text: good.length + ' of ' + plural(N, 'email') + ' done. Keep this tab open until the whole batch is done.',
          }
        : failed.length
          ? {
              bg: '#FBEFD6',
              fg: '#5C3B00',
              icon: K.warn,
              cls: '',
              text:
                good.length +
                ' of ' +
                plural(N, 'email') +
                ' done. ' +
                (failed.length === 1
                  ? '1 couldn\u2019t be opened and won\u2019t be added.'
                  : failed.length + ' couldn\u2019t be opened and won\u2019t be added.') +
                ' Try again, or save the rest.',
            }
          : {
              bg: '#E5F2E8',
              fg: '#1C5530',
              icon: K.done,
              cls: '',
              text: (N === 1 ? 'The email is done. ' : 'All ' + N + ' emails are done. ') + plural(docs, 'document') + ' saved.',
            };
    return {
      ask: s.ask,
      askText: busy ? 'The batch is still running. Stop it and close?' : 'These submissions aren\u2019t saved yet. Close anyway?',
      askYes: busy ? 'Stop and close' : 'Close without saving',
      stay: () => {
        this.setState({ ask: false });
        if (this.props.onStay) this.props.onStay();
      },
      leave: () => this.leave(),
      cancel: () => {
        if (N || s.vals) this.setState({ ask: true });
        else this.leave();
      },
      kindLabel: 'What are you adding?',
      kinds: this.kindsOf(
        'You have the emails only. You enter the ground truth afterwards.',
        'You have the emails and a file with the expected values. We fill in the ground truth.',
      ).map((k, i) => ({
        ...k,
        pick: () => {
          if (!busy) this.setState({ kind: i ? 'move' : 'new', vals: null, left: '' });
        },
      })),
      move: move,
      none: !N,
      any: N > 0,
      idle: !busy,
      count: N + ' of ' + MAX,
      canMore: N > 0 && N < MAX && !busy,
      cols: '34px minmax(0, 1.25fr) minmax(0, 1fr) 140px ' + (move ? '180px ' : '') + '112px',
      say: flat || { bg: '', fg: '', icon: '', cls: '', text: '' },
      left: s.left,
      mz: this.zone(
        'mail',
        'Drop your .eml files here',
        'Up to ' + MAX + ' at a time. Attachments, such as ACORDs and loss runs, come along by themselves.',
      ),
      example: () => {
        this.setState({ left: '' });
        this.addMails(EX[s.kind]());
        if (move) this.setVals(EXV);
      },
      emails: s.emails.map((m, i) => {
        const ok = m.step >= 4,
          l = ok && move ? lineOf(m) : null,
          n = l ? T - l.gap.length : 0;
        return {
          ready: ok,
          notReady: !ok,
          bad: !!m.bad,
          canCut: !busy,
          file: m.file,
          name: m.name,
          broker: m.broker,
          onName: (e) => set(i, { name: e.target.value }),
          onBroker: (e) => set(i, { broker: e.target.value }),
          nameLabel: 'Submission name for ' + m.file,
          brokerLabel: 'Broker for ' + m.file,
          icon: K.mail,
          tile: m.bad ? '#FBE7E7' : '#E6EFFA',
          ink: m.bad ? '#A12B2B' : '#164A84',
          docs: plural(m.atts.length + 1, 'document'),
          exp: m.open ? 'true' : 'false',
          turn: m.open ? '90deg' : '0deg',
          open: ok && !!m.open,
          flip: () => set(i, { open: !m.open }),
          files: [m.file]
            .concat(m.atts)
            .map((f) => ({
              name: f,
              icon: icon(f),
              type: l ? (l.types ? l.types[f] || (/\.eml$/i.test(f) ? 'Broker email' : 'No type in the file') : typeOf(f)) : 'Saved',
            })),
          showGt: ok && move,
          gt: !move
            ? ''
            : l
              ? n + ' of ' + T + ' filled in'
              : s.vals && !s.valsBusy
                ? 'Not in the file'
                : s.vals
                  ? 'Reading'
                  : 'Waiting for the file',
          gt2: l && l.gap.length ? 'Missing ' + namesOf(l.gap, 2) : !l && s.vals && !s.valsBusy ? 'You enter these by hand' : '',
          gtFg: l ? (l.gap.length ? '#7A4E00' : '#22663A') : s.vals && !s.valsBusy ? '#7A4E00' : '#5B6068',
          span: 'span ' + (move ? 4 : 3),
          step: m.bad ? 'Couldn\u2019t open this email' : STEPS[m.step] || '',
          mark: m.bad ? K.bad : m.step ? K.load : K.wait,
          cls: !m.bad && m.step ? 'pulse' : '',
          fg: m.bad ? '#A12B2B' : m.step ? '#164A84' : '#5B6068',
          again: () => {
            set(i, { bad: 0, step: 0, fail: 0 });
            this.run();
          },
          cutLabel: 'Remove ' + m.file,
          cut: () => this.setState((z) => ({ emails: z.emails.filter((_, k) => k !== i), left: '' })),
        };
      }),
      noVals: !s.vals,
      hasVals: !!s.vals,
      vz: this.zone('vals', 'Drop the .jsonl file here', 'One line per email, with the expected field values and the document types.'),
      vf: s.vals
        ? {
            file: s.vals.file,
            mark: s.valsBusy ? K.load : hit && !extra && !s.vals.broken ? K.ok : K.warn,
            cls: s.valsBusy ? 'pulse' : '',
            fg: s.valsBusy ? '#164A84' : hit && !extra && !s.vals.broken ? '#22663A' : '#7A4E00',
            text: s.valsBusy
              ? 'Reading'
              : plural(s.vals.lines.length, 'line') +
                ' read, ' +
                hit +
                ' matched to an email.' +
                (extra ? ' ' + extra + (extra === 1 ? ' has' : ' have') + ' no email here and will be skipped.' : '') +
                (s.vals.broken ? ' ' + plural(s.vals.broken, 'line') + ' couldn\u2019t be read.' : ''),
            cut: () => this.setState({ vals: null }),
          }
        : { file: '', mark: '', cls: '', fg: '', text: '', cut: () => {} },
      line: LINE,
      lineOn: s.line,
      lineExp: s.line ? 'true' : 'false',
      lineTurn: s.line ? '90deg' : '0deg',
      flipLine: () => this.setState({ line: !s.line }),
      saveCls: can ? 'pri' : 'off',
      hint: !N
        ? 'Add your emails first.'
        : busy
          ? 'Wait until the whole batch is done.'
          : !good.length
            ? 'No email could be opened.'
            : move && !s.vals
              ? 'Add the expected values file too.'
              : plural(good.length, 'submission') + ' will be added to the workbench.',
      save: () => {
        if (!can || !this.props.onDone) return;
        this.props.onDone({
          list: good.map((m) => {
            const l = move && lineOf(m);
            return {
              name: (m.name || '').trim() || m.file,
              broker: (m.broker || '').trim() || 'No broker',
              docs: m.atts.length + 1,
              file: l ? s.vals.file : '',
              gap: l ? l.gap : ALL,
              values: l && l.values,
            };
          }),
        });
      },
    };
  }
}
```

### E8. EditGroundTruthComponent

Selector `app-edit-ground-truth`. Work tab: enter or review ground truth. Uses no other component. Imports from the base class, icons.

Gets in `props`: `who`, `onDone`, `register`, `onStay`, `top`.

**Template**

```html
<div style="background: #f6f6f3; font-family: Inter, system-ui, sans-serif; color: #17191c; font-size: 14px; font-variant-numeric: tabular-nums">
  @if (vm().open) {
    <header
      style="position: sticky; top: {{
        vm().top
      }}; z-index: 5; display: flex; align-items: center; gap: 14px 28px; flex-wrap: wrap; padding: 14px 24px; background: #FFFFFF; border-bottom: 1px solid #E4E4DF"
    >
      <div style="min-width: 0">
        <h1 style="margin: 0; font-size: 20px; font-weight: 600; letter-spacing: -0.02em; line-height: 1.25">{{ vm().who.name }}</h1>
        <div style="font-size: 13px; color: #5b6068; margin-top: 2px">{{ vm().who.id }} · {{ vm().who.broker }} · Owner {{ vm().who.owner }}</div>
      </div>
      <div style="display: flex; gap: 8px 22px; flex-wrap: wrap; padding-left: 28px; border-left: 1px solid #e4e4df">
        @for (m of vm().meters; track $index) {
          <div style="display: flex; align-items: center; gap: 9px">
            <svg width="30" height="30" viewBox="0 0 30 30" aria-hidden="true">
              <circle cx="15" cy="15" r="12" fill="none" stroke="#ECECE7" stroke-width="4"></circle>
              <circle
                cx="15"
                cy="15"
                r="12"
                fill="none"
                [attr.stroke]="m.color"
                stroke-width="4"
                stroke-linecap="round"
                [attr.stroke-dasharray]="m.dash"
                transform="rotate(-90 15 15)"
              ></circle>
            </svg>
            <span style="line-height: 1.3"
              ><span style="display: block; font-size: 14px; font-weight: 600">{{ m.n }}</span
              ><span style="display: block; font-size: 12.5px; color: #5b6068">{{ m.label }}</span></span
            >
          </div>
        }
      </div>
      <div style="flex: 1"></div>
      <span role="status" style="display: inline-flex; align-items: center; gap: 6px; font-size: 13px; color: {{ vm().saveFg }}"
        ><svg
          width="15"
          height="15"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="2.2"
          stroke-linecap="round"
          stroke-linejoin="round"
          aria-hidden="true"
        >
          <path [attr.d]="vm().saveIcon"></path></svg
        >{{ vm().saveText }}</span
      >
      <div style="display: flex; gap: 8px; flex-wrap: wrap">
        <button type="button" class="b {{ vm().saveCls }}" (click)="vm().save($event)"><app-icon name="save" [size]="17"></app-icon>Save</button>
        <button type="button" class="b {{ vm().closeCls }}" (click)="vm().saveClose($event)">
          <app-icon name="log-out" [size]="17"></app-icon>Save and close
        </button>

        @if (vm().complete) {
          <button type="button" class="b pri" (click)="vm().saveRun($event)">
            <app-icon name="bot" [size]="18"></app-icon>Save and trigger validation
          </button>
        }
      </div>
    </header>

    @if (vm().ask) {
      <div
        role="alertdialog"
        aria-label="Unsaved changes"
        style="display: flex; align-items: center; gap: 12px; flex-wrap: wrap; padding: 12px 24px; background: #fbefd6; color: #5c3b00"
      >
        <app-icon name="circle-alert" [size]="18" color="#7A4E00"></app-icon><span style="flex: 1 1 260px; font-weight: 500">{{ vm().askText }}</span>
        <button type="button" class="b sm" (click)="vm().discard($event)">Close without saving</button>
        <button type="button" class="b sm" (click)="vm().stay($event)">Keep editing</button>
        <button type="button" class="b sm pri" (click)="vm().saveClose($event)">Save and close</button>
      </div>
    }

    @if (vm().complete) {
      <div
        role="status"
        style="display: flex; align-items: center; gap: 10px; padding: 11px 24px; background: #e5f2e8; color: #1c5530; font-weight: 500"
      >
        <app-icon name="circle-check" [size]="18" color="#22663A"></app-icon>Every document is classified and all 17 fields are ready. Saving
        establishes the ground truth, and the next step is validation.
      </div>
    }

    @if (vm().rv.on) {
      <div
        role="status"
        style="display: flex; align-items: center; gap: 12px; flex-wrap: wrap; padding: 11px 24px; background: {{ vm().rv.bg }}; color: {{
          vm().rv.fg
        }}"
      >
        <span style="flex: none; display: flex"
          ><svg
            width="18"
            height="18"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2"
            stroke-linecap="round"
            stroke-linejoin="round"
            aria-hidden="true"
          >
            <path [attr.d]="vm().rv.icon"></path></svg></span
        ><span style="flex: 1 1 320px; font-weight: 500">{{ vm().rv.text }}</span
        ><button type="button" class="b sm {{ vm().rv.cls }}" (click)="vm().rv.go($event)">{{ vm().rv.act }}</button>
      </div>
    }

    <main style="display: flex; flex-wrap: wrap; gap: 16px; align-items: flex-start; padding: 16px 24px 32px">
      <section
        aria-label="Documents"
        style="
          flex: 1 1 clamp(236px, 19vw, 276px);
          max-width: 100%;
          box-sizing: border-box;
          background: #ffffff;
          border: 1px solid #e4e4df;
          border-radius: 14px;
          overflow: hidden;
        "
      >
        <div style="display: flex; align-items: center; justify-content: space-between; padding: 14px 16px 12px">
          <h2 style="margin: 0; font-size: 15px; font-weight: 600">Documents</h2>
          <span style="font-size: 13px; color: {{ vm().docNoteFg }}">{{ vm().docNote }}</span>
        </div>

        @if (vm().many) {
          <div style="padding: 0 16px 13px">
            <button type="button" class="b sm" (click)="vm().acceptAll($event)" style="width: 100%; border-color: #b5cdeb; color: #164a84">
              <app-icon name="sparkles" [size]="15" color="#164A84"></app-icon>{{ vm().many }}
            </button>
          </div>
        }

        @for (d of vm().docs; track $index) {
          <div style="padding: 11px 16px 13px; border-top: 1px solid #F1F1ED; background: {{ d.bg }}">
            <button type="button" class="doc" (click)="d.open($event)" [attr.aria-current]="d.cur">
              <span style="display: flex; align-items: center; gap: 10px">
                <span
                  style="flex: none; width: 34px; height: 34px; border-radius: 9px; background: {{ d.tile }}; color: {{
                    d.ink
                  }}; display: flex; align-items: center; justify-content: center"
                  ><svg
                    width="18"
                    height="18"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    stroke-width="1.9"
                    stroke-linecap="round"
                    stroke-linejoin="round"
                    aria-hidden="true"
                  >
                    <path [attr.d]="d.icon"></path></svg
                ></span>
                <span style="min-width: 0; flex: 1"
                  ><span style="display: block; font-size: 13.5px; font-weight: {{ d.fw }}; overflow-wrap: anywhere; line-height: 1.35">{{
                    d.file
                  }}</span
                  ><span style="display: block; font-size: 12.5px; color: #5b6068; margin-top: 1px">{{ d.meta }}</span></span
                >
              </span>
            </button>
            <div style="position: relative; margin-top: 9px">
              <select
                [attr.aria-label]="d.selLabel"
                (change)="d.set($event)"
                class="in"
                style="appearance: none; padding-right: 32px; border: 1px solid {{ d.bd }}; cursor: pointer; font-weight: {{ d.selFw }}"
              >
                @for (o of d.opts; track $index) {
                  <option [value]="o.v" [selected]="o.sel">{{ o.label }}</option>
                }
              </select>
              <span style="position: absolute; right: 10px; top: 10px; pointer-events: none; display: flex"
                ><app-icon name="chevron-down" [size]="16" color="#5B6068"></app-icon
              ></span>
            </div>

            @if (d.suggest) {
              <div
                style="
                  display: flex;
                  align-items: center;
                  gap: 8px;
                  margin-top: 9px;
                  padding: 8px 8px 8px 10px;
                  border-radius: 9px;
                  background: #e6effa;
                  color: #164a84;
                  font-size: 13px;
                  line-height: 1.4;
                "
              >
                <span style="flex: none; display: flex"><app-icon name="sparkles" [size]="16" color="#164A84"></app-icon></span
                ><span style="flex: 1"
                  >Likely a <b style="font-weight: 600">{{ d.suggest }}</b></span
                >
                <button type="button" class="b sm" (click)="d.accept($event)" style="border-color: #b5cdeb; color: #164a84">
                  <app-icon name="check" [size]="15" color="#164A84"></app-icon>Accept
                </button>
              </div>
            }
          </div>
        }
      </section>

      <section aria-label="Document preview" style="flex: 999 1 420px; min-width: 0; background: #e9e9e4; border-radius: 14px; overflow: hidden">
        <div style="display: flex; align-items: center; gap: 4px; padding: 8px 10px 8px 16px">
          <span style="flex: 1; min-width: 0; font-size: 13.5px; font-weight: 500; overflow-wrap: anywhere">{{ vm().pv.file }}</span>
          <button type="button" class="ib" (click)="vm().prev($event)" aria-label="Previous document">
            <app-icon name="chevron-left" [size]="18" color="#3E434A"></app-icon>
          </button>
          <span style="font-size: 13px; color: #3e434a; white-space: nowrap">{{ vm().pv.pos }}</span>
          <button type="button" class="ib" (click)="vm().next($event)" aria-label="Next document">
            <app-icon name="chevron-right" [size]="18" color="#3E434A"></app-icon>
          </button>
          <span style="width: 1px; height: 20px; background: #d0d0c9; margin: 0 4px"></span>
          <button type="button" class="ib" (click)="vm().zoomOut($event)" aria-label="Zoom out">
            <app-icon name="zoom-out" [size]="17" color="#3E434A"></app-icon>
          </button>
          <button type="button" class="ib" (click)="vm().zoomIn($event)" aria-label="Zoom in">
            <app-icon name="zoom-in" [size]="17" color="#3E434A"></app-icon>
          </button>
        </div>
        <div style="padding: 4px 20px 22px; overflow-x: auto">
          @if (vm().pv.unclassified) {
            <div
              style="
                display: flex;
                align-items: center;
                gap: 10px;
                flex-wrap: wrap;
                margin-bottom: 12px;
                padding: 10px 12px;
                border-radius: 10px;
                background: #fbefd6;
                color: #5c3b00;
                font-size: 13.5px;
              "
            >
              <app-icon name="file-question-mark" [size]="18" color="#7A4E00"></app-icon
              ><span style="flex: 1 1 220px">Classify this document to use its values.</span
              ><button type="button" class="b sm" (click)="vm().pv.accept($event)">
                <app-icon name="check" [size]="15"></app-icon>{{ vm().pv.suggest }}
              </button>
            </div>
          }

          <div
            style="background: #FFFFFF; border-radius: 4px; box-shadow: 0 1px 3px rgba(23,25,28,.12); padding: 34px 36px 40px; min-height: 700px; box-sizing: border-box; zoom: {{
              vm().pv.zoom
            }}"
          >
            <div style="font-size: 17px; font-weight: 700; letter-spacing: -0.01em">{{ vm().pv.title }}</div>
            <div style="font-size: 12.5px; color: #5b6068; margin-top: 3px; padding-bottom: 14px; border-bottom: 2px solid #17191c">
              {{ vm().pv.sub }}
            </div>

            @for (bl of vm().pv.blocks; track $index) {
              @if (bl.isHead) {
                <div style="margin-top: 20px; font-size: 12px; font-weight: 700; color: #3e434a">{{ bl.text }}</div>
              }

              @if (bl.isCells) {
                <div
                  style="
                    display: grid;
                    grid-template-columns: repeat(2, minmax(0, 1fr));
                    border-top: 1px solid #d4d4ce;
                    border-left: 1px solid #d4d4ce;
                    margin-top: 7px;
                  "
                >
                  @for (c of bl.cells; track $index) {
                    <div style="padding: 7px 10px 9px; border-right: 1px solid #d4d4ce; border-bottom: 1px solid #d4d4ce; min-width: 0">
                      <div style="font-size: 11px; color: #5b6068; margin-bottom: 3px">{{ c.label }}</div>

                      @if (c.live) {
                        <button
                          type="button"
                          class="val"
                          (click)="c.pick($event)"
                          [title]="c.tip"
                          style="background: {{ c.bg }}; border-color: {{ c.bd }}; box-shadow: {{ c.ring }}"
                        >
                          {{ c.v }}
                        </button>
                      }

                      @if (c.dead) {
                        <span
                          style="
                            font-family: &quot;JetBrains Mono&quot;, ui-monospace, Menlo, monospace;
                            font-size: 13px;
                            line-height: 1.7;
                            color: #3e434a;
                          "
                          >{{ c.v }}</span
                        >
                      }
                    </div>
                  }
                </div>
              }

              @if (bl.isPara) {
                <p style="margin: 14px 0 0; font-size: 14px; line-height: 1.9">
                  @for (g of bl.segs; track $index) {
                    @if (g.live) {
                      <button
                        type="button"
                        class="val"
                        (click)="g.pick($event)"
                        [title]="g.tip"
                        style="background: {{ g.bg }}; border-color: {{ g.bd }}; box-shadow: {{ g.ring }}"
                      >
                        {{ g.v }}
                      </button>
                    }

                    @if (g.dead) {
                      <span>{{ g.v }}</span>
                    }
                  }
                </p>
              }

              @if (bl.isLines) {
                <div style="margin-top: 7px; border-top: 1px solid #d4d4ce">
                  @for (ln of bl.lines; track $index) {
                    <div
                      style="display: grid; grid-template-columns: 1.3fr 1fr 1fr 1fr; gap: 10px; padding: 7px 4px; border-bottom: 1px solid #E4E4DF; font-size: 12.5px; font-weight: {{
                        ln.fw
                      }}; color: {{ ln.fg }}"
                    >
                      <span>{{ ln.a }}</span
                      ><span>{{ ln.b }}</span
                      ><span>{{ ln.c }}</span
                      ><span>{{ ln.d }}</span>
                    </div>
                  }
                </div>
              }
            }
          </div>
          <div style="display: flex; align-items: center; justify-content: center; gap: 7px; margin-top: 12px; font-size: 13px; color: #3e434a">
            <app-icon name="mouse-pointer-click" [size]="16" color="#3E434A"></app-icon>{{ vm().pv.help }}
          </div>
        </div>
      </section>

      <section
        aria-label="Fields"
        style="
          flex: 1 1 404px;
          max-width: 100%;
          box-sizing: border-box;
          background: #ffffff;
          border: 1px solid #e4e4df;
          border-radius: 14px;
          overflow: hidden;
        "
      >
        <div style="display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap; padding: 10px 12px 10px 16px">
          <h2 style="margin: 0; font-size: 15px; font-weight: 600">Fields</h2>
          <button type="button" class="b sm" (click)="vm().toggleAll($event)" style="border-color: transparent; font-weight: 400">
            <svg
              width="16"
              height="16"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="2"
              stroke-linecap="round"
              stroke-linejoin="round"
              aria-hidden="true"
            >
              <path [attr.d]="vm().allIcon"></path></svg
            >{{ vm().allLabel }}
          </button>
        </div>
        <div role="group" aria-label="Filter fields" style="display: flex; flex-wrap: wrap; gap: 7px; padding: 2px 16px 14px">
          @for (p of vm().pills; track $index) {
            <button
              type="button"
              class="pill"
              (click)="p.pick($event)"
              [attr.aria-pressed]="p.on"
              style="background: {{ p.bg }}; border-color: {{ p.bd }}; color: {{ p.fg }}"
            >
              {{ p.label }}
              @if (p.isDone) {
                <span role="img" aria-label="all ready" style="display: flex; color: {{ p.okFg }}"
                  ><app-icon name="check" [size]="15"></app-icon
                ></span>
              }

              @if (p.hasN) {
                <span
                  style="min-width: 19px; height: 19px; box-sizing: border-box; padding: 0 5px; border-radius: 999px; background: {{
                    p.nBg
                  }}; color: {{ p.nFg }}; font-size: 12px; font-weight: 600; line-height: 19px; text-align: center"
                  >{{ p.n }}</span
                >
              }
            </button>
          }
        </div>

        @if (vm().noneLeft) {
          <div style="padding: 28px 20px; border-top: 1px solid #f1f1ed; text-align: center; color: #22663a; font-weight: 500">
            Every field is ready.
          </div>
        }

        @for (g of vm().groups; track $index) {
          <div style="border-top: 1px solid #E4E4DF; padding-bottom: {{ g.pad }}">
            <h3 style="margin: 0; font-size: 14px; font-weight: 600">
              <button type="button" class="sec" (click)="g.toggle($event)" [attr.aria-expanded]="g.exp">
                <span style="flex: none; display: flex; transform: rotate({{ g.turn }})"
                  ><app-icon name="chevron-right" [size]="17" color="#5B6068"></app-icon
                ></span>
                <span style="flex: none">{{ g.name }}</span>
                <span
                  style="
                    flex: 1;
                    min-width: 0;
                    font-weight: 400;
                    font-size: 13px;
                    color: #5b6068;
                    overflow: hidden;
                    text-overflow: ellipsis;
                    white-space: nowrap;
                  "
                  >{{ g.peek }}</span
                >
                <span style="flex: none; display: inline-flex; align-items: center; gap: 5px; font-size: 13px; font-weight: 500; color: {{ g.fg }}"
                  ><svg
                    width="15"
                    height="15"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    stroke-width="2.2"
                    stroke-linecap="round"
                    stroke-linejoin="round"
                    aria-hidden="true"
                  >
                    <path [attr.d]="g.icon"></path></svg
                  >{{ g.count }}</span
                >
              </button>
            </h3>

            @for (f of g.rows; track $index) {
              <div class="frow" (click)="f.pick($event)" style="padding: 4px 12px 4px 16px; background: {{ f.bg }}">
                <div style="display: grid; grid-template-columns: 142px minmax(0, 1fr) 24px; gap: 10px; align-items: center">
                  <label [attr.for]="f.id" style="font-size: 13.5px; line-height: 1.3; font-weight: {{ f.fw }}">{{ f.label }}</label>

                  @if (f.isText) {
                    <input
                      [id]="f.id"
                      class="in"
                      [value]="f.value"
                      (input)="f.type($event)"
                      (focus)="f.focus($event)"
                      (keydown)="f.key($event)"
                      [placeholder]="f.ph"
                      style="border: 1px solid {{ f.bd }}; background: {{
                        f.ibg
                      }}; font-family: 'JetBrains Mono', ui-monospace, Menlo, monospace; font-size: 13px"
                    />
                  }

                  @if (f.isPick) {
                    <select
                      [id]="f.id"
                      class="in"
                      (change)="f.type($event)"
                      (focus)="f.focus($event)"
                      style="border: 1px solid {{ f.bd }}; background: {{ f.ibg }}"
                    >
                      @for (o of f.opts; track $index) {
                        <option [value]="o.v" [selected]="o.sel">{{ o.label }}</option>
                      }
                    </select>
                  }

                  <span [title]="f.st" role="img" [attr.aria-label]="f.st" style="display: flex; justify-content: center; color: {{ f.ink }}"
                    ><svg
                      width="19"
                      height="19"
                      viewBox="0 0 24 24"
                      fill="none"
                      stroke="currentColor"
                      stroke-width="2"
                      stroke-linecap="round"
                      stroke-linejoin="round"
                      aria-hidden="true"
                    >
                      <path [attr.d]="f.icon"></path></svg
                  ></span>
                </div>

                @if (f.active) {
                  <div style="margin: 7px 0 8px; font-size: 13px; line-height: 1.5; color: #3e434a">
                    <div style="color: {{ f.msgFg }}">{{ f.msg }}</div>
                    <div style="display: flex; gap: 8px; margin-top: 8px; flex-wrap: wrap">
                      @if (f.canUse) {
                        <button type="button" class="b sm" (click)="f.use($event)" style="border-color: #b5cdeb; color: #164a84">
                          <app-icon name="check" [size]="15" color="#164A84"></app-icon>{{ f.useLabel }}
                        </button>
                      }

                      @if (f.canNone) {
                        <button type="button" class="b sm" (click)="f.none($event)">
                          <app-icon name="ban" [size]="15" color="#3E434A"></app-icon>Not in the documents
                        </button>
                      }

                      @if (f.canUndo) {
                        <button type="button" class="b sm" (click)="f.undo($event)">
                          <app-icon name="undo-2" [size]="15" color="#3E434A"></app-icon>Enter a value instead
                        </button>
                      }
                    </div>
                  </div>
                }
              </div>
            }
          </div>
        }
      </section>
    </main>
  }
</div>
```

**Styles**

```css
button,
input,
select {
  font: inherit;
  color: #17191c;
}
button:focus-visible,
input:focus-visible,
select:focus-visible {
  outline: 2px solid #1d5fa8;
  outline-offset: 1px;
}
.b {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  height: 40px;
  padding: 0 15px;
  border-radius: 9px;
  border: 1px solid #d4d4ce;
  background: #ffffff;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  white-space: nowrap;
}
.b:hover {
  background: #f1f1ee;
}
.b.pri {
  background: #17191c;
  border-color: #17191c;
  color: #ffffff;
}
.b.pri:hover {
  background: #2e3238;
}
.b.off {
  color: #6b7078;
  background: #f6f6f3;
  cursor: default;
}
.b.sm {
  height: 32px;
  padding: 0 11px;
  font-size: 13px;
  border-radius: 8px;
}
.ib {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 32px;
  height: 32px;
  border-radius: 8px;
  border: none;
  background: transparent;
  cursor: pointer;
  color: #3e434a;
}
.doc {
  display: block;
  width: 100%;
  text-align: left;
  border: none;
  background: transparent;
  padding: 0;
  cursor: pointer;
}
.val {
  border-radius: 4px;
  padding: 2px 6px;
  margin: 0 -2px;
  border: 1px solid transparent;
  font-family: "JetBrains Mono", ui-monospace, Menlo, monospace;
  font-size: 13px;
  line-height: 1.5;
  text-align: left;
  cursor: pointer;
}
.pill {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  height: 32px;
  padding: 0 11px;
  border-radius: 999px;
  border: 1px solid;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  white-space: nowrap;
}
.sec {
  display: flex;
  align-items: center;
  gap: 9px;
  width: 100%;
  height: 46px;
  padding: 0 14px 0 12px;
  border: none;
  background: transparent;
  text-align: left;
  cursor: pointer;
}
.sec:hover {
  background: #f6f6f3;
}
.frow {
  cursor: pointer;
}
.frow:hover {
  background: #f9f9f7;
}
.in {
  box-sizing: border-box;
  width: 100%;
  height: 36px;
  border-radius: 8px;
  padding: 0 10px;
  font-size: 13.5px;
  background: #ffffff;
}
.in::placeholder {
  color: #6b7078;
}
```

**Logic**

```js
const ICON = {
  mail: ICONS['mail'],
  form: ICONS['file-text'],
  truck: ICONS['truck'],
  sheet: ICONS['file-spreadsheet'],
  users: ICONS['users'],
  loss: ICONS['shield-alert'],
  ask: ICONS['file-question-mark'],
  clip: ICONS['clipboard-list'],
  ok: ICONS['circle-check'],
  todo: ICONS['circle-dashed'],
  alert: ICONS['circle-alert'],
  ban: ICONS['ban'],
  bot: ICONS['bot'],
  pen: ICONS['square-pen'],
  check: ICONS['check'],
  save: ICONS['save'],
  fold: ICONS['chevrons-down-up'],
  unfold: ICONS['chevrons-up-down'],
  file: ICONS['file-braces'],
};
// Document types come from the approved ontology: name -> [icon, tile colour, ink]
const TYPES = {
  'Broker email': [ICON.mail, '#E6EFFA', '#164A84'],
  'ACORD 125 application': [ICON.form, '#EEEEEA', '#3E434A'],
  'ACORD 127 auto': [ICON.truck, '#EEEEEA', '#3E434A'],
  'Vehicle schedule': [ICON.sheet, '#E5F2E8', '#22663A'],
  'Driver list': [ICON.users, '#E5F2E8', '#22663A'],
  'Loss run': [ICON.loss, '#FBE7E7', '#A12B2B'],
  'Supplemental application': [ICON.clip, '#EEEEEA', '#3E434A'],
};
// Sections come from the approved ontology, in its order. section, code, label, kind, what to enter, value printed in the documents, documents that print it (best source first)
const FIELDS = [
  [
    'Producer',
    'producer_name',
    'Producer name',
    'text',
    'The agency that sent the submission, not the individual agent.',
    'Brown & Brown of Ohio',
    ['d2', 'd1'],
  ],
  ['Producer', 'producer_code', 'Producer code', 'text', 'The agency code the carrier assigned.', 'BB-30882', ['d2']],
  ['Producer', 'producer_email', 'Producer email', 'email', 'The sender of the broker email.', 'l.ortega@bb-example.com', ['d1']],
  ['Insured', 'insured_name', 'Insured name', 'text', 'The full legal name, including Inc. or LLC.', 'Pioneer Movers, Inc.', ['d2', 'd1']],
  ['Insured', 'fein', 'FEIN', 'fein', 'Federal employer ID, 9 digits.', '31-4470926', ['d2']],
  [
    'Insured',
    'mailing_address',
    'Mailing address',
    'text',
    "The insured's mailing address, not a garage location.",
    '2207 Depot St, Dayton, OH 45404',
    ['d2'],
  ],
  ['Insured', 'years_in_business', 'Years in business', 'int', 'Whole years in operation.', '19', ['d2']],
  ['Insured', 'legal_entity_type', 'Entity type', 'pick', 'Choose the box ticked on the application.', 'Corporation', ['d2']],
  [
    'Underwriter',
    'proposed_effective_date',
    'Effective date',
    'date',
    'The requested policy start date, not the date signed.',
    '03/01/2027',
    ['d2', 'd1'],
  ],
  ['Underwriter', 'proposed_expiration_date', 'Expiration date', 'date', 'Usually one year after the effective date.', '03/01/2028', ['d2']],
  [
    'Underwriter',
    'incumbent_carrier',
    'Current carrier',
    'text',
    'The carrier writing commercial auto today.',
    'Progressive Commercial',
    ['d2', 'd5'],
  ],
  [
    'Limits',
    'requested_liability_limit',
    'Liability limit',
    'money',
    'The combined single limit for auto liability, not the umbrella.',
    '$1,000,000',
    ['d3', 'd1'],
  ],
  ['Vehicles and drivers', 'vehicle_count', 'Vehicle count', 'int', 'Power units only. Leave trailers out.', '18', ['d4', 'd3']],
  ['Vehicles and drivers', 'driver_count', 'Driver count', 'int', 'Every listed driver.', '', []],
  ['Loss runs', 'loss_valuation_date', 'Valuation date', 'date', 'The date printed on the most recent loss run.', '11/20/2026', ['d5']],
  ['Loss runs', 'total_incurred_losses', 'Total incurred', 'money', 'Paid plus reserve, added across every loss run.', '$212,450', ['d5']],
  ['Loss runs', 'claim_count', 'Claim count', 'int', 'Every claim, including those closed with no payment.', '5', ['d5']],
].map(([group, code, label, kind, hint, found, docs]) => ({ group, code, label, kind, hint, found, docs }));
const MISSING = [
  'incumbent_carrier',
  'requested_liability_limit',
  'vehicle_count',
  'driver_count',
  'loss_valuation_date',
  'total_incurred_losses',
  'claim_count',
];
const DOCS = [
  {
    id: 'd1',
    file: 'RE_Pioneer renewal.eml',
    meta: 'Email · 1 page',
    type: 'Broker email',
    title: 'RE: Pioneer Movers renewal, 3/1',
    sub: 'Mon, Dec 14, 2026, 9:12 AM',
    blocks: [
      {
        cells: [
          ['From', 'l.ortega@bb-example.com', 'producer_email'],
          ['Agency', 'Brown & Brown of Ohio', 'producer_name'],
        ],
      },
      { para: ['Hi Ana,'] },
      {
        para: [
          'Please quote commercial auto for ',
          ['Pioneer Movers, Inc.', 'insured_name'],
          ' effective ',
          ['03/01/2027', 'proposed_effective_date'],
          '. They need a ',
          ['$1,000,000', 'requested_liability_limit'],
          ' combined single limit, and we are placing a separate $2,000,000 umbrella elsewhere.',
        ],
      },
      { para: ['The application, fleet list and loss history are attached. The driver list will follow next week.'] },
      { para: ['Thanks,'] },
      { para: ['Luis Ortega'] },
    ],
  },
  {
    id: 'd2',
    file: 'ACORD125_Pioneer.pdf',
    meta: 'PDF · 4 pages',
    type: 'ACORD 125 application',
    title: 'Commercial insurance application',
    sub: 'Applicant information · signed 12/08/2026',
    blocks: [
      { head: 'Agency' },
      {
        cells: [
          ['Agency name', 'Brown & Brown of Ohio', 'producer_name'],
          ['Agency code', 'BB-30882', 'producer_code'],
        ],
      },
      { head: 'Applicant' },
      {
        cells: [
          ['Named insured', 'Pioneer Movers, Inc.', 'insured_name'],
          ['FEIN', '31-4470926', 'fein'],
          ['Mailing address', '2207 Depot St, Dayton, OH 45404', 'mailing_address'],
          ['Entity type', 'Corporation', 'legal_entity_type'],
          ['Years in business', '19', 'years_in_business'],
          ['Date signed', '12/08/2026'],
        ],
      },
      { head: 'Policy' },
      {
        cells: [
          ['Proposed effective date', '03/01/2027', 'proposed_effective_date'],
          ['Proposed expiration date', '03/01/2028', 'proposed_expiration_date'],
          ['Prior carrier, auto', 'Progressive Commercial', 'incumbent_carrier'],
          ['Prior policy number', 'CA 0441 7720'],
        ],
      },
    ],
  },
  {
    id: 'd3',
    file: 'ACORD127_Pioneer.pdf',
    meta: 'PDF · 3 pages',
    type: 'ACORD 127 auto',
    title: 'Business auto section',
    sub: 'Coverages and vehicle summary',
    blocks: [
      { head: 'Coverages' },
      {
        cells: [
          ['Liability, combined single limit', '$1,000,000', 'requested_liability_limit'],
          ['Uninsured motorist', '$1,000,000'],
          ['Comprehensive deductible', '$1,000'],
          ['Collision deductible', '$1,000'],
        ],
      },
      { head: 'Vehicles' },
      {
        cells: [
          ['Power units', '18', 'vehicle_count'],
          ['Radius of operation', '150 miles'],
        ],
      },
    ],
  },
  {
    id: 'd4',
    file: 'Pioneer_fleet_2026.xlsx',
    meta: 'Spreadsheet · 1 sheet',
    type: 'Vehicle schedule',
    title: 'Fleet 2026',
    sub: 'Sheet 1 of 1 · 22 rows',
    blocks: [
      { head: 'Summary' },
      {
        cells: [
          ['Power units', '18', 'vehicle_count'],
          ['Trailers', '4'],
        ],
      },
      { head: 'Units' },
      {
        lines: [
          ['Unit', 'Year', 'Make', 'Weight, lb'],
          ['101', '2021', 'Freightliner', '26,000'],
          ['102', '2021', 'Freightliner', '26,000'],
          ['103', '2019', 'Isuzu', '14,500'],
          ['104', '2022', 'Hino', '25,950'],
          ['105', '2018', 'International', '25,999'],
          ['T-01', '2017', 'Wabash trailer', '–'],
        ],
      },
    ],
  },
  {
    id: 'd5',
    file: 'Scan_0412.pdf',
    meta: 'Scanned PDF · 2 pages',
    type: '',
    suggest: 'Loss run',
    title: 'Loss experience report',
    sub: 'Commercial auto · policy years 2022 to 2026',
    blocks: [
      { head: 'Report' },
      {
        cells: [
          ['Carrier', 'Progressive Commercial', 'incumbent_carrier'],
          ['Valuation date', '11/20/2026', 'loss_valuation_date'],
        ],
      },
      { head: 'By policy year' },
      {
        lines: [
          ['Policy year', 'Claims', 'Paid', 'Reserve'],
          ['2025–2026', '2', '$41,300', '$68,000'],
          ['2024–2025', '1', '$22,150', '$0'],
          ['2023–2024', '2', '$81,000', '$0'],
          ['2022–2023', '0', '$0', '$0'],
        ],
      },
      { head: 'Totals' },
      {
        cells: [
          ['Total incurred', '$212,450', 'total_incurred_losses'],
          ['Total claims', '5', 'claim_count'],
        ],
      },
    ],
  },
];
const RULE = {
  int: [/^\d[\d,]*$/, 'Use a whole number, for example 18.'],
  money: [/^\$?\d[\d,]*(\.\d{2})?$/, 'Use a dollar amount, for example $1,000,000.'],
  date: [/^\d{2}\/\d{2}\/\d{4}$/, 'Use MM/DD/YYYY, for example 03/01/2027.'],
  fein: [/^\d{2}-?\d{7}$/, 'Use 9 digits, for example 31-4470926.'],
  email: [/^\S+@\S+\.\S+$/, 'Use a full email address.'],
};
const PH = { int: 'Number', money: '$0', date: 'MM/DD/YYYY', fein: '00-0000000', email: 'name@company.com', text: 'Type it or click it' };
const stop = (e) => {
  if (e && e.stopPropagation) e.stopPropagation();
}; // the row behind the button also listens for clicks
const ENTITY = ['Corporation', 'LLC', 'Partnership', 'Individual', 'Joint venture', 'Other'];

export class EditGroundTruthComponent extends DesignView {
  init(props) {
    // Used on its own (Pioneer Movers) or inside the workbench, which passes the submission and what is still missing.
    const w = (this.who = (props && props.who) || { name: 'Pioneer Movers', id: 'SUB-1046', broker: 'Brown & Brown', owner: 'Ana Lopez' });
    const miss0 = w.missing || MISSING,
      scan = w.scan !== undefined ? w.scan : '',
      checks = w.checks || ['fein'];
    const fix = (x) =>
      typeof x === 'string'
        ? x
            .split('Pioneer Movers')
            .join(w.name)
            .split('Pioneer')
            .join(w.name.split(' ')[0])
            .split('Brown & Brown')
            .join(w.broker)
            .split('31-4470926')
            .join('31-447' + w.id.slice(-4))
            .split('Hi Ana')
            .join('Hi ' + w.owner.split(' ')[0])
        : Array.isArray(x)
          ? x.map(fix)
          : x && typeof x === 'object'
            ? Object.keys(x).reduce((o, k) => {
                o[k] = fix(x[k]);
                return o;
              }, {})
            : x;
    this.F = fix(FIELDS);
    this.D = fix(DOCS).map((d) =>
      w.types ? { ...d, suggest: d.type || d.suggest, type: w.types[d.id] || '' } : d.id === 'd5' ? { ...d, type: scan } : d,
    );
    if (w.values) this.useValues(w.values);
    const all = props && props.startState === 'all fields ready';
    const v = {},
      st = {};
    this.F.forEach((f) => {
      const miss = miss0.indexOf(f.code) >= 0;
      v[f.code] = miss ? '' : f.found;
      st[f.code] = miss ? 'empty' : !f.found ? 'none' : checks.indexOf(f.code) >= 0 ? 'check' : 'ok';
    });
    const type = {};
    this.D.forEach((d) => {
      type[d.id] = d.type;
    });
    this.state = {
      v,
      st,
      type,
      saved: { v: { ...v }, st: { ...st }, type: { ...type }, seen: w.seen || '' },
      seen: w.seen || '',
      active: 'incumbent_carrier',
      doc: 'd2',
      filter: 'all',
      sec: {},
      zoom: 100,
      open: true,
      ask: false,
      ran: false,
      savedAt: '',
    };
    if (all) {
      this.F.forEach((f) => {
        v[f.code] = f.found;
        st[f.code] = f.found ? 'ok' : 'none';
      });
      type.d5 = 'Loss run';
      this.state.active = 'driver_count';
      this.state.doc = 'd4';
    }
  }
  // Prints this submission's own values in its documents, so every tab shows the same ones.
  useValues(val) {
    this.F = this.F.map((f) => ({ ...f, found: val[f.code] || '', docs: f.code === 'driver_count' && val.driver_count ? ['d4'] : f.docs }));
    const total = parseInt(String(val.total_incurred_losses).replace(/\D/g, ''), 10) || 0,
      n = parseInt(val.claim_count, 10) || 0,
      usd = (x) => '$' + String(x).replace(/\B(?=(\d{3})+$)/g, ',');
    const a = Math.round(total * 0.3),
      b = Math.round(total * 0.25),
      n1 = Math.ceil(n / 2);
    this.D = this.D.map((d) => ({
      ...d,
      blocks: d.blocks.map((bl) =>
        bl.cells
          ? {
              ...bl,
              cells: bl.cells
                .map((c) => (c[2] ? [c[0], val[c[2]] || c[1], c[2]] : c))
                .concat(d.id === 'd4' && val.driver_count && bl.cells[0][2] ? [['Drivers listed', val.driver_count, 'driver_count']] : []),
            }
          : bl.para
            ? { ...bl, para: bl.para.map((s) => (Array.isArray(s) ? [val[s[1]] || s[0], s[1]] : s)) }
            : bl.lines && d.id === 'd5'
              ? {
                  ...bl,
                  lines: [
                    bl.lines[0],
                    ['2025–2026', String(n1), usd(a), usd(b)],
                    ['2024–2025', String(n - n1), usd(total - a - b), '$0'],
                    ['2023–2024', '0', '$0', '$0'],
                    ['2022–2023', '0', '$0', '$0'],
                  ],
                }
              : bl,
      ),
    }));
  }
  componentDidMount() {
    if (this.props.register)
      this.props.register(
        () => this.renderVals().tryClose(),
        (code) => this.focusOn(code),
      );
    this.start = { v: { ...this.state.v }, st: { ...this.state.st } };
    const f = this.nextOpen(this.state, this.F[this.F.length - 1].code);
    if (this.props.who)
      this.setState({
        active: f ? f.code : this.F[0].code,
        doc: this.D.some((d) => !d.type) ? this.D.find((d) => !d.type).id : f ? this.bestDoc(this.state, f) || 'd2' : 'd2',
      });
    if (this.props.who && this.props.who.focus) this.focusOn(this.props.who.focus);
  }
  focusOn(code) {
    const f = this.F.find((y) => y.code === code);
    if (f) this.setState((s) => ({ active: f.code, doc: this.bestDoc(s, f) || s.doc, filter: 'all', sec: {} }));
  } // a field name in the grid opens on that field
  // Tells the workbench what the row should say now.
  finish(s, run) {
    if (!this.props.onDone) return false;
    this.props.onDone({
      run: !!run,
      seen: s.seen,
      types: { ...s.type },
      values: this.F.reduce((o, f) => {
        const k = s.st[f.code];
        if (k === 'none') o[f.code] = 'Not in the documents';
        else if (s.v[f.code]) o[f.code] = s.v[f.code];
        return o;
      }, {}),
      unclassified: this.D.filter((d) => !s.type[d.id]).length,
      ready: this.F.filter((f) => this.ready(s, f)).map((f) => f.code),
      changed: this.F.filter((f) => s.v[f.code] !== this.start.v[f.code] || s.st[f.code] !== this.start.st[f.code]).map((f) => f.code),
    });
    return true;
  }
  bad(f, value) {
    const r = RULE[f.kind];
    return !!(value && r && !r[0].test(value.trim()));
  }
  ready(s, f) {
    const k = s.st[f.code];
    return k === 'none' || (k === 'ok' && !!s.v[f.code] && !this.bad(f, s.v[f.code]));
  }
  bestDoc(s, f) {
    return f.docs.find((id) => s.type[id]) || f.docs[0] || null;
  }
  pickField(code) {
    this.setState((s) => {
      const f = this.F.find((x) => x.code === code);
      return { active: code, doc: s.active === code ? s.doc : this.bestDoc(s, f) || s.doc };
    });
  }
  nextOpen(s, from) {
    const i = this.F.findIndex((x) => x.code === from);
    for (let k = 1; k <= this.F.length; k++) {
      const f = this.F[(i + k) % this.F.length];
      if (!this.ready(s, f)) return f;
    }
    return null;
  }
  put(code, value, state, advance) {
    this.setState((s) => {
      const n = { ...s, v: { ...s.v, [code]: value }, st: { ...s.st, [code]: state } };
      const patch = { v: n.v, st: n.st, active: code };
      if (advance) {
        const f = this.nextOpen(n, code);
        if (f) {
          patch.active = f.code;
          patch.doc = this.bestDoc(n, f) || s.doc;
          patch.sec = { ...s.sec, [f.group]: undefined };
        }
      }
      return patch;
    });
  }
  classify(id, t) {
    this.setState((s) => ({ type: { ...s.type, [id]: t }, doc: id }));
  }
  changes(s) {
    return (
      this.F.filter((f) => s.v[f.code] !== s.saved.v[f.code] || s.st[f.code] !== s.saved.st[f.code]).length +
      this.D.filter((d) => s.type[d.id] !== s.saved.type[d.id]).length +
      (s.seen !== s.saved.seen ? 1 : 0)
    );
  }
  save(extra) {
    this.setState((s) => ({
      saved: { v: { ...s.v }, st: { ...s.st }, type: { ...s.type }, seen: s.seen },
      savedAt: 'just now',
      ask: false,
      ...(extra || {}),
    }));
  }
  mark(s, code, value, docId) {
    if (!code) return { v: value, live: false, dead: true };
    const f = this.F.find((x) => x.code === code),
      on = s.active === code,
      done = this.ready(s, f);
    if (!s.type[docId]) return { v: value, live: false, dead: true };
    return {
      v: value,
      live: true,
      dead: false,
      bg: on ? '#DCE8F7' : done ? '#EDF6EF' : '#FFF1C9',
      bd: on ? '#2F6FBE' : done ? '#BFDDC8' : '#E3BE5C',
      ring: on ? '0 0 0 2px #B5CDEB' : 'none',
      tip: (done ? 'Used for ' : 'Click to use for ') + f.label,
      pick: () => (done ? this.setState({ active: code }) : this.put(code, value, 'ok', true)),
    };
  }
  renderVals() {
    const s = this.state,
      w = this.who,
      n = this.changes(s);
    const typed = this.D.filter((d) => s.type[d.id]).length,
      readyN = this.F.filter((f) => this.ready(s, f)).length;
    const wait = !!w.file && !s.seen,
      full = typed === this.D.length && readyN === this.F.length,
      complete = full && !wait; // values from a file need one review before validation
    const left = this.F.length - readyN,
      C = 75.4;
    const at = this.D.findIndex((d) => d.id === s.doc),
      cur = this.D[at];
    const go = (k) => () => this.setState({ doc: this.D[(at + k + this.D.length) % this.D.length].id });
    const docs = this.D.map((d) => {
      const t = s.type[d.id],
        T = TYPES[t] || [ICON.ask, '#FBEFD6', '#7A4E00'],
        on = d.id === s.doc;
      return {
        file: d.file,
        meta: d.meta,
        icon: T[0],
        tile: T[1],
        ink: T[2],
        bg: on ? '#F1F5FB' : '#FFFFFF',
        fw: on ? '600' : '500',
        cur: on ? 'true' : 'false',
        selLabel: 'Document type for ' + d.file,
        bd: t ? '#D4D4CE' : '#E9A93A',
        selFw: t ? '400' : '500',
        suggest: t ? '' : d.suggest,
        open: () => this.setState({ doc: d.id }),
        accept: () => this.classify(d.id, d.suggest),
        set: (e) => this.classify(d.id, e.target.value),
        opts: (t ? [] : [{ v: '', label: 'Choose a type', sel: true }]).concat(Object.keys(TYPES).map((k) => ({ v: k, label: k, sel: k === t }))),
      };
    });
    const names = [];
    this.F.forEach((f) => {
      if (names.indexOf(f.group) < 0) names.push(f.group);
    });
    const openOf = (g) => this.F.filter((f) => f.group === g && !this.ready(s, f)).length;
    // One section open at a time: the one being worked on. The person's own open or close always wins.
    const isOpen = (g) =>
      s.filter === g || s.filter === 'todo' || (s.sec[g] !== undefined ? s.sec[g] : this.F.find((f) => f.code === s.active).group === g);
    const shown = names.filter((g) => s.filter === 'all' || s.filter === g || (s.filter === 'todo' && openOf(g) > 0));
    const anyShut = shown.some((g) => !isOpen(g));
    const setFilter = (k) => () =>
      this.setState((st) => {
        const patch = { filter: k, sec: {} };
        const f = this.F.find((x) => (k === 'todo' || x.group === k) && !this.ready(st, x));
        if (f && k !== 'all') {
          patch.active = f.code;
          patch.doc = this.bestDoc(st, f) || st.doc;
        }
        return patch;
      });
    const pills = [
      ['all', 'All', this.F.length],
      ['todo', 'To finish', left],
    ]
      .concat(names.map((g) => [g, g, openOf(g)]))
      .map(([k, label, num]) => {
        const on = s.filter === k,
          done = k !== 'all' && num === 0;
        return {
          label: label,
          n: num,
          on: on ? 'true' : 'false',
          isDone: done,
          hasN: !done,
          pick: setFilter(k),
          bg: on ? '#17191C' : '#FFFFFF',
          bd: on ? '#17191C' : '#D4D4CE',
          fg: on ? '#FFFFFF' : '#17191C',
          okFg: on ? '#A9DDB9' : '#3C8A55',
          nBg: on ? '#3B4047' : k === 'all' ? '#ECECE7' : '#FBEFD6',
          nFg: on ? '#FFFFFF' : k === 'all' ? '#3E434A' : '#7A4E00',
        };
      });
    const groups = shown.map((g) => {
      const mine = this.F.filter((f) => f.group === g),
        r = mine.filter((f) => this.ready(s, f)).length,
        open = isOpen(g),
        full = r === mine.length;
      return {
        name: g,
        count: r + ' of ' + mine.length,
        fg: full ? '#22663A' : '#7A4E00',
        icon: full ? ICON.ok : ICON.todo,
        exp: open ? 'true' : 'false',
        turn: open ? '90deg' : '0deg',
        pad: open ? '8px' : '0',
        peek: open
          ? ''
          : full
            ? mine
                .map((f) => s.v[f.code])
                .filter(Boolean)
                .join(', ')
            : 'Needs ' +
              mine
                .filter((f) => !this.ready(s, f))
                .map((f) => f.label.toLowerCase().replace('fein', 'FEIN'))
                .join(', '),
        toggle: () => this.setState({ sec: { ...s.sec, [g]: !open }, filter: s.filter === g ? 'all' : s.filter }),
        rows: !open
          ? []
          : mine
              .filter((f) => s.filter !== 'todo' || !this.ready(s, f) || f.code === s.active)
              .map((f) => {
                const val = s.v[f.code],
                  k = s.st[f.code],
                  bad = this.bad(f, val),
                  done = this.ready(s, f),
                  on = s.active === f.code;
                const src = this.bestDoc(s, f),
                  sd = src && this.D.find((d) => d.id === src),
                  srcOk = !!(sd && s.type[src]);
                const none = k === 'none',
                  check = k === 'check' && !bad;
                const msg = bad
                  ? RULE[f.kind][1]
                  : none
                    ? 'Marked as not in the documents. Agents will confirm that too.'
                    : check
                      ? 'This came from an imported spreadsheet. Check it against ' + sd.file + '.'
                      : done
                        ? f.hint
                        : !sd
                          ? f.hint + ' None of these documents list it.'
                          : !srcOk
                            ? f.hint + ' It is probably in ' + sd.file + ', which needs a document type first.'
                            : f.hint;
                return {
                  id: 'f-' + f.code,
                  label: f.label,
                  value: none ? '' : val,
                  isText: f.kind !== 'pick',
                  isPick: f.kind === 'pick',
                  ph: none ? 'Not in the documents' : PH[f.kind],
                  active: on,
                  fw: on ? '600' : '400',
                  bg: on ? '#F1F5FB' : 'transparent',
                  bd: bad ? '#C0453A' : on ? '#2F6FBE' : check ? '#8FB3DF' : done ? '#DEDED8' : '#E9A93A',
                  ibg: none ? '#F1F1EE' : '#FFFFFF',
                  st: bad ? 'Fix the format' : none ? 'Not in the documents' : check ? 'Imported, needs a check' : done ? 'Ready' : 'Missing',
                  icon: bad ? ICON.alert : none ? ICON.ban : check ? ICON.alert : done ? ICON.ok : ICON.todo,
                  ink: bad ? '#C0453A' : none ? '#5B6068' : check ? '#2F6FBE' : done ? '#3C8A55' : '#B87A0F',
                  msg: msg,
                  msgFg: bad ? '#A12B2B' : '#3E434A',
                  opts: (val ? [] : [{ v: '', label: none ? 'Not in the documents' : 'Choose', sel: true }]).concat(
                    ENTITY.map((x) => ({ v: x, label: x, sel: x === val })),
                  ),
                  canUse: check || (!done && !bad && srcOk && !!f.found && !val),
                  useLabel: check ? 'Correct, keep it' : 'Use ' + f.found,
                  use: (e) => {
                    stop(e);
                    this.put(f.code, check ? val : f.found, 'ok', true);
                  },
                  canNone: !none && !done && !check,
                  none: (e) => {
                    stop(e);
                    this.put(f.code, '', 'none', true);
                  },
                  canUndo: none,
                  undo: (e) => {
                    stop(e);
                    this.put(f.code, '', 'empty', false);
                  },
                  pick: () => this.pickField(f.code),
                  focus: () => {
                    if (s.active !== f.code) this.pickField(f.code);
                  },
                  type: (e) => this.put(f.code, e.target.value, e.target.value ? 'ok' : 'empty', false),
                  key: (e) => {
                    if (e.key === 'Enter' && val && !bad) this.put(f.code, val, 'ok', true);
                  },
                };
              }),
      };
    });
    const blocks = cur.blocks.map((b) => ({
      isHead: !!b.head,
      text: b.head || '',
      isCells: !!b.cells,
      cells: (b.cells || []).map(([label, value, code]) => ({ label: label, ...this.mark(s, code, value, cur.id) })),
      isPara: !!b.para,
      segs: (b.para || []).map((x) => (typeof x === 'string' ? { v: x, live: false, dead: true } : this.mark(s, x[1], x[0], cur.id))),
      isLines: !!b.lines,
      lines: (b.lines || []).map((l, i) => ({ a: l[0], b: l[1], c: l[2], d: l[3], fw: i ? '400' : '600', fg: i ? '#17191C' : '#5B6068' })),
    }));
    const doneWord = (o) => (n === 0 ? o : n + (n === 1 ? ' unsaved change' : ' unsaved changes'));
    return {
      who: w,
      showTabs: !this.props.who,
      open: s.open,
      closed: !s.open,
      complete: s.open && complete,
      ask: s.ask,
      wbBg: s.open ? '#ECECE7' : '#FFFFFF',
      askText: 'Save your ' + (n === 1 ? 'change' : n + ' changes') + ' before closing?',
      meters: [
        {
          n: typed + ' of ' + this.D.length,
          label: 'documents classified',
          color: typed === this.D.length ? '#3C8A55' : '#E9A93A',
          dash: ((C * typed) / this.D.length).toFixed(1) + ' 80',
        },
        {
          n: readyN + ' of ' + this.F.length,
          label: 'fields ready',
          color: left ? '#2F6FBE' : '#3C8A55',
          dash: ((C * readyN) / this.F.length).toFixed(1) + ' 80',
        },
      ],
      saveText: doneWord(s.savedAt ? 'Saved ' + s.savedAt : 'All changes saved'),
      saveFg: n ? '#7A4E00' : '#22663A',
      saveIcon: n ? ICON.pen : ICON.check,
      saveCls: n ? '' : 'off',
      closeCls: complete || wait ? '' : 'pri',
      save: () => {
        if (n) this.save();
      },
      saveClose: () => {
        if (!this.finish(s)) this.save({ open: false, ran: false });
      },
      saveRun: () => {
        if (!this.finish(s, true)) this.save({ open: false, ran: true });
      },
      tryClose: () => {
        if (n) this.setState({ ask: true });
        else if (!this.finish(s)) this.setState({ open: false, ran: false });
      },
      goWorkbench: () => {
        if (s.open) {
          if (n) this.setState({ ask: true });
          else this.setState({ open: false, ran: false });
        }
      },
      top: this.props.top || '0px',
      stay: () => {
        this.setState({ ask: false });
        if (this.props.onStay) this.props.onStay();
      },
      discard: () =>
        this.finish({ ...s, ...s.saved }) ||
        this.setState({
          v: { ...s.saved.v },
          st: { ...s.saved.st },
          type: { ...s.saved.type },
          seen: s.saved.seen,
          ask: false,
          open: false,
          ran: false,
        }),
      reopen: () => this.setState({ open: true }),
      closedTitle: s.ran ? 'Saved, and validation has started' : 'This tab is closed',
      closedFg: s.ran ? '#164A84' : complete ? '#22663A' : '#7A4E00',
      closedIcon: s.ran ? ICON.bot : complete ? ICON.ok : ICON.todo,
      closedStatus: s.ran
        ? 'Agents checking 0 of 17'
        : complete
          ? 'Ground truth established'
          : typed < this.D.length
            ? '1 document to classify'
            : left + (left === 1 ? ' field to finish' : ' fields to finish'),
      closedAct: s.ran ? 'Watch' : complete ? 'Trigger validation' : 'Edit ground truth',
      closedActIcon: complete ? ICON.bot : ICON.pen,
      docs: docs,
      docNote: typed === this.D.length ? 'All classified' : this.D.length - typed + ' to classify',
      docNoteFg: typed === this.D.length ? '#22663A' : '#7A4E00',
      pv: {
        file: cur.file,
        pos: at + 1 + ' of ' + this.D.length,
        unclassified: !s.type[cur.id],
        suggest: 'Mark as ' + (cur.suggest || ''),
        accept: () => this.classify(cur.id, cur.suggest),
        title: cur.title,
        sub: cur.sub,
        blocks: blocks,
        zoom: s.zoom / 100,
        help: s.type[cur.id] ? 'Click a highlighted value to fill its field' : 'Values can be clicked once the document has a type',
      },
      prev: go(-1),
      next: go(1),
      zoomIn: () => this.setState({ zoom: Math.min(150, s.zoom + 10) }),
      zoomOut: () => this.setState({ zoom: Math.max(80, s.zoom - 10) }),
      pills: pills,
      allLabel: anyShut ? 'Expand all' : 'Collapse all',
      allIcon: anyShut ? ICON.unfold : ICON.fold,
      toggleAll: () => {
        const o = {};
        names.forEach((g) => {
          o[g] = anyShut;
        });
        this.setState({ sec: o, filter: s.filter === 'todo' || names.indexOf(s.filter) >= 0 ? 'all' : s.filter });
      },
      many: this.D.length - typed > 1 ? 'Accept all ' + (this.D.length - typed) + ' suggested types' : '',
      acceptAll: () =>
        this.setState({
          type: this.D.reduce((o, d) => {
            o[d.id] = s.type[d.id] || d.suggest;
            return o;
          }, {}),
        }),
      rv: !w.file
        ? { on: false, bg: '', fg: '', icon: '', text: '', cls: '', act: '', go: () => {} }
        : wait
          ? {
              on: true,
              bg: '#FBEFD6',
              fg: '#5C3B00',
              icon: ICON.file,
              text: 'These values came from ' + w.file + '. Nobody has reviewed them yet. Check them against the documents once.',
              cls: 'pri',
              act: 'Mark as reviewed',
              go: () => this.setState({ seen: 'Priya Kumar' }),
            }
          : {
              on: s.seen !== s.saved.seen,
              bg: '#E5F2E8',
              fg: '#1C5530',
              icon: ICON.ok,
              text: 'Marked as reviewed by you. Save to keep it.',
              cls: '',
              act: 'Undo',
              go: () => this.setState({ seen: s.saved.seen }),
            },
      noneLeft: s.filter === 'todo' && left === 0,
      groups: groups,
    };
  }
}
```

### E9. ReviewValuesComponent

Selector `app-review-values`. Work tab: decide, and the audit trail. Uses no other component. Imports from the base class, icons.

Gets in `props`: `who`, `onDone`, `register`, `onStay`, `top`, `closeLabel`.

**Template**

```html
<div style="background: #f6f6f3; font-family: Inter, system-ui, sans-serif; color: #17191c; font-size: 14px; font-variant-numeric: tabular-nums">
  <header
    style="position: sticky; top: {{
      vm().top
    }}; z-index: 5; display: flex; align-items: center; gap: 14px 28px; flex-wrap: wrap; padding: 14px 24px; background: #FFFFFF; border-bottom: 1px solid #E4E4DF"
  >
    <div style="min-width: 0">
      <h1 style="margin: 0; font-size: 20px; font-weight: 600; letter-spacing: -0.02em; line-height: 1.25">{{ vm().title }}</h1>
      <div style="font-size: 13px; color: #5b6068; margin-top: 2px">{{ vm().sub }}</div>
    </div>
    <div style="display: flex; gap: 8px 22px; flex-wrap: wrap; padding-left: 28px; border-left: 1px solid #e4e4df">
      @for (m of vm().meters; track $index) {
        <div style="display: flex; align-items: center; gap: 9px">
          <svg width="30" height="30" viewBox="0 0 30 30" aria-hidden="true">
            <circle cx="15" cy="15" r="12" fill="none" stroke="#ECECE7" stroke-width="4"></circle>
            <circle
              cx="15"
              cy="15"
              r="12"
              fill="none"
              [attr.stroke]="m.color"
              stroke-width="4"
              stroke-linecap="round"
              [attr.stroke-dasharray]="m.dash"
              transform="rotate(-90 15 15)"
            ></circle></svg
          ><span style="line-height: 1.3"
            ><span style="display: block; font-weight: 600">{{ m.n }}</span
            ><span style="display: block; font-size: 12.5px; color: #5b6068">{{ m.label }}</span></span
          >
        </div>
      }
    </div>
    <span style="flex: 1"></span>

    @if (vm().canDecide) {
      <button type="button" class="b {{ vm().saveCls }}" (click)="vm().save($event)">
        <app-icon name="save" [size]="17"></app-icon>Save and close
      </button>
    }

    @if (vm().readOnly) {
      <button type="button" class="b" (click)="vm().leave($event)">{{ vm().closeLabel }}</button>
    }
  </header>

  @if (vm().ask) {
    <div
      role="alertdialog"
      aria-label="Unsaved decisions"
      style="display: flex; align-items: center; gap: 12px; flex-wrap: wrap; padding: 12px 24px; background: #fbefd6; color: #5c3b00"
    >
      <app-icon name="circle-alert" [size]="18" color="#7A4E00"></app-icon
      ><span style="flex: 1 1 240px; font-weight: 500">Save your decisions before closing?</span
      ><button type="button" class="b sm" (click)="vm().leave($event)">Close without saving</button
      ><button type="button" class="b sm" (click)="vm().stay($event)">Keep reviewing</button>
    </div>
  }

  @if (vm().told) {
    <div
      role="status"
      style="display: flex; align-items: center; gap: 10px; padding: 11px 24px; background: #e5f2e8; color: #1c5530; font-weight: 500"
    >
      <app-icon name="circle-check" [size]="18" color="#22663A"></app-icon>{{ vm().told }}
    </div>
  }

  <main style="display: flex; flex-wrap: wrap; gap: 16px; align-items: flex-start; padding: 16px 24px 32px">
    <section
      aria-label="Documents"
      style="
        flex: 1 1 clamp(228px, 18vw, 264px);
        max-width: 100%;
        box-sizing: border-box;
        background: #ffffff;
        border: 1px solid #e4e4df;
        border-radius: 14px;
        overflow: hidden;
      "
    >
      @for (g of vm().docGroups; track $index) {
        <h2 style="margin: 0; padding: 14px 16px 10px; font-size: {{ g.size }}; font-weight: 600; color: {{ g.fg }}; border-top: {{ g.line }}">
          {{ g.name }}
        </h2>

        @for (d of g.docs; track $index) {
          <button type="button" class="doc" (click)="d.open($event)" [attr.aria-current]="d.cur" style="background: {{ d.bg }}">
            <span
              style="flex: none; width: 34px; height: 34px; border-radius: 9px; background: {{ d.tile }}; color: {{
                d.ink
              }}; display: flex; align-items: center; justify-content: center"
              ><svg
                width="18"
                height="18"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="1.9"
                stroke-linecap="round"
                stroke-linejoin="round"
                aria-hidden="true"
              >
                <path [attr.d]="d.icon"></path></svg
            ></span>
            <span style="min-width: 0; flex: 1"
              ><span style="display: block; font-size: 13.5px; font-weight: 500; line-height: 1.35">{{ d.type }}</span
              ><span style="display: block; font-size: 12.5px; color: #5b6068; margin-top: 1px; overflow-wrap: anywhere">{{ d.file }}</span>

              @if (d.hasTags) {
                <span style="display: flex; gap: 5px; flex-wrap: wrap; margin-top: 6px">
                  @for (t of d.tags; track $index) {
                    <span class="tag {{ t.cls }}" style="height: 20px; padding: 0 7px; font-size: 11.5px">{{ t.label }}</span>
                  }
                </span>
              }
            </span>
          </button>
        }
      }
    </section>

    <section aria-label="Document preview" style="flex: 999 1 420px; min-width: 0; background: #e9e9e4; border-radius: 14px; overflow: hidden">
      <div style="display: flex; align-items: center; gap: 4px; padding: 8px 10px 4px 16px">
        <span style="flex: 1; min-width: 0; font-size: 13.5px; font-weight: 500; overflow-wrap: anywhere">{{ vm().pv.file }}</span>
        <button type="button" class="ib" (click)="vm().pv.prev($event)" aria-label="Previous page">
          <app-icon name="chevron-left" [size]="18" color="#3E434A"></app-icon></button
        ><span style="font-size: 13px; color: #3e434a; white-space: nowrap">{{ vm().pv.pos }}</span
        ><button type="button" class="ib" (click)="vm().pv.next($event)" aria-label="Next page">
          <app-icon name="chevron-right" [size]="18" color="#3E434A"></app-icon>
        </button>
      </div>
      <div role="group" aria-label="Show where each value is printed" style="display: flex; gap: 8px; flex-wrap: wrap; padding: 2px 16px 10px">
        @for (j of vm().jumps; track $index) {
          <button type="button" class="jump {{ j.cls }}" (click)="j.go($event)" [attr.aria-pressed]="j.on" style="border-color: {{ j.bd }}">
            <svg
              width="14"
              height="14"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="2.2"
              stroke-linecap="round"
              stroke-linejoin="round"
              aria-hidden="true"
            >
              <path [attr.d]="j.icon"></path></svg
            >{{ j.label }}
          </button>
        }
      </div>
      <div style="padding: 0 20px 22px; overflow-x: auto">
        <div
          style="
            background: #ffffff;
            border-radius: 4px;
            box-shadow: 0 1px 3px rgba(23, 25, 28, 0.12);
            padding: 32px 36px 40px;
            min-height: 640px;
            box-sizing: border-box;
          "
        >
          <div style="font-size: 17px; font-weight: 700; letter-spacing: -0.01em">{{ vm().pv.title }}</div>
          <div style="font-size: 12.5px; color: #5b6068; margin-top: 3px; padding-bottom: 14px; border-bottom: 2px solid #17191c">
            {{ vm().pv.sub }}
          </div>

          @for (bl of vm().pv.blocks; track $index) {
            @if (bl.isHead) {
              <div style="margin-top: 20px; font-size: 12px; font-weight: 700; color: #3e434a">{{ bl.text }}</div>
            }

            @if (bl.isBars) {
              <div aria-hidden="true" style="margin-top: 14px">
                @for (w of bl.bars; track $index) {
                  <div style="height: 8px; border-radius: 4px; background: #ECECE7; margin: 11px 0; width: {{ w }}"></div>
                }
              </div>
            }

            @if (bl.isPara) {
              <p style="margin: 14px 0 0; font-size: 14px; line-height: 1.95">
                @for (c of bl.segs; track $index) {
                  @if (c.plain) {
                    <span>{{ c.v }}</span>
                  }

                  @if (c.live) {
                    <button
                      type="button"
                      (click)="c.pick($event)"
                      class="mono"
                      style="border: 1.5px solid {{ c.bd }}; background: {{ c.bg }}; border-radius: 5px; padding: 1px 6px; font-size: 13px; cursor: {{
                        c.cur
                      }}"
                    >
                      {{ c.v }}
                    </button>
                    @if (c.tag) {
                      <span
                        class="tag {{ c.tcls }}"
                        style="height: 19px; padding: 0 6px; font-size: 11.5px; margin-left: 5px; vertical-align: middle"
                        >{{ c.tag }}</span
                      >
                    }
                  }
                }
              </p>
            }

            @if (bl.isCells) {
              <div
                style="
                  display: grid;
                  grid-template-columns: repeat(2, minmax(0, 1fr));
                  border-top: 1px solid #d4d4ce;
                  border-left: 1px solid #d4d4ce;
                  margin-top: 7px;
                "
              >
                @for (c of bl.cells; track $index) {
                  <div style="padding: 7px 10px 9px; border-right: 1px solid #d4d4ce; border-bottom: 1px solid #d4d4ce; min-width: 0">
                    <div style="display: flex; align-items: center; gap: 6px; min-height: 20px; font-size: 11px; color: #5b6068; margin-bottom: 3px">
                      {{ c.label }}
                      @if (c.tag) {
                        <span class="tag {{ c.tcls }}" style="height: 19px; padding: 0 6px; font-size: 11.5px">{{ c.tag }}</span>
                      }
                    </div>

                    @if (c.live) {
                      <button
                        type="button"
                        class="mono"
                        (click)="c.pick($event)"
                        style="border: 1.5px solid {{ c.bd }}; background: {{
                          c.bg
                        }}; border-radius: 5px; padding: 2px 7px; margin: 0 -3px; font-size: 13px; line-height: 1.45; text-align: left; cursor: {{
                          c.cur
                        }}"
                      >
                        {{ c.v }}
                      </button>
                    }

                    @if (c.plain) {
                      <span class="mono" style="font-size: 13px; line-height: 1.75; color: #3e434a">{{ c.v }}</span>
                    }
                  </div>
                }
              </div>
            }
          }
        </div>
      </div>
    </section>

    <section
      aria-label="Values to review"
      style="
        flex: 1 1 420px;
        max-width: 100%;
        box-sizing: border-box;
        background: #ffffff;
        border: 1px solid #e4e4df;
        border-radius: 14px;
        overflow: hidden;
      "
    >
      @for (f of vm().items; track $index) {
        <div style="border-bottom: 1px solid #e4e4df">
          <h2 style="margin: 0; font-size: 15px; font-weight: 600">
            <button type="button" class="sec" (click)="f.toggle($event)" [attr.aria-expanded]="f.exp">
              <span style="flex: none; display: flex; color: {{ f.fg }}"
                ><svg
                  width="19"
                  height="19"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="2.1"
                  stroke-linecap="round"
                  stroke-linejoin="round"
                  aria-hidden="true"
                >
                  <path [attr.d]="f.icon"></path></svg></span
              ><span style="flex: 1; min-width: 0"
                ><span style="display: block">{{ f.name }}</span
                ><span style="display: block; font-size: 12.5px; font-weight: 400; color: #5b6068; margin-top: 1px">{{ f.note }}</span></span
              ><span style="flex: none; display: flex; transform: rotate({{ f.turn }})"
                ><app-icon name="chevron-right" [size]="17" color="#5B6068"></app-icon
              ></span>
            </button>
          </h2>

          @if (f.open) {
            <div style="padding: 0 14px 16px">
              <div
                role="tablist"
                aria-label="Decide or audit"
                style="display: {{ f.tabsCss }}; padding: 3px; border-radius: 10px; background: #F1F1EE"
              >
                @for (t of f.modes; track $index) {
                  <button
                    type="button"
                    role="tab"
                    [attr.aria-selected]="t.on"
                    (click)="t.pick($event)"
                    style="flex: 1; display: flex; align-items: center; justify-content: center; gap: 7px; height: 32px; border: none; border-radius: 8px; background: {{
                      t.bg
                    }}; box-shadow: {{ t.sh }}; font-size: 13.5px; font-weight: 600; color: {{ t.fg }}; cursor: pointer"
                  >
                    <svg
                      width="15"
                      height="15"
                      viewBox="0 0 24 24"
                      fill="none"
                      stroke="currentColor"
                      stroke-width="2.1"
                      stroke-linecap="round"
                      stroke-linejoin="round"
                      aria-hidden="true"
                    >
                      <path [attr.d]="t.icon"></path></svg
                    >{{ t.label }}
                  </button>
                }
              </div>

              @if (f.deciding) {
                <p style="margin: 14px 2px 12px; font-size: 15px; font-weight: 600; line-height: 1.4">{{ f.q }}</p>
                <div role="group" aria-label="Original or agents' value" style="display: flex; flex-direction: column; gap: 8px">
                  @for (p of f.pair; track $index) {
                    <div style="border-radius: 12px; border: 1.5px solid {{ p.bd }}; background: {{ p.bg }}">
                      <button type="button" class="pick" (click)="p.pick($event)" [attr.aria-pressed]="p.on">
                        <span style="display: flex; align-items: center; gap: 8px"
                          ><span class="tag {{ p.cls }}"
                            ><svg
                              width="14"
                              height="14"
                              viewBox="0 0 24 24"
                              fill="none"
                              stroke="currentColor"
                              stroke-width="2.2"
                              stroke-linecap="round"
                              stroke-linejoin="round"
                              aria-hidden="true"
                            >
                              <path [attr.d]="p.icon"></path></svg
                            >{{ p.tag }}</span
                          ><span style="flex: 1; font-size: 12.5px; color: #5b6068">{{ p.by }}</span
                          ><span
                            aria-hidden="true"
                            style="flex: none; box-sizing: border-box; width: 18px; height: 18px; border-radius: 50%; border: {{
                              p.dot
                            }}; background: #FFFFFF"
                          ></span
                        ></span>
                        <span
                          class="mono"
                          style="display: block; margin-top: 8px; font-size: 21px; font-weight: 500; letter-spacing: -0.01em; overflow-wrap: anywhere"
                        >
                          @for (c of p.chars; track $index) {
                            <span style="border-radius: 3px; background: {{ c.bg }}; font-weight: {{ c.fw }}">{{ c.t }}</span>
                          }
                        </span>
                      </button>
                      <div style="display: flex; flex-wrap: wrap; gap: 3px 14px; padding: 0 14px 12px">
                        @for (a of p.at; track $index) {
                          <button type="button" class="lk" (click)="a.go($event)">{{ a.label }}</button>
                        }
                      </div>
                    </div>
                  }
                </div>
                <p style="margin: 12px 2px 0; font-size: 13.5px; line-height: 1.5; color: #3e434a">{{ f.why }}</p>

                <button
                  type="button"
                  class="lk"
                  (click)="f.moreGo($event)"
                  [attr.aria-expanded]="f.moreExp"
                  style="display: inline-flex; align-items: center; gap: 5px; height: 32px; margin: 6px 2px 0; font-weight: 500"
                >
                  <span style="display: flex; transform: rotate({{ f.moreTurn }})"><app-icon name="chevron-right" [size]="15"></app-icon></span
                  >Neither is right
                </button>

                @if (f.more) {
                  <div role="group" aria-label="Other choices" style="margin-top: 2px; padding: 4px; border: 1px solid #e4e4df; border-radius: 11px">
                    @for (o of f.others; track $index) {
                      <button type="button" class="rowb" (click)="o.pick($event)" [attr.aria-pressed]="o.on" style="background: {{ o.bg }}">
                        <span
                          aria-hidden="true"
                          style="flex: none; box-sizing: border-box; width: 17px; height: 17px; margin-top: 1px; border-radius: 50%; border: {{
                            o.dot
                          }}; background: #FFFFFF"
                        ></span
                        ><span
                          ><span style="display: block; font-weight: 500">{{ o.label }}</span
                          ><span style="display: block; font-size: 12.5px; color: #5b6068">{{ o.sub }}</span></span
                        >
                      </button>
                    }
                  </div>
                }

                @if (f.typing) {
                  <label style="display: block; margin: 12px 2px 0; font-size: 13.5px; font-weight: 500"
                    >Correct value<input
                      [value]="f.typed"
                      (input)="f.onTyped($event)"
                      placeholder="Type it, or click it in the document"
                      class="mono"
                      style="display: block; box-sizing: border-box; width: 100%; height: 40px; margin-top: 6px; padding: 0 12px; border: 1px solid {{
                        f.typedBd
                      }}; border-radius: 9px; font-size: 13.5px"
                  /></label>
                  <p style="margin: 6px 2px 0; font-size: 13px; color: {{ f.typedFg }}">{{ f.typedMsg }}</p>
                }

                @if (f.askWhy) {
                  <label style="display: block; margin: 14px 2px 0; font-size: 13.5px; font-weight: 500"
                    >Reason<select
                      (change)="f.onReason($event)"
                      style="display: block; box-sizing: border-box; width: 100%; height: 40px; margin-top: 6px; padding: 0 10px; border: 1px solid {{
                        f.reasonBd
                      }}; border-radius: 9px; background: #FFFFFF; font-size: 13.5px"
                    >
                      @for (r of f.reasons; track $index) {
                        <option [value]="r.v" [selected]="r.sel">{{ r.label }}</option>
                      }
                    </select></label
                  >
                }

                @if (f.nextGo) {
                  <button type="button" class="b" (click)="f.nextGo($event)" style="width: 100%; margin-top: 14px">
                    {{ f.nextLabel }}<app-icon name="arrow-right" [size]="16"></app-icon>
                  </button>
                }
              }

              @if (f.auditing) {
                <div
                  style="margin: 14px 0 4px; padding: 10px 12px; border-radius: 10px; background: {{ f.a.bg }}; color: {{
                    f.a.fg
                  }}; font-size: 13.5px; line-height: 1.5"
                >
                  <b style="font-weight: 600">{{ f.a.head }}</b> {{ f.a.text }}
                </div>

                @for (s of f.a.steps; track $index) {
                  <div style="border-bottom: 1px solid #f1f1ed">
                    <button type="button" class="sec" (click)="s.toggle($event)" [attr.aria-expanded]="s.exp" style="padding: 9px 2px">
                      <span
                        style="flex: none; width: 30px; height: 30px; border-radius: 9px; background: {{ s.tile }}; color: {{
                          s.ink
                        }}; display: flex; align-items: center; justify-content: center"
                        ><svg
                          width="16"
                          height="16"
                          viewBox="0 0 24 24"
                          fill="none"
                          stroke="currentColor"
                          stroke-width="2.1"
                          stroke-linecap="round"
                          stroke-linejoin="round"
                          aria-hidden="true"
                        >
                          <path [attr.d]="s.icon"></path></svg></span
                      ><span style="flex: 1; min-width: 0"
                        ><span style="display: block; font-size: 13.5px; font-weight: 600">{{ s.name }}</span
                        ><span style="display: block; font-size: 13px; line-height: 1.4; color: #3e434a; margin-top: 1px">{{ s.result }}</span></span
                      ><span style="flex: none; display: flex; transform: rotate({{ s.turn }})"
                        ><app-icon name="chevron-right" [size]="16" color="#5B6068"></app-icon
                      ></span>
                    </button>

                    @if (s.open) {
                      <div style="padding: 0 2px 14px 40px; font-size: 13px; line-height: 1.5; color: #3e434a">
                        @if (s.did) {
                          <p style="margin: 0 0 8px">{{ s.did }}</p>
                        }

                        @for (v of s.values; track $index) {
                          <div style="padding: 8px 0; border-top: 1px solid #f1f1ed">
                            <div style="display: flex; align-items: center; gap: 7px; flex-wrap: wrap">
                              <span class="mono" style="font-weight: 600; color: #17191c">{{ v.v }}</span>
                              @if (v.tag) {
                                <span class="tag {{ v.cls }}" style="height: 19px; padding: 0 6px; font-size: 11.5px">{{ v.tag }}</span>
                              }
                              <span style="font-size: 12.5px; font-weight: 500; color: {{ v.fg }}">{{ v.fit }}</span>
                            </div>
                            <div>{{ v.why }}</div>
                            <button type="button" class="lk" (click)="v.go($event)">{{ v.where }}</button>
                          </div>
                        }

                        @for (c of s.checks; track $index) {
                          <div style="display: grid; grid-template-columns: 18px minmax(0, 1fr); gap: 7px; padding: 5px 0">
                            <span style="color: {{ c.fg }}; padding-top: 2px"
                              ><svg
                                width="15"
                                height="15"
                                viewBox="0 0 24 24"
                                fill="none"
                                stroke="currentColor"
                                stroke-width="2.3"
                                stroke-linecap="round"
                                stroke-linejoin="round"
                                role="img"
                                [attr.aria-label]="c.st"
                              >
                                <path [attr.d]="c.icon"></path></svg></span
                            ><span>{{ c.text }}</span>
                          </div>
                        }

                        @for (q of s.points; track $index) {
                          <div style="margin-top: 8px; padding: 10px 12px; border-radius: 10px; background: #f6f6f3">
                            <div style="display: flex; gap: 8px; align-items: baseline">
                              <b style="flex: 1; font-weight: 600; color: #17191c">{{ q.type }}</b
                              ><span style="font-size: 12.5px; font-weight: 600; color: {{ q.fg }}; white-space: nowrap">{{ q.end }}</span>
                            </div>
                            <div style="margin-top: 4px"><b style="font-weight: 600">Challenger:</b> {{ q.claim }}</div>
                            <div style="margin-top: 3px"><b style="font-weight: 600">Validator:</b> {{ q.reply }}</div>
                          </div>
                        }
                      </div>
                    }
                  </div>
                }

                <p style="margin: 12px 2px 0; font-size: 12.5px; line-height: 1.5; color: #5b6068">{{ f.a.run }}</p>
              }
            </div>
          }
        </div>
      }

      @if (vm().rest.show) {
        <button type="button" class="sec" (click)="vm().rest.toggle($event)" [attr.aria-expanded]="vm().rest.exp">
          <span style="flex: none; display: flex"><app-icon name="circle-check" [size]="19" color="#3C8A55"></app-icon></span
          ><span style="flex: 1; font-weight: 500"
            >{{ vm().rest.label
            }}<span style="display: block; font-size: 12.5px; font-weight: 400; color: #5b6068; margin-top: 1px"
              >Nothing to do. Open one to see its audit.</span
            ></span
          ><span style="flex: none; display: flex; transform: rotate({{ vm().rest.turn }})"
            ><app-icon name="chevron-right" [size]="17" color="#5B6068"></app-icon
          ></span>
        </button>
      }
    </section>
  </main>
</div>
```

**Styles**

```css
button,
input,
select {
  font: inherit;
  color: #17191c;
}
button:focus-visible,
input:focus-visible,
select:focus-visible {
  outline: 2px solid #1d5fa8;
  outline-offset: 1px;
}
.b {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  height: 40px;
  padding: 0 15px;
  border-radius: 9px;
  border: 1px solid #d4d4ce;
  background: #ffffff;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  white-space: nowrap;
}
.b:hover {
  background: #f1f1ee;
}
.b.pri {
  background: #17191c;
  border-color: #17191c;
  color: #ffffff;
}
.b.pri:hover {
  background: #2e3238;
}
.b.sm {
  height: 32px;
  padding: 0 11px;
  font-size: 13px;
  border-radius: 8px;
}
.ib {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 32px;
  height: 32px;
  border-radius: 8px;
  border: none;
  background: transparent;
  cursor: pointer;
  color: #3e434a;
  padding: 0;
}
.mono {
  font-family: "JetBrains Mono", ui-monospace, Menlo, monospace;
}
.tag {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  height: 22px;
  padding: 0 8px;
  border-radius: 6px;
  font-size: 12px;
  font-weight: 600;
  white-space: nowrap;
}
.orig {
  background: #e6effa;
  color: #164a84;
}
.agent {
  background: #ddf1ef;
  color: #0e5752;
}
.jump {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  height: 30px;
  padding: 0 10px;
  border-radius: 8px;
  border: 1.5px solid transparent;
  font-size: 12.5px;
  font-weight: 600;
  cursor: pointer;
  white-space: nowrap;
}
.pick {
  display: block;
  width: 100%;
  border: none;
  background: transparent;
  padding: 12px 14px 6px;
  text-align: left;
  cursor: pointer;
}
.lk {
  border: none;
  background: transparent;
  padding: 0;
  font-size: 13px;
  color: #1d5fa8;
  cursor: pointer;
  text-align: left;
}
.lk:hover {
  text-decoration: underline;
}
.sec {
  display: flex;
  align-items: center;
  gap: 10px;
  width: 100%;
  min-height: 50px;
  padding: 8px 14px 8px 12px;
  border: none;
  background: transparent;
  text-align: left;
  cursor: pointer;
}
.sec:hover {
  background: #f6f6f3;
}
.rowb {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  width: 100%;
  padding: 9px 10px;
  border: none;
  border-radius: 8px;
  background: transparent;
  text-align: left;
  cursor: pointer;
  font-size: 13.5px;
  line-height: 1.4;
}
.rowb:hover {
  background: #f1f1ee;
}
.doc {
  display: flex;
  align-items: center;
  gap: 10px;
  width: 100%;
  padding: 10px 14px;
  border: none;
  border-top: 1px solid #f1f1ed;
  text-align: left;
  cursor: pointer;
}
```

**Logic**

```js
const I = {
  user: ICONS['user-round'],
  bot: ICONS['bot'],
  scale: ICONS['scale'],
  route: ICONS['route'],
  ok: ICONS['circle-check'],
  todo: ICONS['circle-dashed'],
  warn: ICONS['triangle-alert'],
  check: ICONS['check'],
  x: ICONS['x'],
  info: ICONS['info'],
  read: ICONS['scan-text'],
  code: ICONS['list-checks'],
  gauge: ICONS['gauge'],
  swords: ICONS['swords'],
  gavel: ICONS['gavel'],
  ledger: ICONS['book-lock'],
  mail: ICONS['mail'],
  form: ICONS['file-text'],
  truck: ICONS['truck'],
  sheet: ICONS['file-spreadsheet'],
  loss: ICONS['shield-alert'],
};
// code, label, section, where the value is printed: document, page, label beside it
const F = [
  ['producer_name', 'Producer name', 'Producer', 'd2', 1, 'Agency name'],
  ['producer_code', 'Producer code', 'Producer', 'd2', 1, 'Agency code'],
  ['producer_email', 'Producer email', 'Producer', 'd1', 1, 'From'],
  ['insured_name', 'Insured name', 'Insured', 'd2', 1, 'Named insured'],
  ['fein', 'FEIN', 'Insured', 'd2', 1, 'FEIN'],
  ['mailing_address', 'Mailing address', 'Insured', 'd2', 1, 'Mailing address'],
  ['years_in_business', 'Years in business', 'Insured', 'd2', 1, 'Years in business'],
  ['legal_entity_type', 'Entity type', 'Insured', 'd2', 1, 'Entity type'],
  ['proposed_effective_date', 'Effective date', 'Underwriter', 'd2', 1, 'Proposed effective date'],
  ['proposed_expiration_date', 'Expiration date', 'Underwriter', 'd2', 1, 'Proposed expiration date'],
  ['incumbent_carrier', 'Current carrier', 'Underwriter', 'd2', 1, 'Prior carrier, auto'],
  ['requested_liability_limit', 'Liability limit', 'Limits', 'd3', 1, 'Liability, combined single limit'],
  ['vehicle_count', 'Vehicle count', 'Vehicles and drivers', 'd4', 1, 'Power units'],
  ['driver_count', 'Driver count', 'Vehicles and drivers', 'd4', 1, 'Drivers listed'],
  ['loss_valuation_date', 'Valuation date', 'Loss runs', 'd5', 1, 'Valuation date'],
  ['total_incurred_losses', 'Total incurred', 'Loss runs', 'd5', 3, 'Total incurred'],
  ['claim_count', 'Claim count', 'Loss runs', 'd5', 3, 'Total claims'],
].map(([code, label, sec, doc, page, at]) => ({ code, label, sec, doc, page, at }));
const TYPE = {
  d1: ['Broker email', I.mail, '#E6EFFA', '#164A84'],
  d2: ['ACORD 125 application', I.form, '#EEEEEA', '#3E434A'],
  d3: ['ACORD 127 auto', I.truck, '#EEEEEA', '#3E434A'],
  d4: ['Vehicle schedule', I.sheet, '#E5F2E8', '#22663A'],
  d5: ['Loss run, Progressive', I.loss, '#FBE7E7', '#A12B2B'],
  d6: ['Loss run, Travelers', I.loss, '#FBE7E7', '#A12B2B'],
};
const SHORT = { d1: 'Broker email', d2: 'ACORD 125', d3: 'ACORD 127', d4: 'Vehicle schedule', d5: 'Progressive loss run', d6: 'Travelers loss run' };
// Plain words for the validator's reason codes
const WHY = [
  ['typo', 'Typo in the original'],
  ['lower_priority_source', 'Came from a less trusted document'],
  ['quoted_older_message', 'Came from an older message'],
  ['wrong_frame', 'Wrong period or version'],
  ['wrong_party', 'Belongs to another party'],
  ['lookalike_label', 'Similar label, different field'],
  ['computed_value', 'Added up, not printed as one number'],
  ['scale_or_units', 'Wrong scale or units'],
  ['gt_confirmed', 'The original is right'],
  ['document_ambiguous', 'The documents conflict'],
  ['not_printed', 'Not printed anywhere'],
  ['description_unclear', 'The field\u2019s description is unclear'],
  ['other', 'Other'],
];
// What the validator recorded for each unsettled value: [document, page, label] points at the printed text.
const CASE = {
  'SUB-1044 fein': {
    q: 'Which FEIN is right: the typed one or the signed one?',
    orig: ['84-2917735', [['d2', 1, 'FEIN']]],
    agent: [
      '84-2917753',
      [
        ['d2', 4, 'FEIN, signed'],
        ['d1', 1, 'FEIN'],
      ],
    ],
    reason: 'typo',
    conf: 'High',
    why: 'The last two digits are swapped. The signed page and the broker\u2019s signature both end in 53.',
    listed: [],
    route: 'The validator says the original is not correct, and only a person can change ground truth.',
    values: [
      ['84-2917753', 'agent', 'Fits', 'Signed by the applicant. The field trusts the signed page most.', ['d2', 4, 'FEIN, signed']],
      ['84-2917753', 'agent', 'Fits', 'Same number in the sender\u2019s signature.', ['d1', 1, 'FEIN']],
      ['84-2917735', 'orig', 'Ruled out', 'Printed, but two digits differ from both signed sources.', ['d2', 1, 'FEIN']],
      ['47-5510023', '', 'Ruled out by party', 'The producer\u2019s tax ID, not the insured\u2019s.', ['d2', 1, 'Producer tax ID']],
    ],
    checks: [
      ['ok', 'Every quote was found where the validator said'],
      ['ok', 'Both values are printed and have 9 digits'],
      ['ok', 'The original was located on ACORD 125, page 1'],
      ['bad', 'The original is not confirmed, so a person must decide'],
    ],
    dm: [
      '95% sure the validator was right to disagree',
      'It read the documents without seeing the validator\u2019s opinion, then checked each of its claims.',
      [
        ['ok', '9 of 9 claims are supported by the documents'],
        ['ok', 'Reading 84-2917753 from the signed page: 98%'],
      ],
    ],
    ch: [
      'Found 84-2917753 on its own. 2 points, both closed',
      'It searched the documents before seeing the validator\u2019s report and reached the same value.',
      [
        [
          'In defence of the original',
          'Closed',
          'ok',
          'The typed number could be right, and the signed page the mistake.',
          'Two independent signed sources agree. The typed box is the only one that differs.',
        ],
        [
          'Same value elsewhere',
          'Added to the report',
          'ok',
          'The broker\u2019s signature prints the same number.',
          'Agreed. Added as a second source.',
        ],
      ],
    ],
  },
  'SUB-1044 total_incurred_losses': {
    q: 'Should the 2021 Travelers losses be included?',
    orig: ['$1,036,200', [['d5', 3, 'Total incurred']]],
    agent: [
      '$1,284,600',
      [
        ['d5', 3, 'Total incurred'],
        ['d6', 2, 'Total incurred'],
      ],
    ],
    sum: '$1,036,200 + $248,400',
    reason: 'computed_value',
    conf: 'Medium',
    why: 'The original covers one loss run. The agents added the second: $1,036,200 + $248,400.',
    listed: [
      ['$248,400', 'Travelers loss run only', ['d6', 2, 'Total incurred']],
      ['$912,400', 'Progressive, paid amounts only', ['d5', 3, 'Total paid']],
    ],
    route: 'The agents\u2019 value is added up rather than printed, and the challenger still disagrees on one point.',
    values: [
      ['$1,284,600', 'agent', 'Fits', 'Both loss runs added. The field asks for every loss run.', ['d6', 2, 'Total incurred']],
      ['$1,036,200', 'orig', 'Ruled out by period', 'Covers 2022 to 2026 only.', ['d5', 3, 'Total incurred']],
      ['$248,400', '', 'Ruled out by period', 'Covers 2021 only.', ['d6', 2, 'Total incurred']],
      ['$912,400', '', 'Ruled out by basis', 'Paid amounts, without reserves.', ['d5', 3, 'Total paid']],
    ],
    checks: [
      ['ok', 'Every quote was found where the validator said'],
      ['ok', 'The original was located on the Progressive loss run, page 3'],
      ['ok', 'The two printed totals add up to $1,284,600'],
      ['bad', '$1,284,600 is not printed as one number, so a person must confirm it'],
    ],
    dm: [
      '76% sure the validator was right to disagree',
      'It read the documents without seeing the validator\u2019s opinion, then checked each of its claims.',
      [
        ['ok', '10 of 11 claims are supported by the documents'],
        ['info', 'Unsure whether 2021 is inside the period the field covers: 58%'],
      ],
    ],
    ch: [
      'Found $1,284,600 on its own. 1 point still open',
      'It searched the documents before seeing the validator\u2019s report and reached the same value.',
      [
        [
          'Wrong period',
          'Still open',
          'bad',
          '2021 may fall outside the five years of losses the application asks for.',
          'The field\u2019s description says every loss run, with no limit on years.',
        ],
        [
          'Another value could be picked',
          'Closed',
          'ok',
          'Someone could pick the paid total, $912,400.',
          'It leaves out reserves, and incurred means paid plus reserve.',
        ],
      ],
    ],
  },
  'SUB-1041 proposed_effective_date': {
    q: 'Did the broker move the start date?',
    orig: ['02/15/2027', [['d2', 1, 'Proposed effective date']]],
    agent: ['03/01/2027', [['d1', 1, 'effective']]],
    reason: 'quoted_older_message',
    conf: 'High',
    why: 'The broker\u2019s email asks for 03/01/2027 and is dated after the application.',
    listed: [],
    route: 'A more trusted document prints a different value.',
    values: [
      ['03/01/2027', 'agent', 'Fits', 'The latest request, sent after the application was signed.', ['d1', 1, 'effective']],
      ['02/15/2027', 'orig', 'Ruled out by version', 'The date first requested, since corrected.', ['d2', 1, 'Proposed effective date']],
    ],
    checks: [
      ['ok', 'Every quote was found where the validator said'],
      ['ok', 'Both values are real dates'],
      ['bad', 'The broker email ranks above the ACORD 125 for this field and prints another date'],
    ],
    dm: [
      '91% sure the validator was right to disagree',
      'It read the documents without seeing the validator\u2019s opinion, then checked each of its claims.',
      [['ok', '6 of 6 claims are supported by the documents']],
    ],
    ch: [
      'Found 03/01/2027 on its own. Nothing to challenge',
      'It searched the documents before seeing the validator\u2019s report and reached the same value.',
      [],
    ],
  },
};
CASE['SUB-1101 fein'] = CASE['SUB-1044 fein'];
CASE['SUB-1102 proposed_effective_date'] = CASE['SUB-1041 proposed_effective_date'];
const DEMO = {
  producer_name: 'WTW of Ohio',
  producer_code: 'WT-21807',
  producer_email: 'quotes@wtw-example.com',
  insured_name: 'Granite Transport, Inc.',
  fein: '84-2917735',
  mailing_address: '1180 Quarry Rd, Barre, VT 05641',
  years_in_business: '14',
  legal_entity_type: 'LLC',
  proposed_effective_date: '03/01/2027',
  proposed_expiration_date: '03/01/2028',
  incumbent_carrier: 'Progressive Commercial',
  requested_liability_limit: '$1,000,000',
  vehicle_count: '42',
  driver_count: '47',
  loss_valuation_date: '11/20/2026',
  total_incurred_losses: '$1,036,200',
  claim_count: '9',
};
const same = (a, b) => a && b && a[0] === b[0] && a[1] === b[1] && a[2] === b[2];

export class ReviewValuesComponent extends DesignView {
  init(props) {
    const w = (this.who = (props && props.who) || {
      title: 'Granite Transport',
      sub: 'SUB-1044 · WTW · Owner James Miller',
      subs: { 'SUB-1044': { name: 'Granite Transport', owner: 'James Miller', values: DEMO } },
      items: [
        ['SUB-1044', 'fein'],
        ['SUB-1044', 'total_incurred_losses'],
      ],
    });
    this.flagged = w.items.filter(([id, c]) => CASE[id + ' ' + c]).map(([id, c]) => ({ id: id, code: c, key: id + ' ' + c }));
    const one = w.items.length ? w.items[0][0] : Object.keys(w.subs)[0],
      many = w.byField;
    this.settled = many
      ? []
      : F.filter((f) => !this.flagged.some((x) => x.code === f.code) && (!w.settled || w.settled.indexOf(f.code) >= 0)).map((f) => ({
          id: one,
          code: f.code,
          key: one + ' ' + f.code,
          done: true,
        }));
    const focus =
        w.at && this.flagged.some((x) => x.key === w.at)
          ? w.at
          : w.focus
            ? one + ' ' + w.focus
            : this.flagged.length
              ? this.flagged[0].key
              : this.settled[0].key,
      isSet = this.settled.some((x) => x.key === focus);
    this.state = {
      at: focus,
      mode: isSet || (props && props.startMode === 'audit') || w.mode === 'audit' ? 'audit' : 'decide',
      dec: {},
      more: {},
      step: props && props.startMode === 'audit' ? { 0: true } : {},
      rest: isSet || !this.flagged.length,
      ask: false,
      told: '',
      doc: 'd2',
      page: 1,
      view: null,
    };
    const e = this.spots(focus)[0];
    if (e) {
      this.state.doc = e.at[0];
      this.state.page = e.at[1];
      this.state.view = e.at;
    }
  }
  componentDidMount() {
    if (this.props.register)
      this.props.register(
        () => {
          if (Object.keys(this.state.dec).length) this.setState({ ask: true });
          else this.finish(null);
        },
        (key, mode) => {
          if (this.flagged.concat(this.settled).some((x) => x.key === key)) this.open(key, mode);
        },
      );
  }
  finish(dec) {
    if (this.props.onDone) this.props.onDone(dec);
    else
      this.setState({
        ask: false,
        told: dec ? 'Saved to the ground truth. In the workbench, this submission\u2019s row has moved on.' : 'This tab would close here.',
      });
  }
  meta(key) {
    const [id, code] = key.split(' ');
    return { id: id, code: code, f: F.find((x) => x.code === code), val: this.who.subs[id].values, sub: this.who.subs[id], c: CASE[key] };
  }
  // Every place a value of this field is printed, original first.
  spots(key) {
    const m = this.meta(key),
      c = m.c;
    if (!c) return [{ who: 'orig', at: [m.f.doc, m.f.page, m.f.at], v: m.val[m.code] }];
    return c.orig[1]
      .map((at) => ({ who: 'orig', at: at, v: c.orig[0] }))
      .concat(c.agent[1].map((at) => ({ who: 'agent', at: at, v: c.agent[0], part: !!c.sum })));
  }
  look(at) {
    this.setState({ doc: at[0], page: at[1], view: at });
  }
  open(key, mode) {
    const e = this.spots(key)[0];
    this.setState({
      at: key,
      mode: mode || (this.settled.some((x) => x.key === key) ? 'audit' : 'decide'),
      step: {},
      ...(e ? { doc: e.at[0], page: e.at[1], view: e.at } : {}),
    });
  }
  ok(d) {
    return !!(d && d.k && d.why && (d.k !== 'other' || (d.typed && d.at)));
  }
  set(key, p) {
    this.setState((s) => ({ dec: { ...s.dec, [key]: { ...(s.dec[key] || {}), ...p } }, told: '', ask: false }));
  }

  pages(key) {
    // the submission's documents, page by page
    const m = this.meta(key),
      v = m.val,
      name = m.sub.name,
      W = name.split(' ')[0],
      flag = (code) => this.flagged.concat(this.settled).find((x) => x.id === m.id && x.code === code && CASE[x.key]),
      C = (code) => {
        const x = flag(code);
        return x ? CASE[x.key] : null;
      };
    const fein = C('fein'),
      eff = C('proposed_effective_date'),
      tot = C('total_incurred_losses'),
      O = (code, c) => (c ? c.orig[0] : v[code]),
      bars = { bars: ['92%', '78%', '88%', '64%', '81%', '90%', '56%', '84%'] };
    const D = [
      {
        id: 'd1',
        file: 'RE_' + W + ' renewal.eml',
        pages: [
          {
            title: 'RE: ' + name + ' renewal',
            sub: 'Mon, Dec 14, 2026, 9:12 AM',
            b: [
              {
                cells: [
                  ['From', v.producer_email],
                  ['Agency', v.producer_name],
                ],
              },
              { para: ['Hello,'] },
              {
                para: [
                  'Please quote commercial auto for ' + name + ', effective ',
                  [eff ? eff.agent[0] : v.proposed_effective_date, 'effective'],
                  eff ? '. This replaces the date on the application. ' : '. ',
                  'We are placing a separate umbrella elsewhere.',
                ],
              },
              { para: ['Thank you'] },
              { head: 'Signature' },
              {
                cells: [
                  ['Sender', v.producer_name],
                  ['Client', name],
                ]
                  .concat(fein ? [['FEIN', fein.agent[0]]] : [])
                  .concat(fein ? [['Phone', '(614) 555-0142']] : []),
              },
            ],
          },
        ],
      },
      {
        id: 'd2',
        file: 'ACORD125_' + W + '.pdf',
        pages: [
          {
            title: 'Commercial insurance application',
            sub: 'Applicant information · page 1 of 4',
            b: [
              { head: 'Agency' },
              {
                cells: [
                  ['Agency name', v.producer_name],
                  ['Agency code', v.producer_code],
                ].concat(
                  fein
                    ? [
                        ['Producer tax ID', '47-5510023'],
                        ['Phone', '(614) 555-0142'],
                      ]
                    : [],
                ),
              },
              { head: 'Applicant' },
              {
                cells: [
                  ['Named insured', v.insured_name],
                  ['FEIN', O('fein', fein)],
                  ['Mailing address', v.mailing_address],
                  ['Entity type', v.legal_entity_type],
                  ['Years in business', v.years_in_business],
                  ['Date signed', '12/08/2026'],
                ],
              },
              { head: 'Policy' },
              {
                cells: [
                  ['Proposed effective date', O('proposed_effective_date', eff)],
                  ['Proposed expiration date', v.proposed_expiration_date],
                  ['Prior carrier, auto', v.incumbent_carrier],
                  ['Prior policy number', 'CA 0441 7720'],
                ],
              },
            ],
          },
          { title: 'General information', sub: 'Page 2 of 4', b: [bars] },
          { title: 'Remarks', sub: 'Page 3 of 4', b: [bars] },
          {
            title: 'Applicant\u2019s signature',
            sub: 'Page 4 of 4',
            b: [
              { head: 'Statement' },
              { bars: ['94%', '88%', '91%', '40%'] },
              { head: 'Signed by the applicant' },
              {
                cells: [
                  ['Named insured', v.insured_name],
                  ['FEIN, signed', fein ? fein.agent[0] : v.fein],
                  ['Title', 'President'],
                  ['Date', '12/08/2026'],
                ],
              },
            ],
          },
        ],
      },
      {
        id: 'd3',
        file: 'ACORD127_' + W + '.pdf',
        pages: [
          {
            title: 'Business auto section',
            sub: 'Page 1 of 1',
            b: [
              { head: 'Coverages' },
              {
                cells: [
                  ['Liability, combined single limit', v.requested_liability_limit],
                  ['Uninsured motorist', '$500,000'],
                  ['Comprehensive deductible', '$1,000'],
                  ['Collision deductible', '$1,000'],
                ],
              },
            ],
          },
        ],
      },
      {
        id: 'd4',
        file: W + '_fleet_2026.xlsx',
        pages: [
          {
            title: 'Fleet 2026',
            sub: 'Sheet 1 of 1',
            b: [
              { head: 'Summary' },
              {
                cells: [
                  ['Power units', v.vehicle_count],
                  ['Trailers', '9'],
                  ['Drivers listed', v.driver_count],
                  ['Garage', 'Main yard'],
                ],
              },
              { head: 'Units' },
              bars,
            ],
          },
        ],
      },
      {
        id: 'd5',
        file: 'LossRun_Progressive_2022-26.pdf',
        pages: [
          {
            title: 'Loss experience report',
            sub: 'Progressive Commercial · page 1 of 3',
            b: [
              { head: 'Report' },
              {
                cells: [
                  ['Carrier', 'Progressive Commercial'],
                  ['Valuation date', v.loss_valuation_date],
                  ['Policy years', '2022 to 2026'],
                  ['Insured', name],
                ],
              },
            ],
          },
          { title: 'Claims detail', sub: 'Page 2 of 3', b: [bars] },
          {
            title: 'Report totals',
            sub: 'Page 3 of 3 · policy years 2022 to 2026',
            b: [
              { head: 'All policy years' },
              {
                cells: [
                  ['Total incurred', O('total_incurred_losses', tot)],
                  ['Total claims', v.claim_count],
                ].concat(
                  tot
                    ? [
                        ['Total paid', '$912,400'],
                        ['Total reserve', '$123,800'],
                      ]
                    : [],
                ),
              },
            ],
          },
        ],
      },
    ];
    if (tot)
      D.push({
        id: 'd6',
        file: 'LossRun_Travelers_2021.pdf',
        pages: [
          { title: 'Loss history', sub: 'Travelers · page 1 of 2', b: [bars] },
          {
            title: 'Totals',
            sub: 'Travelers · page 2 of 2 · policy year 2021',
            b: [
              { head: 'Policy year 2021' },
              {
                cells: [
                  ['Total incurred', '$248,400'],
                  ['Total claims', '4'],
                ],
              },
            ],
          },
        ],
      });
    return D;
  }
  chars(a, b) {
    // marks the characters that differ when two values are nearly the same
    if (a.length !== b.length) return [{ t: a, bg: 'transparent', fw: '500' }];
    const diff = a.split('').filter((ch, i) => ch !== b[i]).length;
    if (!diff || diff > 4) return [{ t: a, bg: 'transparent', fw: '500' }];
    return a.split('').map((ch, i) => ({ t: ch, bg: ch !== b[i] ? '#FFDF8A' : 'transparent', fw: ch !== b[i] ? '600' : '500' }));
  }
  audit(key, d) {
    const m = this.meta(key),
      c = m.c,
      mine = c && this.settled.some((x) => x.key === key),
      skip = (this.who.skipped || []).indexOf(m.code) >= 0,
      v = m.val[m.code],
      at = [m.f.doc, m.f.page, m.f.at];
    const T = { ok: ['#E5F2E8', '#22663A'], warn: ['#FBEFD6', '#7A4E00'], bad: ['#FBE7E7', '#A12B2B'], wait: ['#F1F1EE', '#3E434A'] };
    const chk = (list) =>
      list.map(([k, text]) => ({
        text: text,
        st: { ok: 'Passed', bad: 'Sends it to a person', info: 'Note' }[k],
        icon: { ok: I.check, bad: I.x, info: I.info }[k],
        fg: { ok: '#22663A', bad: '#A12B2B', info: '#7A4E00' }[k],
      }));
    const val = (list) =>
      list.map(([x, who, fit, why, w]) => ({
        v: x,
        tag: { orig: 'Original', agent: 'Agents' }[who] || '',
        cls: who,
        fit: fit,
        fg: fit === 'Fits' ? '#22663A' : '#5B6068',
        why: why,
        where: this.place(w),
        go: () => this.look(w),
      }));
    const S = (icon, tone, name, result, did, more) => ({
      icon: icon,
      tile: T[tone][0],
      ink: T[tone][1],
      name: name,
      result: result,
      did: did || '',
      values: [],
      checks: [],
      points: [],
      ...(more || {}),
    });
    const h = (key.charCodeAt(7) * 7 + m.code.length * 13) % 8,
      saved = this.ok(d);
    const steps = c
      ? [
          S(
            I.read,
            'warn',
            'Validator',
            'Not correct. ' + c.conf + ' confidence',
            'It read every document, listed each value of this kind and judged which one fits the field.',
            { values: val(c.values) },
          ),
          S(
            I.code,
            c.checks.some((x) => x[0] === 'bad') ? 'warn' : 'ok',
            'Code checks',
            c.checks.filter((x) => x[0] === 'ok').length + ' passed, ' + c.checks.filter((x) => x[0] === 'bad').length + ' needs a person',
            '',
            { checks: chk(c.checks) },
          ),
          S(I.gauge, 'ok', 'Decision Model', c.dm[0], c.dm[1], { checks: chk(c.dm[2]) }),
          S(I.swords, c.ch[2].some((p) => p[2] === 'bad') ? 'bad' : 'ok', 'Challenger', c.ch[0], c.ch[1], {
            points: c.ch[2].map((p) => ({ type: p[0], end: p[1], fg: p[2] === 'bad' ? '#A12B2B' : '#22663A', claim: p[3], reply: p[4] })),
          }),
          mine
            ? S(
                I.gavel,
                'ok',
                'Settlement',
                skip
                  ? 'You left it out of scoring'
                  : v === c.agent[0]
                    ? 'You used the agents\u2019 value'
                    : v === c.orig[0]
                      ? 'You kept the original'
                      : 'You entered ' + v,
                c.route,
              )
            : S(I.gavel, 'warn', 'Settlement', 'Sent to a person', c.route + ' Code makes this call, never an agent.'),
          mine
            ? S(
                I.ledger,
                'ok',
                'Evidence ledger',
                'Recorded',
                'Your decision, your reason and every value above are stored and can\u2019t be changed.',
              )
            : S(
                I.ledger,
                'wait',
                'Evidence ledger',
                saved ? 'Written when you save' : 'Waiting for your decision',
                'It will record your decision, your reason and every value above. Once written it can\u2019t be changed; a correction adds a new version.',
              ),
        ]
      : [
          S(I.read, 'ok', 'Validator', 'Correct. High confidence', 'It read every document and found the original printed where you said.', {
            values: val([[v, 'orig', 'Fits', 'Printed exactly as entered.', at]]),
          }),
          S(I.code, 'ok', 'Code checks', 'All passed', '', {
            checks: chk([
              ['ok', 'The quote was found where the validator said'],
              ['ok', 'The value has the right format'],
              ['ok', 'No more trusted document prints a different value'],
            ]),
          }),
          S(
            I.gauge,
            'ok',
            'Decision Model',
            91 + h + '% sure the original is right',
            'It read the documents without seeing the validator\u2019s opinion.',
          ),
          S(I.swords, 'ok', 'Challenger', 'Found the same value on its own', 'Nothing worth challenging.'),
          S(I.gavel, 'ok', 'Settlement', 'Confirmed by code', 'Every step agreed, so no person was needed.'),
          S(I.ledger, 'ok', 'Evidence ledger', 'Recorded', 'The value, its source and every value considered are stored and can\u2019t be changed.'),
        ];
    return {
      head: mine ? 'Decided by a person.' : c ? 'Why it needs you.' : 'Confirmed.',
      text: mine ? c.why : c ? c.route : 'The validator, code, the Decision Model and the challenger all agree.',
      bg: c && !mine ? '#FBEFD6' : '#E5F2E8',
      fg: c && !mine ? '#5C3B00' : '#1C5530',
      run: 'Run VR-0118, today at 9:42 AM. Ontology version 1, validator version 1.',
      steps: steps.map((x, i) => {
        const on = !!this.state.step[i];
        return {
          ...x,
          open: on,
          exp: on ? 'true' : 'false',
          turn: on ? '90deg' : '0deg',
          toggle: () => this.setState({ step: { ...this.state.step, [i]: !on } }),
        };
      }),
    };
  }
  place(at) {
    return SHORT[at[0]] + (at[0] === 'd1' ? '' : at[0] === 'd4' ? ', summary' : ', page ' + at[1]);
  }

  renderVals() {
    const s = this.state,
      C = 75.4,
      m = this.meta(s.at),
      isFlag = !!m.c,
      D = this.pages(s.at),
      spots = this.spots(s.at),
      d = s.dec[s.at] || {};
    const total = this.flagged.length,
      done = this.flagged.filter((x) => this.ok(s.dec[x.key])).length,
      typing = isFlag && s.mode === 'decide' && d.k === 'other';
    const listed = isFlag ? m.c.listed : [];
    // ---------- document ----------
    const doc = D.find((x) => x.id === s.doc) || D[0],
      pg = doc.pages[Math.min(s.page, doc.pages.length) - 1];
    const cell = (label, value) => {
      const at = [doc.id, s.page, label],
        hits = spots.filter((x) => same(x.at, at)),
        o = hits.some((x) => x.who === 'orig'),
        a = hits.find((x) => x.who === 'agent'),
        seen = listed.some((x) => same(x[2], at)),
        on = same(s.view, at);
      const mark = hits.length || (seen && !typing);
      const base = {
        v: value,
        label: label,
        tag: '',
        tcls: '',
        live: false,
        plain: true,
        bd: 'transparent',
        bg: 'transparent',
        cur: 'default',
        pick: () => {},
      };
      if (typing)
        return {
          ...base,
          live: true,
          plain: false,
          cur: 'pointer',
          bd: same(d.at, at) ? '#17191C' : '#E3BE5C',
          bg: same(d.at, at) ? '#FFE9A8' : '#FFF8E3',
          tag: o ? 'Original' : a ? 'Agents' : '',
          tcls: o ? 'orig' : 'agent',
          pick: () => this.set(s.at, { typed: value, at: at }),
        };
      if (!mark) return base;
      const tag =
        o && a
          ? 'Original, and part of agents\u2019'
          : o
            ? isFlag
              ? 'Original'
              : 'Ground truth'
            : a
              ? a.part
                ? 'Part of agents\u2019'
                : 'Agents'
              : 'Also found';
      return {
        ...base,
        live: true,
        plain: false,
        tag: tag,
        tcls: o ? 'orig' : a ? 'agent' : '',
        bd: o ? '#2F6FBE' : a ? '#1C7F7A' : '#B4B5AE',
        bg: o ? '#EAF2FC' : a ? '#E3F4F2' : '#F6F6F3',
        ...(on ? {} : {}),
      };
    };
    const jumps = spots.map((x) => {
      const on =
        x.at[0] === doc.id &&
        x.at[1] === s.page &&
        (same(s.view, x.at) || spots.filter((y) => y.at[0] === x.at[0] && y.at[1] === x.at[1]).length === 1);
      return {
        label: (x.who === 'orig' ? (isFlag ? 'Original' : 'Ground truth') : 'Agents') + ': ' + this.place(x.at),
        cls: x.who,
        icon: x.who === 'orig' ? I.user : I.bot,
        on: on ? 'true' : 'false',
        bd: on ? (x.who === 'orig' ? '#2F6FBE' : '#1C7F7A') : 'transparent',
        go: () => this.look(x.at),
      };
    });
    const used = spots.map((x) => x.at[0]),
      docRow = (x) => {
        const T = TYPE[x.id],
          on = x.id === doc.id,
          tags = isFlag
            ? [
                ['orig', 'Original'],
                ['agent', 'Agents'],
              ]
                .filter(([k]) => spots.some((y) => y.who === k && y.at[0] === x.id))
                .map(([k, label]) => ({ cls: k, label: label }))
            : [];
        const first = spots.find((y) => y.at[0] === x.id);
        return {
          type: T[0],
          icon: T[1],
          tile: T[2],
          ink: T[3],
          file: x.file,
          bg: on ? '#F1F5FB' : '#FFFFFF',
          cur: on ? 'true' : 'false',
          tags: tags,
          hasTags: tags.length > 0,
          open: () => (first ? this.look(first.at) : this.setState({ doc: x.id, page: 1, view: null })),
        };
      };
    // ---------- the unsettled values ----------
    const item = (x) => {
      const k = x.key,
        mm = this.meta(k),
        c = mm.c,
        on = s.at === k,
        dd = s.dec[k] || {},
        good = this.ok(dd),
        set = !!x.done;
      const base = {
        name: this.who.byField ? mm.sub.name : mm.f.label,
        open: on,
        exp: on ? 'true' : 'false',
        turn: on ? '90deg' : '0deg',
        toggle: () => (on ? this.setState({ at: k }) : this.open(k)),
        tabsCss: 'none',
        modes: [],
        pair: [],
        others: [],
        reasons: [],
        a: { steps: [] },
        deciding: false,
        auditing: false,
        nextGo: null,
      };
      const head = set
        ? { icon: I.ok, fg: '#3C8A55', note: mm.val[x.code] }
        : good
          ? {
              icon: I.ok,
              fg: '#3C8A55',
              note:
                {
                  orig: 'Keeping the original, ' + c.orig[0],
                  agent: 'Using the agents\u2019 value, ' + c.agent[0],
                  other: 'New value, ' + dd.typed,
                  none: 'Left out of scoring',
                  unclear: 'Sent back to the ontology owner',
                }[dd.k] || 'Using ' + dd.k.slice(2),
            }
          : { icon: I.scale, fg: '#7A4E00', note: this.who.byField ? x.id : mm.f.sec + ' · needs your decision' };
      if (!on) return { ...base, ...head };
      const mode = set ? 'audit' : s.mode,
        a = this.audit(k, dd);
      const md = set
        ? []
        : [
            ['decide', 'Decide', I.scale],
            ['audit', 'Audit trail', I.route],
          ].map(([id, label, icon]) => ({
            label: label,
            icon: icon,
            on: mode === id ? 'true' : 'false',
            bg: mode === id ? '#FFFFFF' : 'transparent',
            sh: mode === id ? '0 1px 2px rgba(23,25,28,.16)' : 'none',
            fg: mode === id ? '#17191C' : '#3E434A',
            pick: () => this.setState({ mode: id }),
          }));
      if (set) return { ...base, ...head, auditing: true, a: a };
      const dot = (y) => (y ? '5px solid #17191C' : '1.5px solid #8D9199'),
        choose = (kk, why, at) => () => {
          this.set(k, { k: kk, why: why || '', typed: '', at: null });
          if (at) this.look(at);
        };
      const P = (kk, tag, by, v, other, ats, icon, why) => ({
        cls: kk,
        tag: tag,
        by: by,
        icon: icon,
        chars: this.chars(v, other),
        on: dd.k === kk ? 'true' : 'false',
        dot: dot(dd.k === kk),
        bd: dd.k === kk ? '#17191C' : '#DEDED8',
        bg: '#FFFFFF',
        pick: choose(kk, why, ats[0]),
        at: ats.map((z) => ({ label: this.place(z), go: () => this.look(z) })),
      });
      const others = c.listed
        .map(([v, note, z]) => ({ label: 'Use ' + v, sub: note, kk: 'l:' + v, z: z }))
        .concat([
          { label: 'Enter a different value', sub: 'It must be printed in the documents', kk: 'other' },
          { label: 'The documents can\u2019t settle it', sub: 'Leaves this value out of scoring', kk: 'none', why: 'document_ambiguous' },
          { label: 'The field\u2019s description is unclear', sub: 'Sends it back to the ontology owner', kk: 'unclear', why: 'description_unclear' },
        ]);
      const more = s.more[k] || (dd.k && ['orig', 'agent'].indexOf(dd.k) < 0),
        nx = this.flagged.find((y) => y.key !== k && !this.ok(s.dec[y.key]));
      const show = WHY.filter(([id]) =>
        dd.k === 'orig'
          ? ['gt_confirmed', 'wrong_frame', 'lower_priority_source', 'wrong_party', 'computed_value', 'other'].indexOf(id) >= 0
          : dd.k === 'none'
            ? ['document_ambiguous', 'not_printed', 'other'].indexOf(id) >= 0
            : dd.k === 'unclear'
              ? id === 'description_unclear'
              : id !== 'gt_confirmed' && id !== 'description_unclear',
      );
      const words =
        dd.k === 'orig'
          ? {
              gt_confirmed: 'The original is right',
              wrong_frame: 'The agents used the wrong period or version',
              lower_priority_source: 'The agents used a less trusted document',
              wrong_party: 'The agents\u2019 value belongs to another party',
              computed_value: 'The agents added values that don\u2019t belong together',
            }
          : {};
      return {
        ...base,
        ...head,
        tabsCss: 'flex',
        modes: md,
        deciding: mode === 'decide',
        auditing: mode === 'audit',
        a: a,
        q: c.q,
        why: c.why,
        pair: [
          P('orig', 'Original', 'Entered by ' + mm.sub.owner, c.orig[0], c.agent[0], c.orig[1], I.user, ''),
          P('agent', 'Agents suggest', c.conf + ' confidence', c.agent[0], c.orig[0], c.agent[1], I.bot, c.reason),
        ],
        more: !!more,
        moreExp: more ? 'true' : 'false',
        moreTurn: more ? '90deg' : '0deg',
        moreGo: () => this.setState({ more: { ...s.more, [k]: !more } }),
        others: others.map((o) => ({
          label: o.label,
          sub: o.sub,
          on: dd.k === o.kk ? 'true' : 'false',
          dot: dot(dd.k === o.kk),
          bg: dd.k === o.kk ? '#F1F5FB' : 'transparent',
          pick: choose(o.kk, o.why, o.z),
        })),
        typing: dd.k === 'other',
        typed: dd.typed || '',
        typedBd: dd.typed && !dd.at ? '#C0453A' : '#8D9199',
        typedFg: dd.at ? '#22663A' : dd.typed ? '#A12B2B' : '#5B6068',
        typedMsg: dd.at
          ? 'Found in ' + this.place(dd.at) + '. The agents will check it again.'
          : dd.typed
            ? 'Not printed in these documents. Check the spelling, or click it in the document.'
            : 'Values you can click are outlined in yellow.',
        onTyped: (e) => {
          const t = e.target.value;
          let at = null;
          D.forEach((q) =>
            q.pages.forEach((p, i) =>
              p.b.forEach((b) => {
                (b.cells || []).concat((b.para || []).filter(Array.isArray).map((y) => [y[1], y[0]])).forEach(([l, vv]) => {
                  if (!at && t.trim() && vv === t.trim()) at = [q.id, i + 1, l];
                });
              }),
            ),
          );
          this.set(k, { typed: t, at: at });
          if (at) this.look(at);
        },
        askWhy: !!dd.k && dd.k !== 'unclear',
        reasonBd: dd.why ? '#D4D4CE' : '#E9A93A',
        reasons: (dd.why ? [] : [{ v: '', label: 'Choose a reason', sel: true }]).concat(
          show.map(([id, label]) => ({ v: id, label: words[id] || label, sel: dd.why === id })),
        ),
        onReason: (e) => this.set(k, { why: e.target.value }),
        nextGo: good && nx ? () => this.open(nx.key) : null,
        nextLabel: nx ? 'Next: ' + (this.who.byField ? this.meta(nx.key).sub.name : this.meta(nx.key).f.label) : '',
      };
    };
    return {
      title: this.who.title,
      sub: this.who.sub,
      canDecide: total > 0,
      readOnly: total === 0,
      told: s.told,
      ask: s.ask,
      top: this.props.top || '0px',
      closeLabel: this.props.closeLabel || 'Close tab',
      stay: () => {
        this.setState({ ask: false });
        if (this.props.onStay) this.props.onStay();
      },
      leave: () => this.finish(null),
      meters: (total
        ? [
            {
              n: done + ' of ' + total,
              label: total === 1 ? 'value decided' : 'values decided',
              color: done === total ? '#3C8A55' : done ? '#E9A93A' : 'transparent',
              dash: ((C * done) / total).toFixed(1) + ' 80',
            },
          ]
        : []
      ).concat(
        this.settled.length
          ? [
              {
                n: String(this.settled.length),
                label: 'already settled',
                color: '#3C8A55',
                dash: ((C * this.settled.length) / 17).toFixed(1) + ' 80',
              },
            ]
          : [],
      ),
      saveCls: done ? 'pri' : 'off',
      save: () => {
        if (!done) return;
        const out = {};
        this.flagged.forEach((x) => {
          const y = s.dec[x.key];
          if (this.ok(y)) {
            const c = CASE[x.key];
            out[x.key] = {
              k: y.k,
              why: y.why,
              value: y.k === 'agent' ? c.agent[0] : y.k === 'other' ? y.typed : y.k.slice(0, 2) === 'l:' ? y.k.slice(2) : c.orig[0],
            };
          }
        });
        this.finish(out);
      },
      docGroups: [
        {
          name: (isFlag ? 'Evidence for ' : 'Source of ') + (m.f.label === 'FEIN' ? 'FEIN' : m.f.label.toLowerCase()),
          size: '15px',
          fg: '#17191C',
          line: 'none',
          docs: D.filter((x) => used.indexOf(x.id) >= 0).map(docRow),
        },
        {
          name: 'Other documents',
          size: '13px',
          fg: '#5B6068',
          line: '1px solid #E4E4DF',
          docs: D.filter((x) => used.indexOf(x.id) < 0).map(docRow),
        },
      ],
      jumps: jumps,
      pv: {
        file: doc.file,
        pos: 'Page ' + Math.min(s.page, doc.pages.length) + ' of ' + doc.pages.length,
        prev: () => this.setState({ page: Math.max(1, s.page - 1), view: null }),
        next: () => this.setState({ page: Math.min(doc.pages.length, s.page + 1), view: null }),
        title: pg.title,
        sub: pg.sub,
        blocks: pg.b.map((b) => ({
          isHead: !!b.head,
          text: b.head || '',
          isBars: !!b.bars,
          bars: b.bars || [],
          isCells: !!b.cells,
          cells: (b.cells || []).map((y) => cell(y[0], y[1])),
          isPara: !!b.para,
          segs: (b.para || []).map((y) => (Array.isArray(y) ? cell(y[1], y[0]) : { v: y, plain: true, live: false, tag: '' })),
        })),
      },
      items: this.flagged.map(item).concat(s.rest ? this.settled.map(item) : []),
      rest: {
        show: this.settled.length > 0 && total > 0,
        label: this.settled.length + ' settled fields',
        exp: s.rest ? 'true' : 'false',
        turn: s.rest ? '-90deg' : '90deg',
        toggle: () => this.setState({ rest: !s.rest }),
      },
    };
  }
}
```

### E10. OptimizeRunComponent

Selector `app-optimize-run`. The optimization run of one field. Uses no other component. Imports from the base class, icons, data.ts.

Gets in `props`: `code`, `opt`, `subs`, `onAct`, `focus`.

**Template**

```html
<div style="padding: {{ vm().pad }}; font-family: Inter, system-ui, sans-serif; color: #17191C; font-size: 14px; font-variant-numeric: tabular-nums">
  <div style="display: flex; align-items: flex-start; gap: 12px 16px; flex-wrap: wrap">
    <div style="flex: 1 1 420px">
      <h1 class="h1">{{ vm().title }}</h1>
      <p style="margin: 6px 0 0; font-size: 14.5px; line-height: 1.5; color: #3e434a">{{ vm().sub }}</p>
    </div>

    @if (vm().going) {
      <button type="button" class="b" (click)="vm().stop($event)"><app-icon name="circle-stop" [size]="17"></app-icon>Stop and keep the best</button>
    }

    @if (vm().canStart) {
      <button type="button" class="b {{ vm().startCls }}" (click)="vm().start($event)">
        <app-icon name="wand-sparkles" [size]="17"></app-icon>{{ vm().startLabel }}
      </button>
    }

    @if (vm().canApprove) {
      <button type="button" class="b pri" (click)="vm().approve($event)"><app-icon name="badge-check" [size]="18"></app-icon>Approve prompt</button>
    }
  </div>

  @if (vm().none) {
    <section class="card" style="margin-top: 20px; padding: 44px 24px; text-align: center">
      <h2 style="margin: 0; font-size: 17px; font-weight: 600">{{ vm().noneHead }}</h2>
      <p style="margin: 8px auto 0; max-width: 460px; line-height: 1.55; color: #3e434a">{{ vm().noneText }}</p>
    </section>
  }

  @if (vm().has) {
    <section class="card" aria-label="Score by round" style="margin-top: 20px; padding: 18px 22px 16px">
      <div style="display: flex; flex-wrap: wrap; gap: 14px 32px; align-items: flex-start">
        <div style="flex: 1 1 210px">
          <div style="display: flex; align-items: baseline; gap: 8px">
            <span style="font-size: 44px; font-weight: 600; letter-spacing: -0.04em; line-height: 1.1">{{ vm().best }}</span
            ><span style="font-size: 15px; color: #3e434a">of {{ vm().n }} right</span>
          </div>
          <div style="margin-top: 4px; font-weight: 600; color: {{ vm().tgFg }}">{{ vm().tg }}</div>
          <div style="margin-top: 16px; font-size: 13px; color: #3e434a">{{ vm().tally }}</div>
          <div style="margin-top: 10px; font-size: 13px; color: #5b6068">{{ vm().budget }}</div>
          <div aria-hidden="true" style="height: 5px; margin-top: 5px; border-radius: 3px; background: #ecece7">
            <div style="height: 5px; border-radius: 3px; width: {{ vm().budgetPct }}; background: #8D9199"></div>
          </div>
        </div>
        <div style="flex: 999 1 460px; min-width: 0">
          <div role="group" [attr.aria-label]="vm().chartLabel" style="position: relative; height: 176px; margin: 0 58px 0 40px">
            <svg
              viewBox="0 0 600 176"
              preserveAspectRatio="none"
              aria-hidden="true"
              style="position: absolute; inset: 0; width: 100%; height: 100%; overflow: visible"
            >
              <path [attr.d]="vm().grid" stroke="#ECECE7" stroke-width="1" vector-effect="non-scaling-stroke" fill="none"></path>
              <path
                [attr.d]="vm().target"
                stroke="#17191C"
                stroke-width="1.5"
                stroke-dasharray="5 5"
                vector-effect="non-scaling-stroke"
                fill="none"
              ></path>
              <path [attr.d]="vm().stair" [attr.stroke]="vm().lineFg" stroke-width="2.5" vector-effect="non-scaling-stroke" fill="none"></path>
            </svg>

            @for (y of vm().ys; track $index) {
              <span
                aria-hidden="true"
                style="position: absolute; right: calc(100% + 34px); top: {{
                  y.top
                }}; transform: translate(12px, -50%); font-size: 12px; color: #5B6068"
                >{{ y.t }}</span
              >
            }

            <span
              style="position: absolute; left: calc(100% + 8px); top: {{
                vm().targetTop
              }}; transform: translateY(-50%); font-size: 12.5px; font-weight: 600"
              >Target</span
            >

            @for (m of vm().marks; track $index) {
              <button
                type="button"
                class="mk {{ m.cls }}"
                (click)="m.pick($event)"
                [attr.aria-pressed]="m.on"
                [attr.aria-label]="m.say"
                [title]="m.say"
                style="left: {{ m.x }}; top: {{ m.y }}; border-color: {{ m.bd }}; background: {{ m.bg }}; color: {{ m.fg }}"
              >
                {{ m.t }}
              </button>
            }
          </div>
          <div aria-hidden="true" style="position: relative; height: 18px; margin: 12px 58px 0 40px">
            @for (m of vm().marks; track $index) {
              <span
                style="position: absolute; left: {{ m.x }}; transform: translateX(-50%); font-size: 12px; font-weight: {{ m.fw }}; color: {{
                  m.afg
                }}; white-space: nowrap"
                >{{ m.axis }}</span
              >
            }
          </div>
        </div>
      </div>

      @if (vm().going) {
        <div
          role="status"
          style="
            display: flex;
            align-items: center;
            gap: 10px;
            margin-top: 14px;
            padding: 10px 14px;
            border-radius: 10px;
            background: #e6effa;
            color: #123d6e;
            line-height: 1.45;
          "
        >
          <span class="pulse" style="flex: none; width: 9px; height: 9px; border-radius: 50%; background: #2f6fbe"></span>{{ vm().now }}
        </div>
      }

      @if (vm().trust) {
        <div style="display: flex; flex-wrap: wrap; gap: 10px 32px; margin-top: 14px; padding-top: 14px; border-top: 1px solid #f1f1ed">
          <span style="flex: 1 1 210px; font-weight: 600">Will it hold up on new submissions?</span
          ><span style="flex: 999 1 460px; display: flex; flex-wrap: wrap; gap: 8px 28px; line-height: 1.45">
            @for (p of vm().proofs; track $index) {
              <span style="display: flex; gap: 8px"
                ><span style="color: {{ p.fg }}; padding-top: 1px"
                  ><svg
                    width="17"
                    height="17"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    stroke-width="2.1"
                    stroke-linecap="round"
                    stroke-linejoin="round"
                    aria-hidden="true"
                  >
                    <path [attr.d]="p.icon"></path></svg></span
                ><span
                  ><b style="font-weight: 600">{{ p.n }}</b> {{ p.text }}</span
                ></span
              >
            }
          </span>
        </div>
      }
    </section>

    <section class="card" [attr.aria-label]="vm().fp.head" style="margin-top: 16px; padding: 16px 22px 20px">
      <div style="display: flex; align-items: center; gap: 10px 12px; flex-wrap: wrap">
        <h2 style="margin: 0; font-size: 18px; font-weight: 600; letter-spacing: -0.01em">{{ vm().fp.head }}</h2>
        <span class="tag" style="background: {{ vm().fp.bg }}; color: {{ vm().fp.fg }}">{{ vm().fp.v }}</span
        ><span style="flex: 1; color: #3e434a">{{ vm().fp.note }}</span
        ><button type="button" class="b sm" (click)="vm().fp.copy($event)">
          <app-icon name="copy" [size]="15"></app-icon>{{ vm().fp.copyLabel }}
        </button>
      </div>
      <pre
        class="mono"
        style="
          margin: 12px 0 0;
          padding: 16px 18px;
          border-radius: 10px;
          background: #f6f6f3;
          line-height: 1.6;
          white-space: pre-wrap;
          overflow-wrap: anywhere;
        "
        >{{ vm().fp.text }}</pre
      >

      @if (vm().fp.blocked) {
        <p role="status" style="margin: 10px 0 0; color: #7a4e00">Your browser blocked copying here. Select the prompt text instead.</p>
      }
    </section>

    <div style="display: flex; align-items: center; gap: 10px 14px; flex-wrap: wrap; margin: 24px 0 12px">
      <h2 style="margin: 0; font-size: 18px; font-weight: 600; letter-spacing: -0.01em">{{ vm().rd.name }}</h2>
      <span class="tag" style="background: {{ vm().rd.bg }}; color: {{ vm().rd.fg }}"
        ><svg
          width="14"
          height="14"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="2.1"
          stroke-linecap="round"
          stroke-linejoin="round"
          aria-hidden="true"
        >
          <path [attr.d]="vm().rd.icon"></path></svg
        >{{ vm().rd.stamp }}</span
      ><span style="color: #3e434a">{{ vm().rd.score }}</span
      ><span style="flex: 1"></span>
      <button type="button" class="b sm {{ vm().prevCls }}" (click)="vm().prev($event)" aria-label="Previous round">
        <app-icon name="chevron-left" [size]="16"></app-icon>Earlier</button
      ><button type="button" class="b sm {{ vm().nextCls }}" (click)="vm().next($event)" aria-label="Next round">
        Later<app-icon name="chevron-right" [size]="16"></app-icon>
      </button>
    </div>

    <div style="display: flex; gap: 16px; flex-wrap: wrap; align-items: flex-start">
      <section class="card" aria-label="Prompt at this round" style="flex: 2 1 360px; min-width: 0; padding: 18px 18px 16px">
        <h3 class="h2">{{ vm().rd.head }}</h3>
        <div style="margin: 10px -4px 0; display: flex; flex-direction: column; gap: 4px">
          @for (l of vm().rd.lines; track $index) {
            <div class="ln" style="background: {{ l.bg }}; color: {{ l.fg }}">
              <button
                type="button"
                (click)="l.pick($event)"
                [title]="l.tip"
                class="tag"
                style="flex: none; border: none; cursor: pointer; height: 21px; padding: 0 7px; font-size: 12px; background: {{ l.tbg }}; color: {{
                  l.tfg
                }}"
              >
                {{ l.v }}</button
              ><span style="text-decoration: {{ l.deco }}">{{ l.t }}</span>
            </div>
          }
        </div>
        <h3 class="h2" style="margin-top: 18px">{{ vm().rd.whyHead }}</h3>
        <p style="margin: 6px 0 0; line-height: 1.55; color: #3e434a">{{ vm().rd.why }}</p>
      </section>

      <section class="card" aria-label="Results by submission" style="flex: 3 1 560px; min-width: 0; overflow: hidden">
        <div role="group" aria-label="Filter submissions" style="display: flex; gap: 8px; flex-wrap: wrap; padding: 14px 18px 12px">
          @for (p of vm().pills; track $index) {
            <button
              type="button"
              class="pill"
              (click)="p.pick($event)"
              [attr.aria-pressed]="p.on"
              style="background: {{ p.bg }}; border-color: {{ p.bd }}; color: {{ p.fg }}"
            >
              {{ p.label }}<span style="font-weight: 600">{{ p.n }}</span>
            </button>
          }
        </div>
        <div class="scroll">
          <table class="g" style="min-width: 540px">
            <thead>
              <tr>
                <th scope="col">Submission</th>
                <th scope="col">Correct value</th>
                <th scope="col">Prompt returned</th>
                <th scope="col" style="padding: 0 16px 0 6px">
                  <span style="display: flex; gap: 4px; justify-content: flex-end">
                    @for (c of vm().cols; track $index) {
                      <button
                        type="button"
                        (click)="c.pick($event)"
                        [attr.aria-label]="c.say"
                        [attr.aria-pressed]="c.on"
                        style="width: 28px; height: 26px; padding: 0; border: none; border-radius: 7px; background: {{ c.bg }}; color: {{
                          c.fg
                        }}; font-size: 12px; font-weight: 600; cursor: pointer"
                      >
                        {{ c.t }}
                      </button>
                    }
                  </span>
                </th>
              </tr>
            </thead>
            <tbody>
              @for (r of vm().rows; track $index) {
                <tr>
                  <th scope="row" style="padding-top: 9px; padding-bottom: 9px; font-weight: 500; background: {{ r.bg }}">
                    {{ r.name }}
                    @if (r.note) {
                      <span style="display: block; font-size: 12.5px; font-weight: 500; color: {{ r.nfg }}">{{ r.note }}</span>
                    }
                  </th>
                  <td class="mono" style="padding: 9px 10px; background: {{ r.bg }}; overflow-wrap: anywhere">{{ r.val }}</td>
                  <td
                    class="mono"
                    style="padding: 9px 10px; background: {{ r.bg }}; color: {{ r.fg }}; font-weight: {{ r.fw }}; overflow-wrap: anywhere"
                  >
                    {{ r.got }}
                  </td>
                  <td style="padding: 9px 16px 9px 6px; background: {{ r.bg }}">
                    <span style="display: flex; gap: 4px; justify-content: flex-end">
                      @for (c of r.cells; track $index) {
                        <span role="img" [attr.aria-label]="c.say" [title]="c.say" style="width: 28px; display: flex; justify-content: center"
                          ><span class="mc" style="background: {{ c.bg }}; color: {{ c.fg }}"
                            ><svg
                              width="14"
                              height="14"
                              viewBox="0 0 24 24"
                              fill="none"
                              stroke="currentColor"
                              stroke-width="3"
                              stroke-linecap="round"
                              stroke-linejoin="round"
                              aria-hidden="true"
                            >
                              <path [attr.d]="c.icon"></path></svg></span
                        ></span>
                      }
                    </span>
                  </td>
                </tr>
              }
            </tbody>
          </table>
        </div>

        @if (vm().noRows) {
          <p style="margin: 0; padding: 22px 20px 26px; color: #3e434a">No submissions match this filter.</p>
        }
      </section>
    </div>

    @if (vm().hasPast) {
      <p style="margin: 16px 2px 0; font-size: 13px; line-height: 1.55; color: #5b6068">{{ vm().past }}</p>
    }
  }
</div>
```

**Styles**

```css
.mk {
  position: absolute;
  transform: translate(-50%, -50%);
  box-sizing: border-box;
  min-width: 34px;
  height: 28px;
  padding: 0 8px;
  border-radius: 14px;
  border: 2px solid;
  font-size: 12px;
  font-weight: 700;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 3px;
  background: #ffffff;
}
.mk:hover {
  box-shadow: 0 0 0 4px rgba(23, 25, 28, 0.08);
}
.mc {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 24px;
  height: 24px;
  border-radius: 7px;
}
.ln {
  display: flex;
  gap: 10px;
  align-items: flex-start;
  padding: 8px 10px;
  border-radius: 8px;
  font-size: 13.5px;
  line-height: 1.5;
}
```

**Logic**

```js
const I = {
  ok: ICONS['circle-check'],
  bad: ICONS['circle-x'],
  check: ICONS['check'],
  x: ICONS['x'],
  load: ICONS['loader-circle'],
  flag: ICONS['flag'],
  warn: ICONS['triangle-alert'],
};
// Why each version was written, from the optimizer's notes. [text of the change]: reason
const WHY = {
  'Ignore umbrella limits': 'Two submissions print an umbrella limit next to the auto limit, and the prompt returned the larger one.',
  'Always use the ACORD 127':
    'It was meant to stop the prompt from picking the wrong document. But brokers also change the limit by email, so a submission that was right became wrong.',
  'Prefer the most recent document': 'Dates on documents are often missing, so this fixed one submission and broke another.',
  'If the broker email changes the limit, use the email':
    'One remaining submission had a broker email that raised the limit after the application was signed.',
  'Count every driver list, not only the first': 'One submission has a second driver list for another depot, and it was left out.',
  'Skip drivers marked inactive': 'Most carriers still want inactive drivers listed, so a submission that was right became wrong.',
  'Read names from the vehicle schedule': 'The schedule names only assigned drivers. It fixed one submission and broke another.',
  'Combine lists that cover different depots': 'It counted shared drivers twice, so it fixed one submission and broke another.',
  'Remove drivers listed twice': 'One submission lists the same drivers on two sheets.',
  'Prefer the sender of the first email': 'One forwarded thread has several addresses, and the prompt picked the last one.',
  'Ignore shared mailboxes when a person is named': 'One broker copies a shared mailbox on every submission, and the prompt returned it.',
  'Keep the legal suffix, such as Inc. or LLC': 'Two answers were missing the suffix, so they did not match the ground truth.',
};
const PAST = {
  requested_liability_limit: 'Earlier run: OR-0226 on December 18, by James Miller. It stopped at 7 of 10, below the target.',
  driver_count: 'Earlier run: OR-0219 on December 15, by Ana Lopez. It stopped at 7 of 10, below the target.',
};

export class OptimizeRunComponent extends DesignView {
  init(props) {
    this.state = { at: null, code: null, show: 'all', own: null };
  }
  componentWillUnmount() {
    if (this.t) clearInterval(this.t);
  }
  act(what, code, opt) {
    if (this.props.onAct) {
      this.props.onAct(what, code);
      return;
    }
    const put = (o) => this.setState({ own: { [code]: o } }); // on its own, the board still works
    if (what === 'start') {
      put(startOpt({ [code]: opt }, [code])[code]);
      this.run(code);
    }
    if (what === 'stop') {
      clearInterval(this.t);
      put(stopOpt({ [code]: opt }, code)[code]);
    }
    if (what === 'approve') put(approveOpt({ [code]: opt }, code)[code]);
  }
  run(code) {
    clearInterval(this.t);
    this.t = setInterval(() => {
      this.setState((s) => {
        const z = stepOpt(s.own || { [code]: freshWorld('optimizing').opt[code] }, [code]);
        if (!z.live.length) clearInterval(this.t);
        return { own: z.opt };
      });
    }, 2000);
  }
  componentDidMount() {
    if (!this.props.onAct && !this.props.opt) this.run(this.props.code || 'requested_liability_limit');
  }

  // Which submissions were wrong in each round. A dropped round that only tied fixed one submission and broke another.
  misses(code, o, N) {
    let best = null,
      bestScore = -1;
    return o.rounds.map((r) => {
      const cut = missOf(code, N, onAll(r[0], N));
      if (!r[2] && r[0] === bestScore && best.length) {
        const alt = (best[0] + 1) % N;
        let b = alt;
        while (best.indexOf(b) >= 0) b = (b + 1) % N;
        return best.slice(1).concat([b]);
      }
      if (r[2]) {
        best = cut;
        bestScore = r[0];
      }
      return cut;
    });
  }

  renderVals() {
    const s = this.state,
      code = this.props.code || 'requested_liability_limit',
      W = this.props.opt && this.props.subs ? null : (this.W = this.W || freshWorld('optimizing'));
    const o = (s.own && s.own[code]) || this.props.opt || W.opt[code],
      subs = this.props.subs || W.subs,
      N = subs.length,
      need = Math.ceil(N * 0.9),
      L = LABEL[code],
      going = o.st === 'running';
    const has = o.rounds.length > 0,
      G = ['#E5F2E8', '#22663A'],
      B = ['#E6EFFA', '#164A84'],
      X = ['#F1F1EE', '#3E434A'];
    const lockedN = subs.filter((x) => !settledV(x.vals[code])).length,
      locked = !has && lockedN > 0;
    let v = -1;
    const R = o.rounds.map((r, i) => ({ i: i, score: onAll(r[0], N), text: r[1], kept: !!r[2], v: r[2] ? (v += 1) : null })),
      kept = R.filter((r) => r.kept),
      top = kept[kept.length - 1] || { i: 0 };
    const at = Math.min(s.code === code && s.at !== null ? s.at : top.i, Math.max(0, R.length - 1)),
      cur = R[at] || { i: 0, score: 0, text: '', kept: true, v: 0 },
      miss = this.misses(code, o, N);
    const before = kept.filter((r) => r.i < cur.i).pop(),
      pick = (i) => () => this.setState({ at: Math.max(0, Math.min(R.length - 1, i)), code: code, show: 'all' });
    const nm = (r) => (r.kept ? 'v' + r.v : 'Round ' + r.i);

    // ---------- the climb: every round is a button ----------
    const span = Math.max(4, R.length - (going ? 0 : 1)),
      lo = Math.max(0, Math.min.apply(null, R.map((r) => r.score).concat([need])) - 1),
      Yp = (k) => (1 - (k - lo) / Math.max(1, N - lo)) * 176,
      Xp = (i) => (i / span) * 600;
    let level = has ? R[0].score : 0,
      stair = 'M0 ' + Yp(level);
    R.slice(1).forEach((r) => {
      if (r.kept) {
        stair += 'H' + Xp(r.i) + 'V' + Yp(r.score);
        level = r.score;
      }
    });
    stair += 'H' + Xp(going ? R.length : Math.max(0, R.length - 1));
    const ys = [];
    for (let k = lo; k <= N; k++) ys.push({ t: k, top: (Yp(k) / 176) * 100 + '%' });
    const marks = R.map((r) => {
      const on = r.i === cur.i,
        hit = r.kept && r.score >= need,
        ink = !r.kept ? '#5B6068' : hit ? '#22663A' : r.v ? '#164A84' : '#3E434A';
      return {
        t: r.kept ? 'v' + r.v : '✕',
        x: Xp(r.i) / 6 + '%',
        y: (Yp(r.score) / 176) * 100 + '%',
        cls: '',
        on: on ? 'true' : 'false',
        bd: on ? '#17191C' : r.kept ? ink : '#C4C4BD',
        bg: on ? '#17191C' : hit ? '#E5F2E8' : '#FFFFFF',
        fg: on ? '#FFFFFF' : ink,
        axis: r.i ? 'Round ' + r.i : 'Start',
        fw: on ? '600' : '400',
        afg: on ? '#17191C' : '#5B6068',
        say: (r.i ? 'Round ' + r.i : 'Start') + ': ' + r.score + ' of ' + N + ' right, ' + (r.kept ? 'kept as v' + r.v : 'not kept'),
        pick: pick(r.i),
      };
    }).concat(
      going
        ? [
            {
              t: '…',
              x: Xp(R.length) / 6 + '%',
              y: (Yp(level) / 176) * 100 + '%',
              cls: 'pulse',
              on: 'false',
              bd: '#2F6FBE',
              bg: '#E6EFFA',
              fg: '#164A84',
              axis: 'Round ' + R.length,
              fw: '400',
              afg: '#5B6068',
              say: 'Round ' + R.length + ': being tested',
              pick: () => {},
            },
          ]
        : [],
    );

    // ---------- the selected round ----------
    const now = miss[cur.i] || [],
      was = before ? miss[before.i] : now,
      fixed = was.filter((k) => now.indexOf(k) < 0),
      broke = now.filter((k) => was.indexOf(k) < 0);
    const names = (a) => a.map((k) => subs[k].name).join(' and '),
      gain = before ? cur.score - before.score : 0;
    const line = (t, tag, look, tip, i) => ({
      t: t,
      v: tag,
      tip: tip,
      pick: pick(i),
      deco: look === 'drop' ? 'line-through' : 'none',
      bg: look === 'new' ? '#E5F2E8' : look === 'drop' ? '#FBE7E7' : 'transparent',
      fg: look === 'new' ? '#1C5530' : look === 'drop' ? '#8A2A2A' : '#17191C',
      tbg: look === 'new' ? '#3C8A55' : look === 'drop' ? '#FFFFFF' : '#ECECE7',
      tfg: look === 'new' ? '#FFFFFF' : look === 'drop' ? '#A12B2B' : '#3E434A',
    });
    const lines = has
      ? [line(baseOf(code), 'v0', '', 'Where the prompt started', 0)]
          .concat(
            kept
              .filter((r) => r.v && r.i <= cur.i)
              .map((r) => line(r.text + '.', 'v' + r.v, r.i === cur.i ? 'new' : '', 'Added in round ' + r.i, r.i)),
          )
          .concat(cur.kept ? [] : [line(cur.text + '.', '✕', 'drop', 'Tried in this round and not kept', cur.i)])
      : [];
    const rd = {
      name: cur.i ? 'Round ' + cur.i : 'Start',
      stamp: cur.kept
        ? cur.i === top.i
          ? o.st === 'approved'
            ? 'Approved, v' + cur.v
            : 'Best so far, v' + cur.v
          : 'Kept as v' + cur.v
        : 'Not kept',
      icon: cur.kept ? I.ok : I.bad,
      bg: cur.kept ? (cur.i === top.i ? G[0] : B[0]) : X[0],
      fg: cur.kept ? (cur.i === top.i ? G[1] : B[1]) : X[1],
      score: cur.i ? before.score + ' → ' + cur.score + ' of ' + N + ' right' : cur.score + ' of ' + N + ' right',
      head: cur.i ? 'What changed in the prompt' : 'The first prompt',
      lines: lines,
      whyHead: cur.i ? (cur.kept ? 'Why it was added' : 'Why it was not kept') : 'Where it came from',
      why: cur.i
        ? WHY[cur.text] ||
          (cur.kept
            ? 'Written from the submissions the version before it got wrong.'
            : gain < 0
              ? 'Fewer submissions came out right, so the prompt went back to the version before.'
              : 'It did not get more submissions right, so the prompt stayed as it was.')
        : 'The field’s description in your ontology becomes the first prompt. Every round builds on it.',
    };
    const F2 = [
        ['all', 'All', subs.map((_, k) => k)],
        ['wrong', 'Wrong', now],
        ['fixed', 'Fixed in this round', fixed],
        ['broke', 'Broken in this round', broke],
      ].filter(([k, , a]) => k === 'all' || a.length),
      show = s.code === code && F2.some(([k]) => k === s.show) ? s.show : 'all',
      keep = F2.find(([k]) => k === show)[2];
    const order = subs
      .map((x, k) => k)
      .sort((a, b) => (now.indexOf(b) >= 0) - (now.indexOf(a) >= 0) || (fixed.indexOf(b) >= 0) - (fixed.indexOf(a) >= 0) || a - b);
    const used = Math.max(0, R.length) * N + (going ? 4 : 0),
      drop = R.length - kept.length,
      wrongN = N - level;
    const done = ['target', 'approved', 'below'].indexOf(o.st) >= 0 && has,
      hard = o.st === 'below' ? 9 : 11,
      held = o.st === 'below' ? 4 : 5;
    return {
      pad: this.props.onAct ? '0' : '28px',
      title: L,
      has: has,
      none: !has,
      going: going,
      canApprove: o.st === 'target',
      canStart: !going && !locked && o.st !== 'approved' && o.st !== 'target',
      startLabel: has ? 'Optimize again' : 'Optimize',
      startCls: 'pri',
      sub:
        {
          running: 'Optimizing now. You can leave this page; the agents keep working.',
          target: 'Reached the target. Check the evidence, then approve the prompt for QA.',
          below: 'Stopped below the target. The best prompt is kept, and optimizing again continues from it.',
          approved: 'Approved and with QA.',
        }[o.st] || (locked ? 'Not open for optimization yet.' : 'Ready to optimize. Every submission is validated for this field.'),
      noneHead: locked ? plural(lockedN, 'submission') + ' still to validate' : 'No rounds yet',
      noneText: locked
        ? 'A field opens for optimization once its value is settled on all ' +
          (N || 'your') +
          ' submissions, so prompts are only scored against values you trust.'
        : 'Each round tries a better prompt on all ' + N + ' submissions and keeps it only if more come out right.',
      start: () => {
        this.setState({ at: null });
        this.act('start', code, o);
      },
      stop: () => this.act('stop', code, o),
      approve: () => this.act('approve', code, o),
      best: level,
      n: N,
      tg: level >= need ? 'Target reached, ' + need + ' of ' + N : 'Target: ' + need + ' of ' + N,
      tgFg: level >= need ? '#22663A' : '#3E434A',
      tally: plural(R.length - 1, 'round') + ' · ' + (kept.length - 1) + ' kept · ' + drop + ' not kept',
      budget: used + ' of 120 test runs used',
      budgetPct: Math.min(100, used / 1.2) + '%',
      chartLabel: 'Score by round. Choose a round to see what it changed.',
      grid: ys.map((y) => 'M0 ' + Yp(y.t) + 'H600').join(''),
      target: 'M0 ' + Yp(need) + 'H600',
      targetTop: (Yp(need) / 176) * 100 + '%',
      stair: stair,
      lineFg: level >= need ? '#3C8A55' : '#2F6FBE',
      ys: ys,
      marks: marks,
      now:
        'Round ' +
        R.length +
        ': writing a better prompt from the ' +
        plural(wrongN, 'submission') +
        ' still wrong, then testing it on all ' +
        N +
        '. It replaces v' +
        (kept.length - 1) +
        ' only if more come out right.',
      trust: done,
      proofs: [
        {
          n: held + ' of 5',
          text: 'right on cases set aside before tuning',
          icon: held === 5 ? I.ok : I.warn,
          fg: held === 5 ? '#22663A' : '#7A4E00',
        },
        {
          n: hard + ' of 12',
          text: 'right on harder copies, with pages reordered or the value removed',
          icon: hard > 10 ? I.ok : I.warn,
          fg: hard > 10 ? '#22663A' : '#7A4E00',
        },
      ],
      fp: {
        text: fullPrompt(code, o),
        head: going ? 'Best prompt so far' : 'Final prompt',
        v: 'v' + Math.max(0, kept.length - 1),
        note:
          {
            running: 'It changes only when a round gets more right.',
            target: 'This is what you approve for QA.',
            below: 'Kept from the last run.',
            approved: 'This is what QA uses.',
          }[o.st] || '',
        bg: level >= need ? '#E5F2E8' : '#ECECE7',
        fg: level >= need ? '#22663A' : '#3E434A',
        copyLabel: s.copied === 'yes' ? 'Copied' : 'Copy prompt',
        blocked: s.copied === 'no',
        copy: () => {
          const say = (v) => this.setState({ copied: v });
          try {
            navigator.clipboard.writeText(fullPrompt(code, o)).then(
              () => say('yes'),
              () => say('no'),
            );
          } catch (e) {
            say('no');
          }
        },
      },
      rd: rd,
      prevCls: cur.i ? '' : 'off',
      nextCls: cur.i < R.length - 1 ? '' : 'off',
      prev: pick(cur.i - 1),
      next: pick(cur.i + 1),
      pills: F2.map(([k, label, a]) => ({
        label: label,
        n: a.length,
        on: k === show ? 'true' : 'false',
        bg: k === show ? '#17191C' : '#FFFFFF',
        bd: k === show ? '#17191C' : '#D4D4CE',
        fg: k === show ? '#FFFFFF' : '#17191C',
        pick: () => this.setState({ show: k, at: cur.i, code: code }),
      })),
      cols: R.map((r) => ({
        t: r.kept ? 'v' + r.v : '✕',
        say: 'Show ' + nm(r),
        on: r.i === cur.i ? 'true' : 'false',
        bg: r.i === cur.i ? '#17191C' : 'transparent',
        fg: r.i === cur.i ? '#FFFFFF' : '#5B6068',
        pick: pick(r.i),
      })),
      rows: order
        .filter((k) => keep.indexOf(k) >= 0)
        .map((k) => {
          const val = valueOf(subs[k], code),
            bad = now.indexOf(k) >= 0,
            f = fixed.indexOf(k) >= 0,
            b = broke.indexOf(k) >= 0;
          return {
            name: subs[k].name,
            val: val,
            got: bad ? wrongOf(val) : val,
            fg: bad ? '#A12B2B' : '#17191C',
            fw: bad ? '600' : '400',
            bg: this.props.focus === subs[k].id ? '#FFF9E8' : '#FFFFFF',
            note: f ? 'Fixed in this round' : b ? 'Broken in this round' : '',
            nfg: f ? '#22663A' : '#A12B2B',
            cells: R.map((r) => {
              const w = miss[r.i].indexOf(k) >= 0,
                on = r.i === cur.i;
              return {
                say: nm(r) + ': ' + (w ? 'wrong' : 'right'),
                icon: w ? I.x : I.check,
                bg: w ? (on ? '#C0453A' : '#FBE7E7') : on ? '#3C8A55' : '#E5F2E8',
                fg: on ? '#FFFFFF' : w ? '#A12B2B' : '#22663A',
              };
            }),
          };
        }),
      noRows: false,
      hasPast: !!PAST[code] && has,
      past: PAST[code] || '',
    };
  }
}
```

### E11. ValidationComponent

Selector `app-validation`. Validation. Uses ReviewValuesComponent, SubmissionResultsComponent. Imports from the base class, icons, data.ts, view.ts.

Gets in `props`: `world`, `put`, `go`, `f`, `setF`, `top`.

**Template**

```html
<div style="background: #f6f6f3; font-family: Inter, system-ui, sans-serif; color: #17191c; font-size: 14px; font-variant-numeric: tabular-nums">
  @if (vm().auditOn) {
    <app-review-values
      [props]="{ who: vm().who, onDone: vm().done, register: vm().register, closeLabel: 'Back to results', top: vm().top }"
    ></app-review-values>
  }

  @if (vm().main) {
    <main style="padding: 22px 26px 40px; box-sizing: border-box">
      @if (vm().toast) {
        <div
          role="status"
          style="
            display: flex;
            align-items: center;
            gap: 10px;
            margin-bottom: 16px;
            padding: 9px 10px 9px 14px;
            border-radius: 10px;
            background: #17191c;
            color: #ffffff;
          "
        >
          <span style="flex: 1">{{ vm().toast }}</span
          ><button type="button" class="ib" (click)="vm().noToast($event)" aria-label="Dismiss" style="background: transparent">
            <app-icon name="x" [size]="16" color="#FFFFFF"></app-icon>
          </button>
        </div>
      }

      <div style="display: flex; align-items: center; gap: 12px 20px; flex-wrap: wrap; margin-bottom: 20px">
        @if (vm().back) {
          <button type="button" class="b" (click)="vm().back($event)"><app-icon name="arrow-left" [size]="16"></app-icon>Back to workbench</button>
        }
        <label style="display: flex; align-items: center; gap: 9px; font-weight: 500"
          >Submission<select class="in" (change)="vm().fs.set($event)" style="width: 210px">
            @for (o of vm().fs.opts; track $index) {
              <option [value]="o.v" [selected]="o.sel">{{ o.label }}</option>
            }
          </select></label
        ><label style="display: flex; align-items: center; gap: 9px; font-weight: 500"
          >Field<select class="in" (change)="vm().ff.set($event)" style="width: 210px">
            @for (o of vm().ff.opts; track $index) {
              <option [value]="o.v" [selected]="o.sel">{{ o.label }}</option>
            }
          </select></label
        >
        @for (h of vm().chips; track $index) {
          <button
            type="button"
            (click)="h.off($event)"
            [attr.aria-label]="h.tip"
            style="
              display: inline-flex;
              align-items: center;
              gap: 7px;
              height: 32px;
              padding: 0 9px 0 12px;
              border: none;
              border-radius: 8px;
              background: #e6effa;
              color: #123d6e;
              font-size: 13.5px;
              font-weight: 500;
              cursor: pointer;
            "
          >
            {{ h.t }}<app-icon name="x" [size]="14"></app-icon>
          </button>
        }
      </div>

      @if (vm().blank) {
        <section class="card" style="padding: 52px 24px; text-align: center">
          <h1 style="margin: 0; font-size: 19px; font-weight: 600">No validation runs yet</h1>
          <p style="margin: 8px auto 20px; max-width: 440px; line-height: 1.55; color: #3e434a">
            Add submissions and enter their values, then trigger validation from the workbench. Results appear here.
          </p>
          <button type="button" class="b pri" (click)="vm().toBench($event)">Go to the workbench</button>
        </section>
      }

      @if (vm().one) {
        <app-submission-results [props]="{ sub: vm().x, onAct: vm().act }"></app-submission-results>
      }

      @if (vm().table) {
        <h1 class="h1">{{ vm().title }}</h1>
        <p style="margin: 6px 0 16px; font-size: 14.5px; line-height: 1.5; color: #3e434a">{{ vm().sub }}</p>
        <div role="group" aria-label="Filter by result" style="display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 12px">
          @for (p of vm().pills; track $index) {
            <button
              type="button"
              class="pill"
              (click)="p.pick($event)"
              [attr.aria-pressed]="p.on"
              style="background: {{ p.bg }}; border-color: {{ p.bd }}; color: {{ p.fg }}"
            >
              {{ p.label }}<span style="font-weight: 600">{{ p.n }}</span>
            </button>
          }
        </div>
        <div class="card scroll">
          <table class="g" style="min-width: 860px">
            <thead>
              <tr>
                <th scope="col" style="width: 24%">Submission</th>
                <th scope="col" style="width: 24%">{{ vm().h2 }}</th>
                <th scope="col" style="width: 27%">{{ vm().h3 }}</th>
                <th scope="col" style="width: 13%">Last run</th>
                <th scope="col" style="width: 12%"><br /></th>
              </tr>
            </thead>
            <tbody>
              @for (r of vm().rows; track $index) {
                <tr>
                  <th scope="row">
                    <button type="button" class="lk" (click)="r.pickSub($event)" style="font-weight: 600">{{ r.name }}</button
                    ><span style="display: block; font-size: 13px; font-weight: 400; color: #5b6068; margin-top: 2px">{{ r.id }}</span>
                  </th>
                  <td>
                    <span style="display: flex; gap: 8px; color: {{ r.fg }}"
                      ><span class="{{ r.cls }}" style="flex: none; display: flex; padding-top: 1px"
                        ><svg
                          width="17"
                          height="17"
                          viewBox="0 0 24 24"
                          fill="none"
                          stroke="currentColor"
                          stroke-width="2.1"
                          stroke-linecap="round"
                          stroke-linejoin="round"
                          aria-hidden="true"
                        >
                          <path [attr.d]="r.icon"></path></svg></span
                      ><span
                        ><span style="display: block; font-weight: 500">{{ r.st }}</span>
                        @if (r.st2) {
                          <span style="display: block; font-size: 12.5px; color: #5b6068">{{ r.st2 }}</span>
                        }
                      </span></span
                    >
                  </td>
                  <td>
                    @if (r.vals) {
                      <span class="mono" style="display: block; overflow-wrap: anywhere">{{ r.mine }}</span>
                      @if (r.theirs) {
                        <span style="display: block; margin-top: 3px; font-size: 12.5px; color: #7a4e00"
                          >Agents found <span class="mono" style="font-weight: 600">{{ r.theirs }}</span></span
                        >
                      }
                    }

                    @if (r.names) {
                      {{ r.names }}
                    }

                    @if (r.calm) {
                      <span style="color: #5b6068">None</span>
                    }
                  </td>
                  <td style="color: #3e434a">{{ r.run }}</td>
                  <td style="text-align: right; padding-right: 16px">
                    <button type="button" class="b sm" (click)="r.go($event)">{{ r.act }}</button>
                  </td>
                </tr>
              }
            </tbody>
          </table>
        </div>
      }
    </main>
  }
</div>
```

**Logic**

```js
const I = { ok: ICONS['circle-check'], warn: ICONS['triangle-alert'], bad: ICONS['circle-x'], wait: ICONS['clock'], load: ICONS['loader-circle'] };
export class ValidationComponent extends View {
  init(props) {
    this.state = { toast: '', f: { sub: '', code: '', show: 'all', audit: '' } };
  }
  filters() {
    const s = this.S,
      f = this.f,
      mk = (cur, all, list, key) => ({
        set: (e) => this.setF({ [key]: e.target.value, show: 'all', audit: '' }),
        opts: [{ v: '', label: all, sel: !cur }].concat(list.map(([v, l]) => ({ v: v, label: l, sel: v === cur }))),
      }),
      x = s.subs.find((y) => y.id === f.sub);
    const chip = (t, key) => ({ t: t, tip: 'Remove the filter ' + t, off: () => this.setF({ [key]: '', show: 'all', audit: '' }) });
    return {
      fs: mk(
        f.sub,
        'All submissions',
        s.subs.map((y) => [y.id, y.name]),
        'sub',
      ),
      ff: mk(
        f.code,
        'All fields',
        F.map((y) => [y.code, y.label]),
        'code',
      ),
      chips: [].concat(x ? [chip('Submission: ' + x.name, 'sub')] : [], f.code ? [chip('Field: ' + LABEL[f.code], 'code')] : []),
      back: f.from ? this.nav('back') : null,
    };
  }
  audit(x, code) {
    // looking stays here; deciding opens a work tab in the workbench
    if (x.vals[code] === 'rev') {
      this.nav('workbench', { ret: { to: 'validation', f: this.f }, open: 'review', id: x.id, code: code, mode: 'audit' })();
      return;
    }
    this.setF({ audit: x.id + ' ' + code });
  }
  renderVals() {
    const s = this.S,
      g = this.f,
      x = s.subs.find((y) => y.id === g.sub),
      c = g.code,
      au = g.audit ? g.audit.split(' ') : null,
      ax = au && s.subs.find((y) => y.id === au[0]),
      N = s.subs.length,
      T = ALL.length,
      num = (y, k) => ALL.filter((z) => y.vals[z] === k).length;
    const started = (y) => ALL.some((z) => ['ok', 'rev', 'bad', 'chk', 'skip'].indexOf(y.vals[z]) >= 0),
      RUN = { 'SUB-1044': 'Today, 9:42 AM', 'SUB-1058': 'Today, 9:15 AM', 'SUB-1049': 'Yesterday, 4:10 PM', 'SUB-1045': 'Yesterday, 2:30 PM' };
    const KEY = {
      done: ['done', 'Validated', I.ok, '#22663A'],
      review: ['rev', 'Needs your review', I.warn, '#7A4E00'],
      failed: ['bad', 'Check failed', I.bad, '#A12B2B'],
      running: ['run', 'Agents checking', I.load, '#164A84'],
      queued: ['run', 'Next in line', I.wait, '#3E434A'],
      changed: ['wait', 'Edited since last run', I.wait, '#164A84'],
    };
    const VK = {
      ok: ['done', 'Confirmed', I.ok, '#22663A'],
      skip: ['done', 'Left out of scoring', I.wait, '#5B6068'],
      rev: ['rev', 'Needs your review', I.warn, '#7A4E00'],
      bad: ['bad', 'Check failed', I.bad, '#A12B2B'],
      chk: ['run', 'Checking', I.load, '#164A84'],
    };
    const all = s.subs
      .filter((y) => !x || y.id === x.id)
      .map((y) => {
        const k = c ? VK[y.vals[c]] || ['wait', 'Not checked yet', I.wait, '#5B6068'] : KEY[y.st] || ['wait', 'Not started', I.wait, '#5B6068'],
          d = c && DISPUTE[y.id + ' ' + c],
          need = ALL.filter((z) => ['rev', 'bad'].indexOf(y.vals[z]) >= 0),
          sure = num(y, 'ok') + num(y, 'skip'),
          conf = c ? confOf(y, c) : '';
        const canAudit = c && ['ok', 'rev', 'skip'].indexOf(y.vals[c]) >= 0;
        return {
          k: k[0],
          name: y.name,
          id: y.id + ' · ' + y.broker,
          st: k[1],
          icon: k[2],
          fg: k[3],
          cls: k[0] === 'run' && k[2] === I.load ? 'pulse' : '',
          st2: c ? (conf === '–' ? '' : conf.replace(/^.*, (\d+%)$/, '$1 sure')) : started(y) ? sure + ' of ' + T + ' confirmed' : '',
          vals: !!c,
          mine: c ? (y.vals[c] === 'empty' ? '–' : valueOf(y, c)) : '',
          theirs: c && y.vals[c] === 'rev' && d ? d[2] : '',
          names: c ? '' : namesOf(need, 3),
          calm: !c && !need.length,
          run: started(y) ? (y.st === 'running' ? 'Running now' : RUN[y.id] || (s.stage === 'optimizing' ? 'December 18' : 'Just now')) : '–',
          pickSub: () => this.setF({ sub: y.id, show: 'all' }),
          act: canAudit ? (y.vals[c] === 'rev' ? 'Review' : 'Audit trail') : 'Open',
          go: !canAudit
            ? () => this.setF({ sub: y.id, code: '' })
            : y.vals[c] === 'rev'
              ? this.nav('workbench', { ret: { to: 'validation', f: this.f }, open: 'review', id: y.id, code: c })
              : () => this.audit(y, c),
        };
      });
    const P = [
        ['all', 'All'],
        ['rev', 'Needs your review'],
        ['bad', 'Failed'],
        ['run', 'Agents working'],
        ['wait', 'Not checked'],
        ['done', c ? 'Confirmed' : 'Validated'],
      ].filter(([k]) => k === 'all' || all.some((r) => r.k === k)),
      show = P.some((p) => p[0] === g.show) ? g.show : 'all',
      fine = all.filter((r) => r.k === 'done').length;
    return {
      toast: s.toast || g.note || '',
      noToast: () => {
        this.up({ toast: '' });
        this.setF({ note: '' });
      },
      top: this.props.top || '0px',
      ...this.filters(),
      blank: !N,
      one: !!x && !c && N > 0,
      table: N > 0 && !(x && !c),
      x: x || null,
      main: !ax,
      auditOn: !!ax,
      who: ax ? { ...reviewWho(ax, au[1]), items: [] } : null,
      toBench: this.nav('workbench'),
      act: (what, code) => {
        if (what === 'audit') this.audit(x, code);
        if (what === 'review') this.nav('workbench', { ret: { to: 'validation', f: this.f }, open: 'review', id: x.id })();
        if (what === 'stop')
          this.up((z) => ({
            live: z.live.filter((k) => k !== x.id),
            subs: z.subs.map((y) => (y.id === x.id ? stopSub(y) : y)),
            toast: 'Validation stopped for ' + x.name + '.',
          }));
      },
      done: () => this.setF({ audit: '' }),
      register: () => {},
      title: c ? LABEL[c] + (x ? ' in ' + x.name : ' in every submission') : fine + ' of ' + N + ' submissions are validated',
      sub: c
        ? 'What was entered, what the agents found, and how sure they are.'
        : 'Choose a submission to see its fields, or a field to compare it across submissions.',
      h2: 'Result',
      h3: c ? 'Value' : 'Fields that need you',
      pills: P.map(([k, l]) =>
        this.pill(l, k === 'all' ? all.length : all.filter((r) => r.k === k).length, k === show, () => this.setF({ show: k })),
      ),
      rows: all.filter((r) => show === 'all' || r.k === show),
    };
  }
}
```

### E12. SubmissionResultsComponent

Selector `app-submission-results`. The results of one submission. Uses no other component. Imports from the base class, icons, data.ts.

Gets in `props`: `sub`, `onAct`.

**Template**

```html
<div style="padding: {{ vm().pad }}; font-family: Inter, system-ui, sans-serif; color: #17191C; font-size: 14px; font-variant-numeric: tabular-nums">
  <div style="display: flex; align-items: flex-start; gap: 12px 16px; flex-wrap: wrap">
    <div style="flex: 1 1 420px">
      <h1 class="h1">{{ vm().title }}</h1>
      <p style="margin: 6px 0 0; font-size: 14.5px; line-height: 1.5; color: #3e434a">{{ vm().sub }}</p>
    </div>

    @if (vm().going) {
      <button type="button" class="b" (click)="vm().stop($event)"><app-icon name="circle-stop" [size]="17"></app-icon>Stop</button>
    }

    @if (vm().canReview) {
      <button type="button" class="b pri" (click)="vm().review($event)"><app-icon name="scale" [size]="17"></app-icon>{{ vm().reviewLabel }}</button>
    }
  </div>
  <p style="margin: 18px 0 14px; font-size: 15px">
    <b style="font-weight: 600">{{ vm().count }}</b>
  </p>
  <div role="group" aria-label="Filter fields" style="display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 12px">
    @for (p of vm().pills; track $index) {
      <button
        type="button"
        class="pill"
        (click)="p.pick($event)"
        [attr.aria-pressed]="p.on"
        style="background: {{ p.bg }}; border-color: {{ p.bd }}; color: {{ p.fg }}"
      >
        {{ p.label }}<span style="font-weight: 600">{{ p.n }}</span>
      </button>
    }
  </div>
  <div class="card" style="overflow: hidden">
    <div class="scroll">
      <div style="min-width: 700px">
        <div
          class="row"
          aria-hidden="true"
          style="border-top: none; padding-top: 11px; padding-bottom: 11px; font-size: 12.5px; font-weight: 600; color: #5b6068"
        >
          <span>Field</span><span>Your value</span><span>Agents found</span><span>Result</span><span>Audit</span>
        </div>

        @for (z of vm().secs; track $index) {
          <div style="border-top: 1px solid #e4e4df">
            <button type="button" class="sech" (click)="z.toggle($event)" [attr.aria-expanded]="z.exp">
              <span style="display: flex; color: #5B6068; transform: rotate({{ z.turn }})"
                ><app-icon name="chevron-right" [size]="17"></app-icon></span
              ><span style="font-weight: 600">{{ z.name }}</span
              ><span style="color: #5b6068">{{ z.n }}</span
              ><span style="flex: 1"></span><span style="font-size: 13px; font-weight: 500; color: {{ z.fg }}">{{ z.note }}</span>
            </button>

            @if (z.open) {
              @for (f of z.rows; track $index) {
                <div class="row" style="background: {{ f.bg }}">
                  <span style="font-weight: 500">{{ f.name }}</span
                  ><span class="mono" style="overflow-wrap: anywhere">{{ f.val }}</span
                  ><span class="mono" style="overflow-wrap: anywhere; color: {{ f.afg }}">{{ f.agent }}</span
                  ><span style="display: flex; gap: 8px; color: {{ f.fg }}"
                    ><span class="{{ f.cls }}" style="flex: none; display: flex; padding-top: 2px"
                      ><svg
                        width="16"
                        height="16"
                        viewBox="0 0 24 24"
                        fill="none"
                        stroke="currentColor"
                        stroke-width="2.1"
                        stroke-linecap="round"
                        stroke-linejoin="round"
                        aria-hidden="true"
                      >
                        <path [attr.d]="f.icon"></path></svg></span
                    ><span
                      ><span style="display: block; font-weight: 500">{{ f.say }}</span>
                      @if (f.conf) {
                        <span style="display: block; font-size: 12.5px; color: #5b6068">{{ f.conf }}</span>
                      }
                    </span></span
                  ><span>
                    @if (f.audit) {
                      <button
                        type="button"
                        class="ib"
                        (click)="f.see($event)"
                        [attr.aria-label]="f.auditLabel"
                        title="See how the agents checked this"
                      >
                        <app-icon name="route" [size]="17" color="#1D5FA8"></app-icon>
                      </button>
                    }
                  </span>
                </div>
              }
            }
          </div>
        }
      </div>
    </div>
  </div>
</div>
```

**Styles**

```css
.sech {
  display: flex;
  align-items: center;
  gap: 10px;
  width: 100%;
  box-sizing: border-box;
  padding: 12px 18px;
  border: none;
  background: #fafaf8;
  text-align: left;
  cursor: pointer;
}
.sech:hover {
  background: #f1f1ee;
}
.row {
  display: grid;
  grid-template-columns: minmax(130px, 1.1fr) minmax(130px, 1.2fr) minmax(130px, 1.2fr) minmax(150px, 1.1fr) 40px;
  gap: 4px 14px;
  align-items: center;
  padding: 9px 12px 9px 20px;
  border-top: 1px solid #f1f1ed;
}
```

**Logic**

```js
const I = {
  ok: ICONS['circle-check'],
  warn: ICONS['triangle-alert'],
  bad: ICONS['circle-x'],
  wait: ICONS['clock'],
  load: ICONS['loader-circle'],
  todo: ICONS['circle-dashed'],
};
const RS = {
  skip: ['Left out of scoring', I.wait, '#5B6068'],
  ok: ['Confirmed', I.ok, '#22663A'],
  rev: ['Needs your review', I.warn, '#7A4E00'],
  chk: ['Checking', I.load, '#164A84'],
  has: ['Not checked yet', I.wait, '#5B6068'],
  bad: ['Check failed', I.bad, '#A12B2B'],
  empty: ['No value yet', I.todo, '#5B6068'],
};
export class SubmissionResultsComponent extends DesignView {
  init(props) {
    this.state = { show: 'all', sec: {} };
  }
  renderVals() {
    const x = this.props.sub || (this.x = this.x || buildSubs('building')[0]),
      s = this.state.id === x.id ? this.state : { show: 'all', sec: {} },
      act = (w, c) => () => this.props.onAct && this.props.onAct(w, c);
    const n = (k) => ALL.filter((c) => x.vals[c] === k).length,
      going = x.st === 'running',
      rev = n('rev'),
      T = ALL.length,
      did = ALL.filter((c) => settledV(x.vals[c])).length;
    const P = [['all', 'All', ALL]].concat(
        [
          ['rev', 'Needs your review'],
          ['bad', 'Failed'],
          ['chk', 'Checking'],
          ['has', 'Not checked'],
          ['empty', 'No value'],
          ['ok', 'Confirmed'],
          ['skip', 'Left out'],
        ]
          .map(([k, l]) => [k, l, ALL.filter((c) => x.vals[c] === k)])
          .filter((p) => p[2].length),
      ),
      show = P.some((p) => p[0] === s.show) ? s.show : 'all';
    const secs = F.map((f) => f.sec).filter((v, i, a) => a.indexOf(v) === i),
      hot = secs.filter((z) => F.some((f) => f.sec === z && ['rev', 'bad'].indexOf(x.vals[f.code]) >= 0));
    return {
      pad: this.props.onAct ? '0' : '28px',
      going: going,
      canReview: rev > 0 && !going,
      reviewLabel: 'Review ' + plural(rev, 'value'),
      stop: act('stop'),
      review: act('review'),
      title: going
        ? 'Checking ' + x.name
        : x.st === 'queued'
          ? x.name + ' is next in line'
          : rev
            ? x.name + ': ' + plural(rev, 'value') + ' to review'
            : x.st === 'done'
              ? x.name + ' is validated'
              : x.name + ': validation results',
      sub: going
        ? 'You can leave this page. The agents keep working, and the workbench updates by itself.'
        : x.st === 'queued'
          ? 'It starts by itself as soon as a place frees up.'
          : rev
            ? 'The agents confirmed the rest. These need a decision from you.'
            : x.st === 'done'
              ? 'Every field is settled. This submission now counts toward optimization.'
              : n('bad')
                ? 'The agent timed out on ' + namesOf(ALL.filter((c) => x.vals[c] === 'bad')) + '. Retry it from the workbench.'
                : did
                  ? 'Edited values need another check.'
                  : 'The agents haven\u2019t checked this submission yet.',
      count: did + ' of ' + T + ' fields ' + (going || x.st === 'queued' ? 'checked' : 'settled'),
      pills: P.map(([k, label, a]) => ({
        label: label,
        n: a.length,
        on: k === show ? 'true' : 'false',
        bg: k === show ? '#17191C' : '#FFFFFF',
        bd: k === show ? '#17191C' : '#D4D4CE',
        fg: k === show ? '#FFFFFF' : '#17191C',
        pick: () => this.setState({ id: x.id, show: k, sec: {} }),
      })),
      secs: secs
        .map((z, i) => {
          const all = F.filter((f) => f.sec === z),
            list = all.filter((f) => show === 'all' || x.vals[f.code] === show),
            wait = all.filter((f) => ['rev', 'bad'].indexOf(x.vals[f.code]) >= 0).length,
            ok = all.filter((f) => settledV(x.vals[f.code])).length;
          const open = s.sec[z] !== undefined ? s.sec[z] : show !== 'all' || going || (hot.length ? hot.indexOf(z) >= 0 : i < 2);
          return {
            hide: !list.length,
            name: z,
            n: list.length,
            open: open,
            exp: open ? 'true' : 'false',
            turn: open ? '90deg' : '0deg',
            toggle: () => this.setState({ id: x.id, show: s.show, sec: { ...s.sec, [z]: !open } }),
            note: wait
              ? wait + ' need' + (wait === 1 ? 's' : '') + ' you'
              : ok === all.length
                ? 'All settled'
                : ok + ' of ' + all.length + ' settled',
            fg: wait ? '#7A4E00' : ok === all.length ? '#22663A' : '#3E434A',
            rows: list.map((f) => {
              const k = x.vals[f.code],
                r = RS[k],
                d = DISPUTE[x.id + ' ' + f.code],
                v = valueOf(x, f.code),
                c = confOf(x, f.code);
              return {
                name: f.label,
                val: k === 'empty' ? '–' : v,
                agent: k === 'rev' && d ? d[2] : settledV(k) ? (d ? d[2] : v) : '–',
                afg: k === 'rev' ? '#7A4E00' : '#17191C',
                say: r[0],
                icon: r[1],
                fg: r[2],
                cls: k === 'chk' ? 'pulse' : '',
                conf: c === '–' ? '' : c === 'You decided' ? c : c.replace(/^.*, /, '') + ' sure',
                bg: k === 'rev' ? '#FFFBF0' : '#FFFFFF',
                audit: ['ok', 'rev', 'skip'].indexOf(k) >= 0,
                auditLabel: 'Audit trail for ' + f.label,
                see: act('audit', f.code),
              };
            }),
          };
        })
        .filter((z) => !z.hide),
    };
  }
}
```

### E13. OptimizationComponent

Selector `app-optimization`. Optimization. Uses OptimizeRunComponent, PromptsComponent. Imports from the base class, icons, data.ts, view.ts.

Gets in `props`: `world`, `put`, `go`, `f`, `setF`.

**Template**

```html
<div style="background: #f6f6f3; font-family: Inter, system-ui, sans-serif; color: #17191c; font-size: 14px; font-variant-numeric: tabular-nums">
  <main style="padding: 22px 26px 40px; box-sizing: border-box">
    @if (vm().toast) {
      <div
        role="status"
        style="
          display: flex;
          align-items: center;
          gap: 10px;
          margin-bottom: 16px;
          padding: 9px 10px 9px 14px;
          border-radius: 10px;
          background: #17191c;
          color: #ffffff;
        "
      >
        <span style="flex: 1">{{ vm().toast }}</span
        ><button type="button" class="ib" (click)="vm().noToast($event)" aria-label="Dismiss" style="background: transparent">
          <app-icon name="x" [size]="16" color="#FFFFFF"></app-icon>
        </button>
      </div>
    }

    <div style="display: flex; align-items: center; gap: 12px 20px; flex-wrap: wrap; margin-bottom: 20px">
      @if (vm().back) {
        <button type="button" class="b" (click)="vm().back($event)"><app-icon name="arrow-left" [size]="16"></app-icon>Back to workbench</button>
      }
      <label style="display: flex; align-items: center; gap: 9px; font-weight: 500"
        >Field<select class="in" (change)="vm().ff.set($event)" style="width: 210px">
          @for (o of vm().ff.opts; track $index) {
            <option [value]="o.v" [selected]="o.sel">{{ o.label }}</option>
          }
        </select></label
      ><label style="display: flex; align-items: center; gap: 9px; font-weight: 500"
        >Submission<select class="in" (change)="vm().fs.set($event)" style="width: 210px">
          @for (o of vm().fs.opts; track $index) {
            <option [value]="o.v" [selected]="o.sel">{{ o.label }}</option>
          }
        </select></label
      >
      @for (h of vm().chips; track $index) {
        <button
          type="button"
          (click)="h.off($event)"
          [attr.aria-label]="h.tip"
          style="
            display: inline-flex;
            align-items: center;
            gap: 7px;
            height: 32px;
            padding: 0 9px 0 12px;
            border: none;
            border-radius: 8px;
            background: #e6effa;
            color: #123d6e;
            font-size: 13.5px;
            font-weight: 500;
            cursor: pointer;
          "
        >
          {{ h.t }}<app-icon name="x" [size]="14"></app-icon>
        </button>
      }
    </div>

    @if (vm().one) {
      <app-optimize-run [props]="{ code: vm().code, opt: vm().o, subs: vm().subs, focus: vm().focus, onAct: vm().act }"></app-optimize-run>
    }

    @if (vm().table) {
      <h1 class="h1">{{ vm().title }}</h1>
      <p style="margin: 6px 0 16px; font-size: 14.5px; line-height: 1.5; color: #3e434a">{{ vm().sub }}</p>
      <div role="group" aria-label="Filter by status" style="display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 12px">
        @for (p of vm().pills; track $index) {
          <button
            type="button"
            class="pill"
            (click)="p.pick($event)"
            [attr.aria-pressed]="p.on"
            style="background: {{ p.bg }}; border-color: {{ p.bd }}; color: {{ p.fg }}"
          >
            {{ p.label }}<span style="font-weight: 600">{{ p.n }}</span>
          </button>
        }
      </div>

      @if (vm().list) {
        <div class="card scroll">
          <table class="g" style="min-width: 860px">
            <thead>
              <tr>
                <th scope="col" style="width: 23%">Field</th>
                <th scope="col" style="width: 24%">{{ vm().h2 }}</th>
                <th scope="col" style="width: 22%">{{ vm().h3 }}</th>
                <th scope="col" style="width: 17%">{{ vm().h4 }}</th>
                <th scope="col" style="width: 14%"><br /></th>
              </tr>
            </thead>
            <tbody>
              @for (r of vm().rows; track $index) {
                <tr>
                  <th scope="row">
                    <button type="button" class="lk" (click)="r.go($event)" style="font-weight: 600">{{ r.name }}</button
                    ><span style="display: block; font-size: 13px; font-weight: 400; color: #5b6068; margin-top: 2px">{{ r.sec }}</span>
                  </th>
                  <td>
                    <span style="display: flex; gap: 8px; color: {{ r.fg }}"
                      ><span class="{{ r.cls }}" style="flex: none; display: flex; padding-top: 1px"
                        ><svg
                          width="17"
                          height="17"
                          viewBox="0 0 24 24"
                          fill="none"
                          stroke="currentColor"
                          stroke-width="2.1"
                          stroke-linecap="round"
                          stroke-linejoin="round"
                          aria-hidden="true"
                        >
                          <path [attr.d]="r.icon"></path></svg></span
                      ><span
                        ><span style="display: block; font-weight: 500">{{ r.st }}</span>
                        @if (r.st2) {
                          <span style="display: block; font-size: 12.5px; color: #5b6068">{{ r.st2 }}</span>
                        }
                      </span></span
                    >
                  </td>
                  <td>
                    <span class="{{ r.mono }}" style="font-weight: {{ r.vw }}; color: {{ r.vfg }}; overflow-wrap: anywhere">{{ r.v }}</span>
                  </td>
                  <td>
                    <span class="{{ r.mono }}" style="color: {{ r.wfg }}; overflow-wrap: anywhere">{{ r.w }}</span>
                  </td>
                  <td style="text-align: right; padding-right: 16px">
                    <button type="button" class="b sm" (click)="r.go($event)">{{ r.act }}</button>
                  </td>
                </tr>
              }
            </tbody>
          </table>
        </div>
      }

      @if (vm().records) {
        <app-prompts [props]="{ world: vm().w, put: vm().put, onOpen: vm().openField }"></app-prompts>
      }

      @if (vm().hidden) {
        <p style="margin: 12px 2px 0; color: #5b6068; font-size: 13px">{{ vm().hidden }}</p>
      }
    }
  </main>
</div>
```

**Logic**

```js
const I = {
  ok: ICONS['circle-check'],
  warn: ICONS['triangle-alert'],
  bad: ICONS['circle-x'],
  lock: ICONS['lock'],
  load: ICONS['loader-circle'],
  badge: ICONS['badge-check'],
};
export class OptimizationComponent extends View {
  init(props) {
    this.sample = 'optimizing';
    this.state = { toast: '', f: { sub: '', code: '', show: 'all' } };
  }
  filters() {
    const s = this.S,
      f = this.f,
      mk = (cur, all, list, key) => ({
        set: (e) => this.setF({ [key]: e.target.value, show: 'all', audit: '' }),
        opts: [{ v: '', label: all, sel: !cur }].concat(list.map(([v, l]) => ({ v: v, label: l, sel: v === cur }))),
      }),
      x = s.subs.find((y) => y.id === f.sub);
    const chip = (t, key) => ({ t: t, tip: 'Remove the filter ' + t, off: () => this.setF({ [key]: '', show: 'all', audit: '' }) });
    return {
      fs: mk(
        f.sub,
        'All submissions',
        s.subs.map((y) => [y.id, y.name]),
        'sub',
      ),
      ff: mk(
        f.code,
        'All fields',
        F.map((y) => [y.code, y.label]),
        'code',
      ),
      chips: [].concat(x ? [chip('Submission: ' + x.name, 'sub')] : [], f.code ? [chip('Field: ' + LABEL[f.code], 'code')] : []),
      back: f.from ? this.nav('back') : null,
    };
  }
  renderVals() {
    const s = this.S,
      g = this.f,
      c = g.code,
      x = s.subs.find((y) => y.id === g.sub),
      at = s.subs.indexOf(x),
      N = s.subs.length,
      need = Math.ceil(N * 0.9);
    const K = {
        target: ['you', 'Reached the target', I.ok, '#22663A', 'Waiting for your approval', 'Approve'],
        below: ['you', 'Stopped below target', I.warn, '#7A4E00', 'Needs another run', 'Open run'],
        ready: ['you', 'Ready to optimize', I.ok, '#164A84', 'Every submission is validated', 'Optimize'],
        running: ['run', 'Optimizing', I.load, '#164A84', '', 'Watch'],
        locked: ['lock', 'Waiting for validation', I.lock, '#5B6068', '', 'Open'],
        approved: ['done', 'Prompt approved', I.badge, '#22663A', 'With QA', 'Open run'],
      },
      ORD = ['target', 'below', 'ready', 'running', 'locked', 'approved'];
    let all = F.map((f) => {
      const k = statusOf(s, f.code),
        o = s.opt[f.code],
        q = K[k],
        ok = s.subs.filter((y) => settledV(y.vals[f.code])).length,
        has = o.rounds.length > 0,
        base = { code: f.code, name: f.label, sec: f.sec, go: () => this.setF({ code: f.code }), act: q[5] };
      if (x) {
        // one submission: what each prompt returned for it
        const v = valueOf(x, f.code),
          wrong = has && missOf(f.code, N, onAll(o.score, N)).indexOf(at) >= 0;
        return {
          ...base,
          ord: has ? (wrong ? 0 : 1) : 2,
          k: has ? (wrong ? 'wrong' : 'right') : 'none',
          st: has ? (wrong ? 'Wrong' : 'Right') : 'No prompt yet',
          st2: '',
          icon: has ? (wrong ? I.bad : I.ok) : I.lock,
          fg: has ? (wrong ? '#A12B2B' : '#22663A') : '#5B6068',
          cls: '',
          mono: 'mono',
          v: v,
          vw: '400',
          vfg: '#17191C',
          w: has ? (wrong ? wrongOf(v) : v) : '–',
          wfg: wrong ? '#A12B2B' : '#17191C',
          act: 'Open run',
        };
      }
      return {
        ...base,
        ord: ORD.indexOf(k),
        k: q[0],
        st: q[1],
        st2: k === 'running' ? 'Round ' + o.rounds.length : k === 'locked' ? ok + ' of ' + (N || 0) + ' submissions validated' : q[4],
        icon: q[2],
        fg: q[3],
        cls: k === 'running' ? 'pulse' : '',
        mono: '',
        v: has ? onAll(o.score, N) + ' of ' + N : '–',
        vw: '600',
        vfg: has && onAll(o.score, N) >= need ? '#22663A' : '#17191C',
        w: has ? plural(o.rounds.length - 1, 'round') : '–',
        wfg: '#3E434A',
      };
    }).sort((a, b) => a.ord - b.ord);
    const D = x
        ? [
            ['all', 'All'],
            ['wrong', 'Wrong'],
            ['right', 'Right'],
            ['none', 'No prompt yet'],
          ]
        : [
            ['all', 'All'],
            ['you', 'Needs you'],
            ['run', 'Agents working'],
            ['lock', 'Waiting'],
            ['done', 'Approved'],
          ],
      P = D.filter(([k]) => k === 'all' || all.some((r) => r.k === k)),
      show = P.some((p) => p[0] === g.show) ? g.show : 'all';
    const good = F.filter((f) => ['target', 'approved'].indexOf(statusOf(s, f.code)) >= 0).length,
      wr = all.filter((r) => r.k === 'wrong').length,
      rt = all.filter((r) => r.k === 'right').length;
    return {
      toast: s.toast,
      noToast: () => this.up({ toast: '' }),
      ...this.filters(),
      list: show !== 'done' || !!x,
      records: show === 'done' && !x,
      w: this.props.world || this.own,
      put:
        this.props.put ||
        ((fn) => {
          this.own = { ...this.own, ...fn(this.own) };
          this.setState({});
        }),
      openField: (k) => this.setF({ code: k }),
      one: !!c,
      table: !c,
      code: c || 'fein',
      o: s.opt[c || 'fein'],
      subs: s.subs,
      focus: g.sub,
      hidden: '',
      act: (what, k) => {
        const f = c;
        if (what === 'start') {
          this.up((z) => ({ opt: startOpt(z.opt, [f]) }));
          this.start([f]);
        }
        if (what === 'stop') this.up((z) => ({ live: z.live.filter((y) => y !== f), opt: stopOpt(z.opt, f) }));
        if (what === 'approve')
          this.up((z) => ({ opt: approveOpt(z.opt, f), toast: 'The prompt for ' + lower(LABEL[f]) + ' is approved and with QA.' }));
      },
      title: x
        ? rt + wr
          ? rt + ' of ' + (rt + wr) + ' prompts are right for ' + x.name
          : 'No prompts for ' + x.name + ' yet'
        : good
          ? good + ' of ' + F.length + ' fields reached the target'
          : 'No fields are open yet',
      sub: x
        ? 'What each field\u2019s best prompt returned for this submission, against its correct value.'
        : good
          ? 'A prompt reaches the target when it is right on at least 9 of 10 submissions.'
          : 'A field opens once its value is settled on every submission.',
      h2: x ? 'Result' : 'Status',
      h3: x ? 'Correct value' : 'Best prompt right on',
      h4: x ? 'Prompt returned' : 'Rounds tried',
      pills: P.map(([k, l]) =>
        this.pill(l, k === 'all' ? all.length : all.filter((r) => r.k === k).length, k === show, () => this.setF({ show: k })),
      ),
      rows: all.filter((r) => show === 'all' || r.k === show),
    };
  }
}
```

### E14. PromptsComponent

Selector `app-prompts`. Approved prompts. Uses no other component. Imports from the base class, icons, data.ts, view.ts.

Gets in `props`: `world`, `put`, `onOpen`.

**Template**

```html
<div style="background: #f6f6f3; font-family: Inter, system-ui, sans-serif; color: #17191c; font-size: 14px; font-variant-numeric: tabular-nums">
  <main>
    @if (vm().toast) {
      <div
        role="status"
        style="
          display: flex;
          align-items: center;
          gap: 10px;
          margin-bottom: 16px;
          padding: 9px 10px 9px 14px;
          border-radius: 10px;
          background: #17191c;
          color: #ffffff;
        "
      >
        <span style="flex: 1">{{ vm().toast }}</span
        ><button type="button" class="ib" (click)="vm().noToast($event)" aria-label="Dismiss" style="background: transparent">
          <app-icon name="x" [size]="16" color="#FFFFFF"></app-icon>
        </button>
      </div>
    }

    @if (vm().blank) {
      <section class="card" style="padding: 52px 24px; text-align: center">
        <h1 style="margin: 0; font-size: 19px; font-weight: 600">No approved prompts yet</h1>
        <p style="margin: 8px auto 0; max-width: 440px; line-height: 1.55; color: #3e434a">
          When a field's prompt reaches its target and you approve it, it is saved here for QA.
        </p>
      </section>
    }

    @if (vm().some) {
      <p style="margin: 0 0 14px; line-height: 1.5; color: #3e434a">{{ vm().sub }}</p>
      <div style="display: flex; gap: 16px; flex-wrap: wrap; align-items: flex-start">
        <section class="card scroll" aria-label="Approved prompts" style="flex: 3 1 560px; min-width: 0">
          <table class="g" style="min-width: 600px">
            <thead>
              <tr>
                <th scope="col">Field</th>
                <th scope="col">Version</th>
                <th scope="col">Right on</th>
                <th scope="col">Approved</th>
                <th scope="col">QA</th>
              </tr>
            </thead>
            <tbody>
              @for (r of vm().rows; track $index) {
                <tr>
                  <th scope="row" style="background: {{ r.bg }}">
                    <button type="button" class="lk" (click)="r.pick($event)" [attr.aria-pressed]="r.on" style="font-weight: 600">{{ r.name }}</button
                    ><span style="display: block; font-size: 13px; font-weight: 400; color: #5b6068; margin-top: 2px">{{ r.sec }}</span>
                  </th>
                  <td style="background: {{ r.bg }}">{{ r.v }}</td>
                  <td style="background: {{ r.bg }}; font-weight: 500; white-space: nowrap">{{ r.right }}</td>
                  <td style="background: {{ r.bg }}">
                    {{ r.by }}<span style="display: block; font-size: 13px; color: #5b6068; margin-top: 2px">{{ r.when }}</span>
                  </td>
                  <td style="background: {{ r.bg }}">
                    <span class="tag" style="background: {{ r.qb }}; color: {{ r.qf }}">{{ r.qa }}</span>
                  </td>
                </tr>
              }
            </tbody>
          </table>
        </section>
        <aside class="card" aria-label="Approval record" style="flex: 2 1 340px; min-width: 0; padding: 18px 20px 20px">
          <div style="display: flex; align-items: flex-start; gap: 12px">
            <div style="flex: 1">
              <h2 style="margin: 0; font-size: 18px; font-weight: 600">{{ vm().d.name }}, {{ vm().d.v }}</h2>
              <p style="margin: 4px 0 0; color: #3e434a">{{ vm().d.right }} right when approved</p>
            </div>
            <button type="button" class="b sm" (click)="vm().d.copy($event)">
              <app-icon name="copy" [size]="15"></app-icon>{{ vm().d.copyLabel }}
            </button>
          </div>
          <pre
            class="mono"
            style="
              margin: 14px 0 0;
              padding: 14px 16px;
              border-radius: 10px;
              background: #f6f6f3;
              line-height: 1.6;
              white-space: pre-wrap;
              overflow-wrap: anywhere;
            "
            >{{ vm().d.prompt }}</pre
          >
          <h3 class="h2" style="margin-top: 20px">History</h3>

          @for (h of vm().d.history; track $index) {
            <div
              style="
                display: grid;
                grid-template-columns: 34px minmax(0, 1fr) auto;
                gap: 10px;
                padding: 9px 0;
                border-bottom: 1px solid #f1f1ed;
                line-height: 1.45;
              "
            >
              <span style="font-weight: 600">{{ h.v }}</span
              ><span>{{ h.t }}</span
              ><span style="color: #3e434a; white-space: nowrap">{{ h.s }}</span>
            </div>
          }

          <div style="display: flex; gap: 8px; flex-wrap: wrap; margin-top: 16px">
            <button type="button" class="b sm" (click)="vm().d.open($event)">See how it was tested</button>
            @if (vm().d.canBack) {
              <button type="button" class="b sm" (click)="vm().d.back($event)">{{ vm().d.backLabel }}</button>
            }
          </div>

          @if (vm().d.ask) {
            <div
              role="alertdialog"
              aria-label="Go back"
              style="margin-top: 14px; padding: 12px 14px; border-radius: 10px; background: #fbefd6; color: #5c3b00; line-height: 1.5"
            >
              {{ vm().d.askText }}
              <div style="display: flex; gap: 8px; margin-top: 10px">
                <button type="button" class="b sm" (click)="vm().d.yes($event)">{{ vm().d.backLabel }}</button
                ><button type="button" class="b sm" (click)="vm().d.no($event)">{{ vm().d.keepLabel }}</button>
              </div>
            </div>
          }
        </aside>
      </div>
    }
  </main>
</div>
```

**Logic**

```js
export class PromptsComponent extends View {
  init(props) {
    this.sample = 'optimizing';
    this.state = { toast: '', code: '', ask: false, copied: '' };
  }
  renderVals() {
    const s = this.S,
      N = s.subs.length,
      who = ['Priya Kumar', 'James Miller', 'Ana Lopez'],
      list = F.filter((f) => s.opt[f.code].st === 'approved'),
      kept = (o) => o.rounds.filter((r) => r[2]);
    const cur = list.find((f) => f.code === s.code) || list[0],
      info = (f) => {
        const o = s.opt[f.code],
          h = hash(f.code),
          blind = h % 4 === 0 && !o.fresh;
        return {
          o: o,
          v: 'v' + (kept(o).length - 1),
          by: o.fresh ? 'Priya Kumar' : who[h % 3],
          when: o.fresh ? 'Just now' : 'December ' + (12 + (h % 8)),
          qa: blind ? 'In blind test' : 'Ready for QA',
          qb: blind ? '#E6EFFA' : '#E5F2E8',
          qf: blind ? '#164A84' : '#22663A',
        };
      };
    const E = { name: '', v: '', right: '', prompt: '', history: [], backLabel: '', keepLabel: '', askText: '', copyLabel: 'Copy' };
    let d = E;
    if (cur) {
      const z = info(cur),
        k = kept(z.o),
        p = k[k.length - 2],
        text = fullPrompt(cur.code, z.o);
      d = {
        name: cur.label,
        v: z.v,
        right: onAll(z.o.score, N) + ' of ' + N,
        prompt: text,
        history: k.map((r, i) => ({ v: 'v' + i, t: r[1], s: onAll(r[0], N) + ' of ' + N })).reverse(),
        canBack: k.length > 1,
        backLabel: 'Go back to v' + (k.length - 2),
        keepLabel: 'Keep ' + z.v,
        back: () => this.up({ ask: true }),
        ask: s.ask && k.length > 1,
        askText: p
          ? 'v' +
            (k.length - 2) +
            ' was right on ' +
            onAll(p[0], N) +
            ' of ' +
            N +
            (p[0] < Math.ceil(N * 0.9) ? ', below the target' : '') +
            '. QA will be told that the prompt changed.'
          : '',
        no: () => this.up({ ask: false }),
        yes: () =>
          this.up((w) => ({
            ask: false,
            toast: cur.label + ' went back to v' + (k.length - 2) + '. QA has been told.',
            opt: { ...w.opt, [cur.code]: { ...z.o, score: p[0], rounds: z.o.rounds.slice(0, z.o.rounds.lastIndexOf(k[k.length - 1])), fresh: 1 } },
          })),
        copyLabel: s.copied === cur.code ? 'Copied' : 'Copy',
        copy: () => {
          const say = (ok) => this.up(ok ? { copied: cur.code } : { toast: 'Your browser blocked copying here. Select the prompt text instead.' });
          try {
            navigator.clipboard.writeText(text).then(
              () => say(true),
              () => say(false),
            );
          } catch (e) {
            say(false);
          }
        },
        open: () => this.props.onOpen && this.props.onOpen(cur.code),
      };
    }
    return {
      toast: s.toast,
      noToast: () => this.up({ toast: '' }),
      blank: !list.length,
      some: list.length > 0,
      title: list.length + ' of ' + F.length + ' prompts are with QA',
      sub: 'Each approval keeps its evidence and can\u2019t be edited. QA runs its end-to-end and blind tests from this list.',
      d: d,
      rows: list.map((f) => {
        const z = info(f),
          on = f === cur;
        return {
          name: f.label,
          sec: f.sec,
          v: z.v,
          right: onAll(z.o.score, N) + ' of ' + N,
          by: z.by,
          when: z.when,
          qa: z.qa,
          qb: z.qb,
          qf: z.qf,
          bg: on ? '#F1F5FB' : '#FFFFFF',
          on: on ? 'true' : 'false',
          pick: () => this.up({ code: f.code, ask: false }),
        };
      }),
    };
  }
}
```

