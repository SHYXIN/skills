# OpenGame GUI MCP 接入与排障

MCP server：`opengame-gui`，远程 Streamable HTTP `https://gui.opengame.io/mcp`，无需 API key。除 `get_my_library` 需要可选 `Authorization: Bearer <token>`（read scope，来自 https://opengame.io/settings/tokens）外无认证。

## DSH（dsh-tui profile）

在 `~/.dsh/profiles/dsh-tui/cordis.patch.yml` 末尾追加（幂等检查 `serverName: opengame-gui`，先备份）：

```yaml
# OpenGame Game UI Database MCP (remote streamable-http; no API key)
- insert:
    - id: mcp-opengame-gui
      name: '@deepseek-ai/dsh-mcp-client'
      config:
        serverName: opengame-gui
        transport: streamable-http
        url: https://gui.opengame.io/mcp
```

### 代理（本机实测必需）

- 本机 Node 直连 `gui.opengame.io` 会 `UND_ERR_CONNECT_TIMEOUT`（8 秒超时 ×3）；经本地代理 `curl -x http://127.0.0.1:7897` 正常。
- DSH 的 Node 不读 Windows 系统代理；由 `dsh-http-proxy` 读**进程环境变量或 `$DSH_HOME/.env`**（本机 `C:\Users\WX847\.dsh\.env`）：

```dotenv
HTTPS_PROXY=http://127.0.0.1:7897
HTTP_PROXY=http://127.0.0.1:7897
NO_PROXY=*.deepexi.com,*.deepexios.cn,*.deepexiworks.cn,localhost,127.0.0.1
```

- 代理端口按本机实际端口改；不支持 SOCKS/PAC（会跳过）。如果 `NO_PROXY` 里没有内网 LLM 网关域名，代理挂了会同时拖垮模型调用，务必保留内网直连清单。
- 只改配置不会热生效：**重启 DSH 进程**后新会话才有配置与 `.env`。`dsh --profile dsh-tui --dump-config` 只证明配置被解析，不证明网络已通。

### 验证

重启 DSH 后，新会话里应出现 `mcp__opengame-gui__list_types`、`mcp__opengame-gui__search_screens` 等工具；先调 `list_types` 或 `search_screens`（`query:"zelda", type:["hud"], limit:1`）确认返回有数据。若工具缺失，检查：

1. `dsh --profile dsh-tui --dump-config | Select-String 'opengame-gui'` 有输出；
2. `~/.dsh/.env` 的代理端口正在监听，且重启发生在写 `.env` 之后；
3. 直接 `curl.exe -sS -x http://127.0.0.1:7897 -X POST https://gui.opengame.io/mcp -H 'content-type: application/json' -H 'accept: application/json, text/event-stream' --data '{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}'` 能拿到 `tools` 数组；
4. 仍不行看 DSH 启动日志里的 `mcp-client(opengame-gui)` 报错。

## 其他客户端（未在本机逐项实测）

- **Claude Code**：`claude mcp add --transport http --scope user opengame-gui https://gui.opengame.io/mcp`
- **Codex**：`codex mcp add opengame-gui --url https://gui.opengame.io/mcp`
- **OpenCode**（`~/.config/opencode/opencode.json` 的 `mcp`）：
  ```json
  "opengame-gui": { "type": "remote", "url": "https://gui.opengame.io/mcp", "enabled": true }
  ```
- 这些客户端同样要面对本机到 `gui.opengame.io` 的直连超时；需要各自配置代理/走系统代理后再试。
- 若要启用 `get_my_library`，在该 MCP 配置里加请求头 `Authorization: Bearer <token>`（不要把 token 写进 skill、提交记录或对话）。

## 回滚

- 恢复 `~/.dsh/profiles/dsh-tui/cordis.patch.yml.bak-opengame-*`（或只删 `mcp-opengame-gui` 的 `- insert:` 块）。
- 如果不再有任何远程 MCP 需要代理，可删 `~/.dsh/.env` 里的 `HTTPS_PROXY`/`HTTP_PROXY`/`NO_PROXY` 三行；若还有其它远程 MCP（如 ai-powered）在用代理则保留。
- 重启 DSH 生效。
