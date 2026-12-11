---
name: skills-hub
description: 技能管理流程：在 skills-hub 中增添、更改与引用技能，公地 ~/.agents 与各 agent 的软链装载。当要新增技能、修改技能、把技能接入公地或 CodeBuddy、或判断技能真值在哪时使用。
---

# skills-hub — 技能管理

## 真值与装载

skills-hub（`~/Projects/skills-hub`）是技能真值源。`~/.agents/skills` 是被管理的装载点，CodeBuddy、QoderCN 等 agent 通过软链或原生扫描消费。改技能改真值，不写软链目标。

## 增添

1. 在 `~/Projects/skills-hub/skills/<name>/SKILL.md` 编写技能，frontmatter 含 name 与 description。
2. 在仓库根 `index.csv` 登记一行，字段顺序为 `name,source,upstream-repository,package,version,tags,dependencies`。本地实体的 `source` 为 `./skills`，结尾不留 `/`，技能名由 `name` 推断。
3. 决定装载范围：需要全局可用则建公地软链；只登记不装载则跳过软链，通过只读 MCP 查询。
4. 需要 CodeBuddy 时，在 `~/.codebuddy/skills/` 下建指向公地或 hub 的软链。

## 更改

编辑 hub 中的 `SKILL.md`，公地与 CodeBuddy 的软链自动反映。字段或状态变化时同步更新 `index.csv`。不直接改软链目标，也不在 CodeBuddy 内保留副本。

## 引用

- 公地装载点：`~/.agents/skills/<name>` 用绝对路径指向 hub 实体。
- CodeBuddy：`~/.codebuddy/skills/<name>` 用相对路径指向公地，基准为 `~/.codebuddy/skills`。
- 只登记技能：通过 skills-hub 的只读 MCP 查询（`list_skills` / `search_skills` / `get_skill` / `stats`），不建软链。
- 上游技能：真值在 `reference/` 下的 clone，`index.csv` 的 `source` 指向其 SKILL.md 的母目录，不复制正文。
