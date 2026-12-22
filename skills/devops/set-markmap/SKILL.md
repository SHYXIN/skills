---
name: set-markmap
description: "在本机安装/更新 mindmap-markmap-viewer 技能（Markdown 大纲 → 单文件离线交互思维导图，markmap.js：缩放/折叠/导出 SVG·PNG）并同步到各 agent 技能目录（~/.agents/skills 为主；检测到 Claude Code / Codex / CodeBuddy / WorkBuddy / OpenCode 的 skills 目录就幂等复制）；随包附带通用生成脚本 build_mindmap.py（自动补预设、展开层级、关键词过滤，输出单文件离线 HTML，并固化 100vh 自适应高度 + 窗口 resize 自动 fit 修复，解决地图下半部分被 888px 固定高度截断），含验收、用法速查、排障与回滚；不负责从 PDF/网页抽大纲（Mindlm MCP 的活）、不产出 .xmind。用户手动调用（/set-markmap）。换新机器配思维导图技能、更新 markmap skill、把 Markdown 大纲出成交互 HTML 时用。"
disable-model-invocation: true
---

# Set Markmap（安装 markmap 技能 + 一键生成离线思维导图）

把 `mindmap-markmap-viewer`（第三方 MIT 技能）装进本机各 agent 的技能目录，并附带一个通用生成脚本：任意 Markdown 大纲 → 单文件离线交互 HTML 思维导图。

- 上游：https://github.com/Jaderson-bit/mindmap-markmap-viewer （MIT，作者 Jaderson Vargas）
- 主安装位置：`~/.agents/skills/mindmap-markmap-viewer`
- 本 skill 自带：
  - `scripts/install.py` — 安装/更新 markmap 技能，并同步到检测到的其他 agent 目录
  - `scripts/build_mindmap.py` — Markdown 大纲 → 单文件离线 HTML（含 100vh 自适应 + 自动 fit 修复）
  - `assets/demo.md` — 冒烟测试用的小大纲

## 核心认知

```text
mindmap-markmap-viewer {
  输入: Markdown 大纲（# 标题 + 缩进 2 空格的 - 列表 + 可选 frontmatter）
  处理: 上游 scripts/render_markmap.py（Python 标准库，无第三方依赖）
        apply_presets / set_expand_level / filter_markmap / build_html
  输出: 单个 .html 文件（内嵌 d3 + markmap-lib/view/toolbar，无 CDN、离线可开）
  交互: 缩放、平移、适应窗口、展开/折叠全部、导出 SVG / PNG
}

本 skill 的 build_mindmap.py {
  自动读取并补全 frontmatter 预设（不覆盖已有值）
  --expand-level N 覆盖 initialExpandLevel（-1 = 全部展开）
  --search QUERY   调 filter_markmap，只保留命中节点 + 祖先/子孙上下文
  生成后把上游写死的 #markmap 高度(888px) 改成 100vh + min-height:280px
  追加窗口 resize 自动点击「Fit window size」重新适配的脚本
}
```

- **为什么需要 `build_mindmap.py`**：上游 `write_mindmap()` / `build_html()` 生成的页面把地图容器固定成 `height: 888px`。当浏览器/预览面板比 888px 矮（例如 1453×722 的侧栏），地图下半部分会落在可视区外，看起来像“被盖住了”；点「展开全部」后更容易超出。改成 `100vh` 后，无论窗口多高，初始加载与展开全部都会 fit 到可见区域（展开全部时上游 `rerender()` 本身会调用 `mm.fit()`）。
- **Python 即可，不需要 Node**（上游渲染库是随包 vendored 的，由 Python 脚本内联进 HTML）。
- 工具栏没有实时搜索框；关键词搜索用 `--search` 重新生成为过滤版。
- 不做：从 PDF/网页/长文抽大纲（那是 Mindlm MCP 等工具的活）；不产出 `.xmind`（XMind 桌面用 `/xmind`）。

## 前置

- `git` 在 PATH 中（安装/更新时 clone 上游用；更新脚本也支持本地目录源）
- Python 3.8+（只用标准库）
- 能访问 GitHub（失败时走代理或手动 clone 后用 `--source <本地目录>`）

## Step 1：安装 / 更新 / 同步

```powershell
$SKILL = "$env:USERPROFILE\.agents\skills\set-markmap"
python "$SKILL\scripts\install.py"
```

脚本做的事（幂等，可反复执行 = 更新到上游最新 `main`）：

