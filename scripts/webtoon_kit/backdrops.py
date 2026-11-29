"""Atmospheric backdrops, elemental aura glows, speed lines, halftone gloom, and impact flashes."""
from __future__ import annotations

import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

AURA_PALETTES = {
    'ice': ('#7DD3FC', '#E0F2FE'),     # Nguyet Dao's Han Khi frost mist
    'spirit': ('#34D399', '#A7F3D0'),  # Classroom spiritual energy leak (linh khi)
    'void': ('#8B5CF6', '#C4B5FD'),    # Tran Da's Origin / Cosmic Void
    'gold': ('#FBBF24', '#FEF08A'),    # Divine/System flash
    'danger': ('#EF4444', '#FCA5A5'),  # Killing intent / Hoang Nam pressure
}


def _hex_rgb(code: str) -> tuple[int, int, int]:
    c = code.lstrip('#')
    return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)


def make_gradient_strip(out_path: Path | str, width: int, height: int, top_hex: str, bottom_hex: str) -> Path:
    """Create a smooth vertical transition strip (1px-wide fast stretch)."""
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    r0, g0, b0 = _hex_rgb(top_hex)
    r1, g1, b1 = _hex_rgb(bottom_hex)
    col = Image.new('RGB', (1, max(2, height)))
    px = col.load()
    denom = max(1, height - 1)
    for y in range(height):
        t = y / denom
        t = t * t * (3 - 2 * t)
        px[0, y] = (round(r0 + (r1 - r0) * t), round(g0 + (g1 - g0) * t), round(b0 + (b1 - b0) * t))
    col.resize((width, height), Image.Resampling.NEAREST).save(out)
    return out


def make_speed_lines(
    out_path: Path | str,
    width: int,
    height: int,
    focal_xy: tuple[float, float] = (0.5, 0.5),
    color: str = '#0D121A',
    inner_radius_ratio: float = 0.34,
    rays: int = 84,
    alpha: int = 165,
    seed: int = 11,
) -> Path:
    """Generate transparent radial manga action/shock speed-lines overlay."""
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    scale = 2
    W, H = width * scale, height * scale
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    fx, fy = focal_xy[0] * W, focal_xy[1] * H
    max_r = math.hypot(max(fx, W - fx), max(fy, H - fy)) * 1.15
    base_in = min(W, H) * inner_radius_ratio
    rng = random.Random(seed)
    rgb = _hex_rgb(color)
    for i in range(rays):
        ang = (2 * math.pi * i / rays) + rng.uniform(-0.025, 0.025)
        r_in = base_in * rng.uniform(0.84, 1.18)
        half_w = rng.uniform(0.004, 0.015)
        p0 = (fx + math.cos(ang) * r_in, fy + math.sin(ang) * r_in)
        p1 = (fx + math.cos(ang - half_w) * max_r, fy + math.sin(ang - half_w) * max_r)
        p2 = (fx + math.cos(ang + half_w) * max_r, fy + math.sin(ang + half_w) * max_r)
        a = round(alpha * rng.uniform(0.55, 1.0))
        d.polygon([p0, p1, p2], fill=(*rgb, a))
    im.resize((width, height), Image.Resampling.LANCZOS).save(out)
    return out


