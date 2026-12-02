#!/usr/bin/env python3
"""Deterministic pixel-art facial mark alignment utility for pixel-life (像素人生 / Pixel Life).

Measures exact chin-relative facial mark coordinates and pixel-block size from a
baseline faceless pixel avatar, then cleans drifted dots / accidental eyes from
newly generated avatars and stamps crisp pixel-exact marks at the locked offsets.

Requires: Python 3.9+, Pillow, numpy.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import List, Tuple

import numpy as np
from PIL import Image


def load_rgb(path: Path) -> np.ndarray:
    return np.array(Image.open(path).convert("RGB"))


def find_chin_anchor(arr: np.ndarray) -> Tuple[float, int, np.ndarray]:
    """Return (chin_center_x, chin_bottom_y, median_skin_rgb) for a 1:1 centered bust."""
    h, w, _ = arr.shape
    # Sample skin near lower-center cheek (away from bangs and typical left-cheek moles)
    sy0, sy1 = int(h * 0.51), int(h * 0.57)
    sx0, sx1 = int(w * 0.49), int(w * 0.56)
    skin = np.median(arr[sy0:sy1, sx0:sx1].reshape(-1, 3), axis=0)

    dist = np.linalg.norm(arr.astype(float) - skin, axis=2) < 35.0
    visited = np.zeros((h, w), dtype=bool)
    seed_y, seed_x = int(h * 0.54), int(w * 0.52)
    if not dist[seed_y, seed_x]:
        ys, xs = np.where(dist[int(h * 0.48) : int(h * 0.62), int(w * 0.45) : int(w * 0.60)])
        if len(ys) == 0:
            raise RuntimeError("Could not locate face skin region automatically.")
        seed_y, seed_x = int(ys[0] + h * 0.48), int(xs[0] + w * 0.45)

    y_min, y_max = int(h * 0.30), int(h * 0.76)
    x_min, x_max = int(w * 0.24), int(w * 0.76)

    stack = [(seed_y, seed_x)]
    visited[seed_y, seed_x] = True
    while stack:
        cy, cx = stack.pop()
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            ny, nx = cy + dy, cx + dx
            if y_min <= ny < y_max and x_min <= nx < x_max and dist[ny, nx] and not visited[ny, nx]:
                visited[ny, nx] = True
                stack.append((ny, nx))

    ys, xs = np.where(visited)
    y_chin = int(ys.max())
    chin_xs = xs[ys >= y_chin - max(4, h // 128)]
    cx_chin = float(0.5 * (chin_xs.min() + chin_xs.max()))
    return cx_chin, y_chin, skin.astype(np.uint8)


def detect_interior_marks(
    arr: np.ndarray,
    cx_chin: float,
    y_chin: int,
    max_w: int = 36,
    max_h: int = 48,
) -> List[Tuple[int, int, int, int]]:
    """Detect isolated dark dots/eyes strictly inside the interior face skin."""
    h, w, _ = arr.shape
    dark = arr.mean(axis=2) < 110.0

    # Flood-fill hair/outline connected from outer border or top crown so we never touch bangs/jawline
    connected_outer = np.zeros((h, w), dtype=bool)
    # Seed from chin outline and outer hair boundary
    seeds = []
    for y in range(max(0, y_chin - 2), min(h, y_chin + 16)):
        for x in range(max(0, int(cx_chin) - 30), min(w, int(cx_chin) + 30)):
            if dark[y, x]:
                seeds.append((y, x))
    for y in range(int(h * 0.12), int(h * 0.42)):
        if dark[y, int(cx_chin)]:
            seeds.append((y, int(cx_chin)))

    stack = []
    for sy, sx in seeds:
        if not connected_outer[sy, sx]:
            connected_outer[sy, sx] = True
            stack.append((sy, sx))
    while stack:
        cy, cx = stack.pop()
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dy == 0 and dx == 0:
                    continue
                ny, nx = cy + dy, cx + dx
                if 0 <= ny < h and 0 <= nx < w and dark[ny, nx] and not connected_outer[ny, nx]:
                    connected_outer[ny, nx] = True
                    stack.append((ny, nx))

    y0, y1 = max(0, y_chin - int(h * 0.22)), max(0, y_chin - 10)
    x0, x1 = max(0, int(cx_chin - w * 0.14)), min(w, int(cx_chin + w * 0.14))

    interior_dark = dark & (~connected_outer)
    visited = np.zeros((h, w), dtype=bool)
    marks: List[Tuple[int, int, int, int]] = []
    for yy in range(y0, y1):
        for xx in range(x0, x1):
            if interior_dark[yy, xx] and not visited[yy, xx]:
                st = [(yy, xx)]
                visited[yy, xx] = True
                pts = []
                while st:
                    cy, cx = st.pop()
                    pts.append((cy, cx))
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            if dy == 0 and dx == 0:
                                continue
                            ny, nx = cy + dy, cx + dx
                            if y0 <= ny < y1 and x0 <= nx < x1 and interior_dark[ny, nx] and not visited[ny, nx]:
                                visited[ny, nx] = True
                                st.append((ny, nx))
                pys = [p[0] for p in pts]
                pxs = [p[1] for p in pts]
                bw = max(pxs) - min(pxs) + 1
                bh = max(pys) - min(pys) + 1
                # Ensure the mark sits strictly inside bright skin (not on jawline/hair boundary)
                rx0, rx1 = max(0, min(pxs) - 3), min(w, max(pxs) + 4)
                ry0, ry1 = max(0, min(pys) - 3), min(h, max(pys) + 4)
                border = np.concatenate(
                    [
                        arr[ry0, rx0:rx1],
                        arr[ry1 - 1, rx0:rx1],
                        arr[ry0:ry1, rx0],
                        arr[ry0:ry1, rx1 - 1],
                    ],
                    axis=0,
                )
                surrounded_by_skin = float((border.mean(axis=1) > 140).mean()) > 0.85
                if bw <= max_w and bh <= max_h and len(pts) >= 4 and surrounded_by_skin:
                    marks.append((min(pxs), min(pys), bw, bh))
    return marks


def sample_outline_rgb(arr: np.ndarray, cx_chin: float, y_chin: int) -> np.ndarray:
    h, w, _ = arr.shape
    strip = arr[
        min(h - 1, y_chin) : min(h, y_chin + 16),
        max(0, int(cx_chin) - 25) : min(w, int(cx_chin) + 25),
    ].reshape(-1, 3)
    dark_px = strip[strip.mean(axis=1) < 60]
    if len(dark_px) == 0:
        return np.array([15, 15, 18], dtype=np.uint8)
    return np.median(dark_px, axis=0).astype(np.uint8)


def seamless_erase(arr: np.ndarray, boxes: List[Tuple[int, int, int, int]], pad: int = 6) -> None:
    """Erase each box using median skin RGB from its immediate outer border ring."""
    h, w, _ = arr.shape
    for x, y, bw, bh in boxes:
        y0, y1 = max(4, y - pad), min(h - 4, y + bh + pad)
        x0, x1 = max(4, x - pad), min(w - 4, x + bw + pad)
        ring = np.concatenate(
            [
                arr[y0 - 4 : y0, x0:x1].reshape(-1, 3),
                arr[y1 : y1 + 4, x0:x1].reshape(-1, 3),
                arr[y0:y1, x0 - 4 : x0].reshape(-1, 3),
                arr[y0:y1, x1 : x1 + 4].reshape(-1, 3),
            ],
            axis=0,
        )
        bright = ring[ring.mean(axis=1) > 140]
        fill = np.median(bright if len(bright) else ring, axis=0).astype(np.uint8)
        arr[y0:y1, x0:x1] = fill


def cmd_measure(args: argparse.Namespace) -> int:
    arr = load_rgb(Path(args.image))
    cx, yc, skin = find_chin_anchor(arr)
    marks = detect_interior_marks(arr, cx, yc)
    rel = [
        {
            "x": x,
            "y": y,
            "w": bw,
            "h": bh,
            "dx_from_chin": round(x - cx, 1),
            "dy_from_chin": round(y - yc, 1),
        }
        for x, y, bw, bh in marks
    ]
    print(
        json.dumps(
            {
                "image": str(args.image),
                "size": [int(arr.shape[1]), int(arr.shape[0])],
                "chin_anchor": {"cx": round(cx, 1), "y": yc},
                "skin_rgb": [int(v) for v in skin],
                "marks": rel,
            },
            indent=2,
            ensure_ascii=False,
        )
    )
    return 0


def cmd_align(args: argparse.Namespace) -> int:
    base_arr = load_rgb(Path(args.baseline))
    bcx, byc, _ = find_chin_anchor(base_arr)
    base_marks = detect_interior_marks(base_arr, bcx, byc)
    if not base_marks:
        print("Error: no interior marks detected in baseline image.", file=sys.stderr)
        return 1

    target_arr = load_rgb(Path(args.input))
    tcx, tyc, _ = find_chin_anchor(target_arr)
    existing = detect_interior_marks(target_arr, tcx, tyc)
    outline_rgb = sample_outline_rgb(target_arr, tcx, tyc)

    if not args.dry_run:
        seamless_erase(target_arr, existing, pad=args.pad)

    stamped = []
    for bx, by, bw, bh in base_marks:
        cell = args.cell_size if args.cell_size else int(round((bw + bh) / 2.0))
        tx = int(round(tcx + (bx - bcx)))
        ty = int(round(tyc + (by - byc)))
        stamped.append({"x": tx, "y": ty, "size": cell})
        if not args.dry_run:
            target_arr[ty : ty + cell, tx : tx + cell] = outline_rgb

    if not args.dry_run:
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(target_arr).save(out_path, format="PNG")

    print(
        json.dumps(
            {
                "baseline": str(args.baseline),
                "input": str(args.input),
                "output": str(args.output),
                "dry_run": bool(args.dry_run),
                "erased_count": len(existing),
                "stamped_marks": stamped,
                "outline_rgb": [int(v) for v in outline_rgb],
            },
            indent=2,
            ensure_ascii=False,
        )
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Measure and align pixel-exact facial marks across faceless pixel-art avatars."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_m = sub.add_parser("measure", help="Measure chin anchor and facial marks in a baseline avatar.")
    p_m.add_argument("--image", required=True, help="Path to baseline avatar PNG/JPG.")
    p_m.set_defaults(func=cmd_measure)

    p_a = sub.add_parser("align", help="Erase drifted dots/eyes and stamp locked baseline marks.")
    p_a.add_argument("--baseline", required=True, help="Path to baseline avatar PNG/JPG.")
    p_a.add_argument("--input", required=True, help="Path to newly generated avatar PNG/JPG.")
    p_a.add_argument("--output", required=True, help="Path to save aligned lossless PNG.")
    p_a.add_argument("--cell-size", type=int, default=8, help="Pixel-art cell size in px (default: 8).")
    p_a.add_argument("--pad", type=int, default=6, help="Erase padding in px for JPEG halo cleanup (default: 6).")
    p_a.add_argument("--dry-run", action="store_true", help="Inspect detections without writing output.")
    p_a.set_defaults(func=cmd_align)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
