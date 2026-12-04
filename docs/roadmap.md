# roadmap

## 技能迁入

`skill-creator` 与 `mcp-builder` 已迁入 `skills/`；`kb-tree` 已在 `index.csv` 登记，待迁入。迁入后把登记行的 `source` 改为 `./skills/<name>/`。新迁入技能需在 `index.csv` 填好 `version` / `tags` / `dependencies`。之后再迁 `~/.agents/skills` 中的实体技能。

## 软链接入

在 `~/.agents/skills` 下为每个技能建指向 `skills/<name>/` 的软链，供 CodeBuddy / QoderCN 等其他 agent 消费；沿用已有的绝对路径软链约定。

## 管理视图对接

agent 的 `user/skills.json` 记录每个技能的 `source`（hub / local）、`installed`、`path`、`version`。该配置只作管理视图，agent 仍按目录发现技能；同名技能本地优先。后续若管理视图与实际加载漂移成为问题，再评估 provider 层集成。

## 评测采集

`eval.jsonl` 记录真实使用反馈（成功 / 失败 / 摩擦与用户纠正），不做 golden set 或 benchmark。采集机制暂不实现，待生态跑通后再设计。

## MCP 工具扩展

当前四个只读工具。技能迁入后按需评估是否增加写入或安装类工具；写入需处理路径安全与权限门控。
