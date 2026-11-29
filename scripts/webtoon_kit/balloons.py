"""Manhwa / Webtoon balloon & monologue renderer (9 distinct styles).

Includes:
- classic / translucent / dark / soft ovals with razor-sharp straight triangular tails
- connected_duo (figure-8 bridge for splitting long speeches)
- jagged_shout (spiky electric burst for yelling/shock)
- whisper_dashed (dashed outline for secrets & conspiracies)
- wobbly_nervous (shaky contour for comedy stutter/panic)
- cloud_thought (puffy thought cloud + trailing bubbles)
- group_chorus (multi-tail straight-triangle bubble for class unison)
- starburst_monologue (Ragnarok radial ink-spike inner monologue)
- system_hud (dark-cyan glowing RPG System window)
- editorial_tag (minimal left-accent location/time tag)
"""
from __future__ import annotations

import math
import random
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter


def _hex_rgba(code: str, alpha: int = 255) -> tuple[int, int, int, int]:
    c = code.lstrip('#')
    return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), alpha


def _ellipse_pts(cx: float, cy: float, rx: float, ry: float, n: int = 140) -> list[tuple[float, float]]:
    return [(cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n)]


def _ray_to_ellipse(cx: float, cy: float, rx: float, ry: float, tx: float, ty: float) -> float:
    dx, dy = tx - cx, ty - cy
    return math.atan2(dy / max(1e-6, ry), dx / max(1e-6, rx))


def _clamp_tip(body, mouth, face=None, obstacles=None, max_tail=108, min_tail=44, gap=18):
    bx, by, bw, bh = body
    cx, cy = bx + bw / 2, by + bh / 2
    rx, ry = bw / 2, bh / 2
    mx, my = mouth
    ang = _ray_to_ellipse(cx, cy, rx, ry, mx, my)
    ex, ey = cx + rx * math.cos(ang), cy + ry * math.sin(ang)
    vx, vy = mx - ex, my - ey
    dist = math.hypot(vx, vy)
    if dist < 1e-3:
        ux, uy = math.cos(ang), math.sin(ang)
        tlen = min_tail
    else:
        ux, uy = vx / dist, vy / dist
        tlen = min(max_tail, max(min_tail, dist * 0.55))
        if face is not None:
            fx, fy, fw, fh = face
            for step in range(int(tlen), int(min_tail) - 1, -4):
                px, py = ex + ux * step, ey + uy * step
                if not (fx - gap <= px <= fx + fw + gap and fy - gap <= py <= fy + fh + gap):
                    tlen = step
                    break
            else:
                tlen = min_tail
    tip = [round(ex + ux * tlen, 2), round(ey + uy * tlen, 2)]
    return ang, tip, [round(ux, 6), round(uy, 6)]


def _stroke_and_fill_mask(mask, fill_rgba, stroke_rgba, stroke_w):
    W, H = mask.size
    if stroke_rgba and stroke_w > 0:
        k = max(3, stroke_w * 2 + 1)
        if k % 2 == 0:
            k += 1
        outer = mask.filter(ImageFilter.MaxFilter(k))
        stroke_layer = Image.new('RGBA', (W, H), stroke_rgba)
        fill_layer = Image.new('RGBA', (W, H), fill_rgba)
        if fill_rgba[3] < 255:
            fmask = mask.point(lambda v: round(v * fill_rgba[3] / 255))
            ring = ImageChops.subtract(outer, mask)
            stroke_layer.putalpha(ring)
            fill_layer.putalpha(fmask)
        else:
            stroke_layer.putalpha(outer)
            fill_layer.putalpha(mask)
        return Image.alpha_composite(stroke_layer, fill_layer)
    im = Image.new('RGBA', (W, H), fill_rgba)
    im.putalpha(mask)
    return im


