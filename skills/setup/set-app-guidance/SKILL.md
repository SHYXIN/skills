---
name: set-app-guidance
description: "跨端 App 官方指南包的按需安装器：按项目技术栈装对应官方 agent skill 包——Android（android/skills）、Flutter（flutter/agent-plugins：flutter-* + dart-*）、Expo（expo/skills）、.NET（dotnet/skills）、Windows 原生（microsoft/win-dev-skills：WinUI / WinApp CLI / WinDbg）、Web（modern-web-guidance，已装则跳过）。含来源、官方安装命令、验证、卸载；不复制上游原文，不默认装 Apple / Tauri / React Native 社区包。用户手动调用（/set-app-guidance）。开始做移动 App、桌面 App 或跨端项目，或升级这些官方指南包时用。"
disable-model-invocation: true
---

# Set App Guidance（跨端 App 官方指南包 · 按需安装）

给 coding agent 装「移动端 / 桌面端 / Web 平台」的官方最佳实践 skill 包。按当前项目技术栈只装需要的，不整机全装。

配套路由：`skills/design/app-guidance-usage/`（模型自动发现，只指路）。本技能只负责安装 / 升级 / 验证。

## 装什么 / 不装什么

```text
set-app-guidance {
  按栈装（都是官方包）:
    Android  → android/skills（46 条）
    Flutter  → flutter/agent-plugins（flutter-* + dart-*，25 条）
    Expo     → expo/skills
    .NET     → dotnet/skills（dotnet-maui / winforms / blazor / diag ...）
    Windows  → microsoft/win-dev-skills（winui / winappcli / windbg）
    Web      → modern-web-guidance（通常已装）
  只指路（没有官方最佳实践 skill 仓）:
    Apple    → Xcode 26.3+ MCP（工具）+ 社区 twostraws/swift-agent-skills 目录（非官方）
    Tauri / Electron → WebView 网页层用 modern-web-guidance；Tauri 社区包非官方
  不装:
    不把上游指南原文复制进 SHYXIN/skills —— 直接装官方包 / 用官方 CLI
    不默认装社区包（margelo/react-native-skills、twostraws 目录、Tauri 社区包）
    不默认全装所有平台；只装本次项目确定用到的栈
}
```

## Step 1：识别技术栈（先看文件，别猜）

| 看到 | 栈 | 装 |
|---|---|---|
| `pubspec.yaml` + Flutter 依赖 | Flutter | flutter/agent-plugins |
| `package.json` 有 `expo`，或 `app.json` + Expo 结构 | Expo / React Native | expo/skills |
| `settings.gradle.kts` / `build.gradle.kts` / `AndroidManifest.xml` | Android | android/skills |
| `*.csproj` + MAUI / WinUI / WinForms / WPF | .NET | dotnet/skills（按需选 dotnet-maui / winforms / ...） |
| `*.xcodeproj` / `Package.swift` | Apple 原生 | 无官方包 → Step 3 |
| `tauri.conf.json` / Electron 依赖 / 纯 HTML+CSS+JS | Web 层 | modern-web-guidance |
| 空项目 / 说不清 | — | 先问用户要做哪个平台；不要全装 |

多端项目可叠加多行，例如 Flutter app → flutter/agent-plugins，另写的 WebView 页面 → modern-web-guidance。

## Step 2：按栈装官方包（官方入口优先）

### Web / PWA：modern-web-guidance

Chrome / Edge / Firefox / MDN 联合维护。先查是否已装（`~/.agents/skills/modern-web-guidance/SKILL.md` 存在，或当前会话 skill 列表里有它）；已装跳过。没装：

```bash
npx -y modern-web-guidance@latest install -y --agent '*'
```

- 之后 Web 任务按本仓库 `skills/design/modern-web-guidance-usage/SKILL.md` 的 search / retrieve / legacy-scan 流程走。
- 验证：`npx -y modern-web-guidance@latest search "dialog"` 有结果，且 skill 文件存在。
- 只覆盖 Web / WebView 层；Android / iOS 原生 API 不归它管。

### Android：android/skills（Apache-2.0）

