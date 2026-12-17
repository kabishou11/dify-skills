# Changelog

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Version numbers match **Dify**, not SemVer of this repo.

A frozen GitHub Release (`vX.Y.Z`) is cut only when a Dify line is frozen, and the tag equals that Dify version. `v1.17.1` is the frozen release for Dify Community 1.17.1. `main` keeps tracking the latest Dify. A **pre-release** may attach importable zips; that is not a freeze.

## [Unreleased]

## 2026-12-17 — 第三、四轮：可发现性与实机核销闭环（main）

- **GitHub 元数据**：仓库设置 12 个 topics（dify / agent-skills / claude-skills / claude-code / runbook / self-hosted / llmops / rag / devops / skills / sre / ops）；description 升级为卖点句。dist 目录恢复「默认四包」惯例（`--all`/`--format skill` 产物验证通过后清出）。
- **backup-and-upgrade 新增 Field-check checklist**：10 条命令级的实机核销清单（agent token 503、Compose≥2.35、envs 分层落地、daemon 0.6.15、DSL 版本实值、CSRF-on-GET 是否延续、`.ifpkg` v2、export-app-logs、PAT 的 MCP 握手、MySQL binlog）——把「1.18–1.21 事实来自 Release Notes 未经实机回归」升级为「带着清单上机核销，差异回灌本仓库」。skills 的可信度闭环就此补上。

## 2026-12-17 — 第二轮：升级阶梯逐条复核 + 链接/脚本体检（main）

- **backup-and-upgrade**: 1.18 阶梯补「Weaviate 在 1.39 内做补丁级更新」（从 1.17.1 已跨 1.39 的栈无需再走阶梯，外部/milvus 不受影响）——逐条对照四份官方 Release Notes 复核全表后发现的唯一漏项。
- **跨 skill 口径抽查**：`NEXT_PUBLIC_ENABLE_AGENT_V2` 演进、`DIFY_AGENT_API_TOKEN`、`ops_trace_v2`、daemon `0.6.15-local` 四组事实在多文件间口径统一，无矛盾。
- **README 双语**：全部内部锚点有效；两个 mermaid 图 subgraph/end 配对与箭头语法粗检通过。
- **install.sh 体检**：`rm -rf` 仅限用户指定 dest 下的同名 skill 目录，参数校验与幂等性健康，不动。

## 2026-12-17 — v1.21.0 后第一轮质量打磨（main，不切 tag）

- **api-catalog**: 补回 `ENABLE_OAUTH_BEARER`（1.17–1.19 OAuth bearer 客户端还需它，1.20+ 行为待现场核——此前改写时信息丢失）；OpenAPI 段落补 1.18 官方命令 **`difyctl install skills <dir>`**（给构建 Dify 应用的 agent 装内置技能集）。
- **apps-and-workflows**: draft 同步 payload 表述从「1.17 payload is」改为「Since 1.17」——消除 1.21 语境下"payload 只属于 1.17"的歧义；其余缝合处人工复读未发现新旧矛盾。
- **check-skills.py**: 把人工审计固化为四条自动规则——① dist zip 必须与源 `SKILL.md` 字节一致（stale zip = 忘重打包，FAIL 时提示重跑 package 脚本）② `sand-workflow:dify-*` 交叉引用必须指向真实存在的 skill ③ TODO/FIXME 残留 ④ README 徽章版本必须等于 `VERSION` 钉住的 Dify 版本。stale-zip 拦截已实测（篡改 → FAIL → 重打包 → OK）。

## [1.21.0] - 2026-12-17

Frozen release, pinned to Dify Community 1.21.0. Sources for this pass are the **official 1.18.0 / 1.19.0 / 1.20.0 / 1.21.0 release notes** (2026-10-23 … 2026-12-11); the 1.16/1.17 field-tested material below remains and is marked where its line ends. Not yet re-validated on a live 1.21 box — field-verify before mass-automating against a production instance.

