# skills-hub

agent 生态的技能库，也是技能的唯一真值源。技能元信息（来源、归属、版本、标签、依赖）集中在根目录的 `index.csv`；每个技能目录以 `SKILL.md` 为核心，配 `eval.jsonl`（使用反馈）。`~/.agents/skills` 通过软链指向本仓库的技能，供 CodeBuddy / QoderCN 等其他 agent 消费；agent 本体仍按目录发现技能。

## 结构

- `index.csv` — 所有技能的登记表，MCP server 以它为准
- `refer.csv` — 上游仓库的重建映射（目录名 → URL → 锁定 commit）
- `skills/<name>/` — 已迁入技能的目录，含 `SKILL.md` / `eval.jsonl`
- `assets/` — 文件模板（`SKILL.md` / `eval.jsonl`）
- `docs/` — `roadmap.md` 后续计划、`index-csv.md` 索引约定、`refer-csv.md` 重建约定
- `mcp/` — 只读 MCP server
- `reference/` — 上游仓库副本（`mattpocock-skills` 为 git clone、`skills-base` 为旧快照），不参与技能发现但可被 `index.csv` 的 `source` 引用正文

## 索引登记

`index.csv` 登记所有技能，字段为 `name,source,upstream-repository,package,version,tags,dependencies`（数组用竖线 `|` 分隔）。它是技能元信息的唯一真值源，可以包含尚未迁入 `skills/` 的技能，以 `registered-only` 状态出现在 MCP 结果里。字段含义、取值约定与维护规则见 [`docs/index-csv.md`](docs/index-csv.md)。

引用上游仓库的技能时，`refer.csv` 记录 `reference/` 下每个 clone 的目录名、上游 URL 与锁定 commit，用于换机器后重建；约定见 [`docs/refer-csv.md`](docs/refer-csv.md)。

## 技能规范

### SKILL.md

沿用 agent / CodeBuddy 的技能格式：front matter 至少含 `name` 与 `description`，正文写步骤、规则与示例。可选字段如 `disable-model-invocation` 按各 agent 的加载器约定使用。

### eval.jsonl

记录技能的真实使用反馈。采集机制见 `docs/roadmap.md`，当前不实现。

## MCP server

零依赖，Python 标准库直接运行：

```bash
python3 mcp/server.py
```

stdio 传输，暴露四个只读工具：

| 工具 | 作用 |
|---|---|
| `list_skills` | 列出 index.csv 登记的技能，含来源、包与登记状态 |
| `search_skills` | 按名称、描述、标签或包检索登记的技能 |
| `get_skill` | 读取登记元数据与 SKILL.md 正文；未迁入技能只返回登记元数据 |
| `stats` | 已迁入/待迁入/未登记数、包与标签分布 |

server 以 `index.csv` 为准，`skills/` 只用于补充本地正文，不扫描 `reference/`。stdout 是 JSON-RPC 专用通道，日志走 stderr。

## 与生态的关系

- 本仓库是技能真值源；`~/.agents/skills` 用软链指向技能目录。
- agent 的 `user/skills.json` 记录 `source` / `installed` / `path` / `version`，作为管理视图，不参与加载决策；同名技能本地优先。
- 生态定位见 agent-specs 的 `ECOSYSTEM.md`。

## 当前状态

21 项技能通过 `source` 引用上游 clone 或兄弟项目的正文（只登记不复制）；本地实体有 `grill-with-wing`（package=commons）、`ecosystem-talk`（package=commons）、`writing-mermaid`（package=doc-authoring）、`skills-hub`（package=skills-manage）与 `repo-struct`（package=repo-manage）。`repo-slim` 的全文位于 `skills/repo-struct/references/repo-slim.md`，作为分册按需读取，不在 `index.csv` 单独登记。上游 `grilling` / `grill-me` 作为对照已登记。`reference/skills-base` 仅作格式参考。
