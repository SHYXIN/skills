---
name: set-dsh-tui-image-fix
description: "过渡补丁：让 dsh-tui 的技能斜杠命令（`/grill-one` 等）能带粘贴的图片。定位本机 dsh-tui 安装拓扑（全局瘦壳启动器 → profile 副本）、版本闸、逐文件备份、替换 4 个编译文件、哈希+标记双重校验，一条命令回滚；`dsh-tui update` 覆盖后可重打。上游 ccch1mneyyy/dsh-TUI#2174 合并后本技能自动失效。手动调用（/set-dsh-tui-image-fix）。"
disable-model-invocation: true
---

# Set dsh-tui Image Fix（技能带图过渡补丁）

把「技能斜杠命令不接受粘贴图片」这个上游缺陷在你本机**先修掉**，等官方版本自带修复后卸载本技能。

## 什么时候用

- 在 dsh-tui 里 `/grill-one`、`/ask-wx` 等技能后粘贴截图，回车弹「`/xx` 不接受图片；草稿已保留」。
- 换新机器、或 `dsh-tui update` 之后补丁被冲掉，需要重打。
- 不需要：官方版本已经带修复（Step 1 会先判，为真就到此为止）。

## 背景（一句话）

`/技能` 在 dsh-tui 里被注册成 DSH 斜杠命令，但注册时没声明 `input.attachments`，composer 的准入判定因此把图片拒在本地；上游修法同样是「声明 attachments + 把已准入的图片转发进同一条用户消息」。

- 上游 issue（含根因、复现、修复分支与补丁）：<https://github.com/ccch1mneyyy/dsh-TUI/issues/2174>
- 修复分支：<https://github.com/SHYXIN/dsh-TUI/tree/fix/skill-command-images>

## 核心事实：补丁打在哪个副本上

dsh-tui 是两层安装，**只有 profile 那份在跑**：

| 位置 | 角色 |
| --- | --- |
| `npm root -g` 下的 `@deepseek-harness-tui/dsh-tui`（Windows 常见为 `C:\nvm4w\nodejs\node_modules\...`） | 全局启动器（瘦壳）：自举、版本对齐，然后把执行**委托**给 profile 副本 |
| `%USERPROFILE%\.dsh\profiles\dsh-tui\node_modules\@deepseek-harness-tui\dsh-tui` | profile 副本：真正加载 `lib/types/dsh-adapter/host-entry.js` 在跑 |

所以补丁只落在 **profile 副本**的 `lib\types\` 下 4 个文件：

```
lib/types/i18n.js                                 新增一个内部 hint 键
lib/types/dsh-adapter/channel/skill-catalog.js    声明 attachments + 转发图片
lib/types/dsh-adapter/channel/composer-images.js  bindAdmittedImages：认领已存引用，不重复存字节
lib/types/dsh-adapter/channel/extensions.js       把已准入的图片接进技能投递
```

**版本闸**：`assets/` 里的编译产物构建自 **dsh-tui 0.20.2** 源码，只能打到同版本安装上。宿主需要 `dsh` / `dsh-commands` 0.2.x（`input.attachments` 自 dsh-commands 0.1.5 起提供）；更老的宿主只会退化成「仍然拒绝」，不会崩。

## Step 1 — 先判是否还需要

```powershell
$pkg = Join-Path $env:USERPROFILE '.dsh\profiles\dsh-tui\node_modules\@deepseek-harness-tui\dsh-tui'
(Get-Content "$pkg\package.json" -Raw | ConvertFrom-Json).version
Select-String -Path "$pkg\lib\types\dsh-adapter\channel\extensions.js" -Pattern 'bindAdmittedImages' -Quiet
```

- 第二条输出 `True` → 已经带修复（打过补丁，或官方版已修），**到此为止**。
- `False` 且版本为 `0.20.2` → 进 Step 2。
- 版本不是 `0.20.2` → 停：assets 不匹配新版本，等本技能更新，或改走源码构建。

## Step 2 — 打补丁

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "$env:USERPROFILE\.agents\skills\set-dsh-tui-image-fix\scripts\apply.ps1"
```

