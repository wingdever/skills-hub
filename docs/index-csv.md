# index.csv 约定

## 定位

`index.csv` 位于仓库根目录，是所有技能的**登记表**，也是技能元信息的唯一真值源：来源、归属、版本、标签、依赖都在这里。它可以包含尚未迁入 `skills/` 的技能。每一行代表一个技能，`name` 在表内唯一。技能是否已有本地正文由 `skills/<name>/SKILL.md` 是否存在决定，与登记状态分开看。

## 格式

CSV，UTF-8，首行为表头。解析时对字段名与字段值做 `strip()`，所以字段周围允许空格，但书写时建议不留。数组字段 `tags` / `dependencies` 用**竖线 `|` 分隔**，空单元格表示空数组。表头固定七列、顺序如下：

```csv
name,source,upstream-repository,package,version,tags,dependencies
```

缺列或列名不符的行按无效行忽略；空值保留为空字符串，数组字段解析为空列表。

## 字段

| 字段 | 类型 | 含义 | 取值约定 | 示例 |
|---|---|---|---|---|
| `name` | 字符串 | 技能名 | 与 `SKILL.md` front matter 的 `name` 一致；kebab-case；表内唯一 | `mcp-builder` |
| `source` | 字符串 | 技能目录的**母目录**，也是正文读取路径的起点 | **只记录技能目录的母目录，不写技能名，结尾不留 `/`**——目录名由 `name` 推断，完整路径为 `<source>/<name>/`，路径拼接由程序处理。`./skills` 表示本地实体；其他相对仓库根的路径（含 `../` 指向兄弟项目）从 `<source>/<name>/SKILL.md` 读正文（「只登记不复制」） | `./skills`、`reference/mattpocock-skills/skills/engineering` |
| `upstream-repository` | 字符串 | 上游仓库 URL | `https` URL；自研技能可写本仓库地址或留空 | `https://github.com/anthropics/skills` |
| `package` | 字符串 | 技能所属的包 / 分类 | 小写英文短名，用于分组统计 | `agent-dev`、`kb-tree` |
| `version` | 字符串 | 技能版本 | 语义化版本，如 `0.1.0`；留空表示未标版本 | `0.1.0` |
| `tags` | 数组 | 检索标签 | 多个值用竖线分隔，如 `agent\|research`；为空留空单元格 | `agent\|dev` |
| `dependencies` | 数组 | 依赖的技能名 | 多个值用竖线分隔，如 `kb-tree\|mcp-builder`；为空留空单元格 | `kb-tree` |

数组值内含竖线时该单元格用双引号包裹并按 CSV 规则转义；技能名本身不含竖线，按约定不会有这种情形。

### 与其他文件的分工

- `SKILL.md` 只管 `name` / `description` 与正文，不再有独立的元信息旁文件。
- `eval.jsonl` 管使用反馈（采集机制见 `docs/roadmap.md`）。
- MCP server 返回的 `version` / `tags` / `dependencies` 全部来自 `index.csv`，磁盘上不存在 `meta.json`。

## 状态

登记表中的技能分两种状态，由 MCP server 在返回结果里标记：

- `registered`：登记行存在，且 `skills/<name>/SKILL.md` 存在。server 返回登记元数据与本地正文。
- `registered-external`：登记行存在，`<source>/<name>/SKILL.md` 可读（如 `reference/` 下的上游仓库）。server 从该路径读正文、返回登记元数据；hub 不持有实体，即「只登记不复制」。
- `registered-only`：只有登记行，找不到可读的 `SKILL.md`。server 只返回登记元数据，`description` / `body` 为空，但 `version` / `tags` / `dependencies` 仍来自登记表。

`skills/` 下有正文但 `index.csv` 未登记的技能不进入技能列表；`stats` 会报 `unregistered` 数量，便于发现漏登记。

## 维护规则

- 新增技能先登记 `index.csv`（含 `version` / `tags` / `dependencies`）。
- 本地实体技能的 `source` 写 `./skills`；引用外部仓库技能时写母目录（如 `reference/mattpocock-skills/skills/engineering`），不写技能名、结尾不留 `/`、不复制文件。`upstream-repository` 保留原上游地址。
- 同一母目录下的技能共享一个 `source` 值；技能目录名由 `name` 推断，改 `name` 等于改目录。
- 从「只登记不复制」转为本地实体时，把 `source` 改为 `./skills` 并迁入正文；状态由 `registered-external` 变为 `registered`。
- 版本、标签或依赖变化只改 `index.csv`，不改技能目录里的文件。
- 删除技能时同时删除登记行与 `skills/<name>/`，避免 `registered-only` 残留。
- `name` 变更需同步改 `index.csv`、SKILL.md 的 front matter 与 `~/.agents/skills` 下的软链。
- MCP server 以 `index.csv` 为准；目录扫描只用于补充本地正文，不决定有哪些技能。

## 当前登记

```csv
name,source,upstream-repository,package,version,tags,dependencies
skill-creator,./reference/anthropics-skills/skills,https://github.com/anthropics/skills,agent-dev,,vibe-coding,
mcp-builder,./reference/anthropics-skills/skills,https://github.com/anthropics/skills,agent-dev,,vibe-coding,
kb-tree,../kb-tree/skills,https://github.com/wingdever/kb-tree,kb-tree,0.1.0,,
review-pr,./reference/gitee-agent-skills/mcp-gitee-skills/skills,https://gitee.com/oschina/gitee-agent-skills,gitee,1.0.0,gitee,
... 其余 13 个 gitee 技能同此格式，name 不带 gitee- 前缀 ...
```

21 项的 `source` 指向 `reference/` 下上游 clone 或兄弟项目，为 `registered-external`；本地实体有 `grill-with-wing`（package=commons）、`writing-mermaid`（package=doc-authoring）、`skills-hub`（package=skills-manage）与 `repo-struct`（package=repo-manage）。`repo-slim` 的全文位于 `skills/repo-struct/references/repo-slim.md`，作为分册按需读取，不在 `index.csv` 登记。`grill-with-wing` 是本地 `grill-with-me` 改名版，保留中文触发词与 AskUserQuestion 改编；上游 `grilling` / `grill-me` 作为对照登记。gitee 技能的 `name` 去掉了原 `gitee-` 前缀。
