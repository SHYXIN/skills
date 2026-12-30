---
name: set-dsh-models
description: "DSH（DeepSeek Harness）模型路由层的配置与排障：写/改各 profile 的 cordis.patch.yml 模型配置（自定义 OpenAI 兼容网关 provider、默认模型 agent-default-model、多模态 input 声明、禁用内置官方路由），并定位发消息失败类问题。Use when 用户报 DSH/web 面板/dsh-tui/orca chat 发消息 0s 或几秒后失败、no API key / MISSING_CREDENTIAL、no configured model、贴图报「当前模型不支持图片」或 does not declare image input、改了 patch 没生效、旧会话模型路由异常、想换默认模型/增删模型目录/从下拉移除官方模型，或问 orca 的 dsh chat 用哪个 profile。DSH 本体与 TUI 安装走 /set-dsh-tui。"
---

# Set DSH Models（DSH 模型路由配置与排障）

管「DSH 装好之后」的模型层：模型从哪个网关来、默认路由、模型目录、贴图能力。安装、插件、TUI 本体的问题走 `/set-dsh-tui`。

## 核心认知

- 模型配置住每个 profile 自己的 `~/.dsh/profiles/<name>/cordis.patch.yml`。**profile 之间互不相通**：一个入口配好的模型不会同步到其它入口，每个 profile 各写各的 patch。
- 密钥不进 patch，统一在凭据服务 `~/.dsh/.credentials.yaml`，provider 按 `apiKeyEnv` 声明的环境变量名取值。诊断时只报键名是否在位，绝不回显值。
- 配置只在 **dsh 进程启动时**加载一次。改完 patch 必须重启对应入口（web 重启进程；dsh-tui 重开；orca 关掉对应 chat 页重开）。
- 动手前先确认「用户正在用的入口」到底跑哪个 profile：列活进程命令行找 `dsh` 相关 `--profile` 参数（PowerShell：`Get-CimInstance Win32_Process`）。别修错 profile。

## 两行 LLM，两套 schema，别混

| 行 | 协议 | 模型条目的多模态 key |
| --- | --- | --- |
| `llm-deepseek`（内置官方路由） | Anthropic Messages 兼容 | `inputModalities:` |
| `llm-pi-ai`（自定义 OpenAI 兼容网关） | OpenAI 兼容（pi-ai 库） | `input:` |

在 pi-ai 的模型条目里写 `inputModalities` 会被 schema **静默丢弃**（不报错），之后贴图才报「当前模型不支持图片」。

## patch 模板（自定义网关 + 默认模型）

```yaml
- id: llm-pi-ai
  name: "@deepseek-ai/dsh-llm-pi-ai"
  config:
    providers:
      <provider-name>:               # 自定义 provider 名
        apiKeyEnv: <ENV_VAR_NAME>    # 凭据库里按这个变量名存 key
        baseURL: https://<gateway-host>/<base>   # 只写到 /v1，不带 /chat/completions
        api: openai-completions
        models:
          - id: <model-id>           # 名字与大小写按网关实测（GET {baseURL}/models），别发明
            input: ["text", "image"] # 需要贴图的模型才写这一行
        retryPolicy:
          mode: normal
          maxRetries: 5
          retryableCodes: [EMPTY_RESPONSE, RATE_LIMIT, SERVER, TIMEOUT, TRANSPORT, STREAM_CLOSED]
- id: agent-default-model
  name: "@deepseek-ai/dsh-agent-default-model"
  config:
    provider: <provider-name>
    model: <model-id>
```

三条实测铁律：

1. **baseURL 不带 `/chat/completions`**——底层 OpenAI SDK 自己拼路径，写全了会请求 `.../chat/completions/chat/completions` → 404。
2. **模型名按网关实测，别发明**——随手填的名字网关上可能不存在，发消息报 404 或 `no configured model`。
3. **模型名大小写按网关**——不同网关规则不同，各测各的（同一网关内也可能大小写混用）。

## 验证模型是否真的支持贴图

`GET {baseURL}/models` 只够核对型号和大小写，**通常不返回输入模态**；图片能力要自己探：

1. 用 patch 里 `apiKeyEnv` 对应的那把 key，给 `/chat/completions` 发一张可控图片：纯色图，或左右/上下双色图，问「图片是什么颜色」。颜色、形状各换几种多测几次，答案都对得上才算支持。
2. `usage` 里的图片 token 计数（如 `image_tokens` 或明显增长的 `prompt_tokens`）可作旁证，但不能只看它，有的网关不计。
3. **返回 200 不等于真看了图**：网关可能静默丢掉 `image_url`，模型照常答但颜色乱猜；本地工具记录的 `supportsImages` 之类元数据也会过期，只当线索。
4. 确认支持后才声明：`llm-pi-ai` 用 `input: ["text","image"]`，`llm-deepseek` 用 `inputModalities: ["text","image"]`；不支持就只留文本，别声明图片。

## dsh-tui profile 的两条额外坑（2026-12-29 实测）

- **TUI 自己的部署默认路由也是 `provider + model` 一对**：dsh-tui profile 里 `dsh-tui` 条目（`@deepseek-harness-tui/dsh-tui`）的 `config.provider` / `config.model` 决定 TUI 的部署默认路由（`/model` 持久化到 `~/.dsh-tui/model.json` 的选型会整份盖过它）。**只写 `provider` 不写 `model` 的半对会被忽略**（源码注释 issue #67）。所以改 TUI 默认模型时，除了上面模板的 `agent-default-model`，还要同时覆盖 `dsh-tui` 条目这一对：