1. `git clone --depth 1 https://github.com/Jaderson-bit/mindmap-markmap-viewer.git` 到临时目录，校验 `SKILL.md`、`scripts/render_markmap.py`、`assets/vendor/` 存在
2. 安装到 `~\.agents\skills\mindmap-markmap-viewer`（已存在则覆盖更新，不复制 `.git`）
3. 检测下列**已存在**的 agent skills 目录，各复制一份 `mindmap-markmap-viewer`：
   `~\.claude\skills`、`~\.codex\skills`、`~\.codebuddy\skills`、`~\.workbuddy\skills`、`~\.config\opencode\skills`；不存在的目录直接跳过，不创建
4. 打印上游 commit、安装/同步路径

选项：

| 参数 | 作用 |
| --- | --- |
| `--no-sync` | 只装 `~\.agents\skills`，不复制到其他 agent 目录 |
| `--source <url或本地目录>` | 换上游源；本地目录直接复制（离线/测试用），默认官方 GitHub |

验收（完成标准）：

```powershell
Get-ChildItem "$env:USERPROFILE\.agents\skills\mindmap-markmap-viewer" | Select-Object -ExpandProperty Name
# 应看到：SKILL.md scripts assets references LICENSE README.md 等
Test-Path "$env:USERPROFILE\.agents\skills\mindmap-markmap-viewer\scripts\render_markmap.py"   # True
```

装完新开一个 agent 会话（或重启），`mindmap-markmap-viewer` 技能才会出现在技能清单里。本 skill 本身由技能仓库安装到各 agent；若当前只在 `~\.agents\skills\set-markmap`，路径就按实际的 skill 目录调整。

## Step 2：把 Markdown 大纲生成思维导图

```powershell
$SKILL = "$env:USERPROFILE\.agents\skills\set-markmap"
python "$SKILL\scripts\build_mindmap.py" .\outline.md
# 默认输出 .\outline.html

python "$SKILL\scripts\build_mindmap.py" .\outline.md -o .\outline.html --expand-level 3
python "$SKILL\scripts\build_mindmap.py" .\outline.md --expand-level -1        # 全部展开
python "$SKILL\scripts\build_mindmap.py" .\outline.md --search "显卡"          # 关键词过滤版
```

冒烟测试（用自带 demo）：

```powershell
python "$SKILL\scripts\build_mindmap.py" "$SKILL\assets\demo.md" -o "$env:TEMP\mindmap-demo.html"
Start-Process "$env:TEMP\mindmap-demo.html"   # 应看到可缩放/折叠的思维导图
```

`build_mindmap.py` 选项：

| 参数 | 默认 | 作用 |
| --- | --- | --- |
| `-o, --output` | 输入文件同目录同名 `.html` | 输出 HTML 路径 |
| `--expand-level N` | 沿用 frontmatter / `apply_presets` 自动值 | 初始展开层级；`-1` = 全部展开 |
| `--search QUERY` | 不过滤 | 关键词过滤（去重音、大小写不敏感），保留命中节点及其祖先/子孙，自动全展开 |
| `--background COLOR` | `#0a0f14` | 深色背景色（白字必须配深色底，别改透明） |
| `--skill-dir PATH` | 自动在 `~/.agents/skills`、`~/.claude/skills`、`~/.codex/skills`、`~/.codebuddy/skills`、`~/.workbuddy/skills`、`~/.config/opencode/skills` 里找 `mindmap-markmap-viewer` | 指定 markmap skill 根目录 |

脚本会打印输出路径、大小、是否单文件离线、是否含 `height:100vh` 修复。

## Step 3：验收清单

```powershell
$out = "$env:TEMP\mindmap-demo.html"
$h = Get-Content $out -Raw
"size KB: " + [math]::Round((Get-Item $out).Length / 1KB)
"offline: " + ((-not ($h -match '<script[^>]+src=')) -and (-not ($h -match '<link[^>]+href=')))
"has 100vh: " + ($h -match 'height:100vh')
"has toolbar: " + ($h -match 'mm-toolbar-item')
"has refit script: " + ($h -match 'Fit window size')
```

完成标准：

1. `offline: True`（单文件，无外部 `<script src>` / `<link href>`，断网双击可开）
2. `has 100vh: True`、`has refit script: True`（不是 888px 固定高度）
3. 浏览器里能看到整棵树，包括最底部节点；右下角工具栏有 7 个按钮（放大/缩小/适应窗口/展开全部/折叠全部/导出 SVG/导出 PNG）
4. 在较矮的预览窗口（例如 1453×722）里打开，底部节点不被截断；拖动窗口大小后地图自动重新 fit
5. 点「展开全部」、折叠、导出 SVG 都能用

