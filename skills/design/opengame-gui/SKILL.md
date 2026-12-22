---
name: opengame-gui
description: "做游戏 UI / 游戏界面设计时，用 OpenGame Game UI Database（MCP server `opengame-gui`，工具 `mcp__opengame-gui__*`）按游戏、屏幕类型、美术风格、品类、平台、年代、视角找参考画面与整套界面。自动触发：用户要做游戏 HUD、主菜单、背包、地图、技能树、角色选择、商店、任务、结算、设置等界面，或说「参考某某游戏的界面」「游戏 UI 灵感」「游戏界面风格」「找几个游戏 UI 参考」；也用于为 Sheet / Figma / Web 游戏界面设计收集视觉参考。工具不可用时按 references/setup.md 接入。不用于电子表格；参考图是 AI 生成的概念图，不是真实游戏截图。"
---

# OpenGame GUI（游戏 UI 参考检索）

在动手画游戏界面之前，先用 OpenGame Game UI Database 找到对味的参考，再决定布局、信息层级和美术方向。MCP server 名为 `opengame-gui`，工具在 DSH 里叫 `mcp__opengame-gui__*`（不同客户端前缀可能不同，匹配工具名即可）。

## 核心原则

- **先看再推荐**：用 `get_screen` 真正看过图片后再下「像/适合」的结论；只看标题和 metadata 时明说只做了元数据筛选。
- **给可打开的链接**：推荐每个参考时附带它的 `page` 地址；用户要文件时再给 `image`（1920）/`image_960`/`image_480`。
- **少而准**：第一轮搜 2–6 条，选 2–3 个 `get_screen` 看细节；不要一次把整库图片塞进上下文。
- **参考是灵感，不是素材搬运**：这些是 AI 生成的概念图（Nano Banana 2）/ 概念视频（Veo 3.1 Fast），不是真实游戏截图或实机录像；可以学习构图与信息组织，别把参考里的商标、Logo、角色标识直接搬进产品。

## 工作流

### Step 1 — 明确参考面

从用户 brief 里提取（缺的就合理推断，不要把品味问题全抛回给用户）：

- 参考游戏/系列名（`query`）
- 要做的界面类型（`type`/`category`）——HUD、主菜单、背包、地图、技能树、角色选择、商店、结算、设置等
- 美术风格（`style`）、品类（`genre`）、平台（`platform`）、年代（`era`）、视角（`view`）

不认识合法值就调 `list_types`，不要发明筛选值。全部枚举见 [references/tool-catalog.md](references/tool-catalog.md)。

**完成标准**：能写出一行搜索意图（至少含 `query` 或一个合法 filter，并说明为什么选它）。

### Step 2 — 搜索

- 找**单张界面/同类屏**：`search_screens`。例：`{ "query": "zelda", "type": ["hud"], "limit": 4 }`、`{ "type": ["inventory"], "style": ["dark-and-gritty"] }`。
- 找**一整套界面/完整风格**：`search_sets`，然后对候选调 `get_set` 拿整套屏。
- 用户没指定游戏、只说风格或玩法：用 `style` / `genre` / `era` / `view` 组合探索；也可先 `search_sets` 看概念整包。
- 必须检查返回里的 `not_understood` / `hint`（或 `did_you_mean`）：有被忽略的非法筛选值就按提示改成合法值重搜，不要假装筛选生效了。0 结果就放宽一个维度。

**完成标准**：拿到候选 `set` / `screen` slug，且没有未处理的筛选警告。

### Step 3 — 看图验证

对最相关的 2–3 条候选调用 `get_screen`（`include_image` 默认 `true`，会返回 960px 图；只查元数据才传 `false`）：

- 对照目标评估：构图与焦点、HUD 分区/密度、配色与明暗关系、字体层级、图标语言、可读性与动效线索。
- 用户要动态/实机感参考时，对选定 set 调 `get_gameplay_video`：返回 6 秒 1920×1080 概念片段地址（MP4 1080/720、480 无声预览、poster；MP4 链接加 `&download=1` 可下载）。
- 需要用户收藏/书签过的界面时调 `get_my_library`；它需要 OpenGame token 以 `Authorization: Bearer <token>` 配在 MCP 里，没配就告诉用户去哪配，不要让用户把 token 贴在对话里。

**完成标准**：对推荐的每张图都能说出具体借鉴点（而不只是「好看」）。

### Step 4 — 推荐并落到设计

推荐时每条给出：

- `title` / 屏名 + 灵感来源游戏 `inspired_by` + 风格 `style` + 年份
- 可打开的 `page` 链接
- 1–2 句「值得借什么」和「不要照搬什么」

然后把参考收敛成明确设计决策（布局网格、HUD 安全区、面板密度、色彩角色、字号层级、图标/描边语言、动效意图）再进入绘制：

- 在 **Sheet** 里做界面：配合 `sheet-design-guide` 和 `mcp__sheet__*` 工具，把参考转成原创布局与设计系统。
- 写前端代码：用原创造型/图标与脱敏配色，保留参考的节奏而非复制受保护标识。

**完成标准**：最终方案能指出「哪条设计决策来自哪个参考」，且没有 1:1 复制游戏商标/角色资产。

## 工具速查

| 工具 | 用途 | 关键参数 |
| --- | --- | --- |
| `list_types` | 取合法筛选值、类别与当前数量 | 无 |
| `search_screens` | 按屏搜索 | `query`、`type[]`、`category`、`style[]`、`genre[]`、`platform[]`、`era[]`、`view[]`、`has_video`、`limit`(1–100，默认 24)、`offset` |
| `search_sets` | 按整套界面搜索 | 同上 |
| `get_set` | 取整套屏列表 + 视频信息 | `set`（slug） |
| `get_screen` | 取单屏详情和图片 | `set`、`screen`、`include_image`（默认 true） |
| `get_gameplay_video` | 取 6 秒概念视频地址 | `set` |
| `get_my_library` | 读用户收藏库 | `limit`、`offset`（需 Bearer token） |

当前库快照（2026-12-22）：1574 套、15112 张屏、1574 套都有 gameplay clip。完整参数、枚举值与返回字段见 [references/tool-catalog.md](references/tool-catalog.md)。

## 授权与内容说明

- 图片与视频**免费使用，但不能转售图片本身**（视频同理不可转卖）；灵感来源游戏的商标/角色等权利仍归其所有者。
- 每张屏的 `generated_with`（当前为 `Nano Banana 2`）和视频的 `generated_with`（`Veo 3.1 Fast`）标明生成模型；被问到再说明即可。
- 向用户展示时称为「OpenGame 的概念参考图」，不要称为真实游戏截图。

## 接入与排障

工具列表里没有 `opengame-gui` 的 MCP 工具时：检查 DSH profile 配置里的 `mcp-opengame-gui`，确认代理（部分网络直连 `gui.opengame.io` 会超时）与重启生效；配置片段、代理写法、其他客户端接入和回滚见 [references/setup.md](references/setup.md)。