```yaml
- id: dsh-tui
  name: "@deepseek-harness-tui/dsh-tui"
  config:
    provider: <provider-name>
    model: <model-id>
```

- **id 命中条目的 `config:` 是整段替换，不是深合并**：给 `dsh-tui` 条目只写 `provider` 后，`--dump-config` 里原有的 `fullscreen`、`terminalImages`、`effort`、`preset`、`workspace`、`sessionId`、`backend` 会全部消失。覆盖前先 `--dump-config` 看该条目当前的默认 `config`，把要保留的键一并抄进 patch（`!!js` 表达式原样保留），例如：

```yaml
- id: dsh-tui
  name: "@deepseek-harness-tui/dsh-tui"
  config:
    provider: <provider-name>
    model: <model-id>
    fullscreen: true
    terminalImages: true
    effort: max
    preset: !!js process.env.DSH_TUI_PRESET ?? undefined
    workspace: !!js process.env.DSH_TUI_WORKSPACE_TARGET ?? undefined
    sessionId: !!js process.env.DSH_TUI_RESUME_SESSION ?? undefined
    backend: !!js process.env.DSH_TUI_BACKEND || undefined
```

（上面是 0.22.1 的默认值示例，升级后先 dump 再抄。）

## 症状速查表

| 症状 | 根因 | 修法 |
| --- | --- | --- |
| `llm-deepseek: no API key for provider route "deepseek-official"` | 路由落在内置官方路由，凭据库里没有对应 key | 会话内切到自定义模型；或修 patch 默认模型后新开会话；或往凭据服务存对应 key |
| `MISSING_CREDENTIAL: llm-deepseek` | patch 没配自定义模型，回落内置官方路由 | 按上面模板写 patch |
| 贴图报「当前模型不支持图片」/ `does not declare image input` | pi-ai 行模型缺 `input:`（或写成了另一行的 key） | 给该模型条目加 `input: ["text", "image"]` |
| 带图请求返回 200，但回答与图片无关、颜色乱报 | 网关静默丢图，或该模型实际不支持图片 | 按「验证模型是否真的支持贴图」用多张图复核；不支持就别声明 image |
| `no configured model "xxx"` | 旧会话残留配置改版前的路由 | 会话内重选模型，或 `/new` 开新会话 |
| 改了 patch 但模型列表/行为没变 | 配置只在进程启动时加载 | 重启对应入口（见核心认知） |
| 想从模型下拉移除内置官方路由 | `llm-deepseek` 常驻模型目录 | 用下节禁用 patch |
| 新会话默认模型不对 | `agent-default-model` 缺失或写错 | 改 patch 默认路由后重启 |
| TUI 默认模型还是旧的 / 没换上 | 只改了 `agent-default-model`，没覆盖 `dsh-tui` 条目的 `provider+model`（或只写了半对） | 按「dsh-tui profile 的两条额外坑」同时覆盖 `dsh-tui` 条目，别丢其余 config 键 |
| 一个入口配好、别的入口没用上 | profile 配置隔离 | 每个 profile 单独写 patch |

## 禁用内置官方路由

```yaml
- id: llm-deepseek
  name: "@deepseek-ai/dsh-llm-deepseek-api-key"
  disabled: true
```

`llm-deepseek-account` 是**账号登录**行：禁 API-key 路由时保留它，别影响登录入口。

## orca 内嵌 dsh chat 特例

- orca 的 dsh chat 页**不是 web profile**：实测（2026-12-04）它以 `dsh --profile acp --patch <orca-instructions.patch.json>` 拉起。以进程命令行为准确认，orca 升级后可能变化。
- `--patch` 是**追加** overlay：orca-instructions.patch.json 只注入指令插件，不碰模型行。改 orca chat 的模型要写 `~/.dsh/profiles/acp/cordis.patch.yml`。
- 生效方式：关掉对应 chat 页重开（orca 会重新拉起 dsh 进程）；orca 自身不存默认模型设置。
- 老会话路由残留的修法同速查表。

## 验证

```sh
dsh --profile <name> --dump-config | grep -A3 "agent-default-model"
```

- `--dump-config` 打印合并后的配置树（profile patch + `--patch` overlay），默认路由与 `input` 声明应与预期一致；改 `dsh-tui` 条目后也要看它的 `config` 是否只剩你写的那几个键。
- 验证前先确认 `DSH_HOME` 指向 `~/.dsh`：在 DeepexiWorks/DSH 会话里它常被宿主设成别的目录，会报 profile 不存在。DSH 0.4.x 要求 Node `^24.22.3 || >=26.13.1`，PATH 第一个 node 太旧时用合格 Node 直接跑 `...\npm\node_modules\@deepseek-ai\dsh\lib\bin.js --profile dsh-tui --dump-config`。
- TUI 类 profile 没有 headless 模式：`dsh --profile dsh-tui "提示词"` 会挂起。配置验证用 `--dump-config`，对话验证进真终端。

## 官方 skill 检查

上游 `deepseek-ai/deepseek-harness` 的 `.agents/skills/` 是 DSH 仓库自身开发维护技能，不是用户端配置 skill；本技能不安装它们。