- **backup-and-upgrade**: new **version ladder 1.17.1 → 1.21.0** — per-hop gates: 1.18 agent images move together (run protocol v2, sandbox auth token, `PASSWORD_PEPPER` frozen, Python 3.13, X-Forwarded-For boundary, KnowledgeFS opt-in), 1.19 Compose ≥ 2.35 + envs defaults split + `OPS_TRACE_QUEUE=ops_trace_v2` rolling transition + app package v2, 1.20 `shared.env` dead + urls.defaults + HITL queues + Langfuse legacy endpoint retired + `OPENAPI_ENABLED` flip, 1.21 `DIFY_AGENT_API_TOKEN` fail-closed 503 + `export-app-logs` CSV + MySQL READ COMMITTED + nine migrations (`f8b6e2c4a901`→`b7e4c9a21f58`) + Agent-v2 flag merge + OAuth discovery routes. Rollback note: v2 snapshots are unreadable below 1.18 — restore the dump, not just images.
- **compose-and-config**: "How values actually land" rewritten per line (1.17 env_file / 1.19 defaults+local .env / 1.20 shared.env removed, urls.env); `restart` does not reload envs since 1.19. New **knob table 1.18→1.21** (agent tokens, OpenAPI/MCP + rate limit + file transfer, HITL timeout/transport, file scan suite, `DATASET_DESCRIPTION_MAX_LENGTH`, Agent-v2 flag, stub channel mode, broker socket timeout, external agents, App Builder, end-user auth, removed keys) and **worker-queue matrix by line** (schedule_*, human_input_*, ops_trace_v2, dify_builder, external_agents profile). Troubleshooting rows: agent 503, shared.env reset, restart-vs-up, IM callback 502.
- **api-catalog**: prefixes now include **PAT**-based `/openapi/v1` (on by default since 1.20), **Dify MCP server** `POST /openapi/v1/mcp`, **`/mcp/knowledge`** with `/.well-known/oauth-*` discovery, HITL `/callbacks/human-input/v2/im/`; trigger paths corrected to `/triggers/webhook/{id}`; difyctl expansion (1.18 app ops, 1.19 six Skill commands, 1.21 PAT-managed lifecycle).
- **apps-and-workflows**: new sections — **`.ifpkg` portable app packages** (v2 since 1.19; YAML export lacks Workflow Tool deps; cross-instance only, red line still applies), **Agent-driven branching & nesting** (Output Routes + `switch`, child-graph drilldown, 1.21 external-trace hierarchy, Continue-agent-session, per-tool call cap, tags, reasoning steps), **Human Input over IM** (channels, Contacts, 7-day global timeout, WEBHOOK transport + reverse-proxy route + queues, opt-in migration), **Dify App Builder** (Alpha, off). Target line bumped to 1.21 with re-verify caveat.
- **agents-and-tools**: new **Agent v2 (1.18→1.21 evolution)**, **Agent Knowledge Base / KnowledgeFS** (opt-in, `/ready`, amd64, signing keys), **External Agents BYOA/A2A** (dedicated `worker_external_agents` profile). 1.17 tool-calling caution re-scoped as historical/unverified-on-1.21.
- **knowledge-bases**: new **upload security & sources** — `FILE_SCAN_ENABLED` + Integrations → File Security Scan (Cloudmersive/Scanii/OPSWAT/custom, per-KB opt-in, block-by-default fallbacks, 24h clean-verdict TTL), GitHub source tree picker, external-KB metadata, 400-char descriptions; Agent KB pointed to its own stack.
- **workspace-extras**: **`difyctl` Skill automation** table (get/describe/version/export/import/publish; import is destructive and never auto-publishes), **CSV log export** (Console filters, async + 7-day retention, `flask export-app-logs`, S3 lifecycle prefixes), 1.21 surfaces (Invited rows/seats, unpublished filter, end-user auth flags, localized emails).
- **service-api**: surface table gains PAT + Dify MCP server rows; MCP-native automation paragraph (poll/cancel long runs, file transfer in/out).
- **console-api**: PAT guidance (Account page, scoping, expiry, revoke, `/openapi/v1` not `/console/api`).
- **plugin-install**: daemon chain per release (1.17.x `0.6.10-local` → 1.19 `0.6.14-local` → 1.20/1.21 `0.6.15-local`) + 1.21 upgrade-check concurrency cap (20).
- **intranet**: 1.19+ env layering note; intranet reality check for IM callbacks + MCP discovery (need an exposed origin); `OPENAPI_ENABLED=true` default to close explicitly if unwanted.
- **troubleshooting**: new **1.18→1.21 symptom matrix** (14 rows: agent 503 token, v2 snapshots, MySQL binlog, Langfuse endpoint, trace queue drift, v2 package import, shared.env vanish, restart-vs-up, Compose 2.35, IM callbacks, MCP OAuth routes, broker hang, removed export CLI, stale daemon).
- **development**: routing table + hard rules extended for the ladder (coordinated agent upgrades, env layering, default flips, fail-closed token, v2 packages).
- **VERSION**: `dify: 1.21.0`, `status: frozen`, `release: v1.21.0`; README badges and catalog copy updated.

## [1.17.1] - 2026-10-17

