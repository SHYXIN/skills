---
name: video-usage
description: "视频剪辑 / 配音路由：用户要剪视频、改片、加旁白或字幕、片头标题、竖屏短视频、把脚本变视频时用。先 load 官方 `splice` skill 管剪辑/渲染；配音与 SRT 按本技能走 edge-tts + split_srt.py。缺工具走 /set-video。"
---

# Video Usage（剪视频 / 配音前先 load splice）

做视频剪辑、配音或字幕时按这里路由。`set-video` 只管装（手动调用）；本技能管怎么用。

## 先 load

- 官方 **`splice`** skill：所有剪片、字幕、转场、渲染命令以它为准（命令表在它的 `references/commands.md`）。
- `edge-tts` 没有官方 skill，按下面的流程走。

## 快速流程

1. 先确认：`splice --version`、`splice doctor`、`edge-tts --version`。缺工具就告诉用户运行 `/set-video`，别从零手搓 ffmpeg 管线。
2. 旁白 + SRT：

   ```powershell
   edge-tts --voice zh-CN-XiaoxiaoNeural --rate=+5% --text "旁白文案……" `
     --write-media narration.mp3 --write-subtitles narration.srt
   ```

   其他中文音色：`zh-CN-YunxiNeural`、`zh-CN-XiaoyiNeural`、`zh-CN-YunyangNeural`。
3. 长字幕拆短：

   ```powershell
   python "$env:USERPROFILE\.agents\skills\set-video\scripts\split_srt.py" `
     narration.srt narration.fixed.srt --max-chars 18
   ```

   1280×720 默认 18 字/条；9:16 用 `--max-chars 10`～`12`。
4. `splice init` → `add` / `trim` / `text` / `audio` / `caption` / `key` → `splice render --preview` → `splice render -o out.mp4 --loudnorm` → `splice frames --at "1,6,14" -o stills` → **打开 PNG 看帧**（字幕溢出只能看帧发现）。
5. 完整命令、参数和替换项看 `splice` skill，不要另编一套 ffmpeg 命令。

## 实测坑（2026-12-26，splice 0.1.7 / edge-tts 7.4.2）

- PowerShell 逗号参数要加引号：`--at "0.5,0.5"`、`frames --at "1,6,14"`。
- `splice key` 的目标是层名：主轨叫 `main`，不是 clip id。
- `frames` 必须在正式 `render`（不是 `--preview`）之后。
- 默认没有 ASR provider（whisper/gemini/deepgram 全没 key）：用自己生成的 SRT + `caption`，别硬走 `transcribe`。
- 旁白/配乐走 `splice audio <file>`；`layer add` 层的音频会被丢弃。
- 中文字体通常走 libass 回退能渲染；出现方块再换 CJK 字体。

## 边界

- 只做剪辑 / 配音 / 字幕；AI 生图生视频（Agent Sprite Forge）不归这条。
- 不覆盖用户原文件；先用 `--preview` 和抽帧验证。
