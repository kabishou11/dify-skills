# Dify Operating Skills

**Battle-tested operating knowledge for self-hosted Dify, distilled into 15 agent skills that never guess a route.**

English · [简体中文](README.zh-CN.md)

[![Dify](https://img.shields.io/badge/Dify-1.21.0-1C64F2)](https://github.com/langgenius/dify)
[![Release](https://img.shields.io/github/v/release/kabishou11/dify-skills?include_prereleases)](https://github.com/kabishou11/dify-skills/releases)
[![Skills](https://img.shields.io/badge/Skills-15-111)](skills/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Agent Skills](https://img.shields.io/badge/Agent_Skills-SKILL.md-111)](https://agentskills.io)

Maintainer: [kabishou11](https://github.com/kabishou11) (Zhu Lei)

---

## Why this exists

Every team that self-hosts [Dify](https://github.com/langgenius/dify) relearns the same lessons the hard way: the password is Base64, GET needs a CSRF token, the canvas runs Socket.IO, plugins are judged by `local runtime ready`, an upgraded plugin daemon has its own version chain, and "just re-import the DSL" quietly kills your API keys and test history.

This repository turns those lessons — plus the full 1.17.1 → 1.21.0 evolution — into **15 [Agent Skills](https://agentskills.io)** (`SKILL.md`). They are runbooks for coding agents: real HTTP verbs, real payloads, real env knobs, real failure modes, sourced from production field runs on 1.16/1.17 boxes and the official 1.18–1.21 release notes. The assistant follows the runbook and **does not invent routes**.

They are **not** a substitute for in-app [workspace Skills](https://docs.dify.ai/en/self-host/use-dify/build/skills) — though the same folders import straight into the console (see [Import into Dify](#import-into-dify)).

**This tree targets Dify Community 1.21.0.** [`v1.21.0`](https://github.com/kabishou11/dify-skills/releases/tag/v1.21.0) is the frozen release. `main` keeps tracking the latest Dify.

### What the 1.21 generation covers

The 1.18 → 1.21 wave changed how Dify is operated, and the skills absorbed all of it:

| New in Dify | Where it lives here |
| --- | --- |
| **Dify MCP server** (`POST /openapi/v1/mcp`) + `/mcp/knowledge` + OAuth discovery | api-catalog · service-api |
| **Personal access tokens** + full PAT-managed lifecycle APIs | console-api · api-catalog · service-api |
| **`difyctl`** — apps, env, publish, and six Skill commands from the CLI | workspace-extras · api-catalog |
| **New HITL** — approvals over Slack / Feishu / Teams / DingTalk / WeCom | apps-and-workflows · compose-and-config |
| **Agent v2 everywhere** — Output Routes, Chatflow agents, per-tool call caps, tags, reasoning steps | agents-and-tools · apps-and-workflows |
| **Agent Knowledge Base (KnowledgeFS)** and **External Agents (A2A/BYOA)** | agents-and-tools |
| **`.ifpkg` portable app packages** (format v2) | apps-and-workflows |
| **CSV log export** (`flask export-app-logs`) with async jobs + S3 lifecycle | workspace-extras |
| **Knowledge-file malware scanning** (Cloudmersive / Scanii / OPSWAT / custom) | knowledge-bases |
| **Fail-closed agent auth**, MySQL `READ COMMITTED`, nine migrations | backup-and-upgrade ladder |
| env layering rebuilt (`defaults` + local `.env`, `shared.env` removed) | compose-and-config |
| Dify App Builder (Alpha) | apps-and-workflows |

Plus the standing arsenal: the **upgrade ladder 1.17.1 → 1.21.0** with per-hop gates and rollback rules, the knob-by-knob compose/`.env`/nginx tuning tables, the delete-and-reimport red line, SSRF/intranet allowlists, offline plugin installs with a local PyPI, and a symptom-first troubleshooting matrix that now spans five Dify minor lines.

## Problem map

On a self-hosted Dify, failures usually come from the URL prefix, auth, compose injection, canvas DSL, or the Service API `user` scope. The button you clicked is rarely the cause.

| Symptom | Why | Skill |
| --- | --- | --- |
| Login returns `401 Invalid encrypted data` | The password must be **Base64**, not RSA or plaintext | [dify-console-api](skills/dify-console-api/SKILL.md) |
| `401 CSRF`, or it fails again after an hour | The session cookie is missing `X-CSRF-Token` (**GET needs it too**), or the session has expired | [dify-console-api](skills/dify-console-api/SKILL.md) |
| The home page returns 307 | An unauthenticated visit redirects to `/signin`. The install is not broken | [dify-console-api](skills/dify-console-api/SKILL.md) |
| Web SSR: "Server console API URL is not configured" | `web` is missing `SERVER_CONSOLE_API_URL=http://api:5001` | [dify-compose-and-config](skills/dify-compose-and-config/SKILL.md) |
| nginx 502 `host not found in upstream api_websocket` | nginx was reloaded while the websocket service was stopped | [dify-troubleshooting](skills/dify-troubleshooting/SKILL.md) |
| `GET /apps` is missing an Agent | Agent Studio is `GET /agent` | [dify-console-api](skills/dify-console-api/SKILL.md) |
| The canvas changed, but the demo still runs the old graph | `/v1` runs the **published** graph | [dify-apps-and-workflows](skills/dify-apps-and-workflows/SKILL.md) |
| Every "new version" ships with a vanished API key and empty test logs | Someone deleted and re-imported the app — `imports` mints a new `app_id`; keys/site/logs/triggers die with the old id. Sync drafts **in place** | [dify-apps-and-workflows](skills/dify-apps-and-workflows/SKILL.md) |
| `.env` changed, but the container does not show it | The running process is what counts. Customized compose often **lists** `environment:` or bind-mounts nginx and squid | [dify-compose-and-config](skills/dify-compose-and-config/SKILL.md) |
| `.env` changed and even `up -d` didn't help — values silently reset on 1.20+ | `envs/core-services/shared.env` is no longer loaded; migrate to `api-worker.env` | [dify-compose-and-config](skills/dify-compose-and-config/SKILL.md) |
| Env edits ignored after `docker compose restart` | Since 1.19 a plain restart does not reload env files — recreate | [dify-compose-and-config](skills/dify-compose-and-config/SKILL.md) |
| A long workflow is killed at 6 minutes | `GUNICORN_TIMEOUT` is still **360**, or nginx is still 3600s | [dify-compose-and-config](skills/dify-compose-and-config/SKILL.md) |
| Celery saturates the CPU and models slow down | `CELERY_AUTO_SCALE` was not given `MAX_WORKERS`, so it scaled to nproc | [dify-compose-and-config](skills/dify-compose-and-config/SKILL.md) |
| PDF upload returns 413 | nginx `client_max_body_size` is smaller than Dify `UPLOAD_*` | [dify-compose-and-config](skills/dify-compose-and-config/SKILL.md) |
| The canvas stays on 「同步数据中」 (syncing data) | The canvas uses Socket.IO `/socket.io/`. `NEXT_PUBLIC_SOCKET_URL` must be reachable from the browser | [dify-troubleshooting](skills/dify-troubleshooting/SKILL.md) |
| `POST .../workflows/draft` returns 400 `environment_variables extra_forbidden` | Since 1.17, graph sync no longer accepts a top-level env list | [dify-apps-and-workflows](skills/dify-apps-and-workflows/SKILL.md) |
| React error #130 | A DSL node is missing the top-level `type: "custom"` | [dify-apps-and-workflows](skills/dify-apps-and-workflows/SKILL.md) |
| `Invalid upload file` | The `/v1` upload and the run must use the same API key and the same stable `user` | [dify-service-api](skills/dify-service-api/SKILL.md) |
| External knowledge returns 404, or every hit is filtered out | The RAGFlow endpoint must include `/dify`. That path has no rerank, so turn the score threshold off | [dify-knowledge-bases](skills/dify-knowledge-bases/SKILL.md) |
| Plugin uv exits with `exit status 1` | The container has no outbound network. Use a host `.difypkg` and a local PEP 503 index | [dify-plugin-install](skills/dify-plugin-install/SKILL.md) |
| Every model provider goes red right after a Dify upgrade | The plugin daemon has its own version chain (1.17.x `0.6.10-local` → 1.21 `0.6.15-local`) | [dify-plugin-install](skills/dify-plugin-install/SKILL.md) |
| A tool returns `Unknown error` | `tool_name` must be the OpenAPI `operationId`, not the display name | [dify-agents-and-tools](skills/dify-agents-and-tools/SKILL.md) |
| Webhook 404, or the schedule never runs | The public path is `/triggers/webhook/{id}`. Schedules depend on the worker_beat poller | [dify-apps-and-workflows](skills/dify-apps-and-workflows/SKILL.md) |
| Agent runs / Studio answer **503** after upgrading to 1.21 | `DIFY_AGENT_API_TOKEN` auth now **fails closed** — set matching non-empty tokens | [dify-backup-and-upgrade](skills/dify-backup-and-upgrade/SKILL.md) · [dify-troubleshooting](skills/dify-troubleshooting/SKILL.md) |
| Langfuse traces stopped after 2026-11-16 | Cloud retired the legacy ingestion endpoint; self-hosted v4 rejects it. 1.20.0 is the floor | [dify-troubleshooting](skills/dify-troubleshooting/SKILL.md) |
| An `.ifpkg` import is rejected by the destination | Package format **v2** since 1.19 — upgrade the destination first | [dify-apps-and-workflows](skills/dify-apps-and-workflows/SKILL.md) |
| IM approval cards never arrive | Reverse proxy must forward `/callbacks/human-input/v2/im/` → `api:5001`, and `TRIGGER_URL` must be public | [dify-apps-and-workflows](skills/dify-apps-and-workflows/SKILL.md) |
| MySQL write transactions fail on 1.21 | Isolation pinned to `READ COMMITTED`; needs `binlog_format=ROW` | [dify-backup-and-upgrade](skills/dify-backup-and-upgrade/SKILL.md) |
| `/rbac` or `/billing` returns 403 | Community edition feature gates. CSRF is not the problem | [dify-development](skills/dify-development/SKILL.md) |
| Intranet HTTP or RAGFlow returns 502 | Squid SSRF. Add the intranet host to `NO_PROXY`. `SSRF_PROXY_ALLOW_PRIVATE_IPS` is a CIDR list, not `true` | [dify-intranet](skills/dify-intranet/SKILL.md) |
| A code node is killed at 15 seconds | The limit is `SANDBOX_WORKER_TIMEOUT`, not "sleep ≤ 2s" | [dify-apps-and-workflows](skills/dify-apps-and-workflows/SKILL.md) |
| Knowledge-base hit-testing returns nothing | External knowledge needs `/dify`. Rerank needs four fields. Turn `score_threshold` off | [dify-knowledge-bases](skills/dify-knowledge-bases/SKILL.md) |

## Import into Dify

To put a checklist inside a Dify Agent, zip each `skills/<name>/` so that **`SKILL.md` is at the archive root**. On the Dify **Skills** page, **Import** a `.zip` or `.skill` (default 50 MB, `UPLOAD_SKILL_FILE_SIZE_LIMIT`). The import lands as a **draft**. Review it, then Publish. Do not upload a local copy that contains a password or `SECRET_KEY`. A Dify Agent still needs HTTP or code tools to run these runbooks. On 1.19+ you can also drive this via `difyctl import skill --files <dir>` + `difyctl publish skill` (import never auto-publishes).

Default four packages, in [`dist/`](dist/) and attached to the release:

| Package | Why import it |
| --- | --- |
| `dist/dify-troubleshooting.zip` | When it hangs, triage by symptom first |
| `dist/dify-compose-and-config.zip` | compose / `.env` / nginx knobs, 1.18–1.21 included |
| `dist/dify-plugin-install.zip` | Marketplace, offline `.difypkg`, uv, daemon version chain |
| `dist/dify-console-api.zip` | Login, CSRF, PATs, and console routes |

```bash
python3 scripts/package-dify-workspace.py          # default four → dist/*.zip
python3 scripts/package-dify-workspace.py --all
python3 scripts/package-dify-workspace.py --format skill
# manual: ( cd skills/dify-troubleshooting && zip -r ../../dist/dify-troubleshooting.zip SKILL.md )
```

## Install

Copy `skills/dify-*` into a directory that your assistant reads as [Agent Skills](https://agentskills.io). To load them in a **Dify workspace**, use [Import into Dify](#import-into-dify). Do not copy this whole repository into the console.

```bash
git clone https://github.com/kabishou11/dify-skills.git
cd dify-skills

./scripts/install.sh user       # ~/.agents/skills
./scripts/install.sh project    # ./.agents/skills   (run from the target repo)
./scripts/install.sh --dest /your/skills/dir
```

An existing directory with the same name is replaced. Files in this repository are not modified.

After installing, try `/dify-development` once. If the skill does not appear, restart the assistant.

## How to use

1. **Route first.** For any Dify task, start with `/dify-development`. Do not let the model guess a URL.
2. **Keep instance facts in the conversation, not in the skill.** Examples: `DIFY=http://127.0.0.1`, the admin email, and the compose directory. Passwords, `SECRET_KEY`, and API keys stay in local secrets.
3. **Use the HTTP written in the skill.** Console calls use a cookie plus `X-CSRF-Token` (GET needs it too). Published calls use `Authorization: Bearer`. Automation can use a PAT against `/openapi/v1`.
4. **Do one thing at a time.** Login, then model, plugin, knowledge base, app, publish, and `/v1`. Editing the canvas does not make the product usable.

```text
/dify-development
My Dify is at http://127.0.0.1 and the admin email is admin@example.com.
Log in, confirm setup is finished, then list the apps.
```

Natural language works as well. A matching `description` loads the skill. Examples: upgrade 1.17 to 1.21 → backup-and-upgrade ladder; approvals in Feishu → apps-and-workflows New HITL; agent 503 after upgrade → troubleshooting.

```mermaid
flowchart LR
  Q["your task"] --> R["dify-development"]
  R --> C["console-api"]
  R --> P["plugin-install"]
  R --> A["apps-and-workflows"]
  R --> K["knowledge-bases"]
  R --> M["model-providers"]
  R --> G["agents-and-tools"]
  R --> S["service-api"]
  R --> T["troubleshooting"]
  R --> B["backup-and-upgrade"]
  R --> CFG["compose-and-config"]
  R --> I["intranet"]
```

## Skills catalog

The slash name is the directory name.

| Skill | What it covers |
| --- | --- |
| [dify-development](skills/dify-development/SKILL.md) | Entry point for any Dify task: routing, hard rules 1.17→1.21, new-box order, and which skill to open next |
| [dify-api-catalog](skills/dify-api-catalog/SKILL.md) | Which prefix and which auth: `/console/api`, `/v1`, `/api`, `/openapi/v1`, MCP app/server/knowledge, PATs, inner |
| [dify-console-api](skills/dify-console-api/SKILL.md) | Base64 login, cookies, `X-CSRF-Token`, PATs, and the common console routes |
| [dify-plugin-install](skills/dify-plugin-install/SKILL.md) | Marketplace and offline `.difypkg`, a local PyPI, uv failures, runtime ready, daemon version chain |
| [dify-plugin-development](skills/dify-plugin-development/SKILL.md) | Packaging and debugging your own tool, model, agent-strategy, or endpoint plugin |
| [dify-apps-and-workflows](skills/dify-apps-and-workflows/SKILL.md) | Canvas, DSL, draft plus hash, triggers, `.ifpkg` packages, Output Routes, New HITL, App Builder, sandbox |
| [dify-knowledge-bases](skills/dify-knowledge-bases/SKILL.md) | Chunks, metadata, hit-testing, malware scanning, external RAGFlow at `/dify` |
| [dify-model-providers](skills/dify-model-providers/SKILL.md) | LLM, embedding, rerank, and ASR, including OpenAI-compatible providers |
| [dify-agents-and-tools](skills/dify-agents-and-tools/SKILL.md) | Agents, Agent v2 evolution, OpenAPI `operationId`, workflow-as-tool, KnowledgeFS, A2A |
| [dify-workspace-extras](skills/dify-workspace-extras/SKILL.md) | Workspace Skills, `difyctl`, Agent Studio, logs/statistics, CSV export, MCP, members |
| [dify-service-api](skills/dify-service-api/SKILL.md) | Published `/v1`, file objects, the `user` scope, and the Dify MCP server |
| [dify-intranet](skills/dify-intranet/SKILL.md) | `NO_PROXY`, SSRF, Marketplace off, air-gapped allowlists, what breaks without an exposed origin |
| [dify-troubleshooting](skills/dify-troubleshooting/SKILL.md) | Symptom-first debug: CSRF, uv, 413, SSRF, Socket.IO, plus the 1.18→1.21 symptom matrix |
| [dify-backup-and-upgrade](skills/dify-backup-and-upgrade/SKILL.md) | Two Postgres databases, one shared `SECRET_KEY`, rolling upgrades, and the 1.17.1→1.21.0 ladder |
| [dify-compose-and-config](skills/dify-compose-and-config/SKILL.md) | compose, `.env` layering per Dify line, nginx knobs, timeouts, workers, queues by line |

```
dify-skills/
├── skills/dify-*/SKILL.md
├── dist/                          # Import zips (SKILL.md at zip root)
├── scripts/install.sh             # user | project | --dest
├── scripts/package-dify-workspace.py
├── scripts/check-skills.py
├── VERSION
├── CHANGELOG.md
├── README.md
└── README.zh-CN.md
```

HTTP map:

```mermaid
flowchart LR
  subgraph Browser
    UI["Web UI"]
  end
  subgraph Nginx["nginx :80"]
    C["/console/api Cookie+CSRF"]
    V["/v1 Bearer"]
    W["/api WebApp"]
    O["/openapi/v1 PAT · /openapi/v1/mcp"]
    H["/callbacks/human-input/v2/im/"]
    IO["/socket.io/"]
  end
  UI --> C
  UI --> IO
  Caller["backend / CI / MCP client"] --> V
  Caller --> W
  Caller --> O
  IM["Slack / Feishu / Teams / DingTalk / WeCom"] --> H
```

## Versioning

| Where | Meaning |
| --- | --- |
| [`VERSION`](VERSION) | Dify version this tree targets, and whether that line is frozen |
| `main` | Tracks the latest Dify. Still changing. |
| Pre-release `dify-<ver>-skills-preview` | Import zips. Not a freeze. |
| Release `vX.Y.Z` | Frozen snapshot for Dify `X.Y.Z`. The current frozen release is `v1.21.0` for Dify 1.21.0. |

Version numbers follow Dify, not SemVer of this repository. A stable Release is cut only when a Dify line is frozen, and the tag equals that Dify version. `v1.21.0` is the frozen release for Dify 1.21.0. `main` keeps tracking the latest Dify. Do not treat `main` as a published contract. A pre-release such as `dify-<ver>-skills-preview` is an import zip, not a freeze. Facts are checked against `api/controllers` and the official release notes. The community edition follows the official environment variables and does not present itself as Enterprise.

**Provenance.** 1.16/1.17 facts were field-tested on production boxes (see the dated entries in [CHANGELOG](CHANGELOG.md)). 1.18–1.21 facts are distilled from the official release notes of those versions and marked as such in the skills; re-verify on your own box before mass automation.

## Contributing

Open an [issue](https://github.com/kabishou11/dify-skills/issues) first, then a PR. HTTP, compose, and `.env` facts must be checked on the target machine. Do not guess routes. Field-test, then generalize: secrets, intranet hostnames, and business UUIDs do not belong in git. Run `python3 scripts/check-skills.py`. If you change one of the four skills that import by default, also run `python3 scripts/package-dify-workspace.py`. Details: [CONTRIBUTING](CONTRIBUTING.md).

Hard rules: do not invent routes; keep `/console/api` and `/v1` apart; passwords are Base64; judge a plugin by **runtime ready**; prefer intranet-capable tools; do not set `DEPLOYMENT_EDITION=ENTERPRISE`; never delete-and-reimport to ship a version.

## Security

Do not put any of the following into a skill, an issue, or a screenshot: the admin password, `SECRET_KEY`, an app or dataset API key, a personal access token, an intranet IP, a business UUID, or a chat-share token. Keep those values in secrets or environment variables on the deployment machine. Tell the assistant only the **variable names**.

## Acknowledgements

- **[Dify](https://github.com/langgenius/dify)** / [LangGenius](https://github.com/langgenius) — open-source LLM application platform. This repository is a community set of operating skills. It is not official documentation, and it does not speak for the Dify team.
- **[Agent Skills](https://agentskills.io)** — the open `SKILL.md` specification.
- Operators who hit CSRF, compose injection, Socket.IO, file ACL, offline packs, agent tokens, and IM callbacks on real machines.

Dify is a trademark of LangGenius. MIT license: [LICENSE](LICENSE).
