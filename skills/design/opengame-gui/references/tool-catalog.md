# OpenGame GUI 工具与筛选值参考

来源：`https://gui.opengame.io/mcp`（MCP server `opengame-gui`，远程 streamable HTTP，无需 API key）。以下为 2026-12-22 实测。

## 数据模型

- **set（套）**：一个原创游戏概念的一整套界面（5–15 张屏，同一画风，灵感来自一款已发行游戏）。slug 用于 `get_set` / `get_screen` / `get_gameplay_video`。
- **screen（屏）**：单张 1920×1080 界面图，属于某个 set，有 `screen` slug、`type` / `category`、`label`。
- 当前快照：1574 sets、15112 screens、`sets_with_video` 1574；所有屏与情节片段都是 AI 生成的原创概念，不是游戏截图/实机。
- 大多数结果带 `video` / `gameplay_video` 对象：`mp4`(1080)、`mp4_720`、`preview`(480 无声)、`poster`(webp)、`seconds` 6、`width` 1920、`height` 1080、`audio`、`from_screen`、`page`、`generated_with` "Veo 3.1 Fast"。

## 工具

### `list_types`

无参数。返回 JSON 文本：

```json
{
  "sets": 1574,
  "screens": 15112,
  "sets_with_video": 1574,
  "categories": [{"category":"play","label":"In play","types":[{"type":"hud","label":"HUD","screens":2727}]}],
  "styles": [{"style":"pixel-art","label":"Pixel art"}],
  "genres": [{"genre":"rpg","label":"RPG"}],
  "platforms": ["PC","PlayStation","Xbox","Nintendo","Sega","VR","Arcade and mobile"],
  "eras": ["1980s","1990s","2000s","2010s","2020s"],
  "views": ["First person","Third person","Top down","Side on","Mixed"]
}
```

### `search_screens`

参数（全部可选，`additionalProperties: false`）：

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `query` | string | 游戏名、系列名或画面标签里的词；有 filter 时可省 |
| `type` | string[] | 屏类型，合法值见下表 |
| `category` | string | `start`、`play`、`setup`、`gear`、`growth`、`world`、`outcome`、`system` |
| `style` | string[] | 见「美术风格」 |
| `genre` | string[] | 见「品类」 |
| `platform` | string[] | 见「平台」 |
| `era` | string[] | 见「年代」 |
| `view` | string[] | 见「视角」 |
| `has_video` | boolean | 只要带 gameplay clip 的套 |
| `limit` | integer | 1–100，默认 24 |
| `offset` | integer | ≥0，翻页 |

返回 JSON 文本顶层：`total_screens`、`total_sets`、`offset`、`limit`、`results[]`，可能出现：
- `not_understood`: 被忽略的筛选值字符串数组（如 `style "steampunk"`）
- `hint`: 如何修正的提示
- `did_you_mean`: 服务端猜测的近似合法值（有则优先按它重搜）

每条 `results[]` 字段：`set`、`title`、`inspired_by`、`style`、`year`、`video`、`screen`、`label`、`type`、`type_label`、`category`、`width`、`height`、`image`(1920)、`image_960`、`image_480`、`page`、`generated_with`（当前 "Nano Banana 2"）、`gameplay_video`。

### `search_sets`

参数与 `search_screens` 完全相同（`query` 可搜游戏名/系列/风格/标签词）。返回 `total_sets`、`offset`、`limit`、`results[]`；每条 set 有 `set`、`title`、`inspired_by`、`franchise`、`style`、`style_label`、`genres`、`year`、`platforms` 等摘要。同样检查 `not_understood` / `hint` / `did_you_mean`。

### `get_set`

参数：`set`（必填 slug）。返回 JSON 文本：`set`、`title`、`inspired_by`、`franchise`、`style`、`style_label`、`genres`、`year`、`platforms`、`view`、`look`（风格描述）、`screens[]`（每屏 `screen`、`label`、`type`、`type_label`、`category`、`width`、`height`、`image`、`image_960`、`image_480`、`page`、`generated_with`）、`video`。另有一条文本块描述 gameplay clip 地址与许可。

