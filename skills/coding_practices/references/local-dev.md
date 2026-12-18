# Settings and running locally with .env.local

## Settings

`settings.py` is the only module that reads the environment. No `os.environ` anywhere else.

```python
class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="APP_", env_nested_delimiter="__", extra="forbid"
    )
    env: Literal["local", "test", "dev", "staging", "prod"] = "local"
    mongo: MongoSettings
    kafka: KafkaSettings
    blob: BlobSettings
    llm: LlmSettings
    docintel: DocIntelSettings
    auth: AuthSettings
    log: LogSettings

def load_settings() -> Settings:
    env = os.environ.get("APP_ENV", "local")
    env_files = (".env", f".env.{env}") if env in {"local", "test"} else None
    return Settings(_env_file=env_files)
```

- Precedence: real environment variables beat dotenv files, and later files in the tuple beat earlier ones. So `.env.local` overrides `.env`, and a developer can override one value inline (`APP_LLM__MODE=fake just worker`) without editing files.
- Deployed environments load no dotenv files at all; values come from the platform and Key Vault.
- Required endpoints and secrets have no defaults, so a missing value stops the process at startup with a clear error.
- Nested values use double underscores: `APP_MONGO__URI`, `APP_LLM__DEPLOYMENT`.
- With `extra="forbid"`, any key in a dotenv file that is not a known `APP_` setting fails startup, including unprefixed keys for other tools (checked on pydantic-settings 2.16). So `.env.local` holds only `APP_` keys. Values other libraries read from the environment (for example `AZURE_*`) are modelled as `APP_` settings and applied by `bootstrap.py`, or exported in the shell.
- Secrets are `SecretStr`.
- Validators enforce environment safety, for example:
  - `auth.mode == "dev_bypass"` only when `env` is `local` or `test`
  - Blob connection strings only when `env` is `local` or `test`
  - deployed environments accept only `llm.mode == "real"` and `docintel.mode == "real"`
- Settings are built once in `bootstrap.py` and passed down; adapters receive their own sub-settings.

## Files

| File | Committed | Purpose |
|---|---|---|
| `.env.example` | yes | Every setting with a safe placeholder and a comment |
| `.env` | no | Optional shared local defaults |
| `.env.local` | no | The developer's local values |
| `.env.test` | no (or generated) | Values for integration tests |

- `.gitignore` covers `.env`, `.env.local`, `.env.*.local`, `.env.test`.
- A unit test asserts every settings field has an entry in `.env.example`.
- Agents add new settings to `.env.example` and never edit a developer's `.env.local`.

## Local dependencies (compose.yaml)

| Service | Notes |
|---|---|
| MongoDB | Must run as a replica set (single node is fine) with a one-shot init, because transactions and change streams do not work on a standalone server |
| Kafka | Single-node KRaft broker; topics created by a script, since auto-create is off |
| Azurite | Blob emulator on port 10000, development account; connection-string auth locally |

Azure OpenAI and Document Intelligence have no emulator. Their adapters support three modes chosen by settings:

- `real`: a shared dev resource, authenticated with the developer's `az login`. Budgets still apply.
- `replay`: recorded responses keyed by input hash, for deterministic local runs and demos.
- `fake`: generated schema-valid responses, for UI and pipeline work that does not depend on extraction quality.

`.env.local` defaults to `fake` or `replay` so a new developer can run everything without cloud access.

## Commands (justfile)

```
just up          # start compose services and wait until healthy
just seed        # create topics, indexes, and sample product line / config / ground truth (local only)
just api         # run the FastAPI app with reload
just worker      # run consumers, relay and reaper
just test        # unit tests
just test-int    # integration tests (testcontainers)
just lint        # ruff format --check + ruff check
just typecheck   # pyright
just check       # lint + typecheck + test
just down        # stop services
```

- `scripts/seed_local.py` is idempotent and refuses to run unless `env == "local"`.
- The API and worker run on the host with `uv run`, talking to compose services; no image rebuild is needed during development.
- Local auth: `APP_AUTH__MODE=dev_bypass` injects a configurable fake principal (roles and product lines set in `.env.local`), so authorization rules are still exercised.
- Local logs: a readable console renderer when attached to a terminal, JSON otherwise.

## Local should behave like production

- Same code paths: outbox, relay, consumers, SSE. No "local shortcut" that calls a worker function directly from the API.
- Same timeouts, retry policies and limiters, with smaller numbers if needed.
- Differences are settings only (endpoints, auth mode, adapter mode), never `if env == "local"` branches in domain or application code.
