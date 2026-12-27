---
name: repo-struct
description: 项目结构与协作习惯速查：agent / mobile-agent / agent-specs 三仓库分工、ledger 账目目录约定、先讨论后落盘与 git 交由人类等交互规则。当需要判断在哪个仓库改东西、了解项目分工、初始化新项目、建立 ledger、精简仓库或配置 .gitignore 时使用。
---

# repo-struct — 项目结构与交互习惯

仓库瘦身、上传前清理与 `.gitignore` 配置的完整流程见 `references/repo-slim.md`，需要时读取该分册。

编写或重写项目 `arch.md` 的方法（结构模板、图型选择、规范保留与验收）见 `references/arch-doc.md`，需要时读取该分册。

## 项目落点与远程

- 用户的项目一般放在 `~/Projects/` 下。
- 远程通常在 Gitee，走 SSH 免密连接；git 写操作仍由用户本人执行。
- 默认分支为 `main`。

## 三仓库分工

- `~/Projects/agent`：核心 Harness。一套 core 驱动桌面 UI、HTTP/IPC、ACP、A2A 与 channels。
- `~/Projects/mobile-agent`：Android 本地客户端。本地运行 core，云端只提供模型 API；P1 已实现，P2 端侧模型待做。
- `~/Projects/agent-specs`：统一约定真值源。RPC 命令、SSE 事件、配置字段、会话逻辑模型；不含实现代码。

## ledger 约定

每个项目根目录都有 `ledger/`，包含 `README.md`、`status.md`、`roadmap.md`、`decisions/` 与 `plans/`。

- `status.md`：当下状态与未决问题，不记录已做决策。
- `plans/`：实施计划，按主题命名一份一个文档，含当前阶段计划与专项计划。
- `roadmap.md`：长期里程碑与方向。
- `decisions/`：按主题组合的决策文档；理由、备选与取舍、后果边界只写在这里。

写作用法：

- 决策理由只出现在 `decisions/`，`status.md`、`plans/`、`roadmap.md` 不复述；这些只写当前结论。
- 决策文档用 kebab-case 命名，按主题组合一组相关决策，不为单条决策建一份文件。
- 决策文档分四段：决策、背景与约束、取舍、后果与边界。取舍段写清采用什么、不采用什么；不采用项写作"不采用 X"，不写成变更叙述。
- 所有文档只写当前结论，不写日期，不写"原本 / 改为 / 已迁移"等变更过程；变更归 git log。
- 未决问题留在 `status.md`，当前阶段任务与专项计划留在 `plans/`，长期方向留在 `roadmap.md`。

进入项目工作前读其 `ledger/status.md` 与 `ledger/plans/` 下的相关计划；状态或决策变化时更新对应文档。新建项目时建立 `ledger/` 并按上述结构写入。

## 交互习惯

- 方案先讨论，用户明确表示落盘才创建或修改文件；提问与澄清不构成落盘授权。
- git 写操作（clone / add / commit / push / pull）由用户本人执行；`git fetch` 与 `git ls-remote` 这类非破坏性远端同步可由我直接执行。只读 git 命令可自行跑，代 `git add` 前先说明暂存哪些文件。
- 远程推送约一天一次，由用户在当日收尾统一执行。
- 系统级安装与编译属重型写操作：先给出可粘贴命令，由用户决定执行。
- 实现顺序：正常功能 → 界面样式 → 恶劣条件健壮。
- 文档写最终形态，按树组织；不保留变更痕迹，不靠交叉引用拼成图。
- 跨项目协作靠接口传数据，不留两套真值，不维护臃肿接口或共享代码包；不引入版本握手。
- 默认配置值由主档或资源文件提供，core 不硬编码。