官方推荐 Android CLI，`android skills add --all --project=.` 装进当前项目；或去掉 `--project` 全局装给所有检测到的 agent。也可只装一条：`android skills add r8-analyzer --project=.`。

宿主插件市场（二选一，别和 CLI 装双份）：

- Claude Code：`/plugin marketplace add android/skills` → `/plugin install android-skills@android-skills`
- Codex：`codex plugin marketplace add android/skills` → `codex plugin add android-skills@android-skills`

- 没装 Android CLI：按 https://developer.android.com/tools/agents/android-cli 下载；`android update` 升 CLI；`android init` 装 android-cli 自身 skill。
- `android skills list` 看可用条目；README 的安装/同步命令与 `android skills add --help` 为准。
- 覆盖举例：`jetpack-compose-performance`、`compose-m2-to-m3-migration`、`camerax`、`media3-cast-integration`、`anr-audit-and-fix`、`r8-analyzer`、`testing-setup`、`wear-compose-m3`、`edge-to-edge`。
- 验证：`android skills list` 能看到目标 skill；对应 agent 的 skills 目录（或项目 `.agents/skills`）出现它的 `SKILL.md`。

### Flutter：flutter/agent-plugins（官方；原 flutter/skills 会重定向到这里）

仓库含 `flutter-*` + `dart-*` 共 25 条。官方入口（按宿主选一条，来源 https://docs.flutter.dev/ai/get-started）：

- Claude Code：`claude plugin install dart-and-flutter@anthropic-plugin-directory`
- Codex：`codex plugin marketplace add flutter/agent-plugins` → `codex plugin add dart-flutter@dart-flutter`
- Cursor：聊天里 `/add-plugin dart-flutter`
- Antigravity：`agy plugin install flutter@antigravity-plugins-official`
- 其他支持 skills 的宿主（本机 DSH / CodeBuddy 等）：`npx skills@latest add flutter/agent-plugins --skill '*'`，或把仓库 `skills/` 下对应目录放进该宿主的 skills 目录
- 纯 Dart（无 Flutter）：可另装官方 `npx skills add dart-lang/skills --skill '*' --agent universal --yes`

覆盖：`flutter-apply-architecture-best-practices`、`flutter-build-responsive-layout`、`flutter-setup-declarative-routing`、`flutter-add-widget-test`、`flutter-add-integration-test`、`dart-run-static-analysis` 等。

验证：对应 agent 的 skills 列表能看到 `flutter-*` / `dart-*`（Claude Code 可 `claude plugin list`）。

### Expo / React Native：expo/skills（官方，MIT）

- 通用（官方 README）：`npx skills@latest add expo/skills --skill '*'`（会问装到哪；要定向可加 `--agent <id>`）
- Claude Code：`claude plugin install expo@claude-plugins-official`
- Codex：`codex plugin add expo@openai-curated`
- Antigravity：`agy plugin install https://github.com/expo/skills/tree/main/plugins/expo`

覆盖 `expo-overview`（入口）、`expo-router`、`expo-animation`、`expo-native-ui`、`expo-design-system`、`expo-data-fetching`、`expo-module`、`expo-upgrade` 等。官方包按整包装即可；EAS 相关的付费边界写在 skill 内，安装本身不花钱。

验证：`expo-*` 出现在 skill 列表 / 目录。

可选社区包（非官方，用户点名再装）：`npx skills add margelo/react-native-skills`（RN API 设计、Nitro、Swift/Kotlin 等）。

### .NET 桌面 / 跨端：dotnet/skills（官方）

- Claude Code / Copilot CLI：`/plugin marketplace add dotnet/skills` → `/plugin install dotnet-maui@dotnet-agent-skills`（或 dotnet、dotnet-winforms、dotnet-blazor、dotnet-diag 等）
- Codex：`codex plugin marketplace add dotnet/skills` → `/plugins` 里选 `dotnet-agent-skills` 的插件；更新用 `codex plugin marketplace upgrade dotnet-agent-skills`
- Cursor：Cursor Marketplace 搜 `.NET`；VS Code 预览版按官方 README 配 `chat.plugins.marketplaces`
- 单条：官方 `skill-installer install https://github.com/dotnet/skills/tree/main/plugins/<plugin>/skills/<skill>`
- 插件：dotnet、dotnet-advanced、dotnet-data、dotnet-diag、dotnet-msbuild、dotnet-nuget、dotnet-upgrade、dotnet-maui、dotnet-ai、dotnet-template-engine、dotnet-test、dotnet-test-migration、dotnet-aspnetcore、dotnet-blazor、dotnet-winforms、dotnet11

