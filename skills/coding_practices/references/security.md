# Security: authentication, authorization, secrets, data protection

## Authentication (users)

- Users sign in with Microsoft Entra ID. The API validates the access token on every request, including SSE connections.
- Validation: verify the signature with the tenant's published keys selected by `kid`; require and check `aud` (this API only), exact `iss`, `exp`; pin `algorithms=["RS256"]`. Never decode a token without verification.
- Load the OpenID configuration in the FastAPI `lifespan` handler (not `on_event`).
- Identify a user by tenant id plus subject/object id, never by email or `sub` alone.
- 401 for any validation failure; 403 for a valid identity without permission.

## Authorization

Deny by default, enforced in three places so no path skips it:

1. **Route:** every router has an auth dependency. A test enumerates all routes and fails if one lacks it.
2. **Use case:** `authorize(principal, action, resource)` is the first line of every use case. This is the real enforcement point, because workers and scripts call use cases without HTTP.
3. **Repository:** every query takes a required scope (tenant, product line) that is always in the filter.

Model:

- **Function level:** Entra app roles, for example `Platform.Admin`, `Config.Editor`, `Config.Publisher`, `Reviewer`, `Viewer`.
- **Object level:** an attribute check that the principal's assigned product lines include the resource's. Every function that takes a client-supplied id must check it (this is the top API risk: broken object-level authorization).
- Separate "edit" from "publish": publishing a configuration is a distinct permission and is audited.
- Resource ids are unguessable (UUID/ObjectId), never sequential.
- A missing resource and a forbidden resource both return 404 to callers outside its scope, to avoid leaking existence.

Events and workers:

- The API writes `initiated_by`, `tenant_id` and `product_line_id` into the job and event after authorization. Workers treat them as immutable.
- Workers reload the resource and verify scope; they do not trust ids in a payload.
- The SSE gateway filters every event by the connected user's scope before sending.

## Service identity and secrets

- Service-to-service: managed identity (workload identity on AKS) with least-privilege roles, for Blob, Azure OpenAI, Document Intelligence, Event Hubs and App Configuration.
- Secrets that must exist (for example a MongoDB connection string) come from Key Vault via settings; one vault per application per environment.
- No secrets in code, images, logs, events, exception messages or test fixtures. Secret scanning runs in CI and pre-commit.
- Secret-typed settings use `SecretStr`; never print settings objects.
- Settings validate at startup and the process exits on a missing or invalid value.
- A dev auth bypass exists only for local runs; a settings validator rejects it unless `APP_ENV` is `local` or `test`, and it can never be switched on by a header, cookie or query parameter.

## Data protection

- Broker submissions contain personal and confidential commercial data. Treat document text, OCR output, prompts, completions and extracted values as sensitive everywhere.
- TLS for every connection; encryption at rest on all stores; private networking for data services.
- Sensitive content never goes into logs, events, or error messages. A redaction processor in the logging pipeline is a backstop, not the control.
- Evaluation exports and debugging dumps are access-controlled artifacts in Blob, never attachments in tickets or chat.
- Retention and deletion are implemented per data class and audited (see `architecture.md`).

## Audit

- Append-only `audit_events`, written in the same transaction as the change: actor, action, resource type and id, old and new version ids, tenant, correlation id, timestamp.
- Audited actions: every configuration, prompt, field, threshold and ground-truth change; publish and rollback; role-relevant access to documents; review decisions and overrides; dead-letter replays; kill-switch changes; authorization failures.
- Audit records are never updated or deleted by application code.

## Input handling

- Validate every request body with Pydantic models (`extra="forbid"`); bound string lengths and list sizes.
- File uploads: extension allowlist, signature check, size and page limits, server-generated names, malware verdict before processing (see `azure-services.md`).
- MongoDB: filters built only from typed fields; reject `$`-prefixed keys (see `mongodb.md`).
- Never fetch a URL supplied by a user or found in a document (server-side request forgery). Document Intelligence is given only URLs to the platform's own storage.
- User-editable prompts are untrusted configuration: validated, versioned, evaluated before publish, and unable to change system-level instructions or schemas.

## LLM-specific

- Document content can contain instructions aimed at the model. Mitigations are layered in `llm-gateway.md`; the key property is that model output can only populate a typed schema that code then verifies.
- The model has no tools with side effects and no access to credentials or other tenants' data. Each call contains one tenant's data only.
- Token and cost budgets protect against runaway consumption.