def render_manhwa_balloon(
    name: str,
    body: list[float],
    mouth: list[float] | None = None,
    face: list[float] | None = None,
    obstacles: list[list[float]] | None = None,
    style: str = 'classic',  # 'classic' | 'translucent' | 'dark' | 'soft'
    out_dir: Path | str = '.',
    max_tail: float = 104,
    min_tail: float = 44,
    tail_base_deg: float = 11.5,
) -> dict:
    """Render a crisp Ragnarok-style oval balloon with straight sharp triangular tail."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    bx, by, bw, bh = body
    cx, cy = bx + bw / 2, by + bh / 2
    rx, ry = bw / 2, bh / 2
    n = 160

    tip, direction = None, None
    if mouth is not None:
        ang, tip, direction = _clamp_tip(body, mouth, face, obstacles, max_tail=max_tail, min_tail=min_tail)
        half_rad = math.radians(tail_base_deg)
        start_a, end_a = ang + half_rad, ang - half_rad + 2 * math.pi
        pts = [tuple(tip)]
        for i in range(n + 1):
            a = start_a + (end_a - start_a) * i / n
            pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    else:
        pts = _ellipse_pts(cx, cy, rx, ry, n)

    pad = 8
    x0 = math.floor(min(p[0] for p in pts)) - pad
    y0 = math.floor(min(p[1] for p in pts)) - pad
    x1 = math.ceil(max(p[0] for p in pts)) + pad
    y1 = math.ceil(max(p[1] for p in pts)) + pad
    aw, ah = x1 - x0, y1 - y0
    scale = 3
    W, H = aw * scale, ah * scale
    poly = [((p[0] - x0) * scale, (p[1] - y0) * scale) for p in pts]

    if style == 'dark':
        fill_rgba, stroke_rgba, stroke_w = _hex_rgba('#0B0F15', 250), None, 0
    elif style == 'translucent':
        fill_rgba, stroke_rgba, stroke_w = (255, 255, 255, 232), _hex_rgba('#0D1117', 255), round(2.8 * scale)
    elif style == 'soft':
        fill_rgba, stroke_rgba, stroke_w = (252, 252, 254, 244), _hex_rgba('#4A5B6B', 235), round(2.2 * scale)
    else:
        fill_rgba, stroke_rgba, stroke_w = (255, 255, 255, 255), _hex_rgba('#0D1117', 255), round(3.0 * scale)

    mask = Image.new('L', (W, H), 0)
    ImageDraw.Draw(mask).polygon(poly, fill=255)
    im = _stroke_and_fill_mask(mask, fill_rgba, stroke_rgba, stroke_w)
    path = out / f'{name}.png'
    im.resize((aw, ah), Image.Resampling.LANCZOS).save(path)
    return {'path': str(path), 'asset_box': [x0, y0, aw, ah], 'tip': tip, 'terminal_direction': direction, 'style': style}


def render_connected_duo(
    name: str,
    body1: list[float],
    body2: list[float],
    mouth: list[float] | None = None,
    face: list[float] | None = None,
    style: str = 'classic',
    out_dir: Path | str = '.',
) -> dict:
    """Render two overlapping connected ovals (figure-8 bridge) with one shared outline."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    c1 = (body1[0] + body1[2] / 2, body1[1] + body1[3] / 2)
    c2 = (body2[0] + body2[2] / 2, body2[1] + body2[3] / 2)
    pts1 = _ellipse_pts(c1[0], c1[1], body1[2] / 2, body1[3] / 2, 120)
    pts2 = _ellipse_pts(c2[0], c2[1], body2[2] / 2, body2[3] / 2, 120)

    tail_poly, tip, direction = None, None, None
    if mouth is not None:
        d1 = math.hypot(c1[0] - mouth[0], c1[1] - mouth[1])
        d2 = math.hypot(c2[0] - mouth[0], c2[1] - mouth[1])
        tb = body1 if d1 <= d2 else body2
        tcx, tcy = tb[0] + tb[2] / 2, tb[1] + tb[3] / 2
        trx, try_ = tb[2] / 2, tb[3] / 2
        ang, tip, direction = _clamp_tip(tb, mouth, face, max_tail=96, min_tail=44)
        hr = math.radians(12.0)
        p_a = (tcx + trx * 0.92 * math.cos(ang - hr), tcy + try_ * 0.92 * math.sin(ang - hr))
        p_b = (tcx + trx * 0.92 * math.cos(ang + hr), tcy + try_ * 0.92 * math.sin(ang + hr))
        tail_poly = [tuple(tip), p_a, (tcx, tcy), p_b]

    all_pts = pts1 + pts2 + (tail_poly or [])
    pad = 10
    x0 = math.floor(min(p[0] for p in all_pts)) - pad
    y0 = math.floor(min(p[1] for p in all_pts)) - pad
    x1 = math.ceil(max(p[0] for p in all_pts)) + pad
    y1 = math.ceil(max(p[1] for p in all_pts)) + pad
    aw, ah = x1 - x0, y1 - y0
    scale = 3
    W, H = aw * scale, ah * scale

    mask = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(mask)
    d.polygon([((p[0] - x0) * scale, (p[1] - y0) * scale) for p in pts1], fill=255)
    d.polygon([((p[0] - x0) * scale, (p[1] - y0) * scale) for p in pts2], fill=255)
    mx, my = (c1[0] + c2[0]) / 2, (c1[1] + c2[1]) / 2
    neck_r = 38
    d.ellipse([((mx - neck_r - x0) * scale), ((my - neck_r - y0) * scale),
               ((mx + neck_r - x0) * scale), ((my + neck_r - y0) * scale)], fill=255)
    if tail_poly:
        d.polygon([((p[0] - x0) * scale, (p[1] - y0) * scale) for p in tail_poly], fill=255)

    fill_rgba = _hex_rgba('#0B0F15', 250) if style == 'dark' else (255, 255, 255, 255)
    stroke_rgba = None if style == 'dark' else _hex_rgba('#0D1117', 255)
    im = _stroke_and_fill_mask(mask, fill_rgba, stroke_rgba, 0 if style == 'dark' else 9)
    path = out / f'{name}.png'
    im.resize((aw, ah), Image.Resampling.LANCZOS).save(path)
    return {'path': str(path), 'asset_box': [x0, y0, aw, ah], 'tip': tip, 'terminal_direction': direction}