### `get_screen`

参数：`set`、`screen`（必填），`include_image`（boolean，默认 true）。

- 默认返回 3 个内容块：JSON 详情文本 + gameplay clip 文本 + `image/webp`（960px）图片块。
- 详情包含该屏与所在 set 的元数据、`image`（1920 URL）、`image_960`、`image_480`、`page`、`video`。
- 实测 `include_image:false` 只返回文本块；偶尔出现一次瞬时 `internal` RPC 错误，重试即可。

### `get_gameplay_video`

参数：`set`（必填）。只返回文本地址，不内嵌视频：1080p/720p MP4、480 无声预览、poster webp、时长 6 秒、1920×1080、有无声音、对应屏、生成模型 "Veo 3.1 Fast"、许可。MP4 地址加 `&download=1` 可下载为文件。

### `get_my_library`

参数：`limit`（1–100，默认 24）、`offset`（≥0）。读用户在 opengame.io/gui 收藏的 set/screen（最新在前），每项含 set 摘要、是否整库收藏、已保存屏幕及图片地址。

需要 MCP 配置请求头 `Authorization: Bearer <token>`（token 在 `https://opengame.io/settings/tokens` 生成，带 read scope；或 `opengame login`）。没有 token 时返回 `isError: true` 的文本说明如何添加，不是崩溃。

## 筛选枚举（`list_types` 2026-12-22）

### 屏类型 `type` 与类别 `category`（29 类型 / 8 类别）

- **start**：`title` 1507、`main-menu` 991、`save` 97、`loading` 906
- **play**：`gameplay` 1690、`hud` 2727、`dialogue` 222、`pause` 522
- **setup**：`mode-select` 533、`character-select` 197、`lobby` 105、`briefing` 171
- **gear**：`loadout` 497、`inventory` 229、`garage` 164、`shop` 135、`customize` 55
- **growth**：`skills` 210、`roster` 247、`progression` 89
- **world**：`map` 807、`quests` 103、`journal` 177
- **outcome**：`results` 1006、`records` 62、`replay` 36
- **system**：`settings` 1495、`tutorial` 66、`build` 66

### 美术风格 `style`

`stylized-3d`、`realistic`、`fantasy`、`retro-3d`、`pixel-art`、`dark-and-gritty`、`hand-drawn-2d`、`sci-fi`、`minimalist-and-abstract`、`voxel`

### 品类 `genre`

`action-adventure`、`shooter-survival`、`rpg`、`racing-sports`、`platformer`、`puzzle-casual`、`strategy`、`party-social-sandbox`、`simulation-management`、`fighting`

### 平台 `platform`

`PC`、`PlayStation`、`Xbox`、`Nintendo`、`Sega`、`VR`、`Arcade and mobile`

### 年代 `era`

`1980s`、`1990s`、`2000s`、`2010s`、`2020s`

### 视角 `view`

`First person`、`Third person`、`Top down`、`Side on`、`Mixed`

> 数量和合法值随时间变化；不确定或需要最新清单时调 `list_types`，别猜值。

## 实测样例

- `search_screens {query:"zelda", type:["hud"], limit:2}` → `total_screens: 49`、`total_sets: 26`；首条 set `brass-compass-wilds`（The Legend of Zelda / pixel-art / 1986）。
- `search_sets {query:"sci-fi", style:["sci-fi"], limit:2}` → `total_sets: 122`；首条 `momentum-test-crossing`（Portal / sci-fi / 2007）。
- `search_screens {style:["steampunk"], limit:2}` → 返回全部屏但带 `not_understood: ["style \"steampunk\""]` 和 `hint`，说明未按该风格筛选；应改用合法 style。
- `get_set {set:"brass-compass-wilds"}` → `look: "NES-format top-down tiles..."` + 多屏列表 + gameplay clip。
- `get_screen`（`brass-compass-wilds` / `8-bit-torch-lit-cave-elder-sword-gift`）→ 文本详情 + 83532 字节 base64 的 960px webp 图。
