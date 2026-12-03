"""Manhwa / Webtoon balloon & monologue renderer (19 renderers / v2.8).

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
- phone_voice (modern manhwa jagged lightning-bolt tail for phone/speaker speech)
- narration_card (frosted_light / frosted_dark / letter_paper literary inner-monologue card)
- ominous_dark (oppressive ink-smoke dark-romance intimidation/threat bubble)
- soft_whisper (borderless feathered mist oval for tearful/fragile/memory speech)
- v2.7: floating_thought (frameless haloed monologue/deadpan text)
- v2.7: mist_ominous (feathered dark-smoke predator balloon + long curved razor tail)
- v2.7: emotion_stamp (4x-supersampled manhwa reaction icons: sweat/anger/gloom/shock/sparkle)
- v2.7: countdown_hud (cinema-thriller tactical digital countdown plaque)
- v2.8: margin_aside (Korean-manhwa handwritten deadpan/sarcastic margin aside with pointer tick & clean halo)

All tailed renderers support speaker `face` and `obstacles` avoidance with
uniform Euclidean-dilated outer strokes (no square MaxFilter beveling).
"""
from __future__ import annotations

import math
import random
from pathlib import Path
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

from .composer import FONTS, wrap_manhwa


def _hex_rgba(code: str, alpha: int = 255) -> tuple[int, int, int, int]:
    c = code.lstrip('#')
    return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), alpha


def _ellipse_pts(cx: float, cy: float, rx: float, ry: float, n: int = 140) -> list[tuple[float, float]]:
    return [(cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n)]


def _ray_to_ellipse(cx: float, cy: float, rx: float, ry: float, tx: float, ty: float) -> float:
    dx, dy = tx - cx, ty - cy
    return math.atan2(dy / max(1e-6, ry), dx / max(1e-6, rx))


def _inside_rect(pt: tuple[float, float] | list[float], rect: list[float], pad: float = 0.0) -> bool:
    rx, ry, rw, rh = rect
    return rx - pad < pt[0] < rx + rw + pad and ry - pad < pt[1] < ry + rh + pad


def _segment_hits_rects(
    p0: tuple[float, float],
    p1: tuple[float, float],
    rects: list[list[float]],
    pad: float = 2.0,
) -> bool:
    if not rects:
        return False
    dist = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    steps = max(4, math.ceil(dist / 3.0))
    for i in range(1, steps + 1):
        t = i / steps
        px = p0[0] + (p1[0] - p0[0]) * t
        py = p0[1] + (p1[1] - p0[1]) * t
        if any(_inside_rect((px, py), r, pad) for r in rects):
            return True
    return False


def _clamp_tip(
    body: list[float],
    mouth: list[float],
    face: list[float] | None = None,
    obstacles: list[list[float]] | None = None,
    max_tail: float = 108,
    min_tail: float = 44,
    gap: float = 12,
    tail_base_deg: float = 11.5,
    allow_collision: bool = False,
) -> tuple[float, list[float], list[float], list[dict]]:
    """Find a short, directionally accurate tail tip that avoids `face` and `obstacles`."""
    bx, by, bw, bh = body
    cx, cy = bx + bw / 2, by + bh / 2
    rx, ry = bw / 2, bh / 2
    mx, my = mouth
    obs_list = list(obstacles or [])
    protected = list(obs_list) + ([face] if face is not None else [])
    preferred = _ray_to_ellipse(cx, cy, rx, ry, mx, my)
    half_rad = math.radians(tail_base_deg)
    min_safe = min(min_tail, 16.0)

    offsets = (0, -14, 14, -28, 28, -42, 42, -56, 56, -70, 70, -84, 84)
    for offset in offsets:
        ang = preferred + math.radians(offset)
        ex, ey = cx + rx * math.cos(ang), cy + ry * math.sin(ang)
        ox, oy = (ex - cx) / max(1e-6, rx * rx), (ey - cy) / max(1e-6, ry * ry)
        onorm = math.hypot(ox, oy)
        if onorm < 1e-6:
            continue
        ox, oy = ox / onorm, oy / onorm

        vx, vy = mx - ex, my - ey
        dist = math.hypot(vx, vy)
        if dist < 1e-3:
            continue
        ux, uy = vx / dist, vy / dist
        # Reject backward-turning tails that cross back over the body.
        if ox * ux + oy * uy < 0.12:
            continue

        max_allowed = min(max_tail, dist - gap)
        if max_allowed < min_safe:
            continue
        tlen = min(max_allowed, max(min_tail, dist * 0.55))

        # Shorten tail if it enters `face` (with `gap`) or any `obstacles` (with 4px pad).
        if protected:
            for step in range(1, math.ceil(tlen) + 1):
                px, py = ex + ux * step, ey + uy * step
                hit_face = face is not None and _inside_rect((px, py), face, gap)
                hit_obs = any(_inside_rect((px, py), r, 4.0) for r in obs_list)
                if hit_face or hit_obs:
                    tlen = min(tlen, step - 4.0)
                    break
        if tlen < min_safe:
            continue

        tip = (ex + ux * tlen, ey + uy * tlen)
        p_a = (cx + rx * math.cos(ang - half_rad), cy + ry * math.sin(ang - half_rad))
        p_b = (cx + rx * math.cos(ang + half_rad), cy + ry * math.sin(ang + half_rad))

        # Check centerline and both triangular sides against all protected regions.
        if (
            _segment_hits_rects((ex, ey), tip, protected, pad=2.0)
            or _segment_hits_rects(p_a, tip, protected, pad=2.0)
            or _segment_hits_rects(p_b, tip, protected, pad=2.0)
        ):
            continue

        return ang, [round(tip[0], 2), round(tip[1], 2)], [round(ux, 6), round(uy, 6)], []

    if not allow_collision:
        raise ValueError('No unobstructed tail route: move the balloon body away from protected art.')

    # Explicit opt-in fallback when caller allows collision inspection.
    ex, ey = cx + rx * math.cos(preferred), cy + ry * math.sin(preferred)
    vx, vy = mx - ex, my - ey
    dist = math.hypot(vx, vy)
    ux, uy = (vx / dist, vy / dist) if dist >= 1e-3 else (math.cos(preferred), math.sin(preferred))
    tlen = min(max_tail, max(min_safe, dist * 0.5))
    tip_pt = (ex + ux * tlen, ey + uy * tlen)
    collisions = []
    for idx, r in enumerate(protected):
        if _segment_hits_rects((ex, ey), tip_pt, [r], pad=0.0):
            collisions.append({'obstacle': idx, 'box': r})
    return preferred, [round(tip_pt[0], 2), round(tip_pt[1], 2)], [round(ux, 6), round(uy, 6)], collisions