def render_jagged_shout(
    name: str,
    body: list[float],
    mouth: list[float] | None = None,
    face: list[float] | None = None,
    spikes: int = 18,
    out_dir: Path | str = '.',
    seed: int = 5,
) -> dict:
    """Spiky explosive manhwa shout/shock bubble with sharp outer peaks and straight tail."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    bx, by, bw, bh = body
    cx, cy = bx + bw / 2, by + bh / 2
    rx, ry = bw / 2, bh / 2
    rng = random.Random(seed)

    pts = []
    for i in range(spikes * 2):
        ang = math.pi * i / spikes
        mult = rng.uniform(1.14, 1.30) if i % 2 == 0 else rng.uniform(0.92, 1.00)
        pts.append((cx + rx * mult * math.cos(ang), cy + ry * mult * math.sin(ang)))

    tail_poly, tip, direction = None, None, None
    if mouth is not None:
        ang, tip, direction = _clamp_tip(body, mouth, face, max_tail=112, min_tail=52)
        hr = math.radians(13.0)
        p_a = (cx + rx * 0.90 * math.cos(ang - hr), cy + ry * 0.90 * math.sin(ang - hr))
        p_b = (cx + rx * 0.90 * math.cos(ang + hr), cy + ry * 0.90 * math.sin(ang + hr))
        tail_poly = [tuple(tip), p_a, (cx, cy), p_b]

    all_pts = pts + (tail_poly or [])
    pad = 12
    x0 = math.floor(min(p[0] for p in all_pts)) - pad
    y0 = math.floor(min(p[1] for p in all_pts)) - pad
    x1 = math.ceil(max(p[0] for p in all_pts)) + pad
    y1 = math.ceil(max(p[1] for p in all_pts)) + pad
    aw, ah = x1 - x0, y1 - y0
    scale = 3
    W, H = aw * scale, ah * scale
    mask = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(mask)
    d.polygon([((p[0] - x0) * scale, (p[1] - y0) * scale) for p in pts], fill=255)
    if tail_poly:
        d.polygon([((p[0] - x0) * scale, (p[1] - y0) * scale) for p in tail_poly], fill=255)

    im = _stroke_and_fill_mask(mask, (255, 255, 255, 255), _hex_rgba('#0D1117', 255), 10)
    path = out / f'{name}.png'
    im.resize((aw, ah), Image.Resampling.LANCZOS).save(path)
    return {'path': str(path), 'asset_box': [x0, y0, aw, ah], 'tip': tip, 'terminal_direction': direction}


def render_whisper_dashed(
    name: str,
    body: list[float],
    mouth: list[float] | None = None,
    face: list[float] | None = None,
    out_dir: Path | str = '.',
) -> dict:
    """Soft dashed-outline whisper oval for secret conversations & conspiracies."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    bx, by, bw, bh = body
    cx, cy = bx + bw / 2, by + bh / 2
    rx, ry = bw / 2, bh / 2
    n = 160
    tip, direction = None, None
    if mouth is not None:
        ang, tip, direction = _clamp_tip(body, mouth, face, max_tail=92, min_tail=40)
        hr = math.radians(10.0)
        start_a, end_a = ang + hr, ang - hr + 2 * math.pi
        pts = [tuple(tip)] + [(cx + rx * math.cos(start_a + (end_a - start_a) * i / n),
                               cy + ry * math.sin(start_a + (end_a - start_a) * i / n)) for i in range(n + 1)]
    else:
        pts = _ellipse_pts(cx, cy, rx, ry, n)

    pad = 10
    x0 = math.floor(min(p[0] for p in pts)) - pad
    y0 = math.floor(min(p[1] for p in pts)) - pad
    x1 = math.ceil(max(p[0] for p in pts)) + pad
    y1 = math.ceil(max(p[1] for p in pts)) + pad
    aw, ah = x1 - x0, y1 - y0
    scale = 3
    W, H = aw * scale, ah * scale
    poly = [((p[0] - x0) * scale, (p[1] - y0) * scale) for p in pts]

    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon(poly, fill=(252, 253, 255, 236))
    # Draw crisp dashed outline along polygon perimeter
    dash_on, dash_off = 22 * scale, 12 * scale
    acc, drawing = 0.0, True
    col = _hex_rgba('#334155', 245)
    for i in range(len(poly)):
        p0, p1 = poly[i], poly[(i + 1) % len(poly)]
        seg_len = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        if seg_len < 1e-3:
            continue
        pos = 0.0
        while pos < seg_len:
            limit = dash_on if drawing else dash_off
            step = min(seg_len - pos, limit - acc)
            t0, t1 = pos / seg_len, (pos + step) / seg_len
            if drawing:
                q0 = (p0[0] + (p1[0] - p0[0]) * t0, p0[1] + (p1[1] - p0[1]) * t0)
                q1 = (p0[0] + (p1[0] - p0[0]) * t1, p0[1] + (p1[1] - p0[1]) * t1)
                d.line([q0, q1], fill=col, width=round(2.5 * scale))
            pos += step
            acc += step
            if acc >= limit - 1e-4:
                acc = 0.0
                drawing = not drawing

    path = out / f'{name}.png'
    im.resize((aw, ah), Image.Resampling.LANCZOS).save(path)
    return {'path': str(path), 'asset_box': [x0, y0, aw, ah], 'tip': tip, 'terminal_direction': direction}


