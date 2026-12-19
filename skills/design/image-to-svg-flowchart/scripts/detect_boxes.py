#!/usr/bin/env python3
"""Detect flowchart node boxes from a screenshot with OpenCV.

This is a *measurement aid*, not an OCR/auto-layout tool.  It finds colored
filled rectangles and rectangular outlines so the agent can map them into a
clean SVG layout.  Always inspect the debug overlay before trusting numbers.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path


def load_cv2():
    try:
        import cv2
        import numpy as np
        return cv2, np
    except ImportError:
        print("[image-to-svg-flowchart] cv2 not found; installing opencv-python-headless ...", file=sys.stderr)
        subprocess.run([sys.executable, "-m", "pip", "install", "opencv-python-headless"], check=False)
        try:
            import cv2
            import numpy as np
            return cv2, np
        except ImportError as exc:
            raise SystemExit(
                "OpenCV 不可用。请手动安装 `python -m pip install opencv-python-headless`，"
                "或跳过自动测坐标，直接按图片人工估算坐标。"
            ) from exc


def read_image(path: Path, cv2, np):
    data = np.fromfile(str(path), dtype=np.uint8)
    img = cv2.imdecode(data, cv2.IMREAD_COLOR)
    if img is None:
        raise SystemExit(f"无法读取图片：{path}")
    return img


def rgb_hex(rgb) -> str:
    r, g, b = [int(max(0, min(255, round(float(v))))) for v in rgb]
    return f"#{r:02x}{g:02x}{b:02x}"


def iou(a, b) -> float:
    ax1, ay1, aw, ah = a
    bx1, by1, bw, bh = b
    ax2, ay2 = ax1 + aw, ay1 + ah
    bx2, by2 = bx1 + bw, by1 + bh
    ix1, iy1 = max(ax1, bx1), max(ay1, by1)
    ix2, iy2 = min(ax2, bx2), min(ay2, by2)
    inter = max(0, ix2 - ix1) * max(0, iy2 - iy1)
    union = aw * ah + bw * bh - inter
    return inter / union if union else 0.0


def dedupe(boxes):
    boxes = sorted(boxes, key=lambda b: (0 if b.get("source") == "fill" else 1, -b["area"], b["y"], b["x"]))
    kept = []
    for box in boxes:
        if any(iou((box["x"], box["y"], box["w"], box["h"]),
                   (k["x"], k["y"], k["w"], k["h"])) > 0.82 for k in kept):
            continue
        kept.append(box)
    return sorted(kept, key=lambda b: (b["y"], b["x"]))


def detect(img, small, cv2, np, target_w: int):
    h, w = small.shape[:2]
    rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
    boxes = []

    # Strategy 1: dominant flat fill colors -> connected components.
    q = (rgb // 16) * 16 + 8
    flat = q.reshape(-1, 3)
    counts = Counter(map(tuple, flat[:: max(1, len(flat) // 60000)]))
    min_area = max(250, int(w * h * 0.00025))
    min_w = max(28, int(w * 0.025))
    min_h = max(16, int(h * 0.018))
    max_w = int(w * 0.55)
    max_h = int(h * 0.5)
    seen_colors = []
    for color, count in counts.most_common(28):
        if count < 120:
            continue
        rr, gg, bb = (int(color[0]), int(color[1]), int(color[2]))
        if rr > 238 and gg > 238 and bb > 238:
            continue  # white canvas
        if rr < 35 and gg < 35 and bb < 35:
            continue  # black text
        if any(abs(rr - r) + abs(gg - g) + abs(bb - b) < 36 for r, g, b in seen_colors):
            continue
        seen_colors.append((rr, gg, bb))
        lo = np.array([max(0, rr - 14), max(0, gg - 14), max(0, bb - 14)], dtype=np.uint8)
        hi = np.array([min(255, rr + 14), min(255, gg + 14), min(255, bb + 14)], dtype=np.uint8)
        mask = cv2.inRange(rgb, lo, hi)
        n, labels, stats, _ = cv2.connectedComponentsWithStats(mask, 8)
        for i in range(1, n):
            x, y, bw, bh, area = [int(v) for v in stats[i]]
            if bw < min_w or bh < min_h or bw > max_w or bh > max_h or area < min_area:
                continue
            if bw / max(bh, 1) > 8.5 or bh / max(bw, 1) > 6.0:
                continue
            fill = area / float(bw * bh)
            if fill < 0.48:
                continue
            chip = rgb[y:y + bh, x:x + bw].reshape(-1, 3)
            med = np.median(chip, axis=0)
            boxes.append({
                "x": int(round(x)), "y": int(round(y)), "w": bw, "h": bh,
                "area": int(area), "color": rgb_hex(med), "source": "fill", "fill": round(fill, 2),
            })

    # Strategy 2: rectangular edge outlines (helps white/outlined boxes).
    gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 45, 140)
    edges = cv2.dilate(edges, np.ones((3, 3), np.uint8), iterations=1)
    contours, _ = cv2.findContours(edges, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    for contour in contours:
        x, y, bw, bh = cv2.boundingRect(contour)
        if bw < min_w or bh < min_h or bw > max_w or bh > max_h:
            continue
        if bw / max(bh, 1) > 9.0:
            continue
        if bw * bh > w * h * 0.04:
            continue
        area = cv2.contourArea(contour)
        if area < bw * bh * 0.35:
            continue
        peri = cv2.arcLength(contour, True)
        approx = cv2.approxPolyDP(contour, 0.02 * peri, True)
        if not (4 <= len(approx) <= 10):
            continue
        chip = rgb[y:y + bh, x:x + bw].reshape(-1, 3)
        med = np.median(chip, axis=0)
        boxes.append({
            "x": int(round(x)), "y": int(round(y)), "w": bw, "h": bh,
            "area": int(area), "color": rgb_hex(med), "source": "edge", "fill": round(area / float(bw * bh), 2),
        })

    fills = [b for b in boxes if b["source"] == "fill"]
    edges = [b for b in boxes if b["source"] == "edge"]
    def contains(outer, inner):
        return (outer["x"] <= inner["x"] and outer["y"] <= inner["y"]
                and outer["x"] + outer["w"] >= inner["x"] + inner["w"]
                and outer["y"] + outer["h"] >= inner["y"] + inner["h"])
    filtered_edges = []
    for eb in edges:
        if any(contains(fb, eb) and eb["area"] < fb["area"] * 0.72 for fb in fills):
            continue
        if any(iou((eb["x"], eb["y"], eb["w"], eb["h"]), (fb["x"], fb["y"], fb["w"], fb["h"])) > 0.35 for fb in fills):
            continue
        inside = [fb for fb in fills if contains(eb, fb)]
        if len(inside) >= 2:
            continue
        filtered_edges.append(eb)
    kept = dedupe(fills + filtered_edges)
    for i, box in enumerate(kept, 1):
        box["id"] = i
    return kept


def main() -> int:
    ap = argparse.ArgumentParser(description="Detect flowchart boxes from an image (cv2 measurement aid).")
    ap.add_argument("image", help="flowchart image path (png/jpg/webp)")
    ap.add_argument("--target-width", type=int, default=1600, help="normalize coordinates to this width (default 1600)")
    ap.add_argument("--out", help="write boxes JSON to this path")
    ap.add_argument("--debug-out", help="write a debug overlay PNG with boxes + ids")
    ap.add_argument("--min-area", type=int, default=0, help="optional absolute minimum component area override")
    args = ap.parse_args()
    cv2, np = load_cv2()
    path = Path(args.image)
    img = read_image(path, cv2, np)
    h, w = img.shape[:2]
    scale = min(1.0, args.target_width / float(w))
    tw, th = int(round(w * scale)), int(round(h * scale))
    small = cv2.resize(img, (tw, th), interpolation=cv2.INTER_AREA) if scale < 1 else img.copy()
    boxes = detect(img, small, cv2, np, tw)
    if args.min_area:
        boxes = [b for b in boxes if b["area"] >= args.min_area]
        for i, b in enumerate(boxes, 1):
            b["id"] = i
    payload = {
        "image": str(path),
        "original_size": [w, h],
        "target_size": [tw, th],
        "scale": round(scale, 6),
        "boxes": boxes,
    }
    if args.out:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    if args.debug_out:
        canvas = small.copy()
        for box in boxes:
            x, y, bw, bh = box["x"], box["y"], box["w"], box["h"]
            color = (0, 0, 220) if box["source"] == "fill" else (30, 120, 220)
            cv2.rectangle(canvas, (x, y), (x + bw, y + bh), color, 2)
            cv2.rectangle(canvas, (x, max(0, y - 18)), (x + 54, y), color, -1)
            cv2.putText(canvas, str(box["id"]), (x + 4, max(13, y - 4)), cv2.FONT_HERSHEY_SIMPLEX, 0.52, (255, 255, 255), 1, cv2.LINE_AA)
        dbg = Path(args.debug_out)
        dbg.parent.mkdir(parents=True, exist_ok=True)
        ok, buf = cv2.imencode(dbg.suffix or ".png", canvas)
        if ok:
            buf.tofile(str(dbg))
    print(json.dumps({
        "image": str(path), "target_size": [tw, th], "count": len(boxes),
        "boxes": [{"id": b["id"], "x": b["x"], "y": b["y"], "w": b["w"], "h": b["h"], "color": b["color"], "source": b["source"]} for b in boxes],
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
