# skill-curator —— 市场结构参考

技能启动时读一次。

---

## 三处权威源对比

| 权威源 | 文件 | 承载内容 | 何时为真 |
|---|---|---|---|
| 技能实体 | `skills/<category>/<name>/SKILL.md` | frontmatter (name + description) + 正文 + 脚本 | 用户创建 |
| 注册清单 | `.claude-plugin/plugin.json` | `skills[]` 路径数组（唯一技能清单） | curator 同步 |
| 分类导航 | `README.md` `## 分类导航` | 9 个顶层分类链接 + 一句话用途 | curator 同步（仅分类变更时） |

根 README 不逐技能列清单、不维护目录树、不抄 description；`skills/setup/README.md` 是 `set-*`/`setup-*` 编写参考，不是技能清单。

任一路事件 → 哪些权威源跟着变：

| 事件 | 变更的权威源 |
|---|---|
| 新建 skill | 实体（用户创建）+ 注册清单（curator 同步）；根 README 不动（除非带来新分类） |
| 下架 skill | 注册清单（curator 同步）；实体可选保留或删除（用户决定）；根 README 不动（除非分类变空） |
| category 迁移 | 实体（git mv）+ 注册清单 + 分类导航 |
| description 更新 | 只改实体；根 README 不承载描述，无需同步 |
| 新增 / 删除 / 重命名顶层分类 | 分类目录 + 注册清单路径 + 分类导航 |

---

## plugin.json 格式

```json
{
  "name": "shyxin-skills",
  "skills": [
    "./skills/<category>/<skill-name>",
    ...
  ]
}
```

每条路径必须指向含 `SKILL.md` 的目录。jq 读写示例：

```bash
# 追加
jq --arg p "./skills/research/foo" '.skills += [$p]' .claude-plugin/plugin.json > tmp && mv tmp .claude-plugin/plugin.json

# 移除
jq --arg p "./skills/research/foo" '.skills = [.skills[] | select(. != $p)]' .claude-plugin/plugin.json > tmp && mv tmp .claude-plugin/plugin.json
```

---

## README.md 分类导航位置

`## 分类导航` 下方每类一行：

```
- [<category>](./skills/<category>/) — <一句话用途>
```

- 只在新增 / 删除 / 重命名顶层分类时增删改这一行。
- 不写技能列表（`- **<skill>** — ...`）、不写目录树、不写单技能更新命令清单。
- 新增 / 迁移分类后确认：`skills/` 顶层目录集合 == 分类导航类别集合。

---

## Git 同步规范

- commit message 类型：`feat: add <skill>` / `chore: remove <skill>` / `chore: sync registry` / `refactor(skills): ...`
- 一次 curator 调用对应一个 commit（大改动也合一个）
- push 永远由用户在外部触发（curator 不 push）