def render_wobbly_nervous(
    name: str,
    body: list[float],
    mouth: list[float] | None = None,
    face: list[float] | None = None,
    out_dir: Path | str = '.',
    seed: int = 13,
) -> dict:
    """Trembling/shaky comic contour oval for stuttering, fear, or comedy panic."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    bx, by, bw, bh = body
    cx, cy = bx + bw / 2, by + bh / 2
    rx, ry = bw / 2, bh / 2
    n = 140
    tip, direction = None, None
    ang = None
    if mouth is not None:
        ang, tip, direction = _clamp_tip(body, mouth, face, max_tail=94, min_tail=42)
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        wob = 1.0 + 0.032 * math.sin(a * 14 + seed) + 0.018 * math.cos(a * 23)
        pts.append((cx + rx * wob * math.cos(a), cy + ry * wob * math.sin(a)))

    tail_poly = None
    if mouth is not None and ang is not None:
        hr = math.radians(10.5)
        p_a = (cx + rx * 0.92 * math.cos(ang - hr), cy + ry * 0.92 * math.sin(ang - hr))
        p_b = (cx + rx * 0.92 * math.cos(ang + hr), cy + ry * 0.92 * math.sin(ang + hr))
        tail_poly = [tuple(tip), p_a, (cx, cy), p_b]

    all_pts = pts + (tail_poly or [])
    pad = 10
    x0 = math.floor(min(p[0] for p in all_pts)) - pad
    y0 = math.floor(min(p[1] for p in all_pts)) - pad
    x1 = math.ceil(max(p[0] for p in all_pts)) + pad
    y1 = math.ceil(max(p[1] for p in all_pts)) + pad
    aw, ah = x1 - x0, y1 - y0
    scale = 3
    W, H = aw * scale, ah * scale
    mask = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(mask)
    d.polygon([((p[0] - x0) * scale, (p[1] - y0) * scale) for p in pts], fill=255)
    if tail_poly:
        d.polygon([((p[0] - x0) * scale, (p[1] - y0) * scale) for p in tail_poly], fill=255)

    im = _stroke_and_fill_mask(mask, (255, 255, 255, 255), _hex_rgba('#0D1117', 255), 8)
    path = out / f'{name}.png'
    im.resize((aw, ah), Image.Resampling.LANCZOS).save(path)
    return {'path': str(path), 'asset_box': [x0, y0, aw, ah], 'tip': tip, 'terminal_direction': direction}


def render_cloud_thought(
    name: str,
    body: list[float],
    head_point: list[float] | None = None,
    out_dir: Path | str = '.',
) -> dict:
    """Classic puffy scalloped thought cloud with trailing thought dots toward head."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    bx, by, bw, bh = body
    cx, cy = bx + bw / 2, by + bh / 2
    rx, ry = bw / 2, bh / 2

    # Scalloped cloud puffs around perimeter
    puffs = []
    num_puffs = 16
    for i in range(num_puffs):
        a = 2 * math.pi * i / num_puffs
        px, py = cx + rx * 0.88 * math.cos(a), cy + ry * 0.86 * math.sin(a)
        pr = min(rx, ry) * (0.34 if i % 2 == 0 else 0.28)
        puffs.append((px, py, pr))

    dots = []
    if head_point is not None:
        ang = _ray_to_ellipse(cx, cy, rx, ry, head_point[0], head_point[1])
        ex, ey = cx + rx * math.cos(ang), cy + ry * math.sin(ang)
        vx, vy = head_point[0] - ex, head_point[1] - ey
        dist = max(1e-3, math.hypot(vx, vy))
        ux, uy = vx / dist, vy / dist
        span = min(92, max(48, dist * 0.6))
        dots = [
            (ex + ux * span * 0.35, ey + uy * span * 0.35, 13),
            (ex + ux * span * 0.72, ey + uy * span * 0.72, 9),
            (ex + ux * span * 1.00, ey + uy * span * 1.00, 6),
        ]

    all_circles = puffs + dots + [(cx, cy, max(rx, ry) * 0.7)]
    pad = 12
    x0 = math.floor(min(c[0] - c[2] for c in all_circles)) - pad
    y0 = math.floor(min(c[1] - c[2] for c in all_circles)) - pad
    x1 = math.ceil(max(c[0] + c[2] for c in all_circles)) + pad
    y1 = math.ceil(max(c[1] + c[2] for c in all_circles)) + pad
    aw, ah = x1 - x0, y1 - y0
    scale = 3
    W, H = aw * scale, ah * scale
    mask = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(mask)
    d.ellipse([((cx - rx * 0.82 - x0) * scale), ((cy - ry * 0.80 - y0) * scale),
               ((cx + rx * 0.82 - x0) * scale), ((cy + ry * 0.80 - y0) * scale)], fill=255)
    for px, py, pr in puffs + dots:
        d.ellipse([((px - pr - x0) * scale), ((py - pr - y0) * scale),
                   ((px + pr - x0) * scale), ((py + pr - y0) * scale)], fill=255)

    im = _stroke_and_fill_mask(mask, (250, 252, 255, 248), _hex_rgba('#334155', 255), 7)
    path = out / f'{name}.png'
    im.resize((aw, ah), Image.Resampling.LANCZOS).save(path)
    return {'path': str(path), 'asset_box': [x0, y0, aw, ah]}


