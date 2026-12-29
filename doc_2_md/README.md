# adi_doc2md: insurance submission files → Markdown with Azure Document Intelligence

One Python file, `adi_doc2md.py`, turns a broker submission (an email, a zip, or any single document) into **one Markdown file per document**. It also writes enough metadata to trace every character of the Markdown back to its source file, page, slide or sheet, position, and OCR confidence.

Azure Document Intelligence (ADI) `prebuilt-layout` is the **only** OCR and layout engine. It is called through its REST API with the official `azure-ai-documentintelligence` SDK. The code only:

- converts formats ADI cannot read
- adds text markers to a *copy* of each document so embedded-image positions survive ADI
- swaps those markers for ADI's OCR of the images
- renders ADI's output as **plain Markdown with no HTML tags**, for every document type
- adds metadata

User files are never modified. There is no command-line tool: use the `convert()` function.

## Quick start

```bash
pip install -r requirements.txt
```

Put your ADI endpoint and key in `.env` (`AZURE_DI_ENDPOINT`, `AZURE_DI_KEY`), then call the API:

```python
from adi_doc2md import convert, Settings

result = convert("Acme submission.msg")            # settings come from .env
result.write("out/")                               # or result.write() -> OUTPUT_DIR
doc = result.documents[0]
print(doc.markdown[:500])
doc.index.locate(1200, 1260)      # -> [Citation(origin, page/slide/sheet, words, confidences, polygons, ...)]

# override settings for one run
result = convert("deck.pptx", Settings(vision_enabled=True, images_min_px=80))
```

## Configuration

Every setting is in the **configuration block at the top of `adi_doc2md.py`**. Each one reads an environment variable of the same name and otherwise uses the default shown there. `.env` lists all of them with the same defaults, so you only edit what you need. The precedence is: `Settings(...)` passed to `convert()` > shell environment > `.env` > default in code.

| Group | Main settings |
|---|---|
| ADI | `AZURE_DI_ENDPOINT`, `AZURE_DI_KEY` (or `AZURE_DI_USE_ENTRA_ID=true`), `ADI_API_VERSION`, `ADI_OCR_HIGH_RESOLUTION`, size/page limits, retries, concurrency |
| Vision (off by default) | `VISION_ENABLED`, `VISION_SCOPE`, `VISION_MODEL`, `VISION_MIN_OCR_WORDS_FOR_TEXT_IMAGE`, `OPENAI_API_KEY` |
| Images | `IMAGES_MIN_PX`, `IMAGES_REPEAT_THRESHOLD`, `IMAGES_KNOWN_LOGOS`, `IMAGES_KEEP_DECORATIVE`, `IMAGES_BATCH_SIZE`, `IMAGES_BATCH_MODE` |
| Final Markdown | `MARKDOWN_STYLE` (`clean`, no HTML; or `adi`), `MARKDOWN_PAGE_HEADERS_FOOTERS`, `MARKDOWN_WRITE_RAW` |
| HTML / email | `EMAIL_SIGNATURE_PATTERNS` |
| Network | `NETWORK_GUARD` (on), `NETWORK_ALLOWED_EXTRA_HOSTS` (e.g. a proxy) |
| Limits | `MAX_DEPTH` 5, `MAX_FILES` 500, `MAX_UNPACKED_BYTES` 1 GB |
| Other | `SOFFICE_PATH`, `CACHE_DIR`, `CACHE_ENABLED`, `OUTPUT_DIR`, `ADI_RECORD_DIR` |

`.env` holds secrets and is listed in this folder's `.gitignore`.

## Pipeline

```
file
 1. detect type (magic bytes, then extension)
 2. unpack containers (email -> body + attachments, zip -> files, OLE/PDF embeddings) -> recurse
 3. convert if ADI cannot read it (LibreOffice; email -> HTML; csv/txt -> HTML)
 4. extract embedded images + anchors (DOCX/PPTX/XLSX/HTML/email)
 5. filter decorative images, exact-dedupe on decoded pixels (whole submission)
 6. insert markers (IMGREF0007X) into a copy of each document
 7. ADI analyze each document            -> Markdown + JSON
 8. ADI analyze unique images, batched    -> one PDF per 200 images, one image per page, one ADI call
 9. replace markers with image blocks; fall back to text match / page end / "## Unplaced images"
10. [optional] vision pass on charts
11. write .md, .adi.json, .index.json, images.adi.json, manifest.json
```

## Routing

