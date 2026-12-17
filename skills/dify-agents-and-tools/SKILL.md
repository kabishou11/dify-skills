---
name: Dify agents and tools
description: >-
  Use this when building Dify Agent apps, attaching tools, OpenAPI/workflow-as-tool, or configuring agent strategies.
---
# Dify agents and tools

Use this when building Agent / agent-chat apps or wiring tools. Prefix `/console/api`. Studio roster (`/agent`) is [Dify workspace extras](sand-workflow:dify-workspace-extras), not this.

## Three `tool_name` systems (they do not mix)

| Kind | `tool_name` is | Typical miss |
|---|---|---|
| API / OpenAPI | the spec **`operationId`** | using the human title → `Unknown error` |
| Builtin / plugin | the **plugin tool name** | using the marketplace display name |
| MCP | the **MCP tool name** | using the server label |

API tools return **`text` only** (often a JSON string). Parse in a code node. Builtin/plugin tools may expose structured fields.

List: `GET /workspaces/current/tool-providers?type=builtin|api|workflow|mcp`. Also `/tools/builtin`, `/tools/api`, `/tools/workflow`, `/tools/mcp`.

## OpenAPI / API tools

Parse first, then add. `schema_type`: `openapi` | `swagger` | `openai_plugin`. `auth_type` in credentials is usually `none` or `api_key`.

```http
POST /workspaces/current/tool-provider/api/schema
{"schema":"<openapi yaml or json>"}
GET  /workspaces/current/tool-provider/api/remote?url=http://internal/openapi.json
POST /workspaces/current/tool-provider/api/add
{"provider":"invoice-api","schema_type":"openapi","schema":"<spec>","credentials":{"auth_type":"none"},"icon":{"background":"#E0F2FE","content":"🔧"},"labels":[],"privacy_policy":"","custom_disclaimer":""}
POST /workspaces/current/tool-provider/api/test/pre
{"tool_name":"<operationId>","provider_name":"invoice-api","credentials":{"auth_type":"none"},"parameters":{"id":"1"},"schema_type":"openapi","schema":"<spec>"}
```

Update: `POST .../api/update` (same body + `original_provider`). Delete: `POST .../api/delete` `{"provider":"invoice-api"}`. List tools: `GET .../api/tools?provider=invoice-api`. `provider_id` in a Tool node is the `tool_api_providers.id` UUID (remap on another box). Intranet hosts: [Dify intranet](sand-workflow:dify-intranet).

## Workflow-as-tool

Publish the workflow first. `name` is alphanumeric.

```http
POST /workspaces/current/tool-provider/workflow/create
{"name":"invoice_lookup","label":"发票查询","description":"...","icon":{"background":"#E0F2FE","content":"🔧"},"parameters":[],"workflow_app_id":"<app-uuid>"}
GET  /workspaces/current/tool-provider/workflow/get?workflow_app_id=<app-uuid>
POST /workspaces/current/tool-provider/workflow/update
{"workflow_tool_id":"<uuid>","name":"invoice_lookup","label":"发票查询","description":"...","icon":{"background":"#E0F2FE","content":"🔧"},"parameters":[]}
POST /workspaces/current/tool-provider/workflow/delete
{"workflow_tool_id":"<uuid>"}
```

Map start vars in `parameters[]`. Callers see the **published** graph, not the draft. After you change the source graph: **publish again**, then `POST .../workflow/update` so `version` refreshes.

Caller tool node: `provider_type: workflow`, `provider_id` = `workflow_tool_id` (UUID from GET), `tool_name` = the alphanumeric `name`. End fields named `text` / `json` / `files` are reserved — the tool wraps all outputs into `text`. Use `markdown` / `plain_text` / `meta` / `error` instead. If the caller only sees `text`, JSON-parse it.

**OCR reuse.** Do not drop `langgenius/mineru` `parse-file` on every business canvas. One workflow: file in → plugin (and/or OpenAPI poll fallback) → stable markdown out → publish as tool (example name `mineruocr`). `langgenius/mineru` `server_type=local` reads `/file_parse` **immediately**; MinerU 3.x that returns only `task_id` looks empty unless you fall back to `submit_parse` / `task_status` / `task_result` + loop. Do not invent a parallel HTTP MinerU path until the plugin is proven dead.

## Builtin / plugin credentials

```http
GET  /workspaces/current/tool-provider/builtin/{provider}/tools
GET  /workspaces/current/tool-provider/builtin/{provider}/credentials
POST /workspaces/current/tool-provider/builtin/{provider}/add
{"credentials":{"api_key":"..."},"name":"prod","type":"api-key","visibility":"all_team_members"}
POST /workspaces/current/tool-provider/builtin/{provider}/update
{"credential_id":"<uuid>","credentials":{"api_key":"..."},"name":"prod"}
POST /workspaces/current/tool-provider/builtin/{provider}/delete
{"credential_id":"<uuid>"}
POST /workspaces/current/tool-provider/builtin/{provider}/default-credential
{"id":"<credential_id>"}
```