def render_group_chorus(
    name: str,
    body: list[float],
    mouths: list[list[float]],
    faces: list[list[float] | None] | None = None,
    out_dir: Path | str = '.',
) -> dict:
    """Multi-tail straight-triangle chorus bubble (2-3 sharp tails pointing to distinct speakers)."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    bx, by, bw, bh = body
    cx, cy = bx + bw / 2, by + bh / 2
    rx, ry = bw / 2, bh / 2
    pts = _ellipse_pts(cx, cy, rx, ry, 140)
    faces = faces or [None] * len(mouths)

    tails = []
    tips = []
    for m, fc in zip(mouths, faces):
        ang, tip, _ = _clamp_tip(body, m, fc, max_tail=104, min_tail=44)
        hr = math.radians(10.5)
        p_a = (cx + rx * 0.92 * math.cos(ang - hr), cy + ry * 0.92 * math.sin(ang - hr))
        p_b = (cx + rx * 0.92 * math.cos(ang + hr), cy + ry * 0.92 * math.sin(ang + hr))
        tails.append([tuple(tip), p_a, (cx, cy), p_b])
        tips.append(tip)

    all_pts = pts + [p for t in tails for p in t]
    pad = 10
    x0 = math.floor(min(p[0] for p in all_pts)) - pad
    y0 = math.floor(min(p[1] for p in all_pts)) - pad
    x1 = math.ceil(max(p[0] for p in all_pts)) + pad
    y1 = math.ceil(max(p[1] for p in all_pts)) + pad
    aw, ah = x1 - x0, y1 - y0
    scale = 3
    W, H = aw * scale, ah * scale
    mask = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(mask)
    d.polygon([((p[0] - x0) * scale, (p[1] - y0) * scale) for p in pts], fill=255)
    for t in tails:
        d.polygon([((p[0] - x0) * scale, (p[1] - y0) * scale) for p in t], fill=255)

    im = _stroke_and_fill_mask(mask, (255, 255, 255, 255), _hex_rgba('#0D1117', 255), 9)
    path = out / f'{name}.png'
    im.resize((aw, ah), Image.Resampling.LANCZOS).save(path)
    return {'path': str(path), 'asset_box': [x0, y0, aw, ah], 'tips': tips}


def render_starburst_monologue(
    name: str,
    body: list[float],
    out_dir: Path | str = '.',
    dark_mode: bool = False,
    seed: int = 7,
) -> dict:
    """Ragnarok step_78 style inner-monologue starburst halo (tailless, radial ink spikes)."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    bx, by, bw, bh = body
    margin = 44
    aw, ah = round(bw + margin * 2), round(bh + margin * 2)
    scale = 2
    W, H = aw * scale, ah * scale
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = W / 2, H / 2
    rx, ry = bw * scale / 2, bh * scale / 2
    rng = random.Random(seed)

    spike_color = (220, 232, 248, 190) if dark_mode else (20, 26, 36, 210)
    spikes = 92
    for i in range(spikes):
        ang = 2 * math.pi * i / spikes + rng.uniform(-0.02, 0.02)
        ext = rng.uniform(1.06, 1.24)
        base_in = rng.uniform(0.86, 0.94)
        hw = rng.uniform(0.012, 0.026)
        p0 = (cx + rx * ext * math.cos(ang), cy + ry * ext * math.sin(ang))
        p1 = (cx + rx * base_in * math.cos(ang - hw), cy + ry * base_in * math.sin(ang - hw))
        p2 = (cx + rx * base_in * math.cos(ang + hw), cy + ry * base_in * math.sin(ang + hw))
        d.polygon([p0, p1, p2], fill=spike_color)

    core_fill = (16, 22, 32, 242) if dark_mode else (255, 255, 255, 246)
    core_pad = 4 * scale
    d.ellipse([cx - rx + core_pad, cy - ry + core_pad, cx + rx - core_pad, cy + ry - core_pad], fill=core_fill)
    path = out / f'{name}.png'
    im.resize((aw, ah), Image.Resampling.LANCZOS).save(path)
    return {'path': str(path), 'asset_box': [round(bx - margin), round(by - margin), aw, ah]}


