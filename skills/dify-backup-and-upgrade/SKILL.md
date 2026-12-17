---
name: Dify backup and upgrade
description: >-
  Use this when backing up, restoring, or upgrading self-hosted Dify, or bringing it back after a host reboot.
---
# Dify backup and upgrade

Use this when backing up, restoring, upgrading, or moving a self-hosted Dify (including air-gap). Do not `compose down -v`.

## What must move together

Offline copies that "only brought images + compose" fail. Pack **all** of:

| Piece | Typical path | If missing |
|---|---|---|
| Images | `docker save` matching compose tags | cannot start |
| Compose + nginx | `docker-compose.yaml`, `nginx/` | cannot orchestrate |
| `.env` | includes **`SECRET_KEY`** | model/tool credentials will not decrypt |
| Postgres `dify` | volume or `pg_dump -Fc` | apps/workflows/datasets gone |
| Postgres `dify_plugin` | same | plugin install records gone |
| `volumes/plugin_daemon/plugin_packages/` | `.difypkg` blobs | plugins vanish |
| `volumes/plugin_daemon/cwd/` | plugin venvs | plugins reinstall from scratch |
| Vector store | weaviate / milvus volumes | RAG empty |
| App storage | `volumes/app/storage` | uploads gone |

`SECRET_KEY` must stay **byte-identical**. Changing it logs everyone out and blank-decrypts providers. Plugin-daemon / sandbox **tags may not match** the api/web tag — copy whatever compose currently pins.

## Postgres dump (prefer this over copying `volumes/db` live)

```bash
docker compose exec -T db_postgres pg_dump -U postgres -d dify -Fc > dify.dump
docker compose exec -T db_postgres pg_dump -U postgres -d dify_plugin -Fc > dify_plugin.dump
pg_restore --list dify.dump | head
```

## Air-gap pack / restore

1. `compose stop` api worker worker_beat web plugin_daemon (keep db up for dump, or stop all for volume tar).
2. `docker save` every image in compose (api, web, plugin_daemon, sandbox, agent_*, nginx, postgres, redis, vector, minio/etcd/squid if present).
3. Tar `volumes/plugin_daemon` `volumes/app` vector volumes redis as needed.
4. Copy compose + `.env` + nginx.
5. Target: `docker load`, lay volumes at the **same relative compose paths**, `compose up -d`, wait until api logs `Application startup complete`, then `nginx -s reload`.
6. Air-gap env: `MARKETPLACE_ENABLED=false`, `CHECK_UPDATE_URL=` empty. Point models at an internal OpenAI-compatible URL.

Low-RAM targets: drop `SERVER_WORKER_AMOUNT`, `CELERY_MAX_WORKERS`, `POSTGRES_SHARED_BUFFERS` — those often live in compose `command:` / listed env, not only `.env`.

## Reboot / nested VM

Start `dockerd` if needed, confirm storage-driver, `compose up -d`, `GET /console/api/setup`.

## Upgrade (pin a GitHub tag + digest, not `:latest` / `main`)

Heavily customized compose (custom vector image, `NO_PROXY`, loop/time caps, upload limits) must **not** be replaced with the official file. Merge new keys into yours.

1. Read release notes (1.17: `EDITION` → `DEPLOYMENT_EDITION`; keep `COMMUNITY`. Leaving a leftover `EDITION=` in `.env` is fine). 1.17.1: bundled Weaviate jumps 1.27.0→1.39.2 and needs a staged ladder **only if you run the bundled weaviate** (external / milvus stacks are unaffected); three auto-migrations land incl. **irreversible** `5578e028b2f3a` (legacy model types) — the step-2 dump is the only way back. `plugin-daemon` stays `0.6.10-local` across 1.17.x.
2. Backup: `pg_dump -Fc` **both** `dify` and `dify_plugin`, plus `.env`, compose, nginx, `volumes/app/storage`, `plugin_packages/`. Write a rollback note **before** you migrate.
3. Record current image **tags and digests** (`docker inspect --format '{{.RepoDigests}}'`). Pull the new tag (or `name@sha256:…` through a mirror). Never un-pinned `:latest`.
4. Merge new env keys. Do **not** turn on `WORKFLOW_LOG_CLEANUP_ENABLED` or `ENABLE_CONVERSATION_CLEANUP_TASK` unless the operator asked — 1.17 ships them off; flipping them deletes run history.
5. Prefer rolling recreate, not a stack bounce: `compose up -d --no-deps --force-recreate <svc>`. Recreate **api first** (Alembic). Workers log `Running migrations` for 1–2 minutes — do not kill them. Then websocket / worker / beat / web / plugin_daemon / agent_*. `plugin-daemon` tag is **independent** of api/web; bump it only when the notes say the old daemon breaks model plugins.
6. Never `compose down -v`. `compose down` (no `-v`) is a last resort; volumes stay, but you still lose in-flight runs.
7. After recreating api/web: `nginx -s reload`. Do **not** reload nginx while `api_websocket` is down (`host not found in upstream` → whole console 502).
8. Web 1.17 SSR needs `SERVER_CONSOLE_API_URL=http://api:5001` (container DNS). Leave `CONSOLE_API_URL` / `APP_API_URL` empty for the browser.
9. Verify: `/console/api/setup`, `/` (unauth 307 to signin is OK), `/socket.io/` not 308, login, provider decrypt, plugin list + `local runtime ready`, one dataset hit-test, one **published** `/v1` run (draft-only does not prove the product).