def _render_euclidean_shape(
    W: int,
    H: int,
    polys: list[list[tuple[float, float]]],
    ellipses: list[tuple[float, float, float, float]],
    fill_rgba: tuple[int, int, int, int],
    stroke_rgba: tuple[int, int, int, int] | None,
    stroke_w: int,
) -> Image.Image:
    """Render union of polygons/ellipses with exact Euclidean outer stroke (no internal seams)."""
    fill_mask = Image.new('L', (W, H), 0)
    df = ImageDraw.Draw(fill_mask)
    for poly in polys:
        df.polygon(poly, fill=255)
    for ell in ellipses:
        df.ellipse(ell, fill=255)

    if stroke_rgba and stroke_w > 0:
        outer_mask = fill_mask.copy()
        do = ImageDraw.Draw(outer_mask)
        line_w = max(1, stroke_w * 2)
        for poly in polys:
            if len(poly) >= 2:
                do.line(poly + [poly[0]], fill=255, width=line_w, joint='curve')
                # Round cap on closing vertex (typically tail tip) to match all other vertices.
                x0, y0 = poly[0]
                do.ellipse([x0 - stroke_w, y0 - stroke_w, x0 + stroke_w, y0 + stroke_w], fill=255)
        for x0, y0, x1, y1 in ellipses:
            do.ellipse([x0 - stroke_w, y0 - stroke_w, x1 + stroke_w, y1 + stroke_w], fill=255)

        stroke_layer = Image.new('RGBA', (W, H), (*stroke_rgba[:3], 255))
        fill_layer = Image.new('RGBA', (W, H), (*fill_rgba[:3], 255))
        s_alpha = stroke_rgba[3]
        f_alpha = fill_rgba[3]

        if f_alpha < 255:
            ring = ImageChops.subtract(outer_mask, fill_mask)
            stroke_layer.putalpha(ring if s_alpha == 255 else ring.point(lambda v: round(v * s_alpha / 255)))
            fill_layer.putalpha(fill_mask.point(lambda v: round(v * f_alpha / 255)))
        else:
            stroke_layer.putalpha(outer_mask if s_alpha == 255 else outer_mask.point(lambda v: round(v * s_alpha / 255)))
            fill_layer.putalpha(fill_mask)
        return Image.alpha_composite(stroke_layer, fill_layer)

    im = Image.new('RGBA', (W, H), (*fill_rgba[:3], 255))
    im.putalpha(fill_mask if fill_rgba[3] == 255 else fill_mask.point(lambda v: round(v * fill_rgba[3] / 255)))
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
    allow_collision: bool = False,
    save_svg: bool = False,
) -> dict:
    """Render a crisp Ragnarok-style oval balloon with straight sharp triangular tail."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    bx, by, bw, bh = body
    cx, cy = bx + bw / 2, by + bh / 2
    rx, ry = bw / 2, bh / 2
    n = 160

    tip, direction, collisions = None, None, []
    if mouth is not None:
        ang, tip, direction, collisions = _clamp_tip(
            body, mouth, face, obstacles,
            max_tail=max_tail, min_tail=min_tail,
            tail_base_deg=tail_base_deg, allow_collision=allow_collision,
        )
        half_rad = math.radians(tail_base_deg)
        start_a, end_a = ang + half_rad, ang - half_rad + 2 * math.pi
        pts = [tuple(tip)]
        for i in range(n + 1):
            a = start_a + (end_a - start_a) * i / n
            pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    else:
        pts = _ellipse_pts(cx, cy, rx, ry, n)

    pad = 12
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

    im = _render_euclidean_shape(W, H, [poly], [], fill_rgba, stroke_rgba, stroke_w)
    path = out / f'{name}.png'
    im.resize((aw, ah), Image.Resampling.LANCZOS).save(path)

    res = {
        'path': str(path),
        'asset_box': [x0, y0, aw, ah],
        'tip': tip,
        'terminal_direction': direction,
        'collisions': collisions,
        'style': style,
    }
    if save_svg:
        commands = 'M ' + ' L '.join(f'{px - x0:.2f} {py - y0:.2f}' for px, py in pts) + ' Z'
        fill_hex = f'rgba({fill_rgba[0]},{fill_rgba[1]},{fill_rgba[2]},{fill_rgba[3] / 255:.3f})'
        stroke_attr = (
            f'stroke="rgba({stroke_rgba[0]},{stroke_rgba[1]},{stroke_rgba[2]},{stroke_rgba[3] / 255:.3f})" '
            f'stroke-width="{stroke_w / scale:.2f}" stroke-linejoin="round"'
            if stroke_rgba and stroke_w > 0
            else 'stroke="none"'
        )
        svg_path = out / f'{name}.svg'
        svg_path.write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{aw}" height="{ah}" viewBox="0 0 {aw} {ah}">'
            f'<path d="{commands}" fill="{fill_hex}" {stroke_attr}/></svg>',
            encoding='utf-8',
        )
        res['svg_path'] = str(svg_path)
    return res


def render_connected_duo(
    name: str,
    body1: list[float],
    body2: list[float],
    mouth: list[float] | None = None,
    face: list[float] | None = None,
    obstacles: list[list[float]] | None = None,
    style: str = 'classic',
    out_dir: Path | str = '.',
    allow_collision: bool = False,
) -> dict:
    """Render two connected ovals (figure-8 bridge) with one shared outline."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    c1 = (body1[0] + body1[2] / 2, body1[1] + body1[3] / 2)
    c2 = (body2[0] + body2[2] / 2, body2[1] + body2[3] / 2)
    pts1 = _ellipse_pts(c1[0], c1[1], body1[2] / 2, body1[3] / 2, 120)
    pts2 = _ellipse_pts(c2[0], c2[1], body2[2] / 2, body2[3] / 2, 120)

    # Dynamic connecting bridge scaled to oval sizes so ovals never detach when spaced apart.
    dx, dy = c2[0] - c1[0], c2[1] - c1[1]
    cdist = max(1e-3, math.hypot(dx, dy))
    nx, ny = -dy / cdist, dx / cdist
    neck_hw = max(20.0, min(46.0, min(body1[2], body1[3], body2[2], body2[3]) * 0.24))
    bridge_poly = [
        (c1[0] + nx * neck_hw, c1[1] + ny * neck_hw),
        (c2[0] + nx * neck_hw, c2[1] + ny * neck_hw),
        (c2[0] - nx * neck_hw, c2[1] - ny * neck_hw),
        (c1[0] - nx * neck_hw, c1[1] - ny * neck_hw),
    ]

    tail_poly, tip, direction, collisions = None, None, None, []
    if mouth is not None:
        d1 = math.hypot(c1[0] - mouth[0], c1[1] - mouth[1])
        d2 = math.hypot(c2[0] - mouth[0], c2[1] - mouth[1])
        order = (body1, body2) if d1 <= d2 else (body2, body1)
        chosen = None
        last_err = None
        for tb in order:
            try:
                ang, tip_c, dir_c, col_c = _clamp_tip(
                    tb, mouth, face, obstacles,
                    max_tail=96, min_tail=44, tail_base_deg=12.0,
                    allow_collision=allow_collision,
                )
                chosen = (tb, ang, tip_c, dir_c, col_c)
                break
            except ValueError as exc:
                last_err = exc
        if chosen is None:
            raise last_err  # type: ignore[misc]
        tb, ang, tip, direction, collisions = chosen
        tcx, tcy = tb[0] + tb[2] / 2, tb[1] + tb[3] / 2
        trx, try_ = tb[2] / 2, tb[3] / 2
        hr = math.radians(12.0)
        p_a = (tcx + trx * 0.92 * math.cos(ang - hr), tcy + try_ * 0.92 * math.sin(ang - hr))
        p_b = (tcx + trx * 0.92 * math.cos(ang + hr), tcy + try_ * 0.92 * math.sin(ang + hr))
        tail_poly = [tuple(tip), p_a, (tcx, tcy), p_b]

    all_pts = pts1 + pts2 + bridge_poly + (tail_poly or [])
    pad = 14
    x0 = math.floor(min(p[0] for p in all_pts)) - pad
    y0 = math.floor(min(p[1] for p in all_pts)) - pad
    x1 = math.ceil(max(p[0] for p in all_pts)) + pad
    y1 = math.ceil(max(p[1] for p in all_pts)) + pad
    aw, ah = x1 - x0, y1 - y0
    scale = 3
    W, H = aw * scale, ah * scale

    polys = [
        [((p[0] - x0) * scale, (p[1] - y0) * scale) for p in pts1],
        [((p[0] - x0) * scale, (p[1] - y0) * scale) for p in pts2],
        [((p[0] - x0) * scale, (p[1] - y0) * scale) for p in bridge_poly],
    ]
    if tail_poly:
        polys.append([((p[0] - x0) * scale, (p[1] - y0) * scale) for p in tail_poly])

    fill_rgba = _hex_rgba('#0B0F15', 250) if style == 'dark' else (255, 255, 255, 255)
    stroke_rgba = None if style == 'dark' else _hex_rgba('#0D1117', 255)
    im = _render_euclidean_shape(W, H, polys, [], fill_rgba, stroke_rgba, 0 if style == 'dark' else 9)
    path = out / f'{name}.png'
    im.resize((aw, ah), Image.Resampling.LANCZOS).save(path)
    return {
        'path': str(path),
        'asset_box': [x0, y0, aw, ah],
        'tip': tip,
        'terminal_direction': direction,
        'collisions': collisions,
    }