First frozen release, pinned to Dify Community 1.17.1. It includes all entries listed below (2026-09-06 through 2026-09-11, and the 1.17.0 working notes).

- README is now English-first, with Chinese in `README.zh-CN.md`.
- Badges fixed: Dify 1.17.1, and a live release badge.
- `VERSION` is frozen (`status: frozen`, `release: v1.17.1`).
- Four import zips are attached: `dify-troubleshooting`, `dify-compose-and-config`, `dify-plugin-install`, `dify-console-api`.

## 2026-09-11 — 跟进 Dify 1.17.1（补丁核销 + 行为变化）

- **development**: 第 15 条改为「Through 1.17.1」——1.17.1 实修 Human Input 进 Loop/Iteration、Service API >100 行分页截断、MCP provider DELETE 422；Skill zip/blob 上传（仅修了 Windows-CRLF 包导入）、FastMCP OAuth、QA answer PATCH、Agent Studio 工具调用**仍开**。第 17 条 MTP 口径改为「由宿主唯一 LLM 启动脚本统一开关」。
- **agents-and-tools**: Human Input 进 Loop 警示改为已修（仍要 fail-branch）；Agent Studio 工具调用警示保留。
- **workspace-extras**: 新增 1.17.1 行为变化——**Agent run 保留期默认 3 天→2 小时**（`agent/logs` 空先怀疑保留期，长审计需求设 `DIFY_AGENT_RUN_RETENTION_SECONDS`）。
- **service-api**: workflows/logs 段补 1.17.1 分页修复说明。
- **knowledge-bases**: QA answer 清空警示保留，但口径精确到「1.17.1 只修了 attachment_ids 省略时的附件清空，answer 清空未列修复」。
- **backup-and-upgrade**: 升级第 1 步补 1.17.1 要点——内置 Weaviate 1.27→1.39.2 分阶梯（仅 bundled-weaviate 受影响）、三个自动迁移含**不可逆** `5578e028b2f3a`（dump 是唯一退路）、plugin-daemon 1.17.x 不动（0.6.10-local）。
- **VERSION**: 钉 `dify: 1.17.1`，preview 名同步。

## 2026-09-07 — 发新版本禁止 delete-and-reimport（保住 api-key / test 记录）

- **apps-and-workflows**: 新增红线「NEVER delete-and-reimport to ship a new version」+ Publish checklist 第 8 项。`POST /apps/imports` 每次生成全新 `app_id`，而 Service API key、WebApp site、会话/运行日志（test 记录）、trigger 行都绑在旧 id 上——重导入即整体失联，表现为「每次发新版本 apikey 消失、test 记录没了」。正确做法是**同一 id 原地 draft 同步 + publish**；`ensure_app_key` 类 helper 必须先 GET 复用已有 key，不能重建。
- **service-api**: key 绑定的是 `app_id` 不是 DSL；交叉引用上述红线。
- **完善（同日）**：
  - **troubleshooting**: 症状矩阵补「Service API key 消失 / 运行与 test 记录丢失」行——指向 delete-and-reimport 根因与原地同步修法（症状排查的第一入口）。
  - **console-api**: 端点表 Apps 行加警示（`DELETE /apps/{id}` / `POST /apps/imports` 的失联后果）。
  - **development**: 路由分流「Import vs edit」补红线指引，避免分流时误选 imports 发版。
  - **apps-and-workflows**: 「Bindings when moving DSL between instances」补注——跨实例导入是合法的新 app 场景（新 id、新 key、空日志），红线只管**同实例发版**，两条边界划清。

## 2026-09-06 — contract-tools 插件实战回灌（zhulei/contract-tools 0.1.4）

- **plugin-development**: 守护端 schema 校验细则（label/human_description 必须双语、含冒号值加引号、图标必须在 _assets、find|zip 打包防目录条目、manifest 需 runner/minimum_dify_version）；`model-selector` 复用 Dify 已配置模型实现插件零密钥（多模态消息构造示例）；File.blob 相对 `/files/` URL 修补；同 id 版本切换需卸载重装；PyMuPDF 中文渲染损坏 → pypdfium2。
- **plugin-install**: 上传字段名为 `pkg`；uninstall 端点与同 id 升级切换（symptom: 版本升级不生效）；plugin_daemon 重启窗口 `no available node`。
- **model-providers**: openai_api_compatible 能力标志陷阱（`document_support=support` 会发送 file 类型消息，多数网关 400 Invalid value: file）；`PUT models/credentials` 必须回传完整 api_key（GET 脱敏）。
- **troubleshooting**: 新增四条症状矩阵（渲染乱码/重启窗口/画布清单为空/版本不生效）。