Cross major versions: do not skip (1.16 → last 1.x → 2.x). Plugins may not load.

## Version ladder 1.17.1 → 1.21.0 (facts from official release notes; field-check on your box)

Do not jump blind. Each line below is a gate you must clear **before** the next.

### 1.17.1 → 1.18.0 (Agents route workflows; run protocol v2)

| Gate | What to do |
|---|---|
| Agent images move **together** | Upgrade api, worker, **agent_backend**, and the Agent **runtime** images in one window. `/runs` now accepts composition **v2 only**; old runtimes cannot read newly saved v2 snapshots. |
| Local sandbox auth token | Supply a **non-empty high-entropy token** through the shared Compose interpolation source **before restart**. The 1.17.1 runtime image does not support the new `--require-auth-token` flag — deploy matching 1.18.0 Agent Backend + Local sandbox images. |
| `PASSWORD_PEPPER` | Keep byte-identical. No pepper configured → leave it **empty**. Setting a new pepper mid-upgrade forces a full password reset; it is not a transparent migration. |
| Legacy workflow consumers | Let in-flight runs finish, then retire old workers/resume consumers before admitting new-version traffic (new cancellation guards on the shared queue). Old Agent-specific AskHuman tool and deferred resume are **removed**; historical Agent forms no longer resume. Shared Workflow Human Input nodes remain supported. |
| Source installs | Python **3.13**, Node 24.22.1+, pnpm 12.10.1; `uv sync --project api --frozen`; `flask db upgrade`. |
| Proxy boundary | Bundled nginx now replaces `X-Forwarded-For` with the resolved client address. With an LB / Cloudflare in front, configure trusted real-IP handling there or visitors share the proxy rate-limit bucket. |
| difyctl | New CLI (OpenAPI operation catalog). Requires a **fresh sign-in**. |
| Vector store | Bundled Weaviate moves **within 1.39** (patch update from 1.17.1's 1.39.2) — no new staged ladder if you already crossed 1.17.1. External / milvus stacks unaffected. |
| Opt-in | Agent Knowledge Base (KnowledgeFS) is **off by default** in Compose — separate service + DB + signing keys + `/ready` (not `/health`). Do not enable casually. |

### 1.18.0 → 1.19.0 (nested tracing; app package v2)

| Gate | What to do |
|---|---|
| Docker Compose ≥ **2.35.0** | `docker compose version` first. Root `docker/.env` overrides only resolve correctly from 2.35.0. |
| envs split | `docker/envs/**/*.defaults` load automatically; customize via the matching local `.env` (e.g. `envs/core-services/api-worker.env`, `envs/core-services/web.env`). Legacy `shared.env` still loads **first** in 1.19 (so `api-worker.env` wins conflicts); root `docker/.env` beats both. |
| Tracing queue | New tasks default `OPS_TRACE_QUEUE=ops_trace_v2`; API, workers, Beat must agree. Custom `CELERY_QUEUES` / `--queues` lists must add it. Keep old tracing workers on `ops_trace` until every queued/active/reserved/scheduled/retry message is drained — do **not** purge the old queue. |
| App package format **v2** | All app exports now use v2 (even without Workflow Tools). Older importers may reject v2 packages — upgrade the destination before importing. v1 import and explicit YAML export remain supported. |
| plugin daemon | 0.6.14-local. |

### 1.19.0 → 1.20.0 (HITL over IM; OTel; file scanning)

| Gate | What to do |
|---|---|
| `shared.env` **no longer loaded** | Move every customization from `docker/envs/core-services/shared.env` to `api-worker.env` **before** recreating containers, or those settings silently vanish. |
| Public URLs centralize | `CONSOLE_API_URL` / `CONSOLE_WEB_URL` (and friends) now come from `envs/core-services/urls.defaults` + optional `urls.env`, shared by web/api/workers. |
| New HITL queues | Workers must consume `human_input_delivery` and `human_input_contact_sync` (default Compose worker list includes both; custom `-Q` lists must add them). |
| IM callback route | Reverse proxy must forward `/callbacks/human-input/v2/im/` → `api:5001` preserving path, raw body, and provider signature headers (bundled nginx template already does). `NEXT_PUBLIC_ENABLE_HITL_IM=true` now **default**. |
| Langfuse | Cloud retired the legacy ingestion endpoint **2026-11-16**; self-hosted v4 rejects it too. If you export traces, 1.20.0 is the floor. |
| OpenAPI on by default | `OPENAPI_ENABLED` flips to **true** — `/openapi/v1/*` (and later PATs / `difyctl`) now work out of the box. Set `false` if the box must not expose it. |
| File malware scan | `FILE_SCAN_ENABLED=false` by default; per-KB opt-in on top. Do not enable mid-upgrade. |
| plugin daemon | 0.6.15-local. |

### 1.20.0 → 1.21.0 (MCP server; fail-closed agent auth)

| Gate | What to do |
|---|---|
| **`DIFY_AGENT_API_TOKEN` required** | Protected `dify-agent` routes now **fail closed with 503** when the token is unset/blank. Set a matching non-empty secret in `DIFY_AGENT_API_TOKEN` (`agent_backend`) **and** `AGENT_BACKEND_API_TOKEN` (`api`/`worker`). Override the Compose dev fallback in production. |
| `flask export-app-messages` removed | Use `flask export-app-logs` (Console CSV, `--app-id` / `--agent-id`). For S3-backed exports add 7-day lifecycle rules on `conversation-log-exports/`, `workflow-log-exports/`, `agent-log-exports/`. |
| MySQL pinned to READ COMMITTED | `DB_TYPE=mysql` now enforces `isolation_level="READ COMMITTED"` (was REPEATABLE READ). `binlog_format` must be `ROW` (MySQL 8 default) or `MIXED` — `STATEMENT` **fails write transactions**. PostgreSQL / OceanBase unaffected. |
| Agent-v2 flag merged | `NEXT_PUBLIC_ENABLE_AGENT_V2_IN_CHATFLOW` is **removed**; Chatflow follows `NEXT_PUBLIC_ENABLE_AGENT_V2` (default **true**). Boxes that relied on the Chatflow-only `false` must disable `NEXT_PUBLIC_ENABLE_AGENT_V2` globally. |
| DB migrations | 1.20.0 → 1.21.0 adds **nine** revisions (six schema + three merge), Alembic head `f8b6e2c4a901` → `b7e4c9a21f58`, incl. a **restartable online-aware** Postgres migration (`6ef794ace1e2`, End-User Auth + connection tables with backfill). Plan a window; the step-2 dump remains your only rollback. |
| New worker queues | Generic workers also consume `dify_builder` (App Builder, off by default). External Agents run on a **separate** `worker_external_agents` service (`--profile external-agents`), not on the generic worker. |
| OAuth discovery routes | Forward `/.well-known/oauth-protected-resource` and `/.well-known/oauth-authorization-server` → `api:5001` for MCP clients hitting `/mcp/knowledge` (bundled nginx template already does). |

### Rollback across the ladder

Snapshot rules from *Rollback* above apply at every step. Extra: once 1.18+ snapshots are saved as **v2**, downgrading images below 1.18 makes those Agent runs unreadable — restore the DB dump, not just the images.

## Field-check checklist (when you first touch a live 1.21 box)

Facts for 1.18–1.21 in this tree come from the official release notes, not from a live run. Verify these in order — each is one command — and correct the skills where reality differs:

| # | Check | Expect on 1.21 | If different |
|---|---|---|---|
| 1 | `docker exec <api> printenv OPENAPI_ENABLED DIFY_AGENT_API_TOKEN` | `true`; agent token non-empty, and agent_backend matches | 503 on agent routes = token unset; fix before anything else |
| 2 | `docker compose version` | ≥ 2.35.0 | root `.env` overrides silently unreliable below it |
| 3 | `ls docker/envs/core-services/` | `shared.env` **gone** (1.20+), `api-worker.env` + `web.env` + `urls.defaults` present | leftover `shared.env` values are dead — migrate them |
| 4 | `docker exec <plugin_daemon> printenv SERVER_KEY` and compare daemon image tag | daemon `0.6.15-local` | every model provider red after upgrade = daemon chain mismatch |
| 5 | `curl -s http://<host>/console/api/app-dsl-version` | re-read the actual `version` value; do not assume `0.7.0` carried over from 1.17 | update the DSL pin in apps-and-workflows with the observed value |
| 6 | `GET /console/api/account/profile` **without** `X-CSRF-Token` | still 401 (CSRF-on-GET carried forward) | if it passes, delete the GET-needs-CSRF rule everywhere |
| 7 | Export one app from Studio | `.ifpkg` **v2** format | note the console import route that accepted it |
| 8 | `flask export-app-logs --app-id <id>` (or Console Logs → export CSV) | CSV, async job, 7-day retention | old `export-app-messages` is gone in 1.21 |
| 9 | `POST /openapi/v1/mcp` with a PAT from the Account page | MCP handshake works | note the exact auth header the PAT uses; record it in api-catalog |
| 10 | MySQL (if `DB_TYPE=mysql`): `SHOW VARIABLES LIKE 'binlog_format';` | `ROW` (or MIXED) | `STATEMENT` fails write transactions under READ COMMITTED |

Every row that disagrees is a **release-notes vs reality** delta — file it in this repo's issues and patch the skill, so the next operator inherits verified facts, not distilled notes.

## Rollback

If Alembic already ran, swapping images back is **not** enough.

1. `compose stop` api/websocket/worker/beat/web/plugin_daemon/agent_* (not `down -v`).
2. `dropdb` / `createdb` `dify` and `dify_plugin`, `pg_restore` both dumps.
3. Restore the old compose + `.env`.
4. `up -d --no-deps` those app containers on the **old** image ids.
5. `nginx -s reload`.

Mixing new images with an old schema (or the reverse) breaks the console.
