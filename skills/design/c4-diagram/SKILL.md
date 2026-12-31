---
name: c4-diagram
description: 按 C4 model 画软件架构图（System Context / Container / Component / Dynamic / Deployment 等），默认以 Mermaid C4 专用语法输出；需要终端字符画时复用 tui-diagram。仅显式调用 /c4-diagram 时触发。
---

# C4 Diagram（按 C4 model 画架构图）

用 C4 model 的抽象层级和读者视角组织架构图：先让人看懂系统边界，再按需下钻，不把实现细节一次全画出来。**只在显式调用 `/c4-diagram` 时使用**；参考官方图型说明：<https://c4model.com/diagrams>。

## 核心原则

- **先定读者和范围**：业务/非技术读者看 System Context；开发/运维看 Container；只有需要解释内部实现时才下钻 Component/Code。
- **默认只画一张**：默认画 `System Context` 或 `Container` 其中一张；C4 官方也说明 context + container 对多数团队已经足够。
- **按读者心智模型选元素**：人/角色、软件系统、外部系统、用户直接可见的系统/界面；Container 层才展开容器/数据存储。不要把代码类、函数、缓存实现、运行时、内部准备器当参与方。
- **主图只留主结构/主链路**：异常、重试、边缘场景和实现细节放图下注释，或用户明确要求时另画一张详细图；一次调用默认一张图。
- **名称用业务/领域语言**：用户叫得出的名字放在 label；技术栈/版本放 C4 的技术描述字段，不要用代码标识符代替业务名。
- **读者能在 10 秒内复述主结构或主链路**：不能就删元素、删关系或拆图。

## 图型选择

| 图型 | 何时用 | Mermaid 语法 | 主要元素 |
|---|---|---|---|
| System Context | 系统全景、跨团队或非技术读者；默认图型 | `C4Context` | `Person` / `Person_Ext`、`System` / `System_Ext`、边界 |
| Container | 单个系统内部高层、开发/运维；默认图型之一 | `C4Container` | `Container`、`ContainerDb`、`ContainerQueue`、外部系统/人、`Container_Boundary` |
| Component | 单个容器内部职责和组件协作，确有需要才画 | `C4Component` | `Component`、`ComponentDb`、`ComponentQueue`、外部容器/系统 |
| Dynamic | 一个用例/功能的运行时协作；只在交互复杂或需要解释重复模式时用 | `C4Dynamic` | 静态模型中的元素 + 关系（sequence/collaboration 风格） |
| Deployment | 某部署环境（生产/预发/开发等）的拓扑 | `C4Deployment` | `Deployment_Node`、容器/系统实例、基础设施节点 |
| Code | 只有在用户明确要求且代码结构确实需要解释时 | Mermaid 无 `C4Code`，用 `classDiagram` / `flowchart` / 结构化文本 | 类/模块级元素 |
| System Landscape | 多系统全景（可选） | Mermaid 无专用语法，用 `C4Context` + `Enterprise_Boundary`/`System_Boundary` 或回退 `flowchart` | 多个软件系统及外部依赖 |

补充约束：

- `Code` 图通常成本高、易过时，不默认画；`Dynamic` 图也不默认画。
- 不要为了凑齐四层把 Context/Container/Component/Code 全部输出。
- Mermaid C4 布局按语句顺序排布，不是全自动布局；用少量元素和清晰关系优先于样式微调。
- Mermaid C4 目前不支持 legend 和独立的 System Landscape 语法；需要说明时用图下简短文字/图例，或回退 `flowchart`/文本。

## 建模与输出

- 先确认（或在上下文里推断）图范围、读者和要回答的问题；必要时先问一个澄清问题，再画。
- 元素命名保持统一；关系用“动词 + 可选协议/技术”标注；边界框只圈必要的范围。
- 默认输出一个可复制的 `mermaid` 代码块，首行用对应的 `C4Context` / `C4Container` / …；图下可加一句主结构摘要和必要的文字说明。
- GitLab issue/README 等 Markdown 场景直接输出 Mermaid；如果用户要终端字符画，改用 `tui-diagram` 来排版（本技能不重复字符画实现）。
- 若用户明确要求保存，按与 `tui-diagram` 相同的约定写入工作目录 `diagrams.md`（Mermaid 代码块 + 日期）；不主动写文件。

## 默认输出骨架（System Context）

```mermaid
C4Context
  title 系统上下文：<系统名>
  Person(user, "<用户/角色>")
  System(sys, "<系统>")
  System_Ext(ext, "<外部系统>")
  Rel(user, sys, "<动作>")
  Rel(sys, ext, "<动作>")
```

Container 图把首行换成 `C4Container`，使用 `Container` / `ContainerDb` / `ContainerQueue`、`Container_Boundary` 和 `Rel` 即可；系统外部元素仍用 `Person` / `System_Ext`。

## 自检

- [ ] 选的是不是当前读者需要的 C4 层级？默认只画 Context 或 Container 之一吗？
- [ ] 参与方来自读者心智模型（人/角色、业务系统/外部系统、可见界面/容器），不是代码内部组件吗？
- [ ] 主图只保留主结构/主链路了吗？异常和实现细节是否正确移出或按需另图？
- [ ] 名称是业务语言吗？技术实现信息是否只放在描述字段？
- [ ] 目标读者能在 10 秒内复述主结构或主链路吗？不能就删元素/关系或拆图。
- [ ] Mermaid 语法是该图型支持的 C4 语法吗？没有使用不支持的 legend/System Landscape 专用语法吗？
- [ ] 一次调用是否默认只输出一张图？第二张只在用户明确要求时出现吗？
