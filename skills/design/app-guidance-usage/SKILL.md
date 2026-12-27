---
name: app-guidance-usage
description: "移动端 / 桌面端 App 开发的官方最佳实践指南路由：写 Android（Kotlin / Jetpack Compose）、Flutter / Dart、Expo / React Native、.NET（MAUI / WinForms / Blazor）、WinUI 3 / Windows App SDK、iOS / macOS 的 UI 或平台 API 前，先找到并加载对应的官方 agent skill；Tauri / Electron / WebView 的网页层用 modern-web-guidance。只负责「load 哪个」；没装走 /set-app-guidance。"
---

# App Guidance Usage（App 开发前先 load 官方指南）

写移动端 / 桌面端 App 的 UI 或平台 API 前，先照路由表 load 对应的**官方** skill 全文。本技能只做路由；安装、升级走 `/set-app-guidance`（手动安装器；缺包时提示用户去跑）。

## 路由表

| 要写的栈 | 先找 / load 的官方 skill |
|---|---|
| **Android**：Kotlin、Jetpack Compose、Camera、Media、Performance、Testing | `android/skills` 的对应条：`jetpack-compose-performance`、`compose-m2-to-m3-migration`、`camerax`、`media3-cast-integration`、`anr-audit-and-fix`、`r8-analyzer`、`edge-to-edge`、`testing-setup` 等 |
| **Flutter** | `flutter/agent-plugins` 的 `flutter-*`：`flutter-apply-architecture-best-practices`、`flutter-build-responsive-layout`、`flutter-setup-declarative-routing`、`flutter-add-widget-test`、`flutter-add-integration-test` 等 |
| **Dart** | 同源的 `dart-*`：`dart-run-static-analysis`、`dart-fix-runtime-errors`、`dart-resolve-package-conflicts`、`dart-add-unit-test`、`dart-use-ffigen` 等 |
| **Expo / React Native** | `expo/skills`：先 `expo-overview`，再 `expo-router`、`expo-native-ui`、`expo-animation`、`expo-design-system`、`expo-data-fetching`、`expo-upgrade` 等 |
| **.NET 桌面 / 跨端**（MAUI、WinForms、Blazor） | `dotnet/skills` 的 `dotnet-*` 插件：`dotnet-maui`、`dotnet-winforms`、`dotnet-blazor`、`dotnet-diag`、`dotnet-upgrade` 等 |
| **Windows 原生**（WinUI 3 / Windows App SDK / 打包） | `microsoft/win-dev-skills` 的 `winui`、`winappcli`、`windbg` |
| **iOS / macOS 原生** | **无官方最佳实践 skill**：工具用 Xcode 26.3+ 的 MCP server（`xcrun mcpbridge`）；社区目录 `twostraws/swift-agent-skills` 下的 SwiftUI Pro 等**非官方**，先读再装 |
| **Web / PWA / WebView 网页层**（Electron、Tauri、Capacitor、Flutter WebView） | `modern-web-guidance`：按 `modern-web-guidance-usage` 的 search / retrieve / legacy-scan 流程走 |

## 规则

1. **先 load 再写**：改 UI / 平台 API 前用 `skill` 工具加载对应官方 skill 全文，照它做；别拿训练记忆冒充官方指南。
2. **按层叠加**：一个 App 通常叠 1–2 个——Flutter UI 用 `flutter-*`；落到 Android 原生能力用 Android 对应条；WebView 页面层用 `modern-web-guidance`；.NET 里用 WinUI 就叠 `winui`。只 load 相关的，不全装。
3. **没装 / 找不到**：告诉用户运行 `/set-app-guidance` 装对应官方包；不要用社区包冒充官方，也不要自己编指南。
4. **不管**：后端 / CI / 构建配置；纯 Web 站直接走 `modern-web-guidance-usage`；设计品味类（`frontend-design`、`astryx-usage` 等）不替代本表。
5. **优先级**：已装官方 skill ＞ 官方 CLI 实时查（modern-web-guidance）＞ 官方文档 / Microsoft Learn MCP ＞ 模型记忆。