## 1.17.0 working notes (pre-release dify-1.17.0-skills-preview)

Working notes from `main` before the freeze. No frozen `v1.17.0` Release was cut. Preview zips were published as `dify-1.17.0-skills-preview`.

### Added
- Dify 1.17 workspace Import packages: `scripts/package-dify-workspace.py` zips `skills/<name>/` with `SKILL.md` at the archive root into `dist/*.zip` (default: troubleshooting, compose-and-config, plugin-install, console-api).
- README: these are Agent Skills (`SKILL.md`) for operating self-hosted Dify Community 1.17 — not a substitute for in-app workspace Skills, but folders can be imported as drafts on the Skills page.

### Added (2026-09-01 field run, dify-server-01)
- **Files URL split**: `FILES_URL` = browser origin, `INTERNAL_FILES_URL` = container origin; browser downloads of tool files and plugin-fetching of Dify files are separate audiences (compose-and-config).
- **DSL proven facts 0.7.0**: `document-extractor` node name, unicode if-else operators, tool-parameter split by schema `form` (llm→`tool_parameters`, form→`tool_configurations`), `error_strategy` enum only `fail-branch|default-value`, SSE `draft/run`, KB `result` as JSON string, code-node chained JSON repair for LLM garbage (unescaped quotes, duplicated bare keys).
- **Knowledge-base 1.17 creation path**: `hierarchical_model` + `process_rule.mode: hierarchical` + `segmentation`/`subchunk_segmentation`; upload via `data_source`; node-level `multiple_retrieval_config.weights` must be rewritten on copy (empty results otherwise).
- **Model provider**: OpenAI-compatible per-model credential flow (`models/credentials` → `current_credential_id` → `models`), core-name vs display-name in default-model; plugin-level `add` needs `type: api-key`, key name from plugin yaml.
- **Plugin local patch pattern**: cwd source patches survive until the next upgrade; PaddleOCR VL refuses `outputFormats` (422). OCR fallback graph (default-value extractor → if-else text-layer threshold → OCR → clean LaTeX/img → merge).
- New-box **platform** tune (not custom tools): `dify-development` section 「新环境：Dify 平台基础配置」 plus compose-and-config tables (knob / clone-like example / recommend / why / recreate vs reload) covering workers/Celery/beat, timeout stack, uploads/413, workflow caps, sandbox, SSRF/NO_PROXY, Postgres/Redis, login/mail/marketplace, json-file logs, reverse-proxy URLs, and OpenAI-compatible wiring.
- Triggers (schedule/webhook/plugin), public `/triggers/webhook/{id}` (not `/webhook/{id}`), plugin Endpoint vs trigger, code-node sandbox timeouts.
- Agent Studio runtime (sandbox files, build-draft, snapshot timeout). Dataset metadata, child chunks, hit-test. Workflow/conversation logs and stats.
- `dify-compose-and-config`: 1.17 `.env` / `docker/envs` injection, workers, timeout stack, dual-plane workflow caps, nginx recreate vs reload, postgres/redis, mail, community login gates.
- README rewritten: problem map, mermaid diagrams, per-skill usage, Agent Skills install paths, maintainer contact.
- `scripts/install.sh` copies `skills/dify-*` into a target skills directory (`user` → `~/.agents/skills`, `project` → `./.agents/skills`, or `--dest`).

- Router plus 13 domain skills covering console, plugins, apps, knowledge, models, agents, service API, intranet, backup, troubleshooting, API catalog, and workspace extras (Skills, snippets, Agent roster, RAG pipeline, MCP).
- Routes scanned from Dify 1.17.0 `api/controllers` (console, `/v1`, WebApp `/api`, OpenAPI, MCP, inner API).