`type`: `api-key` | `oauth2` | `unauthorized`. OAuth: `/oauth/plugin/{provider}/tool/authorization-url`.

## MCP tools (workspace MCP client)

This is **not** `POST /apps/{id}/server` (that publishes an app as an MCP server).

```http
POST /workspaces/current/tool-provider/mcp
{"server_url":"http://mcp-internal:8080/mcp","name":"internal-mcp","icon":"🔌","icon_type":"emoji","icon_background":"#E0F2FE","server_identifier":"internal-mcp"}
GET  /workspaces/current/tool-provider/mcp/tools/{provider_id}
POST /workspaces/current/tool-provider/mcp/auth
{"provider_id":"<id>","authorization_code":null}
```

Update: `POST .../mcp/update/{provider_id}` (same body + `provider_id`). Delete: body `{"provider_id":"..."}`. `identity_mode` stays off on community.

## Agent app (`mode: agent-chat`)

Create `agent-chat` (or a workflow with an Agent node). Strategy plugin must be installed. Model row must have the thought-support flavor the strategy expects.

Thought trace:

```http
GET /apps/{id}/agent/logs?conversation_id=<uuid>&message_id=<uuid>
```

Prefer serial tool calls over join when the vendor's parallel join is flaky. Classifier nodes need a `fail-branch`. HTTP **node** is not an agent tool; it still needs `authorization: {"type":"no-auth","config":null}`.

Through 1.17.1, Agent Studio tool calling was flaky (open upstream). Unverified on 1.21 — if the customer demo is a tool-using assistant, a **workflow** (or classic `agent-chat`) is still the conservative path. Human Input inside Loop/Iteration was **fixed in 1.17.1** (forms complete, timeout edge fires the right branch, second pauses resumable) — still give the node a fail-branch.

## Agent v2 (1.18 → 1.21 evolution)

- **1.18** — Agents route workflows: **Output Routes** choose the next branch (read-only `switch` output); plain Agent v2 nodes stream text; run protocol **v2** (`/runs` rejects v1; upgrade agent_backend + runtime images together — see [Dify backup and upgrade](sand-workflow:dify-backup-and-upgrade)).
- **1.20** — Agent v2 usable inside **Chatflow** behind `NEXT_PUBLIC_ENABLE_AGENT_V2_IN_CHATFLOW`; users see live tool activity per turn (streaming only; buffered paths and chat-history replay do not show it).
- **1.21** — that flag is **removed**: Chatflow follows `NEXT_PUBLIC_ENABLE_AGENT_V2` (default **true**). New per-node controls: **Continue agent session** (carry conversation history + working files across turns, or start clean), **per-tool call cap** (a single tool can no longer burn the budget; on cap the Agent gets structured feedback and continues with remaining tools), workspace **tags** for Agents (roster + workflow picker filters), persisted **reasoning steps** in standalone Agent logs.

## Agent Knowledge Base (1.18 beta, opt-in)

Separate KnowledgeFS service + database (defaults **off** in Compose; must pass `/ready`, not only `/health`; amd64-only image for its API; needs Dify signing keys and embedding/reasoning/rerank model profile). Creates a knowledge space for agents with document processing, metadata, retrieval traces, and quality evals; a new **Knowledge Retrieval node** and Agent integrations share access-controlled spaces. Classic Knowledge bases remain the Community default — do not enable KnowledgeFS casually. 1.21 exposes them to personal agents at `/mcp/knowledge` (`KNOWLEDGE_AGENT_ACCESS_ENABLED=true`).

## External Agents / BYOA (1.21, opt-in)

Connect external **A2A 1.0** agents, verify capabilities/credentials, refresh Agent Cards, run on-demand tests with trace inspection, and orchestrate them as async steps in Workflows/Chatflows. Requires `EXTERNAL_AGENTS_ENABLED=true` on api/worker/Beat **and** the dedicated `worker_external_agents` service (`--profile external-agents`) — the generic worker does not consume `external_agents`.

## Failure patterns

| Error | Cause | Fix |
|---|---|---|
| `Unknown error` no traceback | wrong `tool_name` | use `operationId` / plugin name / MCP name |
| Tool node empty output | API tool only returns `text` | parse JSON in a code node |
| Workflow-as-tool stale | draft not published, or tool not updated after publish | publish source app; `POST .../workflow/update` |
| Workflow tool missing `markdown` | end field named `text` | rename to `markdown` / `plain_text`; parse wrapper `text` |
| MCP tools empty after create | server unreachable / SSRF | `NO_PROXY`; retry `.../mcp/tools/{id}` |
| Builtin add 400 | plugin not installed | [Dify plugin install](sand-workflow:dify-plugin-install) |
