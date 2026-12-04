# refer.csv 约定

## 定位

`refer.csv` 位于仓库根目录，记录 `reference/` 下每个 git clone 的**目录名 → 上游仓库 → 锁定 commit** 的映射。它服务于重建：换机器或清空 `reference/` 后，按表重建出与 `index.csv` 的 `source` 路径一致的上游副本。

非 clone 的历史目录（如 `reference/skills-base`）不登记在这里；它已在 `OLD-SNAPSHOT.md` 标注为旧快照。

## 格式

CSV，UTF-8，首行为表头，三列固定顺序：

```csv
name,upstream-repository,commit
```

解析时对字段名与字段值做 `strip()`。空 `commit` 表示跟随上游默认分支；但登记技能时建议锁定具体 commit。

## 字段

| 字段 | 含义 | 取值约定 | 示例 |
|---|---|---|---|
| `name` | `reference/` 下的目录名 | 与 clone 目标目录一致；小写英文短名 / kebab-case | `mattpocock-skills` |
| `upstream-repository` | 上游仓库 URL | `https` URL | `https://github.com/mattpocock/skills` |
| `commit` | 锁定的 commit SHA | 完整 40 位 SHA；重建时 `git checkout` 到该版本 | `e4d08bb...` |

## 与 index.csv 的分工

- `refer.csv` 管**上游仓库的重建**：哪些仓库要 clone 到 `reference/` 下、叫什么名字、锁在哪个版本。
- `index.csv` 管**技能的登记**：技能名、元信息、正文路径。它的 `source` 可以指向 `reference/<name>/...`，即 refer.csv 重建出来的目录。
- 两者通过 `reference/<name>/` 这个路径衔接：`refer.csv.name` 决定目录名，`index.csv.source` 引用该目录下的技能母目录。

## 重建步骤

按 `refer.csv` 逐行执行（git 写操作由人执行）：

```bash
cd ~/Projects/skills-hub/reference
git clone <upstream-repository> <name>
cd <name> && git checkout <commit>
```

重建后 `index.csv` 中 `source` 指向的技能目录应重新可读；用 MCP 的 `get_skill` 验证 `registered-external` 状态的技能正文非空。

## 维护规则

- 新增上游仓库时，先在 `refer.csv` 登记并锁定 commit，再 clone。
- 上游更新后，确认 `index.csv` 的 `source` 路径仍有效，再更新 `commit` 字段并 checkout。
- 删除上游引用时，同时删 `refer.csv` 行、`reference/<name>/` 目录，以及 `index.csv` 中 source 指向该目录的技能行。
- `name` 变更需同步改 `refer.csv` 与所有引用它的 `index.csv.source`。

## 当前登记

```csv
name,upstream-repository,commit
mattpocock-skills,https://github.com/mattpocock/skills,e4d08bbd9e963d9c2ffabefe892a6b2e7f3d1ed1
anthropics-skills,https://github.com/anthropics/skills,6e83444ffacecd38b93d1be8381967de84a427f6
gitee-agent-skills,https://gitee.com/oschina/gitee-agent-skills,9a0e48ea716cf2bb3660df5e88d5c14722f47580
```
