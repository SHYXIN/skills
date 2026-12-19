---
name: image-to-svg-flowchart
description: "把已有的流程图/架构图/泳道图截图或图片，还原成可编辑的矢量 SVG + 单文件交互 HTML。先用视觉读图理解结构，再用 OpenCV(cv2) 辅助检测节点/色块坐标并生成 debug 叠图校验，然后编写通用 layout JSON 渲染 SVG/HTML；支持节点点击显示节点标题/阶段/泳道、默认 100% 完整展示、Ctrl+滚轮/按钮缩放和拖动平移。适用于用户提供流程图图片并要求「照着这张图重画成 SVG / 可编辑流程图 / 交互流程图 / 还原流程图」；不用于凭空画图或业务数据映射。"
---

# Image → SVG Flowchart

把**已经有的一张流程图图片**还原成可编辑矢量 SVG 和可点击交互 HTML。核心不是 OCR 全自动，而是：

> agent 视觉读图 + `cv2` 辅助测坐标 + 人工/agent 校验结构 → 通用 layout JSON → 渲染 SVG + HTML → 截图校验

## 适用 / 不适用

适用：
- 用户给流程图、业务泳道图、架构图、审批链路截图，说「照着这张图重画成 SVG」「做成可编辑流程图」「还原成矢量图」「做个可点击预览」。
- 图中的节点/阶段/泳道/连线是主要信息，不是普通照片/海报/表格截图。

不适用：
- 只有文字需求、没有参考图：用 `excalidraw-diagram` / `visualise`。
- 只想 OCR 提文字、或只需要把截图转 PNG：不需要本 skill。
- 业务规则/审核材料/Excel 节点映射：本 skill 不处理；layout JSON 只是绘图输入，不是业务数据映射。

## 依赖

- Python 3
- `opencv-python-headless`（cv2；只用于测色块/节点坐标）。脚本会先检测 `import cv2`，缺失时自动执行 `python -m pip install opencv-python-headless`；安装失败就跳过自动测坐标，改为人工读图估坐标，仍然继续产出。

## 工作流

### 1. 读图（先看清结构）

用 Read/视觉能力查看原图，记录：
- 标题/副标题、图例（颜色含义）、画布大致宽高比；
- 阶段条（stage）文本和横向范围；
- 泳道（lane）文本和纵向范围；
- 每个节点：编号、标题、描述行、底部标签/tag、形状颜色、所属阶段/泳道；
- 连线：起点→终点、折线走向、实线/虚线/颜色、是否有文字；
- 底部注释。

不要用 OCR 猜测代替看图；节点文字以图片为准。节点多时先给节点编号，再逐个核对。

### 2. cv2 测坐标（辅助，不是黑盒）

```bash
python scripts/detect_boxes.py <图片路径> \
  --target-width 1600 \
  --out <临时目录>/boxes.json \
  --debug-out <临时目录>/boxes-debug.png
```

- 输出坐标已缩放到 `--target-width`（默认 1600）宽；`target_size` 是建议的 SVG viewBox 尺寸。
- **一定要看 `boxes-debug.png`**：框和编号是否落在真实节点上；自动检测会混入标题/色条/标签/泳道框等候选，把它当测量尺，不是最终答案。
- 色块节点优先看 `source: "fill"`；白色/描边节点可能需要看 `source: "edge"` 或手工量。
- 如果检测噪声大/漏节点：直接放大原图裁剪节点区域，用图片坐标换算到 1600 宽，或手工填写近似坐标；不要为调参卡住。

### 3. 写 layout JSON（内部绘图文件）

按 `references/layout-schema.md` 写 layout。要点：
- `canvas` 设为 `target_size`（例如 1600×730）；标题条/阶段/泳道/节点/连线都用同一坐标系。
- 用检测框坐标作为节点 `x/y/w/h` 的起点，再按视觉校正；节点高度/宽度尽量统一，别让文字溢出。
- 节点文字用短行；`desc` 推荐 1–3 行，长描述拆成多行或精简（以图中可读为准，不臆造）。
- `kind` 按图中配色选 `scm / erp / offline / finance / neutral / red / amber`，或直接给 `fill/stroke/chip` 还原颜色。
- 阶段/泳道按图片画成 `stages`/`lanes`；HTML 节点面板会根据节点中心点自动推导「所属阶段/泳道」，无需额外业务字段。
- 连线用 `points` 折线，建议遵循「竖出横走竖进」，箭头不要穿节点文字；颜色/虚线按图还原。

> layout JSON 只是给渲染脚本的绘图输入；不要引入业务字段、Excel 规则映射或外部数据库。

### 4. 渲染 SVG + 交互 HTML

默认输出到原图同目录（也可 `--out-dir`）：

```bash
python scripts/render_flowchart.py \
  --layout <layout.json> \
  --out-dir <原图所在目录> \
  --name <原图文件名主干>
```

产出：
- `<name>.svg`：纯内联矢量 SVG，可独立打开/编辑，无外链资源；
- `<name>.html`：单文件交互预览（内嵌同一 SVG）：
  - 默认 100% 完整展示、无滚动条；
  - 下方工具条：`－ / 100% / ＋ / 重置` + `Ctrl + 滚轮缩放 · 拖动移动`；
  - 放大后才启用滚动/拖动；通过调整 SVG 实际宽度缩放（矢量，不模糊）；
  - 点击节点在图表下方显示「节点编号 / 所属阶段 / 所属泳道 / 节点标签 / 描述」；未点击时面板隐藏。

### 5. 校验与交付

至少检查并迭代：
1. 打开（或截图）HTML，流程图默认完整显示、不裁剪、无滚动条；
2. 阶段条/泳道/节点/连线没有明显重叠，节点文字不溢出，箭头方向正确；
3. 点一个节点：下方出现节点信息，阶段/泳道正确；再点另一个能切换；点「收起」隐藏；
4. 点 `＋`/`－`/`重置` 与 `Ctrl+滚轮`/拖动：缩放比例与画布尺寸变化，放大后仍清晰；
5. 独立打开 `.svg`：矢量内容完整，无外部依赖。

交付 `xxx.svg` + `xxx.html`，并说明基于原图还原、如有无法确认的文字/连线已标注人工核对。

## 工具/脚本

- `scripts/detect_boxes.py`：cv2 检测彩色填充块和矩形描边，输出坐标 JSON + debug 叠图；自动安装 `opencv-python-headless`（失败降级）。
- `scripts/render_flowchart.py`：通用 layout → `<name>.svg` + `<name>.html`；布局契约见 `references/layout-schema.md`。
- 截图校验可用 `webshot` 或 `opencli-browser`；节点点击/缩放可用浏览器或 `opencli-browser eval` 验证。