def render_system_hud(name: str, body: list[float], out_dir: Path | str = '.') -> dict:
    """Sleek dark-cyan sci-fi System notification window with glowing corner brackets."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    bx, by, bw, bh = body
    pad = 12
    aw, ah = round(bw + pad * 2), round(bh + pad * 2)
    scale = 3
    W, H = aw * scale, ah * scale
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    x0, y0, x1, y1 = pad * scale, pad * scale, (bw + pad) * scale, (bh + pad) * scale

    glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).rounded_rectangle([x0, y0, x1, y1], radius=8 * scale, outline=(56, 189, 248, 160), width=8 * scale)
    glow = glow.filter(ImageFilter.GaussianBlur(6 * scale))
    im = Image.alpha_composite(im, glow)
    d = ImageDraw.Draw(im)

    d.rounded_rectangle([x0, y0, x1, y1], radius=6 * scale, fill=(8, 19, 30, 238), outline=(56, 189, 248, 255), width=2 * scale)
    d.rounded_rectangle([x0 + 6 * scale, y0 + 6 * scale, x1 - 6 * scale, y1 - 6 * scale],
                        radius=3 * scale, outline=(56, 189, 248, 95), width=scale)

    L, bw_c, col = 22 * scale, 4 * scale, (125, 211, 252, 255)
    for (cx0, cy0, sx, sy) in [(x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)]:
        d.line([(cx0, cy0 + sy * L), (cx0, cy0), (cx0 + sx * L, cy0)], fill=col, width=bw_c)

    path = out / f'{name}.png'
    im.resize((aw, ah), Image.Resampling.LANCZOS).save(path)
    return {'path': str(path), 'asset_box': [round(bx - pad), round(by - pad), aw, ah]}


def render_editorial_tag(
    name: str,
    body: list[float],
    accent_color: str = '#0EA5E9',
    dark: bool = True,
    out_dir: Path | str = '.',
) -> dict:
    """Minimal cinematic location/time stamp with crisp left accent bar (not a boxy PowerPoint slide)."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    bx, by, bw, bh = body
    scale = 3
    W, H = round(bw * scale), round(bh * scale)
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    bg = (12, 18, 28, 224) if dark else (248, 250, 252, 236)
    d.rectangle([0, 0, W, H], fill=bg)
    d.rectangle([0, 0, 8 * scale, H], fill=_hex_rgba(accent_color, 255))
    path = out / f'{name}.png'
    im.resize((round(bw), round(bh)), Image.Resampling.LANCZOS).save(path)
    return {'path': str(path), 'asset_box': [round(bx), round(by), round(bw), round(bh)]}