| Input | Sent to ADI as | Embedded images |
|---|---|---|
| PDF (digital or scanned) | PDF (split by page range if over the limits) | ADI OCRs them in place |
| JPG, PNG, BMP, TIFF, HEIF | image | the whole file |
| GIF, WebP | PNG | the whole file |
| DOCX, DOCM, DOTX | DOCX with markers | `word/media`, anchored to a paragraph (body/header/footer) |
| DOC, RTF, ODT | LibreOffice → DOCX | as DOCX |
| XLSX, XLTX | XLSX (no markers) | `xl/media`, anchored to a cell; placed at the end of the sheet's page |
| XLS, XLSM, XLSB, ODS | LibreOffice → XLSX | as XLSX |
| PPTX, PPTM, PPSX, POTX | PPTX with marker text boxes | slide pictures; layout/master images are decorative |
| PPT, PPS, ODP | LibreOffice → PPTX | as PPTX |
| HTML | HTML with `<img>` → marker | `data:`, `cid:`, local files next to the HTML; external URLs are never fetched |
| EML, MSG | body → HTML (header table + body) | inline `cid:` images; attachments recurse |
| CSV, TSV, TXT, MD | HTML table / `<pre>` | — |
| ZIP | each member (zip-slip, symlinks, size and count limits enforced) | — |
| Encrypted / unknown | not sent; error in the manifest | — |

Macro, template and slideshow variants (`.docm`, `.dotx`, `.pptm`, `.ppsx`, `.potx`, `.xltx`) get their main content type normalized in the copy so ADI accepts them. Native Office charts are listed in the manifest (`native_charts`, with their source ranges) and are not OCR'd.

## Outputs (per document, `<name>` = sanitized file name)

| File | Content |
|---|---|
| `<name>.md` | Front matter (source, type, route, page count, ADI model/version, scanned pages), then plain Markdown with labelled image blocks |
| `<name>.adi.md` | Only with `MARKDOWN_WRITE_RAW=true`: ADI's original Markdown (with HTML) for audits |
| `<name>.adi.json` | Raw ADI `analyzeResult` (PDF splits are joined, with `_splits` recorded) |
| `<name>.index.json` | Offset map `(final_start, final_end, origin, origin_start, origin_end)`, placements, image records |
| `images.adi.json` | Raw ADI results of every image batch |
| `manifest.json` | File tree, routes, every image record (status, reason, hashes, placement), native charts, errors, ADI calls/pages billed, timings |

## Plain Markdown output (no HTML)

ADI's own Markdown uses HTML for tables, figures and page structure. With `MARKDOWN_STYLE=clean` (the default), the final `.md` for **every document type** is plain Markdown, the way an LLM would write it:

| ADI output | Final Markdown |
|---|---|
| `<table>` with `<th>`/`<td>`, `rowspan`/`colspan` | Pipe table. The first row is the header, a merged cell's value is repeated in each cell it covers, and `\|` escapes a pipe inside a cell |
| `<caption>` | `**Table:** caption` above the table |
| `<figure>` + `<figcaption>` (PDF/image) | `**[Figure]**` … `**Caption:** …` … `**[End of figure]**` |
| `<!-- PageBreak -->` | `---` |
| `<!-- PageHeader="…" -->`, `<!-- PageFooter="…" -->` | `*Page header: …*`, `*Page footer: …*` (`MARKDOWN_PAGE_HEADERS_FOOTERS=false` drops them) |
| `<!-- PageNumber="…" -->` | dropped |
| `☒` / `☐` | `[x]` / `[ ]` |
| `&amp;`, `<br>`, other tags | `&`, line break or space, tag removed (its text is kept) |

Embedded images, duplicates and embedded documents:

```
**[Image img_0007 | source: word/media/image3.png | anchor: p42 | OCR min confidence: 0.91]**

…ADI's OCR of the image…

**[End of image img_0007]**

**[Image img_0012: same image as img_0007 | anchor: p88]**

**[Embedded document: Schedule.xlsx.md | source: word/embeddings/… | anchor: p12]**
```

Citations stay exact. Text copied from ADI maps character by character, and a table cell maps to that cell in ADI's output. Labels such as `**[Image …]**` or `|---|` are recorded as `inserted_meta`. `MARKDOWN_STYLE=adi` keeps ADI's Markdown with HTML, and `MARKDOWN_WRITE_RAW=true` writes both.

`origin` in the offset map is `adi_doc`, `adi_image:<image_id>`, `vision:<id>` or `inserted_meta`. `CitationIndex.locate(start, end)` (in memory, or `CitationIndex.load(out_dir, "<name>.md")` from disk) returns the page/slide/sheet, words with confidences and polygons (PDF/image only), and the image's anchor.

## Image rules

- **Decorative, not OCR'd or inserted** (still listed in the manifest) when any of these is true:
  - the shorter side is under `IMAGES_MIN_PX`
  - it is a header/footer/email-signature image whose perceptual hash repeats `IMAGES_REPEAT_THRESHOLD`+ times in the submission
  - it is a slide layout/master/background image
  - it matches `IMAGES_KNOWN_LOGOS`

  `IMAGES_KEEP_DECORATIVE=true` turns this filter off.