脚本依次做：定位 profile 副本 → 版本闸（不符则拒绝）→ 判「已打过」→ 把 4 个原文件备份到 `~\.dsh\backups\dsh-tui-image-fix-<时间戳>\`（含 `manifest.json` 与逐文件哈希）→ 覆盖 → 哈希校验 + 标记校验。

- 校验失败会**自动回滚**并打印备份路径。
- 目标不在默认位置时加 `-TargetDir <dsh-tui 包目录>`。
- 版本不符但确认目录结构一致时可加 `-Force`（自负风险）。

## Step 3 — 验证（必做）

1. **关掉所有 dsh-tui 窗口再重开**（进程不热更新，只重启其中一个不算）。
2. 进任意会话，输入 `/grill-one` 后 `Ctrl+V` 粘一张截图，回车。
3. 预期：直接发出，对话里是 `/grill-one … [Image #1]` 加图片，不再出现「不接受图片」。
4. 边界反例：`/model` 这类本地命令贴图仍会被拒并保留草稿——那是正确行为。

## Step 4 — 回滚 / 卸载

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "$env:USERPROFILE\.agents\skills\set-dsh-tui-image-fix\scripts\rollback.ps1"
```

默认取 `~\.dsh\backups\dsh-tui-image-fix-*` 里最新一份；备份被挪动时用 `-BackupDir` / `-TargetDir` 指定。重启后回到官方行为。

## 维护者修好之后

- 新版发布后先跑 Step 1：`bindAdmittedImages` 为 `True` 就说明官方已带修复，直接 `dsh-tui update`，然后卸载本技能。
- 本技能**不会阻止官方更新**：`dsh-tui update` / `dsh plugin add` 会把 4 个文件换回发行版内容，补丁自动失效（表现为技能又开始拒图），重跑 Step 2 即可。

## 坑速查表

| 症状 | 原因 | 解法 |
| --- | --- | --- |
| 打完补丁行为没变 | 没重启；或跑的不是 profile 副本（`DSH_TUI_NO_DELEGATE=1`、路径 B 的 `dsh --profile tui`） | 关掉全部实例重开；确认进程加载的是 `~\.dsh\profiles\dsh-tui\...` 那份 |
| `apply.ps1` 报版本不符 | 安装版本 ≠ 0.20.2 | 等本技能跟进新版本，或从源码构建（仓库分支 + `pnpm compile`） |
| 报 already patched 但仍拒图 | 宿主 `dsh-commands` < 0.1.5，descriptor 不认 `attachments` | 升级 `@deepseek-ai/dsh` 到 0.2.x 后重试 |
| `dsh-tui update` 后失效 | 更新覆盖了那 4 个文件（预期行为） | 重跑 Step 2 |
| 只打了全局、没打 profile | 全局是瘦壳，不执行任何 TUI 代码 | 只打 profile（脚本默认就是 profile） |
| 脚本中文乱码 | Windows PowerShell 5.1 对非 ASCII 脚本的编码处理 | 本技能脚本是纯 ASCII，中文只出现在 SKILL.md |
| 想彻底清干净 | 回滚后仍留着备份目录 | `rollback.ps1` 完成后删 `~\.dsh\backups\dsh-tui-image-fix-*` |

## 授权与来源

- 补丁资产（`assets/lib/types/**`）是 [ccch1mneyyy/dsh-TUI](https://github.com/ccch1mneyyy/dsh-TUI)（MIT，Copyright (c) 2026, chimney）在 0.20.2 上应用上述修复后的编译产物；许可全文见 `assets/LICENSE-dsh-TUI`，构建来源见 `assets/PROVENANCE.md`。
- 上游缺陷：<https://github.com/ccch1mneyyy/dsh-TUI/issues/2174>
- 修复分支：<https://github.com/SHYXIN/dsh-TUI/tree/fix/skill-command-images>
- 源码补丁：<https://gist.github.com/SHYXIN/aab1ee21ac25a22dece12c458cbcf2d9>
