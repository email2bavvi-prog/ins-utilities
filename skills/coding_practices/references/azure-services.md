# Azure Document Intelligence and Blob Storage

Both are wrapped by adapters (`adapters/docintel/`, `adapters/blob/`). Use cases see ports such as `OcrService.analyze(document_ref) -> OcrResult` and `BlobStore.put/get/exists`.

## Shared rules for Azure SDK clients

- One long-lived async client per service per process, built in `bootstrap.py`, closed at shutdown.
- Keyless auth. In deployed environments use a specific credential (managed identity / workload identity) rather than the full default chain; if the default chain is kept, constrain it with `AZURE_TOKEN_CREDENTIALS=prod`.
- azure-core defaults are unsafe for this workload: 10 retries, 300-second connect and read timeouts, 7-day operation timeout. Set timeouts explicitly and set `retry_total=0` when the project retry policy owns the retry.
- Never enable `logging_enable=True` outside local debugging; it logs request and response bodies.

## Document Intelligence

- SDK `azure-ai-documentintelligence` (1.0.x, API version `2024-11-30`). Entra auth needs the resource's custom-subdomain endpoint.
- Default model `prebuilt-layout` with markdown output. Analyze from a blob URL the service can read, not by uploading bytes through the worker.
- The call is long-running: start the analysis, then poll. Poll no more often than every 2 seconds and honour `retry-after`.
- Limits on the standard tier: 15 analyze requests per second, 50 result polls per second, 500 MB and 2,000 pages per document. Pace submissions with the limiter; about 100 in-flight operations at a 2-second poll interval saturate the poll limit.
- Cache the result JSON in Blob by content hash (see `llm-gateway.md`); re-running a trial must not re-OCR unchanged files.
- Persist page numbers, span offsets, polygons and word confidence. They power evidence checks and source highlighting in the UI.
- Not supported by layout: tables in XLSX, password-protected PDFs. Parse Excel statements of values with a spreadsheet library in a thread or process pool; mark locked PDFs `UnsupportedDocument` (permanent, routes to review).
- For large offline sweeps, the batch analysis API processes blob-to-blob and skips existing outputs.
- Split or page-range very large documents before analysis and enforce the job's page budget first.

## Blob Storage

- SDK `azure.storage.blob.aio`. Only the top-level service client needs `async with`; container and blob clients share its connection pool.
- Blob retry defaults are slow (first backoff 15 seconds). Configure the retry policy explicitly, with a short initial backoff on interactive paths, or disable it when the project policy owns the retry.
- Layout: `<container-per-data-class>/<tenant>/<product-line>/<submission-id>/<artifact>`. Names are server-generated; never use a client-supplied filename as a path.
- Blobs are immutable artifacts. Mutable status lives in MongoDB.
- Derived artifacts (OCR JSON, step outputs) use deterministic names and a create-if-absent precondition, so a retried step is a no-op.
- Optimistic concurrency uses the ETag with `If-Match`; a 412 is a conflict to re-read, not a transient error to retry.
- Stream large uploads and downloads; do not load whole files into memory.

### Uploads

- Validate before accepting: extension allowlist, file signature (do not trust the client `Content-Type`), size limit, page limit.
- Malware scanning (Defender for Storage) runs on upload with no guaranteed duration. Documents start in an explicit `unscanned` state; processing is gated on a clean verdict with a timeout that routes to review.

### Access from the UI

- The browser never gets account keys or long-lived URLs.
- After an authorization check, mint a short-lived, read-only user-delegation SAS for the specific blob, or proxy the download through the API.
- SAS URLs never appear in logs, events or MongoDB.

## Local

- Azurite emulates Blob; a connection string is allowed only when `APP_ENV` is `local` or `test`. Azurite lacks some features (soft delete, immutability) and does not check permissions, so authorization is tested at the use-case layer.
- There is no emulator for Document Intelligence. The adapter has `real`, `replay` (recorded responses keyed by content hash) and `fake` modes selected by settings. See `local-dev.md`.