- **Duplicates:** exact match on decoded pixels across the whole submission. Only the first copy is OCR'd; later copies become `data-duplicate-of` references, so extraction downstream cannot count them twice.
- **pHash is never used to drop content images.** Two loss-run screenshots from the same template stay separate.

## Vision (optional)

`VISION_ENABLED=true` (or `Settings(vision_enabled=True)`) sends chart figures to `ChatOpenAI(use_responses_api=True)` with image `detail="original"`. Each request includes ADI's OCR text, labelled "exact characters, do not alter", plus the caption and the surrounding paragraph.

The model returns strict JSON (type, title, units, series of label/value/source/uncertainty). From that:

- Values printed on the chart are checked against ADI's OCR; mismatches are flagged in the index.
- Estimated values get a `~` prefix and `estimated` in the table, and `estimated=True` in citations. They must not be auto-filled into financial fields.

Text-heavy figures (≥ 40 OCR words) are skipped. With vision off, no vision calls are made and ADI is never asked for figure crops.

## Network: only ADI and the LLM

The converter sends data to two places only: your ADI endpoint, and the LLM when vision is on (`OPENAI_BASE_URL`, default `api.openai.com`). Three things enforce this:

- **External URLs are never fetched.** This covers remote `<img src>` in HTML and email (`http(s)`, `ftp`, `//host`, `\\server`, `file://host`) and pictures that Office files only link to. Each one is recorded in the manifest as `unsupported` with the reason "external URL not fetched".
- **No tracing.** Vision calls run with LangSmith tracing switched off, so images and OCR text never go to LangSmith, even if `LANGSMITH_TRACING=true` is set in your environment.
- **Network guard (`NETWORK_GUARD=true`).** While `convert()` runs, the process refuses to look up any host except the ADI host and the LLM host. With Entra ID on, it also allows the Microsoft sign-in host and the managed-identity address, for ADI authentication only. This holds for every Python library, including telemetry. `manifest.json` → `network` lists the allowed hosts and any blocked attempts.

The XML namespace strings in the code (`http://schemas.openxmlformats.org/...`) are fixed names inside every Office file. They are never contacted, and XML parsing runs with `no_network=True`.

One gap: LibreOffice runs as a separate process, so the guard does not cover it. It is used only for legacy formats and EMF/WMF images.

## Cache and offline runs

- **Cache:** ADI results are cached under `CACHE_DIR`. The key is the source bytes, route, markers, model, API version and features, so a second run of the same input makes zero ADI calls. `CACHE_ENABLED=false` turns it off.
- **Offline replay:** set `ADI_RECORD_DIR` to save every live response, then run offline with `convert(path, adi_client=FakeADIClient(replay_dir=<dir>))`.

## Tests

```bash
pytest adi_doc2md.py
```

There are 17 tests. They run offline, using a fake ADI client that simulates ADI's Markdown and JSON. They cover:

- DOCX markers between known paragraphs, and the text-match fallback when ADI drops a marker
- PPTX image under the right slide, with the layout logo marked decorative
- XLSX images at the end of the right sheet, ordered by anchor cell
- 25 images OCR'd in one batch call with the correct page-to-image mapping
- a duplicate across two attachments, and near-identical screenshots kept apart
- `locate()` on 20 random substrings, both in memory and loaded from disk
- clean Markdown has no HTML (tables with merged cells, captions, entities, checkboxes, page headers, figures), and `locate()` on a table cell still returns that cell's ADI words
- every document type in a zip (DOCX, HTML, CSV, the zip's own page) renders without HTML; `MARKDOWN_STYLE=adi` keeps ADI's HTML
- vision off makes zero calls; vision estimates and OCR-mismatch flags
- external image URLs never fetched (sockets blocked during the test); the network guard allows only ADI and the LLM
- a second run makes zero ADI calls (cache)
- encrypted, corrupt-zip and zip-slip errors recorded while the other files still convert
- an `.eml` with a signature logo, an inline screenshot and an attached DOCX

## Not yet verified

- **Live ADI:** the request was checked against SDK 1.0.2 (raw bytes, `unicodeCodePoint` offsets, Markdown output, `figures` only when vision is on), but not run against a live endpoint. Two assumptions need a live run:
  - ADI's `pages[].spans` for image batches and XLSX sheets
  - how ADI places PPTX marker text boxes in reading order
- **`.msg`:** written against extract-msg 0.58's API but not run on a real Outlook file.
- **LibreOffice routes** (legacy formats, `.xlsm`/`.xlsb`, EMF/WMF images): not installed on this machine, so untested.
- **Out of scope for v1** (they would change ADI's Markdown): joining tables split across pages, removing repeated headers, inline low-confidence markers, sheet headings, reading native chart XML into tables.