def render_jagged_shout(
    name: str,
    body: list[float],
    mouth: list[float] | None = None,
    face: list[float] | None = None,
    obstacles: list[list[float]] | None = None,
    spikes: int = 18,
    out_dir: Path | str = '.',
    seed: int = 5,
    allow_collision: bool = False,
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

    tail_poly, tip, direction, collisions = None, None, None, []
    if mouth is not None:
        ang, tip, direction, collisions = _clamp_tip(
            body, mouth, face, obstacles,
            max_tail=112, min_tail=52, tail_base_deg=13.0,
            allow_collision=allow_collision,
        )
        hr = math.radians(13.0)
        p_a = (cx + rx * 0.90 * math.cos(ang - hr), cy + ry * 0.90 * math.sin(ang - hr))
        p_b = (cx + rx * 0.90 * math.cos(ang + hr), cy + ry * 0.90 * math.sin(ang + hr))
        tail_poly = [tuple(tip), p_a, (cx, cy), p_b]

    all_pts = pts + (tail_poly or [])
    pad = 16
    x0 = math.floor(min(p[0] for p in all_pts)) - pad
    y0 = math.floor(min(p[1] for p in all_pts)) - pad
    x1 = math.ceil(max(p[0] for p in all_pts)) + pad
    y1 = math.ceil(max(p[1] for p in all_pts)) + pad
    aw, ah = x1 - x0, y1 - y0
    scale = 3
    W, H = aw * scale, ah * scale
    polys = [[((p[0] - x0) * scale, (p[1] - y0) * scale) for p in pts]]
    if tail_poly:
        polys.append([((p[0] - x0) * scale, (p[1] - y0) * scale) for p in tail_poly])

    im = _render_euclidean_shape(W, H, polys, [], (255, 255, 255, 255), _hex_rgba('#0D1117', 255), 10)
    path = out / f'{name}.png'
    im.resize((aw, ah), Image.Resampling.LANCZOS).save(path)
    return {
        'path': str(path),
        'asset_box': [x0, y0, aw, ah],
        'tip': tip,
        'terminal_direction': direction,
        'collisions': collisions,
    }




def render_whisper_dashed(
    name: str,
    body: list[float],
    mouth: list[float] | None = None,
    face: list[float] | None = None,
    obstacles: list[list[float]] | None = None,
    stroke_color: str = '#1E293B',
    out_dir: Path | str = '.',
    allow_collision: bool = False,
) -> dict:
    """Soft dashed-outline whisper oval for secret conversations & conspiracies."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    bx, by, bw, bh = body
    cx, cy = bx + bw / 2, by + bh / 2
    rx, ry = bw / 2, bh / 2
    n = 160
    tip, direction, collisions = None, None, []
    if mouth is not None:
        ang, tip, direction, collisions = _clamp_tip(
            body, mouth, face, obstacles,
            max_tail=92, min_tail=40, tail_base_deg=10.0,
            allow_collision=allow_collision,
        )
        hr = math.radians(10.0)
        start_a, end_a = ang + hr, ang - hr + 2 * math.pi
        pts = [tuple(tip)] + [
            (cx + rx * math.cos(start_a + (end_a - start_a) * i / n),
             cy + ry * math.sin(start_a + (end_a - start_a) * i / n))
            for i in range(n + 1)
        ]
    else:
        pts = _ellipse_pts(cx, cy, rx, ry, n)

    pad = 12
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
    d.polygon(poly, fill=(252, 253, 255, 240))
    # Draw crisp dashed outline along polygon perimeter with high contrast on light or gray gutters.
    dash_on, dash_off = 22 * scale, 12 * scale
    acc, drawing = 0.0, True
    col = _hex_rgba(stroke_color, 250)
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
                d.line([q0, q1], fill=col, width=round(2.8 * scale))
            pos += step
            acc += step
            if acc >= limit - 1e-4:
                acc = 0.0
                drawing = not drawing

    path = out / f'{name}.png'
    im.resize((aw, ah), Image.Resampling.LANCZOS).save(path)
    return {
        'path': str(path),
        'asset_box': [x0, y0, aw, ah],
        'tip': tip,
        'terminal_direction': direction,
        'collisions': collisions,
    }




def render_wobbly_nervous(
    name: str,
    body: list[float],
    mouth: list[float] | None = None,
    face: list[float] | None = None,
    obstacles: list[list[float]] | None = None,
    out_dir: Path | str = '.',
    seed: int = 13,
    allow_collision: bool = False,
) -> dict:
    """Trembling/shaky comic contour oval for stuttering, fear, or comedy panic."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    bx, by, bw, bh = body
    cx, cy = bx + bw / 2, by + bh / 2
    rx, ry = bw / 2, bh / 2
    n = 140
    tip, direction, collisions = None, None, []
    ang = None
    if mouth is not None:
        ang, tip, direction, collisions = _clamp_tip(
            body, mouth, face, obstacles,
            max_tail=94, min_tail=42, tail_base_deg=10.5,
            allow_collision=allow_collision,
        )
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        wob = 1.0 + 0.032 * math.sin(a * 14 + seed) + 0.018 * math.cos(a * 23)
        pts.append((cx + rx * wob * math.cos(a), cy + ry * wob * math.sin(a)))

    tail_poly = None
    if mouth is not None and ang is not None and tip is not None:
        hr = math.radians(10.5)
        p_a = (cx + rx * 0.92 * math.cos(ang - hr), cy + ry * 0.92 * math.sin(ang - hr))
        p_b = (cx + rx * 0.92 * math.cos(ang + hr), cy + ry * 0.92 * math.sin(ang + hr))
        tail_poly = [tuple(tip), p_a, (cx, cy), p_b]

    all_pts = pts + (tail_poly or [])
    pad = 14
    x0 = math.floor(min(p[0] for p in all_pts)) - pad
    y0 = math.floor(min(p[1] for p in all_pts)) - pad
    x1 = math.ceil(max(p[0] for p in all_pts)) + pad
    y1 = math.ceil(max(p[1] for p in all_pts)) + pad
    aw, ah = x1 - x0, y1 - y0
    scale = 3
    W, H = aw * scale, ah * scale
    polys = [[((p[0] - x0) * scale, (p[1] - y0) * scale) for p in pts]]
    if tail_poly:
        polys.append([((p[0] - x0) * scale, (p[1] - y0) * scale) for p in tail_poly])

    im = _render_euclidean_shape(W, H, polys, [], (255, 255, 255, 255), _hex_rgba('#0D1117', 255), 8)
    path = out / f'{name}.png'
    im.resize((aw, ah), Image.Resampling.LANCZOS).save(path)
    return {
        'path': str(path),
        'asset_box': [x0, y0, aw, ah],
        'tip': tip,
        'terminal_direction': direction,
        'collisions': collisions,
    }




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
    pad = 14
    x0 = math.floor(min(c[0] - c[2] for c in all_circles)) - pad
    y0 = math.floor(min(c[1] - c[2] for c in all_circles)) - pad
    x1 = math.ceil(max(c[0] + c[2] for c in all_circles)) + pad
    y1 = math.ceil(max(c[1] + c[2] for c in all_circles)) + pad
    aw, ah = x1 - x0, y1 - y0
    scale = 3
    W, H = aw * scale, ah * scale

    ellipses = [
        ((cx - rx * 0.82 - x0) * scale, (cy - ry * 0.80 - y0) * scale,
         (cx + rx * 0.82 - x0) * scale, (cy + ry * 0.80 - y0) * scale),
    ]
    for px, py, pr in puffs + dots:
        ellipses.append(((px - pr - x0) * scale, (py - pr - y0) * scale,
                         (px + pr - x0) * scale, (py + pr - y0) * scale))

    im = _render_euclidean_shape(W, H, [], ellipses, (250, 252, 255, 248), _hex_rgba('#334155', 255), 7)
    path = out / f'{name}.png'
    im.resize((aw, ah), Image.Resampling.LANCZOS).save(path)
    return {'path': str(path), 'asset_box': [x0, y0, aw, ah]}


def render_group_chorus(
    name: str,
    body: list[float],
    mouths: list[list[float]],
    faces: list[list[float] | None] | None = None,
    obstacles: list[list[float]] | None = None,
    out_dir: Path | str = '.',
    allow_collision: bool = False,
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
    all_collisions = []
    for m, fc in zip(mouths, faces):
        ang, tip, _, cols = _clamp_tip(
            body, m, fc, obstacles,
            max_tail=104, min_tail=44, tail_base_deg=10.5,
            allow_collision=allow_collision,
        )
        hr = math.radians(10.5)
        p_a = (cx + rx * 0.92 * math.cos(ang - hr), cy + ry * 0.92 * math.sin(ang - hr))
        p_b = (cx + rx * 0.92 * math.cos(ang + hr), cy + ry * 0.92 * math.sin(ang + hr))
        tails.append([tuple(tip), p_a, (cx, cy), p_b])
        tips.append(tip)
        all_collisions.extend(cols)

    all_pts = pts + [p for t in tails for p in t]
    pad = 14
    x0 = math.floor(min(p[0] for p in all_pts)) - pad
    y0 = math.floor(min(p[1] for p in all_pts)) - pad
    x1 = math.ceil(max(p[0] for p in all_pts)) + pad
    y1 = math.ceil(max(p[1] for p in all_pts)) + pad
    aw, ah = x1 - x0, y1 - y0
    scale = 3
    W, H = aw * scale, ah * scale
    polys = [[((p[0] - x0) * scale, (p[1] - y0) * scale) for p in pts]]
    for t in tails:
        polys.append([((p[0] - x0) * scale, (p[1] - y0) * scale) for p in t])

    im = _render_euclidean_shape(W, H, polys, [], (255, 255, 255, 255), _hex_rgba('#0D1117', 255), 9)
    path = out / f'{name}.png'
    im.resize((aw, ah), Image.Resampling.LANCZOS).save(path)
    return {'path': str(path), 'asset_box': [x0, y0, aw, ah], 'tips': tips, 'collisions': all_collisions}


def render_starburst_monologue(
    name: str,
    body: list[float],
    out_dir: Path | str = '.',
    dark_mode: bool = False,
    seed: int = 7,
) -> dict:
    """Ragnarok-style inner-monologue starburst halo (tailless, radial ink spikes, dynamically padded)."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    bx, by, bw, bh = body
    # Dynamic margin guarantees spikes (up to 1.24 * radius) are NEVER clipped at any width/height.
    margin_x = math.ceil(bw * 0.16) + 16
    margin_y = math.ceil(bh * 0.16) + 16
    aw, ah = round(bw + margin_x * 2), round(bh + margin_y * 2)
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
    return {'path': str(path), 'asset_box': [round(bx - margin_x), round(by - margin_y), aw, ah]}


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


def render_phone_voice(
    name: str,
    body: list[float],
    mouth: list[float] | None = None,
    face: list[float] | None = None,
    obstacles: list[list[float]] | None = None,
    out_dir: Path | str = '.',
    allow_collision: bool = False,
) -> dict:
    """Modern manhwa phone-call / speakerphone speech bubble with lightning-bolt zig-zag tail."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    bx, by, bw, bh = body
    cx, cy = bx + bw / 2, by + bh / 2
    rx, ry = bw / 2, bh / 2
    pts = _ellipse_pts(cx, cy, rx, ry, 140)

    tail_poly, tip, direction, collisions = None, None, None, []
    if mouth is not None:
        ang, tip, direction, collisions = _clamp_tip(
            body, mouth, face, obstacles,
            max_tail=112, min_tail=52, tail_base_deg=10.0,
            allow_collision=allow_collision,
        )
        ex, ey = cx + rx * 0.90 * math.cos(ang), cy + ry * 0.90 * math.sin(ang)
        ux, uy = direction
        px, py = -uy, ux
        tlen = max(36.0, math.hypot(tip[0] - ex, tip[1] - ey))
        # Clean monotonic comic lightning-bolt zig-zag tail (zero self-intersection).
        kink = min(14.0, max(8.0, tlen * 0.16))
        hw0 = min(13.0, max(8.0, min(rx, ry) * 0.13))
        hw1 = hw0 * 0.68
        hw2 = hw0 * 0.44
        m1 = (ex + ux * tlen * 0.36 + px * kink, ey + uy * tlen * 0.36 + py * kink)
        m2 = (ex + ux * tlen * 0.62 - px * (kink * 0.65), ey + uy * tlen * 0.62 - py * (kink * 0.65))
        tail_poly = [
            (ex + px * hw0, ey + py * hw0),
            (m1[0] + px * hw1, m1[1] + py * hw1),
            (m2[0] + px * hw2, m2[1] + py * hw2),
            tuple(tip),
            (m2[0] - px * hw2, m2[1] - py * hw2),
            (m1[0] - px * hw1, m1[1] - py * hw1),
            (ex - px * hw0, ey - py * hw0),
            (cx, cy),
        ]

    all_pts = pts + (tail_poly or [])
    pad = 16
    x0 = math.floor(min(p[0] for p in all_pts)) - pad
    y0 = math.floor(min(p[1] for p in all_pts)) - pad
    x1 = math.ceil(max(p[0] for p in all_pts)) + pad
    y1 = math.ceil(max(p[1] for p in all_pts)) + pad
    aw, ah = x1 - x0, y1 - y0
    scale = 3
    W, H = aw * scale, ah * scale

    polys = [[((p[0] - x0) * scale, (p[1] - y0) * scale) for p in pts]]
    if tail_poly:
        polys.append([((p[0] - x0) * scale, (p[1] - y0) * scale) for p in tail_poly])

    im = _render_euclidean_shape(W, H, polys, [], (246, 250, 255, 252), _hex_rgba('#1E293B', 255), round(2.8 * scale))
    path = out / f'{name}.png'
    im.resize((aw, ah), Image.Resampling.LANCZOS).save(path)
    return {
        'path': str(path),
        'asset_box': [x0, y0, aw, ah],
        'tip': tip,
        'terminal_direction': direction,
        'collisions': collisions,
    }




def render_narration_card(
    name: str,
    body: list[float],
    style: str = 'frosted_light',  # 'frosted_light' | 'frosted_dark' | 'letter_paper'
    out_dir: Path | str = '.',
) -> dict:
    """Refined prestige-romance narration / flashback / letter card (delicate hairline + soft shadow)."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    bx, by, bw, bh = body
    pad = 14
    aw, ah = round(bw + pad * 2), round(bh + pad * 2)
    scale = 3
    W, H = aw * scale, ah * scale
    x0, y0 = pad * scale, pad * scale
    x1, y1 = (bw + pad) * scale, (bh + pad) * scale

    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    # Subtle diffused ambient shadow
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([x0 + 3 * scale, y0 + 4 * scale, x1 + 3 * scale, y1 + 4 * scale], fill=(10, 15, 24, 52))
    sh = sh.filter(ImageFilter.GaussianBlur(4 * scale))
    im = Image.alpha_composite(im, sh)

    card = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    if style == 'frosted_dark':
        fill = (12, 17, 26, 224)
        border = (203, 213, 225, 175)
        inner = (148, 163, 184, 75)
        accent = (226, 232, 240, 215)
    elif style == 'letter_paper':
        fill = (253, 249, 240, 244)
        border = (168, 148, 120, 210)
        inner = (196, 178, 150, 130)
        accent = (146, 118, 84, 210)
    else:  # frosted_light
        fill = (255, 255, 255, 232)
        border = (148, 163, 184, 215)
        inner = (203, 213, 225, 125)
        accent = (71, 85, 105, 210)

    d.rectangle([x0, y0, x1, y1], fill=fill, outline=border, width=round(1.6 * scale))
    d.rectangle([x0 + 5 * scale, y0 + 5 * scale, x1 - 5 * scale, y1 - 5 * scale], outline=inner, width=scale)
    # Delicate minimal corner ticks for cinematic polish
    tick = 10 * scale
    tw = round(2.0 * scale)
    for (cx0, cy0, sx, sy) in [(x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)]:
        d.line([(cx0, cy0 + sy * tick), (cx0, cy0), (cx0 + sx * tick, cy0)], fill=accent, width=tw)

    im = Image.alpha_composite(im, card)
    path = out / f'{name}.png'
    im.resize((aw, ah), Image.Resampling.LANCZOS).save(path)
    return {'path': str(path), 'asset_box': [round(bx - pad), round(by - pad), aw, ah], 'style': style}


def render_ominous_dark(
    name: str,
    body: list[float],
    mouth: list[float] | None = None,
    face: list[float] | None = None,
    obstacles: list[list[float]] | None = None,
    out_dir: Path | str = '.',
    seed: int = 23,
    allow_collision: bool = False,
) -> dict:
    """Oppressive dark-romance dread/threat bubble with smoky ink-mist halo and jagged dark contour."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    bx, by, bw, bh = body
    cx, cy = bx + bw / 2, by + bh / 2
    rx, ry = bw / 2, bh / 2
    rng = random.Random(seed)

    # Organic ominous jagged-smoke perimeter
    n = 96
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        wob = 1.0 + 0.065 * math.sin(a * 11 + seed) + 0.045 * math.cos(a * 19 + seed * 0.7) + rng.uniform(-0.02, 0.025)
        pts.append((cx + rx * wob * math.cos(a), cy + ry * wob * math.sin(a)))

    tail_poly, tip, direction, collisions = None, None, None, []
    if mouth is not None:
        ang, tip, direction, collisions = _clamp_tip(
            body, mouth, face, obstacles,
            max_tail=104, min_tail=44, tail_base_deg=11.0,
            allow_collision=allow_collision,
        )
        hr = math.radians(11.0)
        p_a = (cx + rx * 0.90 * math.cos(ang - hr), cy + ry * 0.90 * math.sin(ang - hr))
        p_b = (cx + rx * 0.90 * math.cos(ang + hr), cy + ry * 0.90 * math.sin(ang + hr))
        tail_poly = [tuple(tip), p_a, (cx, cy), p_b]

    all_pts = pts + (tail_poly or [])
    pad = 24
    x0 = math.floor(min(p[0] for p in all_pts)) - pad
    y0 = math.floor(min(p[1] for p in all_pts)) - pad
    x1 = math.ceil(max(p[0] for p in all_pts)) + pad
    y1 = math.ceil(max(p[1] for p in all_pts)) + pad
    aw, ah = x1 - x0, y1 - y0
    scale = 2
    W, H = aw * scale, ah * scale

    # Layer 1: Dark ink-smoke ominous mist glow behind the core + tail
    haze = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    dh = ImageDraw.Draw(haze)
    outer_pts = [(cx + (p[0] - cx) * 1.12, cy + (p[1] - cy) * 1.16) for p in pts]
    dh.polygon([((p[0] - x0) * scale, (p[1] - y0) * scale) for p in outer_pts], fill=(9, 12, 18, 195))
    if tail_poly:
        dh.polygon([((p[0] - x0) * scale, (p[1] - y0) * scale) for p in tail_poly], fill=(127, 29, 29, 140))
    haze = haze.filter(ImageFilter.GaussianBlur(7 * scale))

    # Layer 2: Unified Euclidean crimson-smoke contour around BOTH body + tail so dark tails read clearly on dark panels!
    polys = [[((p[0] - x0) * scale, (p[1] - y0) * scale) for p in pts]]
    if tail_poly:
        polys.append([((p[0] - x0) * scale, (p[1] - y0) * scale) for p in tail_poly])
    core = _render_euclidean_shape(W, H, polys, [], (12, 15, 22, 250), (190, 42, 54, 185), round(1.8 * scale))

    im = Image.alpha_composite(haze, core)
    path = out / f'{name}.png'
    im.resize((aw, ah), Image.Resampling.LANCZOS).save(path)
    return {
        'path': str(path),
        'asset_box': [x0, y0, aw, ah],
        'tip': tip,
        'terminal_direction': direction,
        'collisions': collisions,
    }




def render_soft_whisper(
    name: str,
    body: list[float],
    mouth: list[float] | None = None,
    face: list[float] | None = None,
    obstacles: list[list[float]] | None = None,
    out_dir: Path | str = '.',
    allow_collision: bool = False,
) -> dict:
    """Borderless feathered mist oval for tearful, fragile, or distant memory speech."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    bx, by, bw, bh = body
    cx, cy = bx + bw / 2, by + bh / 2
    rx, ry = bw / 2, bh / 2
    pts = _ellipse_pts(cx, cy, rx, ry, 140)

    tail_poly, tip, direction, collisions = None, None, None, []
    if mouth is not None:
        ang, tip, direction, collisions = _clamp_tip(
            body, mouth, face, obstacles,
            max_tail=84, min_tail=36, tail_base_deg=9.0,
            allow_collision=allow_collision,
        )
        hr = math.radians(9.0)
        p_a = (cx + rx * 0.88 * math.cos(ang - hr), cy + ry * 0.88 * math.sin(ang - hr))
        p_b = (cx + rx * 0.88 * math.cos(ang + hr), cy + ry * 0.88 * math.sin(ang + hr))
        tail_poly = [tuple(tip), p_a, (cx, cy), p_b]

    all_pts = pts + (tail_poly or [])
    pad = 26
    x0 = math.floor(min(p[0] for p in all_pts)) - pad
    y0 = math.floor(min(p[1] for p in all_pts)) - pad
    x1 = math.ceil(max(p[0] for p in all_pts)) + pad
    y1 = math.ceil(max(p[1] for p in all_pts)) + pad
    aw, ah = x1 - x0, y1 - y0
    scale = 2
    W, H = aw * scale, ah * scale

    mask = Image.new('L', (W, H), 0)
    dm = ImageDraw.Draw(mask)
    dm.polygon([((p[0] - x0) * scale, (p[1] - y0) * scale) for p in pts], fill=245)
    if tail_poly:
        dm.polygon([((p[0] - x0) * scale, (p[1] - y0) * scale) for p in tail_poly], fill=235)
    # Soft feathering removes hard outlines for fragile emotional delivery.
    feathered = mask.filter(ImageFilter.GaussianBlur(9 * scale))
    im = Image.new('RGBA', (W, H), (252, 254, 255, 255))
    im.putalpha(feathered)
    path = out / f'{name}.png'
    im.resize((aw, ah), Image.Resampling.LANCZOS).save(path)
    return {
        'path': str(path),
        'asset_box': [x0, y0, aw, ah],
        'tip': tip,
        'terminal_direction': direction,
        'collisions': collisions,
    }



# ==============================================================================
# webtoon_kit v2.7 — Psychological, Predator Mist, Emotion Stamps & Countdown HUD
# ==============================================================================

def _parse_color_rgba(
    color: tuple[int, int, int] | tuple[int, int, int, int] | str,
    default_alpha: int = 255,
) -> tuple[int, int, int, int]:
    if isinstance(color, str):
        c = color.lstrip('#')
        if len(c) == 8:
            return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), int(c[6:8], 16)
        return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), default_alpha
    if len(color) == 4:
        return int(color[0]), int(color[1]), int(color[2]), int(color[3])
    return int(color[0]), int(color[1]), int(color[2]), default_alpha


def _measure_multiline_vn(
    lines: list[str],
    font: ImageFont.FreeTypeFont,
    line_gap_ratio: float = 0.24,
) -> tuple[list[tuple[int, int, int, int]], list[int], int, int, int]:
    """Accurately measure Vietnamese multi-line text including high diacritics and descenders."""
    boxes = [font.getbbox(ln if ln else 'Ấg') for ln in lines]
    widths = [max(0, b[2] - b[0]) for b in boxes]
    max_w = max(widths, default=1)
    sample_b = font.getbbox('ẤỆỘỰgỵ')
    base_line_h = max(1, sample_b[3] - sample_b[1])
    gap = max(2, round(base_line_h * line_gap_ratio))
    total_h = base_line_h * len(lines) + gap * max(0, len(lines) - 1)
    return boxes, widths, max_w, base_line_h, total_h


def render_floating_thought(
    text: str,
    font_size: int = 26,
    color: tuple[int, int, int] | tuple[int, int, int, int] | str = (242, 246, 252),
    glow_color: tuple[int, int, int] | tuple[int, int, int, int] | str = (8, 12, 20),
    max_w: int = 420,
    align: str = 'center',
    font_key: str = 'monologue',
    uppercase: bool = False,
    glow_radius: float = 6.0,
    glow_alpha: int = 215,
    italic_slant: float = 0.0,
    out_path: Path | str | None = None,
) -> Image.Image:
    """Frameless manhwa internal monologue / deadpan thought text with soft outer halo & shadow.

    Floats cleanly on dark gutters, negative space, or quiet frames without heavy speech-bubble clutter.
    """
    wrapped, _, _ = wrap_manhwa(text, max_w, font_key=font_key, font_size=font_size, uppercase=uppercase)
    lines = wrapped.split('\n')

    scale = 2
    font = ImageFont.truetype(str(FONTS[font_key]), round(font_size * scale))
    boxes, widths, tw, base_h, th = _measure_multiline_vn(lines, font, line_gap_ratio=0.22)
    line_step = base_h + max(2, round(base_h * 0.22))

    gr = max(1.0, float(glow_radius) * scale)
    pad_x = math.ceil(gr * 3.0 + font_size * scale * 0.55)
    pad_y = math.ceil(gr * 3.0 + font_size * scale * 0.45)
    W = tw + pad_x * 2
    H = th + pad_y * 2

    fg_rgba = _parse_color_rgba(color, 255)
    gl_rgba = _parse_color_rgba(glow_color, glow_alpha)

    # Layer 1: Wide soft halo for effortless contrast on both dark & busy backgrounds
    halo = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    dh = ImageDraw.Draw(halo)
    # Layer 2: Subtle tight drop shadow for editorial depth
    shadow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ds = ImageDraw.Draw(shadow)
    # Layer 3: Razor-sharp foreground glyphs
    fg = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    df = ImageDraw.Draw(fg)

    sample_top = font.getbbox('ẤỆỘỰgỵ')[1]
    stroke_halo = max(2, round(2.6 * scale))
    for i, (ln, lw) in enumerate(zip(lines, widths)):
        if not ln:
            continue
        b = boxes[i]
        if align == 'left':
            tx = pad_x - b[0]
        elif align == 'right':
            tx = pad_x + (tw - lw) - b[0]
        else:
            tx = pad_x + (tw - lw) / 2.0 - b[0]
        ty = pad_y + i * line_step - sample_top

        dh.text((tx, ty), ln, font=font, fill=gl_rgba, stroke_width=stroke_halo, stroke_fill=gl_rgba)
        ds.text((tx + 1.5 * scale, ty + 2.2 * scale), ln, font=font, fill=(*gl_rgba[:3], min(255, round(gl_rgba[3] * 0.85))))
        df.text((tx, ty), ln, font=font, fill=fg_rgba)

    halo_wide = halo.filter(ImageFilter.GaussianBlur(gr))
    halo_tight = halo.filter(ImageFilter.GaussianBlur(max(1.0, gr * 0.38)))
    shadow = shadow.filter(ImageFilter.GaussianBlur(max(1.0, 1.6 * scale)))

    im = Image.alpha_composite(halo_wide, halo_tight)
    im = Image.alpha_composite(im, shadow)
    im = Image.alpha_composite(im, fg)

    if abs(italic_slant) > 1e-3:
        # Subtle affine horizontal shear for whispered/thought nuance
        sh = float(italic_slant)
        extra = int(abs(sh) * H) + 8
        sheared = Image.new('RGBA', (W + extra * 2, H), (0, 0, 0, 0))
        sheared.paste(im, (extra, 0))
        im = sheared.transform(
            sheared.size,
            Image.Transform.AFFINE,
            (1.0, sh, -sh * H * 0.5, 0.0, 1.0, 0.0),
            resample=Image.Resampling.BICUBIC,
        )

    tb = im.getbbox()
    if tb:
        margin = 3 * scale
        im = im.crop((
            max(0, tb[0] - margin),
            max(0, tb[1] - margin),
            min(im.width, tb[2] + margin),
            min(im.height, tb[3] + margin),
        ))

    out = im.resize((max(1, round(im.width / scale)), max(1, round(im.height / scale))), Image.Resampling.LANCZOS)
    if out_path is not None:
        p = Path(out_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        out.save(p)
    return out

def render_mist_ominous(
    text: str,
    font_size: int = 24,
    max_w: int = 320,
    tail_dir: str = 'bottom_left',  # 'bottom_left'|'bottom_right'|'top_left'|'top_right'|'left'|'right'|'none'
    mist_color: tuple[int, int, int] | tuple[int, int, int, int] | str = (10, 12, 18),
    accent_color: tuple[int, int, int] | tuple[int, int, int, int] | str = (185, 35, 52),
    text_color: tuple[int, int, int] | tuple[int, int, int, int] | str = (248, 250, 252),
    font_key: str = 'speech',
    uppercase: bool = True,
    seed: int = 37,
    out_path: Path | str | None = None,
) -> Image.Image:
    """Feathered dark-smoke/shadow predator balloon with long sharp curved tapered tail.

    Upgraded boss/villain/dark-romance threat presence over rigid dark ovals.
    Self-contained: wraps and renders crisp Vietnamese text inside the obsidian core.
    """
    wrapped, _, _ = wrap_manhwa(text, max_w, font_key=font_key, font_size=font_size, uppercase=uppercase)
    lines = wrapped.split('\n')
    scale = 2
    font = ImageFont.truetype(str(FONTS[font_key]), round(font_size * scale))
    boxes, widths, tw_2x, base_h_2x, th_2x = _measure_multiline_vn(lines, font, line_gap_ratio=0.22)
    line_step = base_h_2x + max(2, round(base_h_2x * 0.22))

    # Core organic body radii in 1x pixels (sleek dark smoke framing around text)
    tw = tw_2x / scale
    th = th_2x / scale
    rx = max(84.0, tw * 0.60 + 32.0)
    ry = max(54.0, th * 0.76 + 30.0)

    # Tail geometry in local coordinates relative to body center (0, 0)
    tail_len = max(72.0, min(118.0, rx * 0.68))
    dir_angles = {
        'bottom_left': math.radians(126.0),
        'bottom_right': math.radians(54.0),
        'top_left': math.radians(-126.0),
        'top_right': math.radians(-54.0),
        'left': math.radians(176.0),
        'right': math.radians(4.0),
    }
    rng = random.Random(seed)

    # Organic shadowy smoke perimeter (smooth billowing ink, not jagged spikes)
    n_pts = 120
    body_pts: list[tuple[float, float]] = []
    for i in range(n_pts):
        a = 2.0 * math.pi * i / n_pts
        wob = (
            1.0
            + 0.048 * math.sin(a * 5 + seed * 0.5)
            + 0.032 * math.cos(a * 9 - seed * 0.3)
            + 0.018 * math.sin(a * 14 + seed)
        )
        body_pts.append((rx * wob * math.cos(a), ry * wob * math.sin(a)))

    # Detached floating smoke wisps orbiting the perimeter
    wisps: list[tuple[float, float, float, float]] = []
    for i in range(18):
        a = 2.0 * math.pi * i / 18.0 + rng.uniform(-0.12, 0.12)
        dist = rng.uniform(0.92, 1.14)
        wx = rx * dist * math.cos(a)
        wy = ry * dist * math.sin(a)
        wrx = rng.uniform(16.0, 34.0)
        wry = rng.uniform(12.0, 26.0)
        wisps.append((wx, wy, wrx, wry))

    tail_poly: list[tuple[float, float]] = []
    tail_spine: list[tuple[float, float]] = []
    if tail_dir in dir_angles:
        ang = dir_angles[tail_dir]
        # Base point slightly inside body edge
        bx0, by0 = rx * 0.80 * math.cos(ang), ry * 0.80 * math.sin(ang)
        ux, uy = math.cos(ang), math.sin(ang)
        # Curve sweep perpendicular for sleek predatory fang-like taper
        px, py = -uy, ux
        curve_sign = 1.0 if 'left' in tail_dir else -1.0
        p0 = (bx0, by0)
        p1 = (bx0 + ux * tail_len * 0.52 + px * curve_sign * 18.0, by0 + uy * tail_len * 0.52 + py * curve_sign * 18.0)
        p2 = (bx0 + ux * tail_len + px * curve_sign * 6.0, by0 + uy * tail_len + py * curve_sign * 6.0)

        steps = 26
        left_edge: list[tuple[float, float]] = []
        right_edge: list[tuple[float, float]] = []
        hw0 = max(13.0, min(22.0, min(rx, ry) * 0.24))
        for k in range(steps + 1):
            t = k / steps
            mt = 1.0 - t
            sx = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
            sy = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
            tx_v = 2 * mt * (p1[0] - p0[0]) + 2 * t * (p2[0] - p1[0])
            ty_v = 2 * mt * (p1[1] - p0[1]) + 2 * t * (p2[1] - p1[1])
            tnorm = max(1e-4, math.hypot(tx_v, ty_v))
            nx, ny = -ty_v / tnorm, tx_v / tnorm
            hw = hw0 * (mt ** 1.45)
            tail_spine.append((sx, sy))
            left_edge.append((sx + nx * hw, sy + ny * hw))
            right_edge.append((sx - nx * hw, sy - ny * hw))
        tail_poly = left_edge + list(reversed(right_edge))

    all_pts = body_pts + tail_poly + [(wx - wrx, wy - wry) for wx, wy, wrx, wry in wisps] + [
        (wx + wrx, wy + wry) for wx, wy, wrx, wry in wisps
    ]
    pad = 36
    min_x = math.floor(min(p[0] for p in all_pts)) - pad
    min_y = math.floor(min(p[1] for p in all_pts)) - pad
    max_x = math.ceil(max(p[0] for p in all_pts)) + pad
    max_y = math.ceil(max(p[1] for p in all_pts)) + pad
    aw, ah = max_x - min_x, max_y - min_y
    W, H = aw * scale, ah * scale

    def to_px(pt: tuple[float, float]) -> tuple[float, float]:
        return ((pt[0] - min_x) * scale, (pt[1] - min_y) * scale)

    mist_rgba = _parse_color_rgba(mist_color, 255)
    acc_rgba = _parse_color_rgba(accent_color, 255)
    txt_rgba = _parse_color_rgba(text_color, 255)

    body_2x = [to_px(p) for p in body_pts]
    tail_2x = [to_px(p) for p in tail_poly] if tail_poly else []

    # Layer 1: Wide billowing shadow smoke mist
    outer_mist = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    dm = ImageDraw.Draw(outer_mist)
    outer_body = [to_px((p[0] * 1.13, p[1] * 1.15)) for p in body_pts]
    dm.polygon(outer_body, fill=(*mist_rgba[:3], 195))
    for wx, wy, wrx, wry in wisps:
        c = to_px((wx, wy))
        dm.ellipse([c[0] - wrx * scale, c[1] - wry * scale, c[0] + wrx * scale, c[1] + wry * scale], fill=(*mist_rgba[:3], 145))
    if tail_2x:
        dm.polygon(tail_2x, fill=(*mist_rgba[:3], 180))
    outer_mist = outer_mist.filter(ImageFilter.GaussianBlur(12.5 * scale))

    # Layer 2: Subtle menacing crimson/accent rim aura right beneath the obsidian core
    rim_aura = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(rim_aura)
    rim_body = [to_px((p[0] * 1.04, p[1] * 1.05)) for p in body_pts]
    dr.polygon(rim_body, fill=(*acc_rgba[:3], 165))
    if tail_2x:
        dr.polygon(tail_2x, fill=(*acc_rgba[:3], 185))
    rim_aura = rim_aura.filter(ImageFilter.GaussianBlur(5.0 * scale))

    # Layer 3: Dense obsidian smoke core + sharp curved tapered tail
    core_mask = Image.new('L', (W, H), 0)
    dc = ImageDraw.Draw(core_mask)
    dc.polygon(body_2x, fill=248)
    if tail_2x:
        dc.polygon(tail_2x, fill=252)
    # Soft feather on body while keeping tail needle-sharp
    core_soft = core_mask.filter(ImageFilter.GaussianBlur(2.6 * scale))
    if tail_2x:
        tail_sharp = Image.new('L', (W, H), 0)
        ImageDraw.Draw(tail_sharp).polygon(tail_2x, fill=245)
        tail_sharp = tail_sharp.filter(ImageFilter.GaussianBlur(0.8 * scale))
        core_soft = ImageChops.lighter(core_soft, tail_sharp)

    core_layer = Image.new('RGBA', (W, H), (*mist_rgba[:3], 255))
    core_layer.putalpha(core_soft)

    im = Image.alpha_composite(outer_mist, rim_aura)
    im = Image.alpha_composite(im, core_layer)

    # Delicate luminous predator rim trace along the tail edge so it pops on dark canvases
    if tail_2x:
        trace = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(trace).line(tail_2x, fill=(*acc_rgba[:3], 155), width=max(2, round(1.5 * scale)))
        trace = trace.filter(ImageFilter.GaussianBlur(0.7 * scale))
        im = Image.alpha_composite(im, trace)

    # Layer 4: Crisp Vietnamese lettering centered inside core body
    cx_px, cy_px = to_px((0.0, 0.0))
    txt_layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    dt = ImageDraw.Draw(txt_layer)
    sample_top = font.getbbox('ẤỆỘỰgỵ')[1]
    start_y = cy_px - th_2x / 2.0
    for i, (ln, lw) in enumerate(zip(lines, widths)):
        if not ln:
            continue
        b = boxes[i]
        tx = cx_px - lw / 2.0 - b[0]
        ty = start_y + i * line_step - sample_top
        dt.text((tx, ty), ln, font=font, fill=txt_rgba)

    im = Image.alpha_composite(im, txt_layer)
    out = im.resize((aw, ah), Image.Resampling.LANCZOS)
    if out_path is not None:
        p = Path(out_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        out.save(p)
    return out


def render_emotion_stamp(
    kind: str,  # 'sweat' | 'anger' | 'gloom' | 'shock' | 'sparkle'
    size: int = 72,
    out_path: Path | str | None = None,
) -> Image.Image:
    """Crisp 4x-supersampled classic manhwa reaction stamp icons.

    Supported `kind`:
    - `'sweat'`   : glossy blue sweat drop (deadpan awkwardness, silent panic)
    - `'anger'`   : crimson cross-vein pop (suppressed fury, irritation)
    - `'gloom'`   : vertical purple-black dread lines `|||` (soul leaving body)
    - `'shock'`   : jagged yellow-white comic lightning sparks (sudden startle)
    - `'sparkle'` : warm golden 4-point astroid sparkles (delicious food, delight)
    """
    valid = ('sweat', 'anger', 'gloom', 'shock', 'sparkle')
    k = kind.lower().strip()
    if k not in valid:
        raise ValueError(f"Unknown emotion stamp kind {kind!r}; expected one of {valid}")

    sz = max(24, int(round(size)))
    scale = 4
    S = sz * scale
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))

    if k == 'sweat':
        # Parametric glossy teardrop tilted slightly (-10 deg) with white knockout halo
        cx, cy = S * 0.50, S * 0.54
        rx, ry = S * 0.25, S * 0.36
        pts = []
        n = 120
        for i in range(n):
            t = 2.0 * math.pi * i / n
            # Classic teardrop: sharp top apex (y=-1), plump round bottom (y=+1)
            sin_t = math.sin(t)
            cos_t = math.cos(t)
            y_n = -cos_t
            x_n = sin_t * (0.5 * (1.0 - cos_t)) ** 0.58 * 1.18
            # Slight organic curve toward upper-right
            x_n += 0.10 * ((1.0 - y_n) * 0.5) ** 2.2
            pts.append((cx + x_n * rx, cy + y_n * ry))

        # Fill mask + vertical sky-to-cobalt gradient
        mask = Image.new('L', (S, S), 0)
        ImageDraw.Draw(mask).polygon(pts, fill=255)
        ys = np.linspace(0.0, 1.0, S, dtype=np.float32)[:, None]
        xs = np.linspace(0.0, 1.0, S, dtype=np.float32)[None, :]
        grad_t = np.clip((ys - 0.16) / 0.72 * 0.78 + (xs - 0.25) * 0.28, 0.0, 1.0)
        # #E0F2FE -> #38BDF8 -> #0284C7
        r = np.where(grad_t < 0.5, 224 + (56 - 224) * (grad_t * 2), 56 + (2 - 56) * ((grad_t - 0.5) * 2))
        g = np.where(grad_t < 0.5, 242 + (189 - 242) * (grad_t * 2), 189 + (132 - 189) * ((grad_t - 0.5) * 2))
        b = np.where(grad_t < 0.5, 254 + (248 - 254) * (grad_t * 2), 248 + (199 - 248) * ((grad_t - 0.5) * 2))
        grad_arr = np.stack([r, g, b, np.array(mask, dtype=np.float32)], axis=-1).astype(np.uint8)
        fill_im = Image.fromarray(grad_arr, mode='RGBA')

        # White knockout halo -> crisp dark-navy outline -> glossy fill -> specular crescent
        halo_w = max(4, round(S * 0.060))
        ink_w = max(3, round(S * 0.032))
        halo_mask = mask.copy()
        ImageDraw.Draw(halo_mask).line(pts + [pts[0]], fill=255, width=halo_w * 2, joint='curve')
        halo_layer = Image.new('RGBA', (S, S), (255, 255, 255, 235))
        halo_layer.putalpha(halo_mask.filter(ImageFilter.GaussianBlur(0.8 * scale)))

        ink_mask = mask.copy()
        ImageDraw.Draw(ink_mask).line(pts + [pts[0]], fill=255, width=ink_w * 2, joint='curve')
        ink_layer = Image.new('RGBA', (S, S), (15, 23, 42, 255))
        ink_layer.putalpha(ink_mask)

        im = Image.alpha_composite(halo_layer, ink_layer)
        im = Image.alpha_composite(im, fill_im)

        # Specular glossy highlight arc + lower rim glow
        spec = Image.new('RGBA', (S, S), (0, 0, 0, 0))
        ds = ImageDraw.Draw(spec)
        ds.ellipse([cx - rx * 0.58, cy + ry * 0.02, cx - rx * 0.16, cy + ry * 0.54], fill=(255, 255, 255, 230))
        ds.ellipse([cx - rx * 0.34, cy - ry * 0.24, cx - rx * 0.14, cy - ry * 0.04], fill=(255, 255, 255, 215))
        spec = spec.filter(ImageFilter.GaussianBlur(0.9 * scale))
        im = Image.alpha_composite(im, spec)

    elif k == 'anger':
        # Authentic 4-quadrant outward-curving crimson vein brackets tilted -7 deg
        cx, cy = S * 0.5, S * 0.5
        arm = S * 0.31
        gap = S * 0.095
        thick = S * 0.062

        def bezier_ribbon(p0, p1, p2, w_mid, w_end, steps=28):
            left_pts, right_pts = [], []
            for i in range(steps + 1):
                t = i / steps
                mt = 1.0 - t
                x = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
                y = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
                dx = 2 * mt * (p1[0] - p0[0]) + 2 * t * (p2[0] - p1[0])
                dy = 2 * mt * (p1[1] - p0[1]) + 2 * t * (p2[1] - p1[1])
                ln = max(1e-4, math.hypot(dx, dy))
                nx, ny = -dy / ln, dx / ln
                # Bulge smoothly at the elbow (t=0.5), taper cleanly at both tips
                w = w_end + (w_mid - w_end) * math.sin(math.pi * t) ** 0.75
                left_pts.append((x + nx * w, y + ny * w))
                right_pts.append((x - nx * w, y - ny * w))
            return left_pts + list(reversed(right_pts))

        polys = []
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            p0 = (cx + sx * gap * 0.85, cy + sy * (gap + arm))
            p1 = (cx + sx * gap * 1.15, cy + sy * gap * 1.15)
            p2 = (cx + sx * (gap + arm), cy + sy * gap * 0.85)
            polys.append(bezier_ribbon(p0, p1, p2, w_mid=thick * 0.65, w_end=thick * 0.24))

        # White knockout halo -> dark crimson ink -> vivid crimson fill -> inner highlight
        fill_mask = Image.new('L', (S, S), 0)
        df = ImageDraw.Draw(fill_mask)
        for poly in polys:
            df.polygon(poly, fill=255)

        halo_mask = fill_mask.copy()
        dh = ImageDraw.Draw(halo_mask)
        ink_mask = fill_mask.copy()
        di = ImageDraw.Draw(ink_mask)
        hw_o = max(4, round(S * 0.048))
        iw_o = max(3, round(S * 0.024))
        for poly in polys:
            dh.line(poly + [poly[0]], fill=255, width=hw_o * 2, joint='curve')
            di.line(poly + [poly[0]], fill=255, width=iw_o * 2, joint='curve')

        halo_l = Image.new('RGBA', (S, S), (255, 255, 255, 240))
        halo_l.putalpha(halo_mask.filter(ImageFilter.GaussianBlur(0.6 * scale)))
        ink_l = Image.new('RGBA', (S, S), (42, 8, 16, 255))
        ink_l.putalpha(ink_mask)
        fill_l = Image.new('RGBA', (S, S), (225, 38, 52, 255))
        fill_l.putalpha(fill_mask)

        im = Image.alpha_composite(halo_l, ink_l)
        im = Image.alpha_composite(im, fill_l)
        im = im.rotate(7.0, resample=Image.Resampling.BICUBIC)

    elif k == 'gloom':
        # 7 sleek vertical purple-black dread lines descending with smooth fadeout + subtle edge clarity
        haze = Image.new('RGBA', (S, S), (0, 0, 0, 0))
        dh = ImageDraw.Draw(haze)
        dh.ellipse([S * 0.06, -S * 0.16, S * 0.94, S * 0.44], fill=(49, 46, 129, 130))
        haze = haze.filter(ImageFilter.GaussianBlur(S * 0.08))

        bars_specs = [
            (0.14, 0.08, 0.76, 0.044),
            (0.26, 0.03, 0.94, 0.056),
            (0.38, 0.07, 0.80, 0.046),
            (0.50, 0.02, 0.97, 0.060),
            (0.62, 0.06, 0.82, 0.048),
            (0.74, 0.03, 0.91, 0.054),
            (0.86, 0.09, 0.70, 0.042),
        ]
        arr = np.zeros((S, S, 4), dtype=np.float32)
        ys = np.linspace(0.0, 1.0, S, dtype=np.float32)[:, None]
        xs = np.linspace(0.0, 1.0, S, dtype=np.float32)[None, :]

        for x_c, y0, y1, bw in bars_specs:
            t_y = np.clip((ys - y0) / max(1e-4, y1 - y0), 0.0, 1.0)
            half_w = (bw * 0.5) * (1.0 - 0.52 * t_y)
            dist_x = np.abs(xs - x_c)
            in_x = np.clip(1.0 - (dist_x - half_w) / 0.009, 0.0, 1.0)
            in_y = ((ys >= y0) & (ys <= y1)).astype(np.float32)
            fade_top = np.clip((ys - y0) / 0.05, 0.0, 1.0)
            fade_bot = (1.0 - t_y) ** 1.35
            a = in_x * in_y * fade_top * fade_bot * 248.0

            # Luminous violet edge sheen around deep indigo-black core so lines read on dark & light art
            edge_hl = np.clip(dist_x / np.maximum(1e-4, half_w), 0.0, 1.0) ** 2.0
            r = (26.0 + 78.0 * t_y) * (1.0 - 0.35 * edge_hl) + 129.0 * (0.35 * edge_hl)
            g = (22.0 + 62.0 * t_y) * (1.0 - 0.35 * edge_hl) + 140.0 * (0.35 * edge_hl)
            b = (64.0 + 130.0 * t_y) * (1.0 - 0.35 * edge_hl) + 248.0 * (0.35 * edge_hl)

            mask_better = a > arr[:, :, 3]
            arr[:, :, 0] = np.where(mask_better, r, arr[:, :, 0])
            arr[:, :, 1] = np.where(mask_better, g, arr[:, :, 1])
            arr[:, :, 2] = np.where(mask_better, b, arr[:, :, 2])
            arr[:, :, 3] = np.maximum(arr[:, :, 3], a)

        bars = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode='RGBA')
        im = Image.alpha_composite(haze, bars)

    elif k == 'shock':
        # Dynamic jagged golden-yellow lightning burst with bold comic ink contour & glow
        bolt1 = [
            (S * 0.56, S * 0.08),
            (S * 0.28, S * 0.47),
            (S * 0.49, S * 0.47),
            (S * 0.30, S * 0.92),
            (S * 0.74, S * 0.43),
            (S * 0.51, S * 0.43),
        ]
        # Two crisp companion shock spark rays
        ray1 = [(S * 0.14, S * 0.22), (S * 0.30, S * 0.31), (S * 0.26, S * 0.37)]
        ray2 = [(S * 0.87, S * 0.62), (S * 0.68, S * 0.58), (S * 0.72, S * 0.66)]

        polys = [bolt1, ray1, ray2]
        fill_mask = Image.new('L', (S, S), 0)
        df = ImageDraw.Draw(fill_mask)
        for p in polys:
            df.polygon(p, fill=255)

        glow_l = Image.new('RGBA', (S, S), (250, 204, 21, 200))
        glow_l.putalpha(fill_mask.filter(ImageFilter.GaussianBlur(S * 0.065)))

        halo_mask = fill_mask.copy()
        ink_mask = fill_mask.copy()
        dh = ImageDraw.Draw(halo_mask)
        di = ImageDraw.Draw(ink_mask)
        for p in polys:
            dh.line(p + [p[0]], fill=255, width=max(4, round(S * 0.075)), joint='curve')
            di.line(p + [p[0]], fill=255, width=max(3, round(S * 0.042)), joint='curve')

        halo_l = Image.new('RGBA', (S, S), (255, 255, 255, 235))
        halo_l.putalpha(halo_mask)
        ink_l = Image.new('RGBA', (S, S), (13, 17, 23, 255))
        ink_l.putalpha(ink_mask)
        yellow_l = Image.new('RGBA', (S, S), (250, 204, 21, 255))
        yellow_l.putalpha(fill_mask)

        # Bright white-yellow inner core inside main bolt
        core = Image.new('RGBA', (S, S), (0, 0, 0, 0))
        dc = ImageDraw.Draw(core)
        core_pts = [(S * 0.53, S * 0.17), (S * 0.37, S * 0.44), (S * 0.54, S * 0.44), (S * 0.39, S * 0.78), (S * 0.64, S * 0.46), (S * 0.48, S * 0.46)]
        dc.polygon(core_pts, fill=(254, 252, 232, 240))
        core = core.filter(ImageFilter.GaussianBlur(0.8 * scale))

        im = Image.alpha_composite(glow_l, halo_l)
        im = Image.alpha_composite(im, ink_l)
        im = Image.alpha_composite(im, yellow_l)
        im = Image.alpha_composite(im, core)

    else:  # 'sparkle'
        # Razor-sharp concave 4-point manhwa astroid sparkles + starlight bokeh dots
        def star4_pts(cx: float, cy: float, r: float, exp: float = 2.75, n: int = 96):
            pts = []
            for i in range(n):
                a = 2.0 * math.pi * i / n
                ca, sa = math.cos(a), math.sin(a)
                # Pure concave astroid superellipse -> slender razor-sharp 4-point manhwa twinkle!
                x = math.copysign(abs(ca) ** exp, ca) * r
                y = math.copysign(abs(sa) ** exp, sa) * r
                pts.append((cx + x, cy + y))
            return pts

        stars = [
            (S * 0.42, S * 0.50, S * 0.40),  # Hero tall twinkle
            (S * 0.78, S * 0.24, S * 0.20),  # Upper-right satellite
            (S * 0.77, S * 0.76, S * 0.16),  # Lower-right satellite
        ]
        dots = [
            (S * 0.18, S * 0.22, S * 0.038),
            (S * 0.22, S * 0.80, S * 0.028),
        ]

        bloom = Image.new('RGBA', (S, S), (0, 0, 0, 0))
        db = ImageDraw.Draw(bloom)
        amber = Image.new('RGBA', (S, S), (0, 0, 0, 0))
        da = ImageDraw.Draw(amber)
        gold = Image.new('RGBA', (S, S), (0, 0, 0, 0))
        dg = ImageDraw.Draw(gold)
        core = Image.new('RGBA', (S, S), (0, 0, 0, 0))
        dc = ImageDraw.Draw(core)

        for cx, cy, r in stars:
            db.polygon(star4_pts(cx, cy, r * 1.12, exp=2.35), fill=(245, 158, 11, 215))
            da.polygon(star4_pts(cx, cy, r * 1.03, exp=2.65), fill=(217, 119, 6, 235))
            dg.polygon(star4_pts(cx, cy, r * 0.96, exp=2.75), fill=(253, 224, 71, 255))
            dc.polygon(star4_pts(cx, cy, r * 0.64, exp=2.95), fill=(255, 255, 255, 255))
        for cx, cy, r in dots:
            db.ellipse([cx - r * 2.0, cy - r * 2.0, cx + r * 2.0, cy + r * 2.0], fill=(245, 158, 11, 200))
            dg.ellipse([cx - r * 1.15, cy - r * 1.15, cx + r * 1.15, cy + r * 1.15], fill=(253, 224, 71, 245))
            dc.ellipse([cx - r * 0.65, cy - r * 0.65, cx + r * 0.65, cy + r * 0.65], fill=(255, 255, 255, 255))

        bloom = bloom.filter(ImageFilter.GaussianBlur(S * 0.055))
        im = Image.alpha_composite(bloom, amber)
        im = Image.alpha_composite(im, gold)
        im = Image.alpha_composite(im, core.filter(ImageFilter.GaussianBlur(0.35 * scale)))

    out = im.resize((sz, sz), Image.Resampling.LANCZOS)
    if out_path is not None:
        p = Path(out_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        out.save(p)
    return out


def render_countdown_hud(
    time_text: str,
    label: str = '',
    accent_color: tuple[int, int, int] | tuple[int, int, int, int] | str = (235, 55, 55),
    width: int | None = None,
    height: int | None = None,
    font_size: int = 54,
    scanlines: bool = True,
    pulse_glow: bool = True,
    out_path: Path | str | None = None,
) -> Image.Image:
    """Sleek cinema-thriller tactical digital countdown plaque (e.g. '07:00', '00:03', 'CÒN 3 PHÚT')."""
    scale = 2
    acc = _parse_color_rgba(accent_color, 255)
    time_font = ImageFont.truetype(str(FONTS['title']), round(font_size * scale))
    lbl_size = max(14, round(font_size * 0.34))
    lbl_font = ImageFont.truetype(str(FONTS['monologue']), round(lbl_size * scale))

    disp_time = time_text.upper()
    disp_lbl = label.strip().upper()
    tb_time = time_font.getbbox(disp_time)
    tw_time = tb_time[2] - tb_time[0]
    th_time = tb_time[3] - tb_time[1]

    tw_lbl = th_lbl = 0
    if disp_lbl:
        tb_lbl = lbl_font.getbbox(disp_lbl)
        tw_lbl = tb_lbl[2] - tb_lbl[0]
        th_lbl = tb_lbl[3] - tb_lbl[1]

    inner_w = max(tw_time, tw_lbl + round(24 * scale)) + round(56 * scale)
    header_h = (th_lbl + round(18 * scale)) if disp_lbl else 0
    inner_h = th_time + header_h + round(36 * scale)

    box_w = round(width * scale) if width is not None else max(round(200 * scale), inner_w)
    box_h = round(height * scale) if height is not None else max(round(88 * scale), inner_h)

    pad = round(18 * scale)
    W, H = box_w + pad * 2, box_h + pad * 2
    x0, y0, x1, y1 = pad, pad, pad + box_w, pad + box_h
    ch = min(round(14 * scale), box_h // 4)  # Chamfered tactical corners (TL & BR)
    chassis = [
        (x0 + ch, y0), (x1, y0), (x1, y1 - ch),
        (x1 - ch, y1), (x0, y1), (x0, y0 + ch),
    ]

    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))

    # Layer 1: Outer neon alert glow
    if pulse_glow:
        glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(glow).line(chassis + [chassis[0]], fill=(*acc[:3], 175), width=round(7 * scale))
        glow = glow.filter(ImageFilter.GaussianBlur(7 * scale))
        im = Image.alpha_composite(im, glow)

    # Layer 2: Obsidian dark-glass chassis + subtle inner scanlines
    glass = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    dg = ImageDraw.Draw(glass)
    dg.polygon(chassis, fill=(9, 12, 18, 236))

    if scanlines:
        scan = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ds = ImageDraw.Draw(scan)
        step = max(3, round(3.0 * scale))
        for sy in range(y0 + 2, y1 - 2, step):
            ds.line([(x0 + 2, sy), (x1 - 2, sy)], fill=(255, 255, 255, 16), width=max(1, scale // 2))
        mask_ch = Image.new('L', (W, H), 0)
        ImageDraw.Draw(mask_ch).polygon(chassis, fill=255)
        scan.putalpha(ImageChops.multiply(scan.getchannel('A'), mask_ch))
        glass = Image.alpha_composite(glass, scan)

    # Subtle accent border + inner technical frame
    dg = ImageDraw.Draw(glass)
    dg.line(chassis + [chassis[0]], fill=(*acc[:3], 220), width=max(2, round(1.8 * scale)))
    # Left crimson tactical bar
    dg.rectangle([x0 + round(5 * scale), y0 + ch + round(4 * scale), x0 + round(9 * scale), y1 - round(8 * scale)], fill=(*acc[:3], 235))

    # Corner targeting ticks (top-right & bottom-left brackets + chamfer ticks)
    tk = round(14 * scale)
    tw_c = max(2, round(2.6 * scale))
    bright_acc = tuple(min(255, round(c * 0.55 + 255 * 0.45)) for c in acc[:3])
    dg.line([(x1 - tk, y0), (x1, y0), (x1, y0 + tk)], fill=(*bright_acc, 255), width=tw_c)
    dg.line([(x0, y1 - tk), (x0, y1), (x0 + tk, y1)], fill=(*bright_acc, 255), width=tw_c)
    dg.line([(x0 + ch, y0), (x0, y0 + ch)], fill=(*bright_acc, 255), width=tw_c)
    dg.line([(x1, y1 - ch), (x1 - ch, y1)], fill=(*bright_acc, 255), width=tw_c)

    im = Image.alpha_composite(im, glass)

    # Layer 3: Optional Vietnamese label header + pulsing status LED + separator rule
    content_y0 = y0 + round(12 * scale)
    if disp_lbl:
        dot_r = round(4.2 * scale)
        dot_cx = x0 + round(24 * scale)
        dot_cy = content_y0 + th_lbl / 2.0 + round(2 * scale)
        dot_g = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(dot_g).ellipse([dot_cx - dot_r * 2.2, dot_cy - dot_r * 2.2, dot_cx + dot_r * 2.2, dot_cy + dot_r * 2.2], fill=(*acc[:3], 180))
        dot_g = dot_g.filter(ImageFilter.GaussianBlur(2.5 * scale))
        im = Image.alpha_composite(im, dot_g)

        dhdr = ImageDraw.Draw(im)
        dhdr.ellipse([dot_cx - dot_r, dot_cy - dot_r, dot_cx + dot_r, dot_cy + dot_r], fill=(*bright_acc, 255))
        tb_l = lbl_font.getbbox(disp_lbl)
        lx = dot_cx + round(12 * scale) - tb_l[0]
        ly = content_y0 + round(2 * scale) - tb_l[1]
        dhdr.text((lx, ly), disp_lbl, font=lbl_font, fill=(226, 232, 240, 245))

        sep_y = content_y0 + th_lbl + round(10 * scale)
        dhdr.line([(x0 + round(16 * scale), sep_y), (x1 - round(14 * scale), sep_y)], fill=(*acc[:3], 125), width=max(1, scale))
        time_area_top = sep_y + round(6 * scale)
    else:
        time_area_top = y0 + round(8 * scale)

    time_area_h = (y1 - round(8 * scale)) - time_area_top
    tx = x0 + round(4 * scale) + (box_w - round(4 * scale) - tw_time) / 2.0 - tb_time[0]
    ty = time_area_top + (time_area_h - th_time) / 2.0 - tb_time[1]

    # Layer 4: Illuminated LED countdown readout (accent glow + crisp hot core)
    led_glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(led_glow).text((tx, ty), disp_time, font=time_font, fill=(*acc[:3], 235), stroke_width=round(3 * scale), stroke_fill=(*acc[:3], 220))
    led_glow = led_glow.filter(ImageFilter.GaussianBlur(4.2 * scale))
    im = Image.alpha_composite(im, led_glow)

    core_col = tuple(min(255, round(c * 0.28 + 255 * 0.72)) for c in acc[:3])
    led_fg = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(led_fg).text(
        (tx, ty), disp_time, font=time_font, fill=(*core_col, 255),
        stroke_width=max(1, round(0.9 * scale)), stroke_fill=(*acc[:3], 210),
    )
    im = Image.alpha_composite(im, led_fg)

    out = im.resize((max(1, round(W / scale)), max(1, round(H / scale))), Image.Resampling.LANCZOS)
    if out_path is not None:
        p = Path(out_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        out.save(p)
    return out


# ==============================================================================
# webtoon_kit v2.8 — Korean Manhwa Handwritten Margin Aside
# ==============================================================================

def render_margin_aside(
    text: str,
    font_size: int = 26,
    color: tuple[int, int, int] | tuple[int, int, int, int] | str = (45, 48, 58),
    halo_color: tuple[int, int, int] | tuple[int, int, int, int] | str = (255, 255, 255),
    tilt_deg: float = -4.0,
    max_w: int = 260,
    dark_mode: bool = False,
    pointer_side: str = 'left',  # 'left' | 'right' | 'none'
    out_path: Path | str | None = None,
) -> Image.Image:
    """Crisp Korean-manhwa handwritten deadpan/sarcastic margin aside (`PatrickHand`).

    Includes a delicate hand-inked directional pointer tick/bracket and clean multi-pass halo
    so sarcastic whispers and dry inner-commentary pop cleanly along light OR dark panel margins.
    When `dark_mode=True` with default light colors, automatically flips to crisp pale ink on dark obsidian halo.
    """
    default_fg = (45, 48, 58)
    default_halo = (255, 255, 255)
    fg_rgba = _parse_color_rgba(color, 255)
    hl_rgba = _parse_color_rgba(halo_color, 245)

    if dark_mode:
        if fg_rgba[:3] == default_fg:
            fg_rgba = (242, 246, 252, 255)
        if hl_rgba[:3] == default_halo:
            hl_rgba = (10, 14, 22, 240)

    # Preserve authentic natural-case Korean hand-lettered voice via PatrickHand
    wrapped, _, _ = wrap_manhwa(text, max_w, font_key='hand', font_size=font_size, uppercase=False)
    lines = wrapped.split('\n')

    scale = 3
    font = ImageFont.truetype(str(FONTS['hand']), round(font_size * scale))
    boxes, widths, tw, base_h, th = _measure_multiline_vn(lines, font, line_gap_ratio=0.18)
    line_step = base_h + max(2, round(base_h * 0.18))

    pside = pointer_side.lower().strip()
    tick_space = round(font_size * 1.15 * scale) if pside in ('left', 'right') else 0
    pad_x = round(font_size * 0.72 * scale)
    pad_y = round(font_size * 0.68 * scale)

    W = tw + pad_x * 2 + tick_space
    H = th + pad_y * 2

    text_x0 = pad_x + (tick_space if pside == 'left' else 0)
    align_mode = 'left' if pside == 'left' else ('right' if pside == 'right' else 'center')

    # Render halos in pure 'L' alpha masks first so GaussianBlur NEVER bleeds transparent-black grey fringes!
    halo_solid_m = Image.new('L', (W, H), 0)
    dhs = ImageDraw.Draw(halo_solid_m)
    halo_soft_m = Image.new('L', (W, H), 0)
    dhg = ImageDraw.Draw(halo_soft_m)
    fg_layer = Image.new('RGBA', (W, H), (*fg_rgba[:3], 0))
    dfg = ImageDraw.Draw(fg_layer)

    sample_top = font.getbbox('ẤỆỘỰgỵ')[1]
    sw_solid = max(2, round(2.8 * scale))
    sw_soft = max(3, round(4.8 * scale))

    for i, (ln, lw) in enumerate(zip(lines, widths)):
        if not ln:
            continue
        b = boxes[i]
        if align_mode == 'left':
            tx = text_x0 - b[0]
        elif align_mode == 'right':
            tx = text_x0 + (tw - lw) - b[0]
        else:
            tx = text_x0 + (tw - lw) / 2.0 - b[0]
        ty = pad_y + i * line_step - sample_top

        dhg.text((tx, ty), ln, font=font, fill=255, stroke_width=sw_soft, stroke_fill=255)
        dhs.text((tx, ty), ln, font=font, fill=255, stroke_width=sw_solid, stroke_fill=255)
        dfg.text((tx, ty), ln, font=font, fill=fg_rgba)

    # Sleek Korean-manhwa single curved hand-inked pointer flick + crisp minimal tip
    if pside in ('left', 'right'):
        stroke_ink = max(2, round(2.3 * scale))
        stroke_hl = stroke_ink + sw_solid * 2
        stroke_gh = stroke_ink + sw_soft * 2
        cy = pad_y + th * 0.52
        tick_len = round(font_size * 0.85 * scale)
        steps = 16

        if pside == 'left':
            p0 = (text_x0 - round(6 * scale), cy - round(3 * scale))
            p1 = (text_x0 - tick_len * 0.52, cy - round(5 * scale))
            p2 = (text_x0 - tick_len, cy + round(10 * scale))
            # Tangent near tip for crisp minimal chevron flick
            vx, vy = p2[0] - p1[0], p2[1] - p1[1]
        else:
            bx = text_x0 + tw + round(6 * scale)
            p0 = (bx, cy - round(3 * scale))
            p1 = (bx + tick_len * 0.52, cy - round(5 * scale))
            p2 = (bx + tick_len, cy + round(10 * scale))
            vx, vy = p2[0] - p1[0], p2[1] - p1[1]

        curve_pts: list[tuple[float, float]] = []
        for k in range(steps + 1):
            t = k / steps
            mt = 1.0 - t
            qx = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
            qy = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
            curve_pts.append((qx, qy))

        vnorm = max(1e-4, math.hypot(vx, vy))
        ux, uy = vx / vnorm, vy / vnorm
        px, py = -uy, ux
        barb_len = round(font_size * 0.28 * scale)
        barb_w = round(font_size * 0.19 * scale)
        barb = [
            (p2[0] - ux * barb_len + px * barb_w, p2[1] - uy * barb_len + py * barb_w),
            p2,
            (p2[0] - ux * barb_len - px * barb_w, p2[1] - uy * barb_len - py * barb_w),
        ]

        for pts in (curve_pts, barb):
            dhg.line(pts, fill=255, width=stroke_gh, joint='curve')
            dhs.line(pts, fill=255, width=stroke_hl, joint='curve')
            dfg.line(pts, fill=(*fg_rgba[:3], 230), width=stroke_ink, joint='curve')

    halo_soft_m = halo_soft_m.filter(ImageFilter.GaussianBlur(2.6 * scale))
    halo_solid_m = halo_solid_m.filter(ImageFilter.GaussianBlur(0.55 * scale))

    soft_ratio = (hl_rgba[3] * 0.72) / 255.0
    solid_ratio = hl_rgba[3] / 255.0

    halo_soft = Image.new('RGBA', (W, H), (*hl_rgba[:3], 255))
    halo_soft.putalpha(halo_soft_m.point(lambda v: round(v * soft_ratio)))

    halo_solid = Image.new('RGBA', (W, H), (*hl_rgba[:3], 255))
    halo_solid.putalpha(halo_solid_m.point(lambda v: round(v * solid_ratio)))

    im = Image.alpha_composite(halo_soft, halo_solid)
    im = Image.alpha_composite(im, fg_layer)

    if abs(tilt_deg) > 1e-3:
        im = im.rotate(-float(tilt_deg), resample=Image.Resampling.BICUBIC, expand=True)

    tb = im.getbbox()
    if tb:
        margin = 4 * scale
        im = im.crop((
            max(0, tb[0] - margin),
            max(0, tb[1] - margin),
            min(im.width, tb[2] + margin),
            min(im.height, tb[3] + margin),
        ))

    out = im.resize((max(1, round(im.width / scale)), max(1, round(im.height / scale))), Image.Resampling.LANCZOS)
    if out_path is not None:
        p = Path(out_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        out.save(p)
    return out