### Changed
- New-box scope is **Dify 1.17 Community itself**. Do not treat OpenAPI/PageIndex/MinerU-local/workflow-as-tool/pboc_dsl import as the platform checklist.
- Runtime vs files: customized compose often lists `environment:` or bind-mounts nginx/squid — `.env` and official `NGINX_*` can lie. Clone pitfalls documented: Celery autoscale to nproc, gunicorn 360 vs 7200, Loop on api only, plugin_daemon 50MiB vs api 500MiB, `CONSOLE_API_URL` on web, unpinned `:latest`.
- Host iron: one LLM :8001, Dense 27B **TP=4** ctx 262144, `--disable-custom-all-reduce`; obsolete “TP=1 / ctx 16384”; no MTP; no `compose down -v`; no unpinned `:latest`.
- OCR: reuse one published workflow-as-tool (`provider_type: workflow`); do not drop `langgenius/mineru` on every canvas. Plugin `parse-file` does not poll async MinerU `/file_parse` — fall back to OpenAPI submit/status/result + loop. End fields must not be named `text` (reserved). Code nodes cannot take File; optional file → if-else `not empty`. After OCR graph edits, publish then `workflow/update`.
- Triggers: no delay queue; `start` and `trigger-schedule` cannot share a graph (split ingest vs daily cron). Cron must be published. `draft/trigger/run` returns `waiting` until due — simulate with `draft/run` `inputs: {}` or `/v1/workflows/run`.
- Folded generic lessons from 1.16.1 production ops into the 1.17 skills (no host secrets, IPs, or app ids):
  - Service API file ACL: same key + same stable `user`; file input is one object; prefer `blocking` with HTTP timeout ≥ 600s; `/v1/chat/completions` is often 404.
  - 1.17 api/worker/web load `.env` via `env_file`; nginx/ssrf/weaviate/db still need listed keys. `SSRF_PROXY_ALLOW_PRIVATE_IPS` is a CIDR list, not `true`. Canvas sync is Socket.IO `/socket.io/`.
  - Offline pack must include images, compose, `.env` (`SECRET_KEY`), both `dify` and `dify_plugin` dumps, `plugin_packages/`, `cwd/`, and vector volumes.
  - RAGFlow endpoint is `.../api/v1/dify` (Dify appends `/retrieval`); disable score_threshold because that path has no reranker.
  - DSL: `GET /app-dsl-version` (1.17 = `0.7.0`); every node needs top-level `type: custom`; Loop `break_conditions` need `id`+`varType` on loop vars; rerank needs four name fields; tools use OpenAPI `operationId`.
  - Intranet: `NO_PROXY` for SSRF, empty `CONSOLE_API_URL`/`APP_API_URL`/`CHECK_UPDATE_URL`, `MARKETPLACE_ENABLED=false`.
  - 1.17 `POST .../workflows/draft` no longer accepts `environment_variables` (`extra_forbidden`). Use `environment_variable_patch`. Do not mix OCR tool loops into a text-PDF app via if-else; keep OCR as a separate published app. Multiple inbound edges to one LLM are a join stall. Product backends run the published graph, not draft.
  - 1.17 Console **GET** requires `X-CSRF-Token`. Unauthenticated `/` → 307 `/signin`. Agent Studio is `GET /agent`, not `/apps`. Skip `GET /version` (422 without a `query` shape).
  - Upgrade: merge compose (never replace a customized file), pin image digests, rolling `--no-deps --force-recreate`, wait for worker Alembic, never `down -v`. Rollback after migration is `pg_restore` both DBs. Do not enable workflow/conversation log cleanup by accident. Do not nginx-reload while `api_websocket` is down.
  - Web SSR needs `SERVER_CONSOLE_API_URL=http://api:5001`; browser `CONSOLE_API_URL`/`APP_API_URL` stay empty. `plugin-daemon` tag is independent of api/web.
  - Same physical vLLM: two Dify rows (`agent_thought_support` supported vs not). Fast path = not_supported + `/no_think`. Display `name` may lag `served-model-name`.
  - `/v1` file ACL is per app key + `user`. Uploading with app A then running app B → `Invalid upload file`.
  - 1.17.0: treat workspace Skill file upload, FastMCP OAuth, QA-segment answer PATCH, Agent Studio tool calling, and Human Input inside Loop as unstable. Demo on classic workflow + `/v1`.

### Notes
- Community edition only. RBAC / billing / some RAG publish endpoints 403 by design.
- These notes were not a frozen 1.17.0 snapshot. No frozen `v1.17.0` Release was cut.

## 2026-09-10 — minimax 0.0.27 regression incident

- **troubleshooting**: `Messages.create() got an unexpected keyword argument 'temperature'` — plugin 0.0.27 Anthropic channel rejects sampling params; only nodes WITH temperature/top_p fail (nodes without them work). Downgrade to 0.0.26.
- **plugin-install**: Regression rollback procedure (pack from daemon cwd old dir, uninstall with preserve_credentials, install old, archive rollback pkg).
- **Lesson**: marketplace plugin upgrades can silently regress model invocation. Archive known-good difypkg; test upgrades on staging first; pin versions in ops docs.

[Unreleased]: https://github.com/kabishou11/dify-skills/compare/v1.17.1...HEAD
[1.17.1]: https://github.com/kabishou11/dify-skills/releases/tag/v1.17.1