## Step 4：Markdown 大纲怎么写

```markdown
---
markmap:
  initialExpandLevel: 3   # 初始展开几层；-1 = 全部
  maxWidth: 380
  colorFreezeLevel: 2
---

# 根节点

## 分支 A
- 子项
  - 说明写在子节点的子节点里
### 子分支
- 叶子

## 分支 B
- 子项
```

- 层级来自 `#` 标题和缩进的 `-` / `*` / `+` / 编号列表；**每级缩进 2 个空格**（Tab 也可，但不要混用）
- 标签保持 1–3 个词；长解释放到子节点（term → 子节点写解释）
- 根下 5–8 个主分支，每个分支 3–6 个子节点，深度尽量均衡
- 节点文本里可以自由写 `<`、`>`、`&`，**不要手动转义**（`build_html` 会处理）
- frontmatter 只能有一个 `---` 块；不要堆第二个
- 想改展开层级优先用 `--expand-level`，不用手改 frontmatter

上游完整作者规则见 `~/.agents/skills/mindmap-markmap-viewer/SKILL.md`。

## 排障速查

| 症状 | 原因 | 解法 |
| --- | --- | --- |
| 地图下半部分看不到 / 像被块东西盖住 | 用了上游 `write_mindmap()` 生成的固定 `888px` 高度，或旧 HTML；预览窗口更矮 | 用 `build_mindmap.py` 重新生成（内置 100vh + refit）；旧文件可先点右下角「Fit window size」；检查 HTML 里是 `height:100vh` |
| 点「展开全部」后又看不全 | 旧 HTML 只有初始 fit；固定高度容器 | 重新生成；新版展开后上游会 `fit()`，resize 也会自动 fit |
| 打开一片白 / 看不到字 | 白色字体配了白/透明背景（上游 `build_html` 自带深色底；自己拼 HTML 时漏了） | 用 `build_html` / `build_mindmap.py`，不要传 `background="transparent"` 除非宿主确定是深色 |
| 地图空白或节点被截断 | 源里出现 `</div>` 等标签/未转义，或 frontmatter 重复 | 节点原样写文本，不手动转义；只保留一个 frontmatter；用 `build_mindmap.py` 重新生成 |
| `--search` 生成空白 | 关键词无命中（`filter_markmap` 故意返回空） | 换关键词；脚本会提示匹配数并退出 |
| 提示找不到 markmap skill | 没跑安装，或在非默认路径 | 先跑 `install.py`；或 `--skill-dir` 指定 `mindmap-markmap-viewer` 根目录；确认存在 `scripts/render_markmap.py` |
| `git clone` 失败/超时 | 网络或代理 | 设置 `HTTPS_PROXY` 后重试，或手动 clone 后 `install.py --source <本地目录>` |
| agent 里没有 `/set-markmap` 或思维导图技能 | 技能装到了别处 / 未同步对应 agent / 会话未重启 | 检查目标 agent 的 `skills` 目录是否有 `set-markmap` 与 `mindmap-markmap-viewer`；重启会话 |
| `python` 不是可识别命令 | Windows 只有 `py` 启动器或没装 Python | 用 `py -3` 或完整 `python.exe` 路径；脚本仅需 Python 3.8+ 标准库 |
| 地图中文/其他语言标签乱 | 源文件编码不是 UTF-8 | 大纲存成 UTF-8（无 BOM 或有 BOM 均可） |

## 更新与回滚

- **更新 markmap 技能**：重跑 `install.py` 即可拉取上游最新 `main` 并覆盖各 agent 副本；生成的 HTML 不受影响（HTML 是独立快照）
- **回滚**：删除 `~/.agents/skills/mindmap-markmap-viewer` 以及各 agent skills 目录下的同名目录；若不再需要本 skill，再删除各 agent 目录的 `set-markmap`
- 已生成的 `.html` 文件是自包含的，即使删掉技能目录也能继续打开

## 来源

- 上游仓库与文档：https://github.com/Jaderson-bit/mindmap-markmap-viewer （MIT；`SKILL.md` / `scripts/render_markmap.py` / `assets/vendor/`）
- 目录收录：https://ai-powered.com/skills/mindmap-markmap-viewer
- 888px 截断问题与 100vh 修复：在 `llmfit-learn` 项目生成 `hardware-mindmap.html` 时实测（1453×722 @2x 下底部“机房”分支被截），修复为 `height:100vh` + `Fit window size` 自动 refit