def make_vignette(out_path: Path | str, width: int, height: int, color: str = '#080C12', max_alpha: int = 140) -> Path:
    """Subtle atmospheric radial edge darkening for dramatic close-ups."""
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    rw, rh = max(4, min(160, width // 6)), max(4, min(160, height // 6))
    im = Image.new('RGBA', (rw, rh), (0, 0, 0, 0))
    px = im.load()
    rgb = _hex_rgb(color)
    for y in range(rh):
        ny = (y / max(1, rh - 1) - 0.5) * 2
        for x in range(rw):
            nx = (x / max(1, rw - 1) - 0.5) * 2
            dist = math.hypot(nx, ny)
            t = max(0.0, min(1.0, (dist - 0.58) / 0.72))
            a = round(max_alpha * t * t)
            if a:
                px[x, y] = (*rgb, a)
    im.resize((width, height), Image.Resampling.BILINEAR).save(out)
    return out


def make_aura_glow(
    out_path: Path | str,
    width: int,
    height: int,
    element: str = 'ice',  # 'ice' | 'spirit' | 'void' | 'gold' | 'danger'
    edge: str = 'bottom',  # 'bottom' | 'all' | 'left' | 'right'
    max_alpha: int = 135,
    sparkles: int = 24,
    seed: int = 21,
) -> Path:
    """Elemental rim/mist glow with delicate floating particles (frost, linh khi, void)."""
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    primary, core = AURA_PALETTES.get(element, AURA_PALETTES['ice'])
    rgb = _hex_rgb(primary)
    crgb = _hex_rgb(core)
    rw, rh = max(4, min(160, width // 6)), max(4, min(160, height // 6))
    im = Image.new('RGBA', (rw, rh), (0, 0, 0, 0))
    px = im.load()
    for y in range(rh):
        ny = y / max(1, rh - 1)
        for x in range(rw):
            nx = x / max(1, rw - 1)
            if edge == 'bottom':
                t = max(0.0, (ny - 0.52) / 0.48)
            elif edge == 'left':
                t = max(0.0, (0.45 - nx) / 0.45)
            elif edge == 'right':
                t = max(0.0, (nx - 0.55) / 0.45)
            else:
                d = max(abs(nx - 0.5) * 2, abs(ny - 0.5) * 2)
                t = max(0.0, (d - 0.62) / 0.38)
            a = round(max_alpha * (t ** 2.2))
            if a:
                px[x, y] = (*rgb, a)
    im = im.resize((width, height), Image.Resampling.BILINEAR)
    if sparkles > 0:
        sp = Image.new('RGBA', (width, height), (0, 0, 0, 0))
        d = ImageDraw.Draw(sp)
        rng = random.Random(seed)
        for _ in range(sparkles):
            sx = rng.uniform(width * 0.05, width * 0.95)
            sy = rng.uniform(height * (0.58 if edge == 'bottom' else 0.08), height * 0.96)
            r = rng.uniform(2.0, 5.5)
            a = rng.randint(130, 235)
            d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(*crgb, a))
        sp = sp.filter(ImageFilter.GaussianBlur(1.5))
        im = Image.alpha_composite(im, sp)
    im.save(out)
    return out


def make_impact_flash(
    out_path: Path | str,
    size: int = 360,
    color: str = '#FFFFFF',
    stroke_color: str = '#0D1117',
    spikes: int = 16,
    seed: int = 9,
) -> Path:
    """Sharp comic radial flash star behind a sudden strike / slam / pen snap."""
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    scale = 2
    S = size * scale
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = cy = S / 2
    rng = random.Random(seed)
    pts = []
    for i in range(spikes * 2):
        ang = math.pi * i / spikes
        r = S * (rng.uniform(0.36, 0.47) if i % 2 == 0 else rng.uniform(0.14, 0.22))
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    d.polygon(pts, fill=(*_hex_rgb(color), 245))
    d.line(pts + [pts[0]], fill=(*_hex_rgb(stroke_color), 235), width=4)
    im.resize((size, size), Image.Resampling.LANCZOS).save(out)
    return out


def make_screentone_gloom(
    out_path: Path | str,
    width: int,
    height: int,
    color: str = '#1E293B',
    mode: str = 'gloom_bars',  # 'gloom_bars' | 'halftone_top'
    max_alpha: int = 155,
    seed: int = 17,
) -> Path:
    """Manga comedy dread/paranoia overlay: vertical gloom bars or halftone dot fade."""
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    im = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rgb = _hex_rgb(color)
    rng = random.Random(seed)
    if mode == 'halftone_top':
        step = 14
        for y in range(0, int(height * 0.55), step):
            t = 1.0 - y / max(1, height * 0.55)
            r = max(1.0, 5.2 * t)
            a = round(max_alpha * t)
            for x in range((y // step % 2) * (step // 2), width, step):
                d.ellipse([x - r, y - r, x + r, y + r], fill=(*rgb, a))
    else:  # Classic anime/manhwa vertical gloom lines descending from top
        for x in range(8, width, 11):
            bar_h = rng.uniform(height * 0.24, height * 0.52)
            bar_w = rng.uniform(1.5, 4.5)
            steps = 10
            for k in range(steps):
                y0 = bar_h * k / steps
                y1 = bar_h * (k + 1) / steps
                a = round(max_alpha * (1.0 - k / steps))
                d.rectangle([x, y0, x + bar_w, y1], fill=(*rgb, a))
    im.save(out)
    return out


def make_motion_streaks(
    out_path: Path | str,
    width: int,
    height: int,
    angle_deg: float = 0.0,
    color: str = '#FFFFFF',
    streaks: int = 38,
    alpha: int = 150,
    seed: int = 33,
) -> Path:
    """Directional wind/speed streaks for sprinting, dodging, or throwing props."""
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    im = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rgb = _hex_rgb(color)
    rng = random.Random(seed)
    rad = math.radians(angle_deg)
    dx, dy = math.cos(rad), math.sin(rad)
    for _ in range(streaks):
        x0 = rng.uniform(-width * 0.1, width * 0.9)
        y0 = rng.uniform(0, height)
        length = rng.uniform(width * 0.18, width * 0.55)
        thick = rng.uniform(1.5, 4.5)
        a = round(alpha * rng.uniform(0.45, 1.0))
        d.line([(x0, y0), (x0 + dx * length, y0 + dy * length)], fill=(*rgb, a), width=round(thick))
    im = im.filter(ImageFilter.GaussianBlur(0.8))
    im.save(out)
    return out