验证：`/skills` 或 skill 列表出现目标 `dotnet-*`。可选另配官方 Microsoft Learn MCP（`MicrosoftDocs/mcp`）查最新文档，它不是 skill。

### Windows 原生（WinUI 3 / Windows App SDK）：microsoft/win-dev-skills（官方）

- Claude Code：`claude plugin marketplace add microsoft/win-dev-skills` → `claude plugin install winui@win-dev-skills`（或 `winappcli`、`windbg`）
- Codex：`codex plugin marketplace add microsoft/win-dev-skills` → `codex plugin add winui@win-dev-skills`（Codex 只加载 skills）
- Copilot CLI：`copilot plugin marketplace add microsoft/win-dev-skills` → `copilot plugin install winui@win-dev-skills`

- `winui`：WinUI 3 + Windows App SDK 的脚手架、设计、构建、运行、测试、打包、发布。
- `winappcli`：MSIX、签名、包身份、商店，支持 Electron / .NET / C++ / Rust / Flutter / Tauri。
- `windbg`：WinDbg 诊断工作流。
- winui / winappcli 的插件源维护在 `microsoft/winappCli`；同一个插件只从一个市场装，别装双份。

验证：`claude plugin list` 有 winui，skill 列表出现 `winui-*`。

## Step 3：没有官方包的栈（只指路，不默认装）

### Apple 原生（iOS / macOS）

- **没找到官方最佳实践 skill 仓**（截至 2026-12-27）。官方给的是工具能力：Xcode 26.3+ 内置 MCP server，外部 agent 可用 `xcrun mcpbridge` 连接，文档见 https://developer.apple.com/documentation/xcode/giving-external-agents-access-to-xcode 。
- 社区：`twostraws/swift-agent-skills` 是**目录**（不是单个包，约 3.1k★，MIT），列有 SwiftUI Pro 等。**非官方**，装前先读 SKILL.md，用户点名再装。
- WebView 的网页层仍用 modern-web-guidance。

### Tauri / Electron

没找到官方同类 skills 仓。WebView / 页面层用 modern-web-guidance；Tauri 有社区 tauri-skills（非官方）；Electron 无。用户点名再装并先读。

## Step 4：验收、更新、卸载

1. 只装本次项目栈的包；装完在对应 agent 的 skill 列表里能看到，目录里有 `SKILL.md`。
2. 优先项目级安装（Android `--project=.`、`npx skills add` 的 project 选项），避免全局技能目录继续膨胀。
3. 告知用户装了哪些栈、装在哪、来源；更新随各自安装器：Claude / Codex 的 plugin marketplace 升级、`npx skills@latest update`、`android skills update --all`。
4. 卸载：用对应安装器的 remove / uninstall（如 `claude plugin uninstall ...`、`codex plugin remove ...`），或删除对应 skill 目录后重启会话。
5. 装完需新会话 / 刷新 skill 列表才生效。

## 来源（2026-12-27 核对）

- Web：https://github.com/GoogleChrome/modern-web-guidance-src
- Android：https://github.com/android/skills · https://developer.android.com/tools/agents/android-skills · https://developer.android.com/tools/agents/android-cli
- Flutter：https://github.com/flutter/agent-plugins · https://docs.flutter.dev/ai/get-started
- Dart：https://github.com/dart-lang/skills
- Expo：https://github.com/expo/skills · https://docs.expo.dev/skills/
- .NET：https://github.com/dotnet/skills
- Windows：https://github.com/microsoft/win-dev-skills · https://github.com/microsoft/winappCli
- Apple：https://developer.apple.com/documentation/xcode/giving-external-agents-access-to-xcode · 社区 https://github.com/twostraws/swift-agent-skills
- React Native 社区：https://github.com/margelo/react-native-skills
