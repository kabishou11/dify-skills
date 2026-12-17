# Dify Operating Skills

**把自托管 Dify 的实战运维知识，蒸馏成 15 个永不瞎编路由的 Agent Skills。**

[English](README.md) · 简体中文

[![Dify](https://img.shields.io/badge/Dify-1.21.0-1C64F2)](https://github.com/langgenius/dify)
[![Release](https://img.shields.io/github/v/release/kabishou11/dify-skills?include_prereleases)](https://github.com/kabishou11/dify-skills/releases)
[![Skills](https://img.shields.io/badge/Skills-15-111)](skills/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Agent Skills](https://img.shields.io/badge/Agent_Skills-SKILL.md-111)](https://agentskills.io)

维护者：[kabishou11](https://github.com/kabishou11)（Zhu Lei）

---

## 为什么有这个仓库

每个自托管 [Dify](https://github.com/langgenius/dify) 的团队都会把同一批坑重新踩一遍：密码要 Base64、GET 也要带 CSRF、画布跑的是 Socket.IO、插件要看 `local runtime ready`、插件守护进程有自己独立的版本链、"重新导入一遍 DSL 就好"会悄无声息地弄死你的 API Key 和测试记录。

本仓库把这些教训——加上 1.17.1 → 1.21.0 的完整演进——做成了 **15 个 [Agent Skills](https://agentskills.io)**（`SKILL.md`）。它们是给编码助手用的运维手册：真实的 HTTP 动词、真实的 payload、真实的环境变量、真实的失败模式；事实来自 1.16/1.17 生产环境的实战记录与 1.18–1.21 官方 Release Notes。助手按手册做，**不自己编路由**。

这**不是**控制台内[工作区 Skills](https://docs.dify.ai/en/self-host/use-dify/build/skills) 的替代品——不过同一批目录可以直接导入控制台（见[导入 Dify](#导入-dify)）。

**本树对准 Dify Community 1.21.0。** [`v1.21.0`](https://github.com/kabishou11/dify-skills/releases/tag/v1.21.0) 是冻结发布。`main` 继续跟踪最新 Dify。

### 1.21 一代覆盖了什么

1.18 → 1.21 这一波改变的是 Dify 的**操作方式**，skills 全部吸收：

| Dify 新特性 | 落在本仓库哪里 |
| --- | --- |
| **Dify MCP server**（`POST /openapi/v1/mcp`）+ `/mcp/knowledge` + OAuth 发现 | api-catalog · service-api |
| **个人访问令牌（PAT）** + PAT 管理的全生命周期 API | console-api · api-catalog · service-api |
| **`difyctl`** —— 命令行管应用、环境变量、发布、六条 Skill 命令 | workspace-extras · api-catalog |
| **New HITL** —— Slack / 飞书 / Teams / 钉钉 / 企业微信里审批 | apps-and-workflows · compose-and-config |
| **Agent v2 全面铺开** —— Output Routes、Chatflow 里的 Agent、单工具调用上限、标签、推理步骤 | agents-and-tools · apps-and-workflows |
| **Agent 知识库（KnowledgeFS）** 与 **External Agents（A2A/BYOA）** | agents-and-tools |
| **`.ifpkg` 可移植应用包**（格式 v2） | apps-and-workflows |
| **CSV 日志导出**（`flask export-app-logs`，异步 + S3 生命周期） | workspace-extras |
| **知识库文件病毒扫描**（Cloudmersive / Scanii / OPSWAT / 自定义） | knowledge-bases |
| **Agent 鉴权 fail-closed**、MySQL `READ COMMITTED`、九个迁移 | backup-and-upgrade 升级阶梯 |
| env 分层重构（`defaults` + 本地 `.env`，`shared.env` 移除） | compose-and-config |
| Dify App Builder（Alpha） | apps-and-workflows |

还有压箱底的东西：**1.17.1 → 1.21.0 的升级阶梯**（逐跳闸门 + 回滚规则）、逐旋钮的 compose/`.env`/nginx 调优表、delete-and-reimport 红线、SSRF/内网白名单、本地 PyPI 离线装插件，以及一张现在横跨五个 Dify 小版本、按症状排查的故障矩阵。

## 问题地图

自托管 Dify 的故障多半出在 URL 前缀、鉴权、compose 注入、画布 DSL 或 Service API 的 `user` 作用域上。你点的那个按钮几乎从来不是原因。

| 症状 | 原因 | Skill |
| --- | --- | --- |
| 登录返回 `401 Invalid encrypted data` | 密码必须 **Base64**，不是 RSA 或明文 | [dify-console-api](skills/dify-console-api/SKILL.md) |
| `401 CSRF`，或一小时后又失效 | 会话 cookie 少了 `X-CSRF-Token`（**GET 也要带**），或会话过期 | [dify-console-api](skills/dify-console-api/SKILL.md) |
| 首页返回 307 | 未登录访问重定向到 `/signin`，安装没坏 | [dify-console-api](skills/dify-console-api/SKILL.md) |
| Web SSR："Server console API URL is not configured" | `web` 缺 `SERVER_CONSOLE_API_URL=http://api:5001` | [dify-compose-and-config](skills/dify-compose-and-config/SKILL.md) |
| nginx 502 `host not found in upstream api_websocket` | websocket 停着的时候 reload 了 nginx | [dify-troubleshooting](skills/dify-troubleshooting/SKILL.md) |
| `GET /apps` 里少了一个 Agent | Agent Studio 是 `GET /agent` | [dify-console-api](skills/dify-console-api/SKILL.md) |
| 画布改了，演示还是跑旧图 | `/v1` 跑的是**已发布**的图 | [dify-apps-and-workflows](skills/dify-apps-and-workflows/SKILL.md) |
| 每次"发新版本"都丢 API Key、测试记录全空 | 有人删了应用重新导入——`imports` 铸新 `app_id`，key/站点/日志/触发器全绑旧 id。必须**原地**同步 draft | [dify-apps-and-workflows](skills/dify-apps-and-workflows/SKILL.md) |
| `.env` 改了，容器里没变 | 以运行时为准。魔改 compose 常把键**列在** `environment:` 或 bind-mount 了 nginx/squid | [dify-compose-and-config](skills/dify-compose-and-config/SKILL.md) |
| 升到 1.20+ 后 `.env` 改了、`up -d` 也没用，值还悄悄重置 | `envs/core-services/shared.env` 不再加载，迁到 `api-worker.env` | [dify-compose-and-config](skills/dify-compose-and-config/SKILL.md) |
| `docker compose restart` 之后 env 修改不生效 | 1.19 起 restart 不重载 env 文件，要重建 | [dify-compose-and-config](skills/dify-compose-and-config/SKILL.md) |
| 长流程 6 分钟被杀 | `GUNICORN_TIMEOUT` 还是 **360**，或 nginx 还是 3600s | [dify-compose-and-config](skills/dify-compose-and-config/SKILL.md) |
| Celery 吃满 CPU、模型变慢 | `CELERY_AUTO_SCALE` 没给 `MAX_WORKERS`，按 nproc 扩了 | [dify-compose-and-config](skills/dify-compose-and-config/SKILL.md) |
| PDF 上传 413 | nginx `client_max_body_size` 小于 Dify `UPLOAD_*` | [dify-compose-and-config](skills/dify-compose-and-config/SKILL.md) |
| 画布一直「同步数据中」 | 画布走 Socket.IO `/socket.io/`，`NEXT_PUBLIC_SOCKET_URL` 必须浏览器可达 | [dify-troubleshooting](skills/dify-troubleshooting/SKILL.md) |
| `POST .../workflows/draft` 400 `environment_variables extra_forbidden` | 1.17 起图同步不再接受顶层 env 列表 | [dify-apps-and-workflows](skills/dify-apps-and-workflows/SKILL.md) |
| React #130 | DSL 节点缺顶层 `type: "custom"` | [dify-apps-and-workflows](skills/dify-apps-and-workflows/SKILL.md) |
| `Invalid upload file` | `/v1` 上传和运行必须同一 API key + 同一稳定 `user` | [dify-service-api](skills/dify-service-api/SKILL.md) |
| 外部知识 404 或全被过滤 | RAGFlow 端点要带 `/dify`；该路径没有 rerank，关掉分数阈值 | [dify-knowledge-bases](skills/dify-knowledge-bases/SKILL.md) |
| 插件 uv `exit status 1` | 容器无外网。用宿主机 `.difypkg` + 本地 PEP 503 索引 | [dify-plugin-install](skills/dify-plugin-install/SKILL.md) |
| Dify 升级后所有模型供应商全红 | 插件守护进程有独立版本链（1.17.x `0.6.10-local` → 1.21 `0.6.15-local`） | [dify-plugin-install](skills/dify-plugin-install/SKILL.md) |
| 工具返回 `Unknown error` | `tool_name` 必须是 OpenAPI `operationId`，不是显示名 | [dify-agents-and-tools](skills/dify-agents-and-tools/SKILL.md) |
| Webhook 404，或定时任务不跑 | 公共路径是 `/triggers/webhook/{id}`；调度依赖 worker_beat 轮询器 | [dify-apps-and-workflows](skills/dify-apps-and-workflows/SKILL.md) |
| 升 1.21 后 Agent 运行 / Studio **503** | `DIFY_AGENT_API_TOKEN` 鉴权改为 **fail-closed**，两侧设一致的非空令牌 | [dify-backup-and-upgrade](skills/dify-backup-and-upgrade/SKILL.md) · [dify-troubleshooting](skills/dify-troubleshooting/SKILL.md) |
| 2026-11-16 之后 Langfuse 追踪断了 | Cloud 退役 legacy ingestion 端点；自建 v4 也拒收。底线是 1.20.0 | [dify-troubleshooting](skills/dify-troubleshooting/SKILL.md) |
| `.ifpkg` 导入被目标端拒绝 | 1.19 起包格式 **v2**，先升级目标端 | [dify-apps-and-workflows](skills/dify-apps-and-workflows/SKILL.md) |
| IM 审批卡片永远收不到 | 反代要转发 `/callbacks/human-input/v2/im/` → `api:5001`，且 `TRIGGER_URL` 要公网 | [dify-apps-and-workflows](skills/dify-apps-and-workflows/SKILL.md) |
| 1.21 上 MySQL 写事务失败 | 隔离级别钉在 `READ COMMITTED`；需要 `binlog_format=ROW` | [dify-backup-and-upgrade](skills/dify-backup-and-upgrade/SKILL.md) |
| `/rbac` 或 `/billing` 403 | 社区版功能闸门，不是 CSRF | [dify-development](skills/dify-development/SKILL.md) |
| 内网 HTTP 或 RAGFlow 502 | Squid SSRF。把内网主机加进 `NO_PROXY`；`SSRF_PROXY_ALLOW_PRIVATE_IPS` 是 CIDR 列表不是 `true` | [dify-intranet](skills/dify-intranet/SKILL.md) |
| 代码节点 15 秒被杀 | 限制是 `SANDBOX_WORKER_TIMEOUT`，不是"sleep ≤ 2s" | [dify-apps-and-workflows](skills/dify-apps-and-workflows/SKILL.md) |
| 知识库命中测试全空 | 外部知识要 `/dify`；rerank 要四个字段；关掉 `score_threshold` | [dify-knowledge-bases](skills/dify-knowledge-bases/SKILL.md) |

## 导入 Dify

要把检查清单放进 Dify Agent，把每个 `skills/<name>/` 打成 zip，**`SKILL.md` 在压缩包根目录**。在 Dify 的 **Skills** 页 **Import** `.zip` 或 `.skill`（默认 50 MB，`UPLOAD_SKILL_FILE_SIZE_LIMIT`）。导入是**草稿**，审阅后 Publish。不要上传含密码或 `SECRET_KEY` 的本地副本。Dify Agent 仍然需要 HTTP 或代码工具才能执行这些手册。1.19+ 也可以走 `difyctl import skill --files <dir>` + `difyctl publish skill`（导入永远不会自动发布）。

默认四个包，在 [`dist/`](dist/) 并附在 Release 里：

| 包 | 为什么导入它 |
| --- | --- |
| `dist/dify-troubleshooting.zip` | 出问题时按症状先分诊 |
| `dist/dify-compose-and-config.zip` | compose / `.env` / nginx 旋钮，含 1.18–1.21 |
| `dist/dify-plugin-install.zip` | Marketplace、离线 `.difypkg`、uv、守护进程版本链 |
| `dist/dify-console-api.zip` | 登录、CSRF、PAT 和控制台路由 |

```bash
python3 scripts/package-dify-workspace.py          # 默认四个 → dist/*.zip
python3 scripts/package-dify-workspace.py --all
python3 scripts/package-dify-workspace.py --format skill
# 手动：( cd skills/dify-troubleshooting && zip -r ../../dist/dify-troubleshooting.zip SKILL.md )
```

## 安装

把 `skills/dify-*` 拷进你的助手识别为 [Agent Skills](https://agentskills.io) 的目录。要在 **Dify 工作区**里用，走[导入 Dify](#导入-dify)。不要把整个仓库拷进控制台。

```bash
git clone https://github.com/kabishou11/dify-skills.git
cd dify-skills

./scripts/install.sh user       # ~/.agents/skills
./scripts/install.sh project    # ./.agents/skills   （在目标仓库根执行）
./scripts/install.sh --dest /你的/skills/目录
```

同名目录会被替换。本仓库文件不会被修改。

装完后跑一次 `/dify-development`。skill 没出现就重启助手。

## 怎么用

1. **先路由。** 任何 Dify 任务从 `/dify-development` 开始。别让模型猜 URL。
2. **实例信息放对话里，不放进 skill。** 比如 `DIFY=http://127.0.0.1`、管理员邮箱、compose 目录。密码、`SECRET_KEY`、API key 留在本地密钥管理里。
3. **用 skill 里写明的 HTTP。** 控制台调用带 cookie + `X-CSRF-Token`（GET 也要）。已发布调用用 `Authorization: Bearer`。自动化可以走 PAT 打 `/openapi/v1`。
4. **一次做一件事。** 登录 → 模型 → 插件 → 知识库 → 应用 → 发布 → `/v1`。改画布不等于产品可用。

```text
/dify-development
我的 Dify 在 http://127.0.0.1，管理员邮箱 admin@example.com。
登录，确认 setup 完成，然后列出应用。
```

自然语言也行，`description` 匹配上就会加载。例：1.17 升 1.21 → backup-and-upgrade 阶梯；飞书里审批 → apps-and-workflows New HITL；升级后 agent 503 → troubleshooting。

```mermaid
flowchart LR
  Q["你的任务"] --> R["dify-development"]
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

## Skills 目录

斜杠名即目录名。

| Skill | 覆盖什么 |
| --- | --- |
| [dify-development](skills/dify-development/SKILL.md) | 任何 Dify 任务的入口：路由、1.17→1.21 硬规则、新机器流程、下一步看哪个 skill |
| [dify-api-catalog](skills/dify-api-catalog/SKILL.md) | 哪个前缀配哪种鉴权：`/console/api`、`/v1`、`/api`、`/openapi/v1`、MCP app/server/knowledge、PAT、内部 API |
| [dify-console-api](skills/dify-console-api/SKILL.md) | Base64 登录、cookie、`X-CSRF-Token`、PAT 和常用控制台路由 |
| [dify-plugin-install](skills/dify-plugin-install/SKILL.md) | Marketplace 与离线 `.difypkg`、本地 PyPI、uv 失败、runtime ready、守护进程版本链 |
| [dify-plugin-development](skills/dify-plugin-development/SKILL.md) | 打包和调试自己的 tool / model / agent-strategy / endpoint 插件 |
| [dify-apps-and-workflows](skills/dify-apps-and-workflows/SKILL.md) | 画布、DSL、draft+hash、触发器、`.ifpkg` 包、Output Routes、New HITL、App Builder、沙箱 |
| [dify-knowledge-bases](skills/dify-knowledge-bases/SKILL.md) | 分段、元数据、命中测试、病毒扫描、RAGFlow `/dify` 外接 |
| [dify-model-providers](skills/dify-model-providers/SKILL.md) | LLM、embedding、rerank、ASR，含 OpenAI 兼容供应商 |
| [dify-agents-and-tools](skills/dify-agents-and-tools/SKILL.md) | Agents、Agent v2 演进、OpenAPI `operationId`、workflow-as-tool、KnowledgeFS、A2A |
| [dify-workspace-extras](skills/dify-workspace-extras/SKILL.md) | 工作区 Skills、`difyctl`、Agent Studio、日志/统计、CSV 导出、MCP、成员 |
| [dify-service-api](skills/dify-service-api/SKILL.md) | 已发布 `/v1`、文件对象、`user` 作用域、Dify MCP server |
| [dify-intranet](skills/dify-intranet/SKILL.md) | `NO_PROXY`、SSRF、关 Marketplace、气隙白名单、没有暴露源时什么会坏 |
| [dify-troubleshooting](skills/dify-troubleshooting/SKILL.md) | 按症状排障：CSRF、uv、413、SSRF、Socket.IO，外加 1.18→1.21 症状矩阵 |
| [dify-backup-and-upgrade](skills/dify-backup-and-upgrade/SKILL.md) | 两套 Postgres、共享 `SECRET_KEY`、滚动升级、1.17.1→1.21.0 升级阶梯 |
| [dify-compose-and-config](skills/dify-compose-and-config/SKILL.md) | compose、按版本分的 `.env` 分层、nginx 旋钮、超时、worker、按版本的队列矩阵 |

```
dify-skills/
├── skills/dify-*/SKILL.md
├── dist/                          # 导入用 zip（SKILL.md 在 zip 根）
├── scripts/install.sh             # user | project | --dest
├── scripts/package-dify-workspace.py
├── scripts/check-skills.py
├── VERSION
├── CHANGELOG.md
├── README.md
└── README.zh-CN.md
```

HTTP 地图：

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
  Caller["后端 / CI / MCP 客户端"] --> V
  Caller --> W
  Caller --> O
  IM["Slack / 飞书 / Teams / 钉钉 / 企业微信"] --> H
```

## 版本策略

| 位置 | 含义 |
| --- | --- |
| [`VERSION`](VERSION) | 本树对准的 Dify 版本，以及该线是否冻结 |
| `main` | 跟踪最新 Dify，持续变动。 |
| 预发布 `dify-<ver>-skills-preview` | 只有导入 zip，不是冻结。 |
| 正式发布 `vX.Y.Z` | Dify `X.Y.Z` 的冻结快照。当前冻结发布是 Dify 1.21.0 的 `v1.21.0`。 |

版本号跟随 Dify，不是本仓库的 SemVer。只有某条 Dify 线冻结时才切正式 Release，tag 等于该 Dify 版本。`v1.21.0` 是 Dify 1.21.0 的冻结发布；`main` 继续跟踪最新 Dify。别把 `main` 当已发布契约；`dify-<ver>-skills-preview` 这类预发布只提供导入 zip，不是冻结。事实以 `api/controllers` 和官方 Release Notes 为准。社区版遵循官方环境变量，不冒充企业版。

**事实来源。** 1.16/1.17 的事实来自生产环境实测（见 [CHANGELOG](CHANGELOG.md) 的日期条目）；1.18–1.21 的事实提炼自官方 Release Notes 并已在 skill 中注明——大规模自动化前请在自己的机器上复核。

## 参与贡献

先开 [issue](https://github.com/kabishou11/dify-skills/issues)，再提 PR。HTTP、compose、`.env` 事实必须在目标机器上核对，不要猜路由。先实战再归纳：密钥、内网主机名、业务 UUID 不进 git。跑 `python3 scripts/check-skills.py`；改了默认导入的四个 skill 之一，再跑 `python3 scripts/package-dify-workspace.py`。细节见 [CONTRIBUTING](CONTRIBUTING.md)。

硬规则：不编造路由；`/console/api` 和 `/v1` 分清；密码是 Base64；插件以 **runtime ready** 判活；优先内网可达的工具；不设 `DEPLOYMENT_EDITION=ENTERPRISE`；发新版本永远不许 delete-and-reimport。

## 安全

不要把以下任何内容写进 skill、issue 或截图：管理员密码、`SECRET_KEY`、应用或数据集 API key、个人访问令牌、内网 IP、业务 UUID、会话分享 token。这些值留在部署机的密钥或环境变量里，只告诉助手**变量名**。

## 致谢

- **[Dify](https://github.com/langgenius/dify)** / [LangGenius](https://github.com/langgenius) —— 开源 LLM 应用平台。本仓库是社区运维技能集，不是官方文档，也不代表 Dify 团队发声。
- **[Agent Skills](https://agentskills.io)** —— 开放的 `SKILL.md` 规范。
- 那些在真机上撞过 CSRF、compose 注入、Socket.IO、文件 ACL、离线包、agent 令牌和 IM 回调的运维者们。

Dify 是 LangGenius 的商标。MIT 许可证：[LICENSE](LICENSE)。
