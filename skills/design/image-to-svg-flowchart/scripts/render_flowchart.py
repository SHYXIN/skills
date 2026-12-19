#!/usr/bin/env python3
"""Render a general flowchart layout JSON to standalone SVG + interactive HTML.

The layout is intentionally domain-agnostic: nodes, edges, stages, lanes and
optional title/legend only.  No business fields, no Excel/JSON mapping rules.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path

KINDS = {
    "scm": ("#e8f3ff", "#2f77c5", "#1f5fa8"),
    "erp": ("#eef1f5", "#73879b", "#586d82"),
    "offline": ("#fff3e3", "#d9832a", "#b4691d"),
    "finance": ("#eaf8f0", "#419b73", "#2f7d5a"),
    "neutral": ("#f6f8fb", "#9aaec2", "#5e748d"),
    "red": ("#fff0f1", "#d9534f", "#c8424d"),
    "amber": ("#fff8e8", "#c58a24", "#9a641c"),
}

EDGE_KINDS = {
    "solid": ("#4d7fb0", "arrowBlue", ""),
    "dashed": ("#6b8fb5", "arrowBlue", ' stroke-dasharray="5 4"'),
    "orange": ("#d9832a", "arrowOrange", ""),
    "green": ("#419b73", "arrowGreen", ""),
    "red": ("#d9534f", "arrowRed", ""),
    "gray": ("#73879b", "arrowGray", ""),
}


def esc(value) -> str:
    return html.escape(str(value if value is not None else ""), quote=True)


def visual_len(text: str) -> float:
    total = 0.0
    for ch in str(text or ""):
        if ord(ch) < 128:
            total += 0.56
        else:
            total += 1.0
    return total


def wrap_lines(text: str, max_units: float, max_lines: int = 3) -> list[str]:
    text = str(text or "").replace("\r", " ").replace("\n", " ").strip()
    if not text:
        return []
    lines, cur, width = [], "", 0.0
    for ch in text:
        unit = 0.56 if ord(ch) < 128 else 1.0
        if cur and width + unit > max_units:
            lines.append(cur.strip())
            cur, width = ch, unit
            if len(lines) >= max_lines:
                break
        else:
            cur += ch
            width += unit
    if cur and len(lines) < max_lines:
        lines.append(cur.strip())
    if len(lines) == max_lines and sum(visual_len(x) for x in lines) + 1 < visual_len(text):
        lines[-1] = lines[-1].rstrip("，。；;,. ") + "…"
    return lines


def rect_contains(rect: dict, x: float, y: float) -> bool:
    rx, ry = float(rect.get("x", 0)), float(rect.get("y", 0))
    rw, rh = float(rect.get("w", 0)), float(rect.get("h", 0))
    return rx <= x <= rx + rw and ry <= y <= ry + rh


def _label_text(region: dict) -> str:
    label = region.get("label", "")
    if isinstance(label, list):
        return " / ".join(str(v) for v in label if v)
    return str(label or "")


def stage_label(regions: list[dict], x: float, y: float) -> str:
    # Stage bars are usually header columns; assign by horizontal range first.
    candidates = []
    for region in regions or []:
        rx, ry = float(region.get("x", 0)), float(region.get("y", 0))
        rw, rh = float(region.get("w", 0)), float(region.get("h", 0))
        if rx <= x <= rx + rw and (y >= ry or y <= ry + rh):
            candidates.append(region)
    if not candidates:
        candidates = [r for r in (regions or []) if rect_contains(r, x, y)]
    if not candidates:
        return "—"
    region = min(candidates, key=lambda r: float(r.get("w", 0)) * float(r.get("h", 0)))
    return _label_text(region) or "—"


def lane_label(regions: list[dict], x: float, y: float) -> str:
    # Lanes are usually horizontal bands; assign by vertical range first (supports label-only columns too).
    candidates = []
    for region in regions or []:
        ry, rh = float(region.get("y", 0)), float(region.get("h", 0))
        if ry <= y <= ry + rh and _label_text(region):
            candidates.append(region)
    if not candidates:
        candidates = [r for r in (regions or []) if rect_contains(r, x, y) and _label_text(r)]
    if not candidates:
        return "—"
    region = min(candidates, key=lambda r: float(r.get("w", 0)) * float(r.get("h", 0)))
    return _label_text(region) or "—"


def render_svg(layout: dict, interactive: bool = False) -> str:
    canvas = layout.get("canvas") or {}
    width = float(canvas.get("width") or layout.get("width") or 1600)
    height = float(canvas.get("height") or layout.get("height") or 900)
    stages = layout.get("stages") or []
    lanes = layout.get("lanes") or []
    nodes = layout.get("nodes") or []
    edges = layout.get("edges") or []
    title = str(layout.get("title") or "")
    subtitle = str(layout.get("subtitle") or "")
    legend = layout.get("legend") or []
    note = str(layout.get("note") or "")
    title_h = float(layout.get("title_height") or (56 if title or legend else 0))
    clickable_cls = " clickable" if interactive else ""
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:g} {height:g}" preserveAspectRatio="xMidYMid meet" role="img" aria-label="{esc(layout.get("aria_label") or title or "流程图")}">',
        '<defs>',
    ]
    for name, color in (("arrowBlue", "#4d7fb0"), ("arrowOrange", "#d9832a"), ("arrowGreen", "#419b73"), ("arrowRed", "#d9534f"), ("arrowGray", "#73879b")):
        parts.append(f'<marker id="{name}" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 Z" fill="{color}"/></marker>')
    parts.append('</defs>')
    parts.append('<style>'
                 '.flow-svg-text{font-family:"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif}'
                 '.flow-stage-label{font-size:11px;font-weight:600;fill:#fff}'
                 '.flow-lane-label{font-size:9.4px;font-weight:600;fill:#29527a}'
                 '.flow-node-title{font-weight:700;fill:#17324f}.flow-node-desc{fill:#4e647a}'
                 '.flow-node-tag{font-size:6.4px;fill:#fff;text-anchor:middle}'
                 '.flow-edge-label{font-size:8px;fill:#64798e}'
                 '.flow-node.clickable{cursor:pointer}.flow-node.clickable:hover .flow-box{filter:brightness(.97);stroke-width:2.2}'
                 '</style>')
    parts.append(f'<rect x="0" y="0" width="{width:g}" height="{height:g}" rx="10" fill="#ffffff"/>')

    if title or legend:
        parts.append(f'<rect x="0" y="0" width="{width:g}" height="{title_h:g}" fill="#0b3a70"/>')
        if title:
            parts.append(f'<text class="flow-svg-text" x="18" y="24" font-size="17" font-weight="700" fill="#ffffff">{esc(title)}</text>')
        if subtitle:
            parts.append(f'<text class="flow-svg-text" x="18" y="41" font-size="9.5" fill="#c9ddf2">{esc(subtitle)}</text>')
        items = []
        for item in legend:
            if isinstance(item, dict):
                items.append((str(item.get("label", "")), str(item.get("color", "#e8f3ff")), str(item.get("stroke", "#2f77c5"))))
            else:
                items.append((str(item), "#e8f3ff", "#2f77c5"))
        cursor = width - 18
        for label, fill, stroke in reversed(items):
            lw = max(34, visual_len(label) * 5.6 + 10)
            cursor -= lw + 14
            parts.append(f'<rect x="{cursor:.1f}" y="17" width="12" height="12" rx="2" fill="{esc(fill)}" stroke="{esc(stroke)}"/>')
            parts.append(f'<text class="flow-svg-text" x="{cursor + 16:.1f}" y="27" font-size="9.3" fill="#eaf4ff">{esc(label)}</text>')

    for lane in lanes:
        x, y, w, h = [float(lane.get(k, 0)) for k in ("x", "y", "w", "h")]
        fill = lane.get("fill") or "#eef4fb"
        parts.append(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{esc(fill)}"/>')
        parts.append(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="none" stroke="#cfdcec" stroke-width="1"/>')
        labels = lane.get("label") or []
        if isinstance(labels, str):
            labels = [labels]
        if labels:
            label_x = float(lane.get("label_x") or (x + w / 2 if w <= 300 else x + 51))
            ly = lane.get("label_y")
            if ly is None:
                start = y + h / 2 - (len(labels) - 1) * 6
            else:
                start = float(ly) - (len(labels) - 1) * 6
            for j, line in enumerate(labels):
                parts.append(f'<text class="flow-svg-text flow-lane-label" x="{label_x:g}" y="{start + j * 12 + 3:.1f}" text-anchor="middle">{esc(line)}</text>')

    for stage in stages:
        x, y, w, h = [float(stage.get(k, 0)) for k in ("x", "y", "w", "h")]
        color = stage.get("color") or "#1d5f9c"
        parts.append(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="3" fill="{esc(color)}"/>')
        parts.append(f'<text class="flow-svg-text flow-stage-label" x="{x + w / 2:g}" y="{y + h / 2 + 4:g}" text-anchor="middle">{esc(stage.get("label", ""))}</text>')

    for edge in edges:
        kind = str(edge.get("kind") or "solid")
        color, marker, dash = EDGE_KINDS.get(kind, EDGE_KINDS["solid"])
        if edge.get("color"):
            color = str(edge["color"])
        if edge.get("marker") in ("arrowBlue", "arrowOrange", "arrowGreen", "arrowRed", "arrowGray"):
            marker = str(edge["marker"])
        points = edge.get("points") or edge.get("path") or []
        if points and isinstance(points[0], dict):
            points = [(float(p.get("x", 0)), float(p.get("y", 0))) for p in points]
        else:
            points = [(float(p[0]), float(p[1])) for p in points if isinstance(p, (list, tuple)) and len(p) >= 2]
        if len(points) >= 2:
            pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
            parts.append(f'<polyline class="flow-edge" points="{pts}" fill="none" stroke="{esc(color)}" stroke-width="{edge.get("stroke_width", 1.4)}"{dash} marker-end="url(#{marker})"/>')
            if edge.get("label"):
                mx, my = points[len(points) // 2]
                parts.append(f'<text class="flow-svg-text flow-edge-label" x="{mx:.1f}" y="{my - 5:.1f}" text-anchor="middle">{esc(edge["label"])}</text>')

    nodew = []
    for index, node in enumerate(nodes):
        x, y, w, h = [float(node.get(k, 0)) for k in ("x", "y", "w", "h")]
        kind = str(node.get("kind") or "scm")
        fill, stroke, chip = KINDS.get(kind, KINDS["scm"])
        if node.get("fill"):
            fill = str(node["fill"])
        if node.get("stroke"):
            stroke = str(node["stroke"])
        if node.get("chip"):
            chip = str(node["chip"])
        title_text = str(node.get("title") or node.get("id") or "")
        desc = node.get("desc") or []
        if isinstance(desc, str):
            desc = [desc]
        tag = str(node.get("tag") or "")
        badge = str(node.get("badge") or "")
        attrs = f' class="flow-node{clickable_cls}"'
        if interactive:
            attrs += f' onclick="openNode(\'{index}\')"'
        parts.append(f'<g{attrs}><title>{esc(node.get("id", index))} {esc(title_text)}；点击查看节点信息</title>')
        parts.append(f'<rect class="flow-box" x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{node.get("radius", 7):g}" fill="{esc(fill)}" stroke="{esc(stroke)}" stroke-width="1.3"/>')
        title_fs = max(7.0, min(14.0, (w - 12) / max(visual_len(title_text), 1.5)))
        title_fs = min(title_fs, 11.5)
        title_lines = wrap_lines(title_text, max((w - 12) / title_fs, 4), 2)
        ty = y + 15
        for line in title_lines:
            parts.append(f'<text class="flow-svg-text flow-node-title" x="{x + w / 2:g}" y="{ty:g}" font-size="{title_fs:.1f}" text-anchor="middle">{esc(line)}</text>')
            ty += title_fs + 2.5
        desc_fs = max(6.0, min(9.5, (w - 10) / max(max((visual_len(d) for d in desc), default=8), 6)))
        desc_lines = []
        for line in desc:
            desc_lines.extend(wrap_lines(line, max((w - 10) / desc_fs, 5), 2))
        desc_lines = desc_lines[:3]
        ty += 1.5
        for line in desc_lines:
            if ty > y + h - (18 if tag else 6):
                break
            parts.append(f'<text class="flow-svg-text flow-node-desc" x="{x + w / 2:g}" y="{ty:g}" font-size="{desc_fs:.1f}" text-anchor="middle">{esc(line)}</text>')
            ty += desc_fs + 2.2
        if tag:
            tw = min(w - 8, max(38, visual_len(tag) * 6.2 + 10))
            parts.append(f'<rect x="{x + w - tw - 4:g}" y="{y + h - 13:g}" width="{tw:g}" height="10.5" rx="2.5" fill="{esc(chip)}" opacity="0.93"/>')
            parts.append(f'<text class="flow-svg-text flow-node-tag" x="{x + w - tw / 2 - 4:g}" y="{y + h - 5.6:g}">{esc(tag)}</text>')
        if badge:
            bw = max(44, visual_len(badge) * 6.2 + 12)
            bx = x + w - bw + 2
            by = y - 8
            parts.append(f'<rect x="{bx:g}" y="{by:g}" width="{bw:g}" height="14.5" rx="7.2" fill="#e05a68"/>')
            parts.append(f'<text class="flow-svg-text" x="{bx + bw / 2:g}" y="{by + 10.2:g}" font-size="7.4" font-weight="700" fill="#fff" text-anchor="middle">{esc(badge)}</text>')
        parts.append('</g>')
        nodew.append((node, x, y, w, h))

    if note:
        parts.append(f'<text class="flow-svg-text" x="18" y="{height - 10:g}" font-size="8" fill="#64798e">{esc(note)}</text>')
    parts.append('</svg>')
    return "".join(parts)


HTML_CSS = """
*{box-sizing:border-box}
body{margin:0;background:#f2f5f9;color:#17324f;font:14px/1.55 "Segoe UI","PingFang SC","Microsoft YaHei",sans-serif}
.page{max-width:1640px;margin:0 auto;padding:22px 26px 36px}
.head{display:flex;align-items:flex-end;justify-content:space-between;gap:16px;margin-bottom:16px}
.head h1{margin:0 0 4px;font-size:22px}
.head p{margin:0;color:#72859b;font-size:12px}
.head .hint{color:#8a9bb0;font-size:11px;text-align:right}
.card{background:#fff;border:1px solid #e1e8f1;border-radius:12px;box-shadow:0 2px 8px rgba(20,45,80,.06);overflow:hidden}
.flow-stage{width:100%;display:block;line-height:0}
.flow-viewport{position:relative;overflow:hidden;background:#fff;cursor:grab;user-select:none}
.flow-viewport.dragging{cursor:grabbing}
.flow-canvas-wrap{position:relative}
.flow-toolbar{display:flex;align-items:center;gap:6px;padding:8px 12px;background:#fbfdff;border-top:1px solid #e1e8f1}
.flow-zoom-hint{font-size:10px;color:#8a9bb0;margin-right:auto}
.btn{border:1px solid #d7e1ed;border-radius:7px;background:#fff;color:#26476b;padding:5px 9px;font-size:11px;line-height:1;cursor:pointer;min-width:28px;font-family:inherit}
.btn:hover{border-color:#9cb8d8;background:#f7fbff}
.zoom-label{font-size:11px;color:#72859b;min-width:38px;text-align:center;font-variant-numeric:tabular-nums}
.node-panel{margin-top:15px;padding:18px 20px}
.node-panel-content{display:none}
.node-panel-head{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:12px}
.node-panel-head h3{margin:0;font-size:17px}
.node-meta{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin-bottom:12px}
.node-meta div{background:#f6f8fb;border:1px solid #e6ecf3;border-radius:8px;padding:9px 11px}
.node-meta span{display:block;color:#8a9bb0;font-size:10px;margin-bottom:4px}
.node-meta b{font-size:12px;font-weight:600;color:#26476b;word-break:break-word}
.node-desc{color:#3f556c;font-size:12px;margin:0;line-height:1.7}
@media(max-width:900px){.page{padding:14px}.node-meta{grid-template-columns:repeat(2,minmax(0,1fr))}}
"""

HTML_JS = """
(function(){
  const viewport=document.getElementById('flowViewport');
  const stage=document.getElementById('flowStage');
  const label=document.getElementById('flowZoomLabel');
  if(!viewport||!stage) return;
  let scale=1, baseW=0, baseH=0;
  let dragging=false, moved=false, sx=0, sy=0, sl0=0, st0=0;
  function measure(){
    viewport.style.height=''; viewport.style.overflow='hidden';
    stage.style.width='100%'; baseW=viewport.clientWidth;
    stage.style.width=baseW+'px'; baseH=stage.getBoundingClientRect().height;
  }
  function apply(){
    stage.style.width=Math.round(baseW*scale)+'px';
    if(scale<=1.001){viewport.style.overflow='hidden'; viewport.style.height='';}
    else{viewport.style.overflow='auto'; viewport.style.height=(Math.ceil(baseH)+2)+'px';}
    if(label) label.textContent=Math.round(scale*100)+'%';
  }
  function zoomTo(next,clientX,clientY){
    const rect=viewport.getBoundingClientRect();
    const px=clientX-rect.left+viewport.scrollLeft;
    const py=clientY-rect.top+viewport.scrollTop;
    const clamped=Math.max(0.6,Math.min(3,next));
    const ratio=clamped/scale; scale=clamped; apply();
    viewport.scrollLeft=px*ratio-(clientX-rect.left);
    viewport.scrollTop=py*ratio-(clientY-rect.top);
  }
  window.flowZoom=function(delta){
    const rect=viewport.getBoundingClientRect();
    zoomTo(scale+delta,rect.left+rect.width/2,rect.top+rect.height/2);
  };
  window.flowReset=function(){scale=1; viewport.scrollLeft=0; viewport.scrollTop=0; apply();};
  viewport.addEventListener('wheel',function(e){
    if(!e.ctrlKey) return;
    e.preventDefault();
    zoomTo(scale*(e.deltaY<0?1.15:1/1.15),e.clientX,e.clientY);
  },{passive:false});
  viewport.addEventListener('mousedown',function(e){
    if(e.button!==0) return;
    dragging=true; moved=false; sx=e.clientX; sy=e.clientY;
    sl0=viewport.scrollLeft; st0=viewport.scrollTop;
    viewport.classList.add('dragging');
    if(scale>1.001) e.preventDefault();
  });
  document.addEventListener('mousemove',function(e){
    if(!dragging) return;
    const dx=e.clientX-sx, dy=e.clientY-sy;
    if(Math.abs(dx)+Math.abs(dy)>4) moved=true;
    viewport.scrollLeft=sl0-dx; viewport.scrollTop=st0-dy;
  });
  document.addEventListener('mouseup',function(){if(!dragging) return; dragging=false; viewport.classList.remove('dragging');});
  viewport.addEventListener('click',function(e){if(moved){e.stopPropagation(); e.preventDefault(); moved=false;}},true);
  window.openNode=function(index){
    const panel=document.getElementById('nodePanel');
    if(!panel) return;
    document.querySelectorAll('.node-panel-content').forEach(el=>{el.style.display='none';});
    const content=document.getElementById('node-content-'+String(index));
    if(!content){panel.style.display='none'; return;}
    panel.style.display='block'; content.style.display='block';
    panel.scrollIntoView({behavior:'smooth',block:'nearest'});
  };
  window.closeNodePanel=function(){const p=document.getElementById('nodePanel'); if(p) p.style.display='none';};
  measure(); apply();
  window.addEventListener('resize',function(){measure(); apply();});
})();
"""


def build_html(layout: dict, svg: str, name: str) -> str:
    canvas = layout.get("canvas") or {}
    width = float(canvas.get("width") or layout.get("width") or 1600)
    height = float(canvas.get("height") or layout.get("height") or 900)
    stages = layout.get("stages") or []
    lanes = layout.get("lanes") or []
    nodes = layout.get("nodes") or []
    title = str(layout.get("title") or name)
    subtitle = str(layout.get("subtitle") or "图片流程图还原 · 可交互矢量预览")
    panels = []
    for index, node in enumerate(nodes):
        x = float(node.get("x", 0)) + float(node.get("w", 0)) / 2
        y = float(node.get("y", 0)) + float(node.get("h", 0)) / 2
        stage = str(node.get("stage") or stage_label(stages, x, y))
        lane = str(node.get("lane") or lane_label(lanes, x, y))
        desc = node.get("desc") or []
        if isinstance(desc, str):
            desc = [desc]
        desc_html = " ".join(str(v) for v in desc if v)
        meta = [
            ("节点编号", node.get("id", index + 1)),
            ("所属阶段", stage),
            ("所属泳道", lane),
            ("节点标签", node.get("tag") or "—"),
        ]
        meta_html = "".join(f'<div><span>{esc(k)}</span><b>{esc(v)}</b></div>' for k, v in meta)
        panels.append(
            f'<div class="node-panel-content" id="node-content-{index}" style="display:none">'
            f'<div class="node-panel-head"><h3>{esc(node.get("title") or node.get("id") or "节点")}</h3>'
            f'<button class="btn" type="button" onclick="closeNodePanel()">收起</button></div>'
            f'<div class="node-meta">{meta_html}</div>'
            f'<p class="node-desc">{esc(desc_html or "该节点暂无补充描述。")}</p></div>'
        )
    panel_html = '<div class="card node-panel" id="nodePanel" style="display:none">' + "".join(panels) + '</div>'
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<style>{HTML_CSS}</style>
</head>
<body>
<div class="page">
  <div class="head">
    <div><h1>{esc(title)}</h1><p>{esc(subtitle)}</p></div>
    <div class="hint">默认 100% 完整展示<br>点击节点查看节点信息</div>
  </div>
  <div class="card">
    <div class="flow-canvas-wrap">
      <div class="flow-viewport" id="flowViewport">
        <div class="flow-stage" id="flowStage">{svg}</div>
      </div>
    </div>
    <div class="flow-toolbar">
      <span class="flow-zoom-hint">Ctrl + 滚轮缩放 · 拖动移动</span>
      <button class="btn" type="button" title="缩小" onclick="flowZoom(-0.15)">－</button>
      <span class="zoom-label" id="flowZoomLabel">100%</span>
      <button class="btn" type="button" title="放大" onclick="flowZoom(0.15)">＋</button>
      <button class="btn" type="button" title="重置/适应窗口" onclick="flowReset()">重置</button>
    </div>
  </div>
  {panel_html}
</div>
<script>{HTML_JS}</script>
</body>
</html>
"""


def normalize_layout(layout: dict) -> dict:
    nodes = layout.get("nodes") or []
    if not isinstance(nodes, list):
        raise SystemExit("layout.nodes 必须是数组")
    width = float((layout.get("canvas") or {}).get("width") or layout.get("width") or 1600)
    height = float((layout.get("canvas") or {}).get("height") or layout.get("height") or 900)
    if not layout.get("nodes"):
        raise SystemExit("layout 至少需要一个 node")
    for i, node in enumerate(nodes):
        for key in ("x", "y", "w", "h"):
            if key not in node:
                raise SystemExit(f"node[{i}] 缺少 {key}")
    layout.setdefault("canvas", {"width": width, "height": height})
    return layout


def main() -> int:
    ap = argparse.ArgumentParser(description="Render generic flowchart layout JSON to SVG + interactive HTML.")
    ap.add_argument("--layout", required=True, help="layout JSON path")
    ap.add_argument("--out-dir", help="output directory (default: layout file directory)")
    ap.add_argument("--name", help="output file stem (default: layout filename without .json)")
    args = ap.parse_args()
    layout_path = Path(args.layout)
    try:
        layout = json.loads(layout_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise SystemExit(f"无法读取 layout JSON：{exc}")
    layout = normalize_layout(layout)
    out_dir = Path(args.out_dir) if args.out_dir else layout_path.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    name = args.name or re.sub(r"\.(layout\.)?json$", "", layout_path.name)
    svg = render_svg(layout, interactive=False)
    html_text = build_html(layout, render_svg(layout, interactive=True), name)
    svg_path = out_dir / f"{name}.svg"
    html_path = out_dir / f"{name}.html"
    svg_path.write_text(svg, encoding="utf-8")
    html_path.write_text(html_text, encoding="utf-8")
    print(json.dumps({"svg": str(svg_path.resolve()), "html": str(html_path.resolve())}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
