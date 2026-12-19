# Layout JSON schema（绘图输入，不是业务映射）

`render_flowchart.py` 的 `--layout` 接收一个通用 JSON。坐标可以基于图片测出的坐标（建议统一缩放到 1600 宽的 viewBox），也可以由 agent 手动估算。**所有坐标都是 SVG 绝对坐标**。

```json
{
  "canvas": {"width": 1600, "height": 730},
  "title": "示例流程图",
  "subtitle": "副标题（可选）",
  "aria_label": "流程图无障碍标题（可选）",
  "title_height": 56,
  "legend": [
    {"label": "SRM 系统", "color": "#e8f3ff", "stroke": "#2f77c5"},
    {"label": "线下/纸质", "color": "#fff3e3", "stroke": "#d9832a"}
  ],
  "stages": [
    {"x": 103, "y": 64, "w": 569, "h": 24, "label": "一、需求与寻源", "color": "#1d5f9c"}
  ],
  "lanes": [
    {"x": 0, "y": 94, "w": 103, "h": 122, "label": ["供应商"], "fill": "#eef4fb"},
    {"x": 103, "y": 94, "w": 1486, "h": 122, "fill": "#ffffff"}
  ],
  "nodes": [
    {
      "id": "1",
      "x": 111, "y": 490, "w": 92, "h": 65,
      "title": "1. 生产需求",
      "desc": ["按月产量/库存/在途", "线下拆分料型"],
      "tag": "线下确定",
      "kind": "offline",
      "fill": "#fff3e3",
      "stroke": "#d9832a",
      "chip": "#b4691d",
      "badge": "可选角标"
    }
  ],
  "edges": [
    {"points": [[203, 522], [221, 522]], "kind": "solid"},
    {"points": [[616, 490], [616, 188]], "kind": "dashed", "label": "可选连线说明"}
  ],
  "note": "可选底部注释"
}
```

## 字段说明

- `canvas.width/height`：viewBox 尺寸；默认 1600×900。结构坐标都按此空间填写。
- `title` / `subtitle` / `legend`：设置后自动绘制顶部深蓝标题条；未设置则不留标题区，节点/泳道可按 y=0 开始排。
- `stages`：阶段色条；`label`、`color` 可选。
- `lanes`：泳道；`label` 可以是字符串或字符串数组（多行）；`label_x` / `label_y` 可覆盖文字位置；`fill` 默认浅蓝。
- `nodes`：必填 `x y w h`；`title` / `desc`（字符串或数组）/ `tag` / `badge`；`kind` 可选 `scm`（蓝）、`erp`（灰）、`offline`（橙）、`finance`（绿）、`neutral`、`red`、`amber`；也可直接给 `fill` / `stroke` / `chip` 覆盖。
- `edges`：`points` 是折线点数组 `[[x,y], ...]`；`kind` 可选 `solid`（默认蓝）、`dashed`、`orange`、`green`、`red`、`gray`；可用 `color` 覆盖颜色、`label` 加连线说明。
- `note`：画布底部小字注释（可选）。
- `node.stage` / `node.lane`：可选覆盖 HTML 节点面板里的阶段/泳道；默认用节点中心点与 stage/lane 矩形求交自动推导。

## 渲染命令

```bash
python scripts/render_flowchart.py --layout layout.json --out-dir <输出目录> --name <文件名主干>
```

输出 `<name>.svg`（纯矢量，可独立打开/编辑）和 `<name>.html`（单文件交互预览：默认 100% 完整展示、下方缩放工具条、Ctrl+滚轮/拖动、节点点击显示节点编号/阶段/泳道/标签/描述）。
