---
name: set-video
description: "在一台新机器上安装/升级 agent 视频剪辑与配音工具链：splice-cli（agent-first 视频剪辑 CLI，MIT，npm splice-cli，JSON 项目 + ffmpeg 渲染，自带 splice skill）+ edge-tts（微软 Edge 神经语音 CLI，免费无 API key，输出 MP3 + SRT）→ 检测现有安装 → npm/uv 安装 → 把 splice skill 同步到检测到的 agent 技能目录 → 用 scripts/split_srt.py 把 edge-tts 过长的 SRT 按标点拆短（不拆会溢出画面）→ 跑 scripts/smoke-video.ps1 端到端冒烟（中文旁白→拆字幕→splice 剪辑/标题/缩放/烧字幕/响度归一→ffprobe/帧校验）。不默认装 ASR key、付费 TTS、ElevenLabs 或 eva 等模板 skill。用户手动调用（/set-video）。换新电脑准备 agent 剪辑配音、或升级 splice/edge-tts 时用。"
disable-model-invocation: true
---

# Set Video（新机器备好 agent 剪辑 + 配音）

给新电脑安装 agent 可直接驱动的视频剪辑与配音工具链：

- [matthew-eth724/splice-cli](https://github.com/matthew-eth724/splice-cli)（MIT，npm `splice-cli`）：agent-first 的剪辑 CLI，一个 JSON 项目 + 类型化命令改剪，ffmpeg 渲染，带缓存；包内自带官方 `splice` skill。
- [rany2/edge-tts](https://github.com/rany2/edge-tts)（LGPLv3；`srt.py` 为 MIT）：微软 Edge 在线神经语音 CLI，免费、无需 API key，一条命令出 MP3 + SRT，支持中文音色；原仓库无官方 skill（仅 CLI）。

## 装什么 / 不装什么

```text
set-video {
  剪辑 CLI: splice（npm -g splice-cli，Windows x64 预编译二进制）
            + 官方 splice skill → splice-skill 自动写 ~/.claude/skills、~/.agents/skills；
              脚本再对检测到的 codebuddy / workbuddy / codex / opencode / cursor / copilot / gemini 目录补 --dir
  配音 CLI: edge-tts（uv tool install edge-tts → ~/.local/bin/edge-tts.exe；原仓库无官方 skill）
  辅助脚本: scripts/split_srt.py（SRT 长句按标点拆短，防字幕溢出）
  验收:     splice doctor + scripts/smoke-video.ps1（edge-tts → 拆字幕 → splice 出片 → ffprobe/响度/帧）
  不默认做: ASR provider key（whisper / Gemini / Deepgram）、付费 TTS、ElevenLabs、eva 等模板 skill
}
```

## 新机器使用顺序

```text
新电脑 {
  1. /set-video        ← 本技能（splice-cli + edge-tts + splice skill）
  2. 让 agent 用 splice + edge-tts 剪片/配音（见 Step 3）
}
```

## Step 1：运行安装脚本

```powershell
$SET = "$env:USERPROFILE\.agents\skills\set-video"
powershell -NoProfile -ExecutionPolicy Bypass -File "$SET\scripts\install-video.ps1"
# 只装工具、不跑冒烟：-SkipSmoke   不同步 splice skill：-SkipSkillSync
```

前置：Node.js + npm（装 splice-cli）、uv（装 edge-tts）、Python 3（跑 `split_srt.py`）；`ffmpeg`/`ffprobe` 缺失时脚本会尝试 `splice ffmpeg install`。

脚本做的事：检查 node/npm/uv/python → `npm install -g splice-cli` → `uv tool install edge-tts`（已装则 `uv tool upgrade`）并确保 `~/.local/bin` 在 PATH → `splice --version` → `splice doctor`（失败尝试 `splice ffmpeg install` 后复检）→ `splice-skill` 及对各 agent 目录 `--dir` 同步官方 `splice` skill → 跑 `smoke-video.ps1`。

**完成标准**：输出 `VIDEO_ENV_READY`；冒烟输出 `[ok] VIDEO_SMOKE_PASS`；`splice --version` 有版本号、`splice doctor` 的 `ok` 为 `true`。

非 Windows（macOS/Linux）手动等价命令：

```bash
npm install -g splice-cli
uv tool install edge-tts
splice --version && splice doctor
splice-skill            # 自动写已存在的 ~/.claude/skills、~/.agents/skills、~/.pi/agent/skills
pwsh <此技能目录>/scripts/smoke-video.ps1
```

## Step 2：手工验证

```powershell
splice --version
splice doctor                  # 关注 ok=true、encoders.libx264、filters.libass、font 非空
Get-Content "$env:USERPROFILE\.agents\skills\splice\SKILL.md" -TotalCount 6
powershell -NoProfile -ExecutionPolicy Bypass -File "$env:USERPROFILE\.agents\skills\set-video\scripts\smoke-video.ps1"
# 完成标准: [ok] VIDEO_SMOKE_PASS
```

装完新开一个 agent 会话，`splice` 与 `set-video` 才会出现在技能目录缓存里。

## Step 3：剪辑 + 配音工作流（给 agent 的速查）

先加载 `splice` skill，按它的闭环走：`doctor → inspect → 编辑命令 → render --preview → 看帧 → 正式 render`。

典型"脚本 → 旁白 → 成片"管线：

```powershell
# 1) 生成旁白 + 字幕（中文音色示例；其他：zh-CN-YunxiNeural / zh-CN-XiaoyiNeural / zh-CN-YunyangNeural）
edge-tts --voice zh-CN-XiaoxiaoNeural --rate=+5% --text "旁白文案……" `
  --write-media narration.mp3 --write-subtitles narration.srt

# 2) 长 cue 按标点拆短（1280x720 默认 18 字/条；9:16 用 --max-chars 10~12）
python "$env:USERPROFILE\.agents\skills\set-video\scripts\split_srt.py" `
  narration.srt narration.fixed.srt --max-chars 18

# 3) splice 工程：加画面 → 对齐旁白时长 → 标题/旁白/字幕/推近 → 渲染
splice init --size 1280x720 --fps 30
splice add base.mp4
splice trim clip_1 --from 0 --to 16.3
splice text "标题" --from 0.4 --to 5 --pos top-left --size 46
splice audio narration.mp3
splice caption narration.fixed.srt
splice key main --t 0 --zoom 1.0 --at "0.5,0.5"
splice key main --t 16 --zoom 1.12 --at "0.5,0.5"
splice render --preview --no-progress
splice render -o out.mp4 --loudnorm --no-progress
splice frames --at "1,6,14" -o stills      # 必须打开 PNG 看
```

常用命令：`add` / `trim`（`--words`、`--from --to`）/ `cut`（`--fillers`、`--silences`、`--words`）/ `speed` / `ramp` / `text` / `image` / `layer add` / `key` / `grade` / `audio` / `duck` / `caption` / `transcribe` / `render --preset reels|shorts|youtube` / `frames --sheet` / `inspect` / `list` / `plan` / `undo`。完整命令表在 `splice` skill 的 `references/commands.md`。

## 实测坑（Windows，2026-12-26，splice 0.1.7 / edge-tts 7.4.2）

| 坑 | 现象 | 解法 |
| --- | --- | --- |
| PowerShell 逗号参数被拆 | `splice key ... --at 0.5,0.5` 报 `usage` / `bad time` | 逗号参数必须加引号：`--at "0.5,0.5"`、`frames --at "1,6,14"` |
| key 的目标是层名不是 clip id | `splice key clip_1` 报 `no layer clip_1` | 底层主轨叫 `main`：`splice key main ...` |
| `frames` 必须正式渲染后 | `--preview` 后跑 `frames` 报 `nothing_rendered` | 先 `splice render -o out.mp4`，再 `splice frames` |
| edge-tts 的长 cue 溢出画面 | 30+ 字一条字幕在 34 字时左右被裁掉（1280x720 约 21 字仍可，34 字溢出） | 先跑 `split_srt.py`（默认 18 字/条）；9:16 用 `--max-chars 10`～`12` |
| 默认没有 ASR provider | `splice doctor` 显示 whisper/gemini/deepgram 全 `key_set:false`，`transcribe` 不可用 | 脚本配音自带 SRT，走 `caption` 即可；要识别现有视频再装 whisper 或配 Gemini/Deepgram key |
| splice skill 只进部分 agent | npm postinstall 只写 `~/.claude/skills`、`~/.agents/skills`、`~/.pi/agent/skills` | 安装脚本已对检测到的 codebuddy/workbuddy 等目录补 `splice-skill --dir <dir>`；手跑：`splice-skill --dir "$env:USERPROFILE\.workbuddy\skills"` |
| `splice audio` 是"背景音床" | 旁白走 `audio` 可以，但只有 z=0 的主层音频是 program 音频；`layer add` 层的音频会被丢弃并给 warning | 旁白/配乐走 `splice audio <file>`，仔细看 `warnings[]` |
| 中文字体 | `doctor` 的 font 是 `segoeui.ttf`，但中文标题/字幕实测能正常渲染（libass 回退） | 若出现方块，换带 CJK 的字体或用 `caption --out` 的 ASS 局部处理 |
| 字幕溢出无法靠肉眼从 JSON 看出 | render 退出 0 但文字在画面外 | 必须 `splice frames` 抽帧并打开 PNG 检查 |

## 排障速查

| 症状 | 原因 | 解法 |
| --- | --- | --- |
| `npm install -g splice-cli` 慢/失败 | npm 源网络 | 切源后重跑，或 `npm install -g splice-cli --registry=https://registry.npmmirror.com` |
| `splice` 命令找不到 | npm 全局 prefix 不在 PATH | 新开终端；把 `npm config get prefix` 加进 PATH |
| `edge-tts` 命令找不到 | `~/.local/bin` 不在 PATH | 新开终端；脚本已尝试加入用户 PATH |
| `splice doctor` 报 `ffmpeg_missing` / `ffmpeg_incapable` | 系统 ffmpeg 缺失或无 libass | `splice ffmpeg install`（约 56MB，校验 sha256 放到 splice 缓存） |
| 冒烟在 edge-tts 步骤失败 | 网络波动 / 语音服务不可达 | 重跑一次 `smoke-video.ps1`；仍失败换 `-Voice` 或检查代理 |
| `split_srt.py` 输出为空 | 输入不是合法 SRT / 编码异常 | 打开输入 SRT 确认含 `-->` 时间行；脚本按 UTF-8/UTF-8-SIG 读取 |
| 中文文案在 Windows PowerShell 5.1 传给 edge-tts 变乱码 | 脚本文件本身带中文且被按 ANSI 读取 | 本技能的 smoke 文案放在 UTF-8 的 `smoke-voice.txt` 里读取；自写脚本别把中文硬编码进 PS 5.1 `.ps1` |

## 回滚 / 卸载

```powershell
npm uninstall -g splice-cli
uv tool uninstall edge-tts
# 删 splice / set-video 技能副本（各 agent 目录按需）
Remove-Item "$env:USERPROFILE\.agents\skills\splice" -Recurse -Force
Remove-Item "$env:USERPROFILE\.claude\skills\splice" -Recurse -Force
```

- splice 的 ffmpeg 缓存（若跑过 `splice ffmpeg install`）在 `%LOCALAPPDATA%\splice\ffmpeg`，按需删除。
- 项目 `.splice/` 缓存与 `splice.json` 全是本地文件，删项目目录即可；splice 不写系统服务、不常驻。
- 若脚本往用户 PATH 追加过 `~/.local/bin`，按需移除。

## 来源与实测

- splice-cli：https://github.com/matthew-eth724/splice-cli （MIT，npm `splice-cli@0.1.7`；包内 `skills/splice` 为官方 skill，`references/commands.md` 是命令真相源）
- edge-tts：https://github.com/rany2/edge-tts （LGPLv3，`srt.py` MIT；`uv tool install edge-tts`，7.4.2 实测输出中文 MP3+SRT）
- 2026-12-26 Windows 实测：splice 0.1.7 + edge-tts 7.4.2 + ffmpeg 6.1.1（PATH，含 libx264/libass）；冒烟产物 16.3s 1280x720@30 H.264+AAC，loudnorm `i=-14.0 LUFS`，音频 mean_volume -16.8 dB。
