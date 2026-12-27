---
name: app-sprite-forge-usage
description: "2D 游戏美术（Agent Sprite Forge）路由：要做游戏角色 / 怪物 / 道具 / 图标的 sprite、动作动画、sprite sheet、tilemap / 地图、视差背景、FX 或可玩的 2D 场景时，先 load Agent Sprite Forge 的 5 个 skill（generate2dsprite、video2dsprite、generate2dmap、generate2dmedia、codeart2d）。没装走 /set-app-sprite-forge。"
---

# App Sprite Forge Usage（游戏美术前先 load 对应 skill）

做 2D 游戏美术时，按任务 load 对应的 Agent Sprite Forge skill。它们是同一套 5 个，互相用相对路径找对方（`<skill-dir>/../video2dsprite`），要整组装。

## 路由表

| 要做的事 | 先 load |
|---|---|
| 角色 / 怪物 / Boss / 道具 / 图标 / FX 的 master still、sprite sheet、帧包；导出 Aseprite JSON、Godot SpriteFrames / Sprite3D | `generate2dsprite` |
| 把 approved master still 变成整套动作动画：每个动作一段 image-to-video → 去背 / 裁帧 / 挑循环 / 时间轴 | `video2dsprite` |
| 俯视 / 横版地图、tilemap、场景、视差背景、HD-2D、碰撞 / 可达性 / 可玩页 | `generate2dmap` |
| 只调生图 / 图生视频（API key 或本地 Codex / Antigravity / Grok） | `generate2dmedia` |
| 用代码画像素图、SVG、UI、图标、FX（不用生图模型） | `codeart2d`（仅用户明确要求或没有生图路由时） |

## 规则

1. **先 load 再开工**：用 `skill` 工具加载上表对应的 SKILL.md 全文，照它的命令与契约做；不要自己另写生成/切图脚本。
2. **没装**：告知用户运行 `/set-app-sprite-forge`；别把社区/自写的 sprite 生成当它。
3. **顺序**：角色先 `generate2dsprite` 产出一个 approved master still，再用 `video2dsprite` 做整套动作；地图走 `generate2dmap`；`codeart2d` 只在用户明确要求或 `route_media` 返回 no-route 时用。
4. **先确认媒体路由**：需要 Python 3.10+、numpy / Pillow / scipy；视频要 ffmpeg 5.1+；生图 / 生视频走已配置 API key（**计费**）或本机已登录的 Codex / Antigravity / Grok CLI。按 skill 的 Capability check 报告路由，不自己配/换 key。
5. **不管**：游戏 UI 参考（`opengame-gui`）、普通图表（`diagram-design` / `tui-diagram`）、非游戏 2D 设计；也不代替引擎/游戏逻辑开发。

来源：https://github.com/0x0funky/agent-sprite-forge
