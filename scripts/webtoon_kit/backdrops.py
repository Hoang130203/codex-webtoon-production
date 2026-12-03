"""Atmospheric backdrops, elemental aura glows, speed lines, halftone gloom, impact flashes, v2.7 physics FX & v2.8 cinema FX."""
from __future__ import annotations

import math
import random
from pathlib import Path
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

AURA_PALETTES = {
    'ice': ('#7DD3FC', '#E0F2FE'),     # Frost mist / cold pressure / icy tension
    'spirit': ('#34D399', '#A7F3D0'),  # Spiritual energy / healing / mystic glow
    'void': ('#8B5CF6', '#C4B5FD'),    # Cosmic void / shadow power / dark memory
    'gold': ('#FBBF24', '#FEF08A'),    # Divine radiance / system flash / luxury glow
    'danger': ('#EF4444', '#FCA5A5'),  # Killing intent / fury / crimson threat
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


BOKEH_PALETTES = {
    'warm_gold': ('#F59E0B', '#FEF3C7', '#FBBF24'),   # Luxury chandelier / golden-hour sunset
    'winter_blue': ('#7DD3FC', '#E0F2FE', '#93C5FD'), # Snowy night / cold city lights
    'rose_dusk': ('#FDA4AF', '#FFE4E6', '#FDE68A'),   # Romantic twilight / nostalgic memory
}


def make_snowfall_overlay(
    out_path: Path | str,
    width: int,
    height: int,
    flakes: int = 95,
    wind_deg: float = 14.0,
    color: str = '#FFFFFF',
    max_alpha: int = 225,
    seed: int = 41,
) -> Path:
    """Multi-depth winter snowfall overlay (crisp distant flakes + soft foreground bokeh snow)."""
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    rgb = _hex_rgb(color)
    rng = random.Random(seed)
    rad = math.radians(wind_deg)
    wx, wy = math.sin(rad), math.cos(rad)

    far_layer = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    df = ImageDraw.Draw(far_layer)
    near_layer = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    dn = ImageDraw.Draw(near_layer)

    for i in range(flakes):
        cx = rng.uniform(0, width)
        cy = rng.uniform(0, height)
        if i < int(flakes * 0.72):
            r = rng.uniform(1.2, 3.2)
            a = round(max_alpha * rng.uniform(0.42, 0.92))
            df.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(*rgb, a))
        else:
            r = rng.uniform(4.0, 9.5)
            a = round(max_alpha * rng.uniform(0.30, 0.72))
            dn.ellipse([cx - r, cy - r, cx + r + wx * 2.0, cy + r + wy * 1.2], fill=(*rgb, a))

    far_layer = far_layer.filter(ImageFilter.GaussianBlur(0.5))
    near_layer = near_layer.filter(ImageFilter.GaussianBlur(2.6))
    im = Image.alpha_composite(far_layer, near_layer)
    im.save(out)
    return out


def make_rain_overlay(
    out_path: Path | str,
    width: int,
    height: int,
    drops: int = 140,
    angle_deg: float = 76.0,
    color: str = '#CBD5E1',
    alpha: int = 160,
    seed: int = 47,
) -> Path:
    """Cinematic diagonal night-rain streaks for melodrama, heartbreak, and noir scenes."""
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    im = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rgb = _hex_rgb(color)
    rng = random.Random(seed)
    rad = math.radians(angle_deg)
    dx, dy = math.cos(rad), math.sin(rad)

    for _ in range(drops):
        x0 = rng.uniform(-width * 0.15, width * 1.1)
        y0 = rng.uniform(-height * 0.15, height * 0.95)
        length = rng.uniform(height * 0.08, height * 0.26)
        thick = 1 if rng.random() < 0.75 else 2
        a = round(alpha * rng.uniform(0.32, 1.0))
        d.line([(x0, y0), (x0 + dx * length, y0 + dy * length)], fill=(*rgb, a), width=thick)

    im = im.filter(ImageFilter.GaussianBlur(0.6))
    im.save(out)
    return out


def make_bokeh_lights(
    out_path: Path | str,
    width: int,
    height: int,
    palette: str = 'warm_gold',  # 'warm_gold' | 'winter_blue' | 'rose_dusk'
    count: int = 36,
    max_alpha: int = 155,
    seed: int = 53,
) -> Path:
    """Soft out-of-focus luxury chandelier / twilight bokeh orbs for emotional romance scenes."""
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    cols = [_hex_rgb(c) for c in BOKEH_PALETTES.get(palette, BOKEH_PALETTES['warm_gold'])]
    rng = random.Random(seed)
    soft = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    ds = ImageDraw.Draw(soft)
    crisp = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    dc = ImageDraw.Draw(crisp)

    for i in range(count):
        cx = rng.uniform(width * 0.02, width * 0.98)
        cy = rng.uniform(height * 0.02, height * 0.98)
        rgb = cols[i % len(cols)]
        if i % 3 == 0:
            r = rng.uniform(width * 0.04, width * 0.11)
            a = round(max_alpha * rng.uniform(0.28, 0.58))
            ds.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(*rgb, a))
        else:
            r = rng.uniform(width * 0.015, width * 0.048)
            a = round(max_alpha * rng.uniform(0.35, 0.85))
            dc.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(*rgb, a), outline=(*rgb, min(255, a + 45)), width=2)

    soft = soft.filter(ImageFilter.GaussianBlur(max(4.0, width * 0.018)))
    crisp = crisp.filter(ImageFilter.GaussianBlur(1.4))
    im = Image.alpha_composite(soft, crisp)
    im.save(out)
    return out


def make_glass_shatter(
    out_path: Path | str,
    width: int,
    height: int,
    impact_xy: tuple[float, float] = (0.5, 0.5),
    color: str = '#F8FAFC',
    stroke_color: str = '#0F172A',
    cracks: int = 14,
    alpha: int = 215,
    seed: int = 59,
) -> Path:
    """Psychological heartbreak / shattered-glass crack veins radiating from impact point."""
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    scale = 2
    W, H = width * scale, height * scale
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ix, iy = impact_xy[0] * W, impact_xy[1] * H
    max_r = math.hypot(max(ix, W - ix), max(iy, H - iy)) * 1.05
    rng = random.Random(seed)
    c_hi = (*_hex_rgb(color), alpha)
    c_lo = (*_hex_rgb(stroke_color), round(alpha * 0.82))

    rays_pts: list[list[tuple[float, float]]] = []
    for i in range(cracks):
        ang = 2 * math.pi * i / cracks + rng.uniform(-0.14, 0.14)
        segs = 5
        pts = [(ix, iy)]
        cur_ang = ang
        for s in range(1, segs + 1):
            cur_ang += rng.uniform(-0.12, 0.12)
            r = max_r * (s / segs) * rng.uniform(0.88, 1.08)
            pts.append((ix + math.cos(cur_ang) * r, iy + math.sin(cur_ang) * r))
        rays_pts.append(pts)
        # Draw dark hairline shadow + bright highlight fracture line
        d.line([(p[0] + 2, p[1] + 2) for p in pts], fill=c_lo, width=3)
        d.line(pts, fill=c_hi, width=2)

    # Cross-ring spiderweb fractures linking neighboring rays
    for ring_idx in (1, 2):
        for i in range(cracks):
            if rng.random() < 0.72:
                p0 = rays_pts[i][ring_idx]
                p1 = rays_pts[(i + 1) % cracks][ring_idx]
                d.line([(p0[0] + 1, p0[1] + 1), (p1[0] + 1, p1[1] + 1)], fill=c_lo, width=2)
                d.line([p0, p1], fill=c_hi, width=1)

    im.resize((width, height), Image.Resampling.LANCZOS).save(out)
    return out


# ==============================================================================
# webtoon_kit v2.7 — Atmosphere, Physics, Chromatic Shock & Vertical Scroll Flow
# ==============================================================================

PETAL_PALETTES = {
    'crimson_poppy': ('#DC2626', '#991B1B', '#F87171', '#7F1D1D'),
    'sakura': ('#FBCFE8', '#F472B6', '#FFF1F2', '#EC4899'),
    'violet': ('#C4B5FD', '#8B5CF6', '#EDE9FE', '#5B21B6'),
}


def _parse_rgb_fx(color: tuple[int, int, int] | tuple[int, int, int, int] | str) -> tuple[int, int, int]:
    if isinstance(color, str):
        return _hex_rgb(color)
    return int(color[0]), int(color[1]), int(color[2])


def _load_img_fx(img: Image.Image | Path | str) -> Image.Image:
    if isinstance(img, Image.Image):
        return img.copy()
    with Image.open(Path(img)) as src:
        return src.copy()


def make_fire_embers_overlay(
    w: int,
    h: int,
    density: float = 1.0,
    seed: int = 71,
    smoke_haze: bool = True,
    heat_glow: bool = True,
    wind_deg: float = -18.0,
    out_path: Path | str | None = None,
) -> Image.Image:
    """Glowing drifting orange-gold fire embers, warm heat-glow sparks, and faint rising smoke haze."""
    W, H = max(16, int(round(w))), max(16, int(round(h)))
    rng = random.Random(seed)
    dens = max(0.15, float(density))
    canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0))

    # 1. Warm bottom-up heat glow
    if heat_glow:
        ys = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None]
        xs = np.linspace(0.0, 1.0, W, dtype=np.float32)[None, :]
        # Gently stronger at bottom & bottom corners
        t = np.clip((ys - 0.42) / 0.58, 0.0, 1.0)
        edge_boost = 0.78 + 0.22 * np.abs(xs - 0.5) * 2.0
        a = np.clip((t ** 2.1) * edge_boost * 88.0, 0, 120)
        arr = np.zeros((H, W, 4), dtype=np.uint8)
        arr[:, :, 0] = 234
        arr[:, :, 1] = np.clip(78 + (1.0 - t) * 52, 0, 255).astype(np.uint8)
        arr[:, :, 2] = 24
        arr[:, :, 3] = a.astype(np.uint8)
        canvas = Image.alpha_composite(canvas, Image.fromarray(arr, mode='RGBA'))

    # 2. Faint rising warm-charcoal smoke haze
    if smoke_haze:
        smoke = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ds = ImageDraw.Draw(smoke)
        n_puffs = max(4, round(10 * dens))
        for _ in range(n_puffs):
            cx = rng.uniform(-W * 0.05, W * 1.05)
            cy = rng.uniform(H * 0.35, H * 1.08)
            rx = rng.uniform(W * 0.10, W * 0.28)
            ry = rng.uniform(H * 0.09, H * 0.24)
            col = (28, 20, 22, rng.randint(24, 52)) if rng.random() < 0.7 else (120, 46, 22, rng.randint(18, 36))
            ds.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=col)
        smoke = smoke.filter(ImageFilter.GaussianBlur(max(12.0, min(W, H) * 0.055)))
        canvas = Image.alpha_composite(canvas, smoke)

    # 3. Multi-plane glowing drifting fire embers & streaks
    rad = math.radians(wind_deg - 90.0)  # Rising upward tilted by wind_deg
    ux, uy = math.cos(rad), math.sin(rad)
    px, py = -uy, ux

    glow_layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    dg = ImageDraw.Draw(glow_layer)
    core_layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    dc = ImageDraw.Draw(core_layer)
    bokeh_layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    db = ImageDraw.Draw(bokeh_layer)

    area_scale = (W * H) / (1000.0 * 600.0)
    n_sparks = max(18, round(85 * dens * max(0.45, area_scale ** 0.65)))
    ember_glow_cols = [(249, 115, 22), (239, 68, 68), (245, 158, 11)]
    ember_core_cols = [(255, 251, 235), (254, 240, 138), (253, 186, 116)]

    for i in range(n_sparks):
        cx = rng.uniform(0, W)
        # Slightly denser in lower 2/3 of frame
        cy = H * (1.0 - (rng.random() ** 1.25))
        plane = rng.random()
        gcol = ember_glow_cols[i % len(ember_glow_cols)]
        ccol = ember_core_cols[i % len(ember_core_cols)]

        if plane < 0.16:
            # Near-lens large blurred bokeh ember
            r = rng.uniform(6.0, 15.0)
            a = rng.randint(85, 165)
            db.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(*gcol, a))
            db.ellipse([cx - r * 0.45, cy - r * 0.45, cx + r * 0.45, cy + r * 0.45], fill=(*ccol, min(255, a + 45)))
        elif plane < 0.62:
            # Mid-ground streaked flying ember spark
            ang_j = rad + rng.uniform(-0.28, 0.28)
            dx, dy = math.cos(ang_j), math.sin(ang_j)
            nx, ny = -dy, dx
            length = rng.uniform(6.0, 22.0)
            hw = rng.uniform(1.1, 2.8)
            a = rng.randint(165, 250)
            pts = [
                (cx - dx * length * 0.5 + nx * hw, cy - dy * length * 0.5 + ny * hw),
                (cx + dx * length * 0.5, cy + dy * length * 0.5),
                (cx - dx * length * 0.5 - nx * hw, cy - dy * length * 0.5 - ny * hw),
                (cx - dx * length * 0.72, cy - dy * length * 0.72),
            ]
            dg.polygon(pts, fill=(*gcol, a))
            dc.line([(cx - dx * length * 0.35, cy - dy * length * 0.35), (cx + dx * length * 0.42, cy + dy * length * 0.42)],
                    fill=(*ccol, min(255, a + 20)), width=max(1, round(hw)))
        else:
            # Distant crisp hot pinpoint ember
            r = rng.uniform(1.2, 3.2)
            a = rng.randint(155, 245)
            dg.ellipse([cx - r * 2.2, cy - r * 2.2, cx + r * 2.2, cy + r * 2.2], fill=(*gcol, round(a * 0.75)))
            dc.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(*ccol, a))

    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(3.4))
    core_layer = core_layer.filter(ImageFilter.GaussianBlur(0.5))
    bokeh_layer = bokeh_layer.filter(ImageFilter.GaussianBlur(5.8))

    canvas = Image.alpha_composite(canvas, bokeh_layer)
    canvas = Image.alpha_composite(canvas, glow_layer)
    canvas = Image.alpha_composite(canvas, core_layer)

    if out_path is not None:
        p = Path(out_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        canvas.save(p)
    return canvas


def _petal_polygon(
    cx: float,
    cy: float,
    length: float,
    width: float,
    angle_rad: float,
    notch: float = 0.14,
    steps: int = 24,
) -> list[tuple[float, float]]:
    """Generate an organic curved flower-petal silhouette (poppy / sakura / violet)."""
    ca, sa = math.cos(angle_rad), math.sin(angle_rad)
    pts: list[tuple[float, float]] = []
    for i in range(steps):
        t = 2.0 * math.pi * i / steps
        # Obovate petal: tapered base, lush curved tip with subtle organic notch
        u = math.cos(t)  # -1 (base) .. +1 (tip)
        v = math.sin(t)
        # Taper towards base (u=-1), widen towards tip (u=+0.4), slight inward heart notch at u=+1
        w_env = (0.52 + 0.48 * (u * 0.5 + 0.5) ** 0.75) * (1.0 - 0.18 * max(0.0, u - 0.65))
        u_mod = u - notch * max(0.0, u - 0.72) ** 2 * (1.0 - abs(v))
        lx = u_mod * length * 0.5
        ly = v * width * 0.5 * w_env + 0.08 * length * (u * u - 0.5)
        pts.append((cx + lx * ca - ly * sa, cy + lx * sa + ly * ca))
    return pts


def make_petals_overlay(
    w: int,
    h: int,
    palette: str = 'crimson_poppy',  # 'crimson_poppy' | 'sakura' | 'violet'
    density: float = 1.0,
    seed: int = 79,
    wind_deg: float = 28.0,
    out_path: Path | str | None = None,
) -> Image.Image:
    """Depth-of-field bokeh flower petals (distant specks + crisp mid-ground + soft blurred foreground)."""
    W, H = max(16, int(round(w))), max(16, int(round(h)))
    cols = [_hex_rgb(c) for c in PETAL_PALETTES.get(palette, PETAL_PALETTES['crimson_poppy'])]
    rng = random.Random(seed)
    dens = max(0.15, float(density))
    area_scale = (W * H) / (1000.0 * 600.0)
    count = max(12, round(46 * dens * max(0.45, area_scale ** 0.65)))
    base_ang = math.radians(wind_deg)

    far_l = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    df = ImageDraw.Draw(far_l)
    # 2x supersampled crisp mid-ground petals
    mid_l = Image.new('RGBA', (W * 2, H * 2), (0, 0, 0, 0))
    dm = ImageDraw.Draw(mid_l)
    near_l = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    dn = ImageDraw.Draw(near_l)

    for i in range(count):
        cx = rng.uniform(-W * 0.04, W * 1.04)
        cy = rng.uniform(-H * 0.04, H * 1.04)
        ang = base_ang + rng.uniform(-0.85, 0.85)
        col = cols[i % len(cols)]
        hi_col = cols[(i + 2) % len(cols)]
        plane = rng.random()

        if plane < 0.35:
            # Far drifting petals
            plen = rng.uniform(7.0, 14.0)
            pwid = plen * rng.uniform(0.55, 0.82)
            a = rng.randint(120, 195)
            df.polygon(_petal_polygon(cx, cy, plen, pwid, ang, notch=0.12), fill=(*col, a))
        elif plane < 0.80:
            # Mid-ground crisp hero petals with soft asymmetric silk sheen (never concentric rings)
            plen = rng.uniform(16.0, 32.0) * 2.0
            pwid = plen * rng.uniform(0.58, 0.86)
            a = rng.randint(200, 246)
            outer = _petal_polygon(cx * 2, cy * 2, plen, pwid, ang, notch=0.22)
            # Soft translucent tip highlight blended harmoniously with petal base color
            blend_hi = tuple(round(col[k] * 0.55 + hi_col[k] * 0.45) for k in range(3))
            inner = _petal_polygon(
                cx * 2 + math.cos(ang) * plen * 0.14,
                cy * 2 + math.sin(ang) * plen * 0.14,
                plen * 0.52, pwid * 0.48, ang, notch=0.14,
            )
            dm.polygon(outer, fill=(*col, a))
            dm.polygon(inner, fill=(*blend_hi, round(a * 0.38)))
        else:
            # Near-lens large blurred bokeh petals (bias slightly away from dead-center face zone)
            if abs(cx - W * 0.5) < W * 0.22 and abs(cy - H * 0.45) < H * 0.22:
                cx = rng.choice([rng.uniform(0, W * 0.24), rng.uniform(W * 0.76, W)])
            plen = rng.uniform(36.0, 68.0)
            pwid = plen * rng.uniform(0.62, 0.90)
            a = rng.randint(115, 185)
            dn.polygon(_petal_polygon(cx, cy, plen, pwid, ang, notch=0.18), fill=(*col, a))

    far_l = far_l.filter(ImageFilter.GaussianBlur(0.8))
    mid_1x = mid_l.resize((W, H), Image.Resampling.LANCZOS)
    near_l = near_l.filter(ImageFilter.GaussianBlur(max(4.2, min(W, H) * 0.009)))

    canvas = Image.alpha_composite(far_l, mid_1x)
    canvas = Image.alpha_composite(canvas, near_l)

    if out_path is not None:
        p = Path(out_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        canvas.save(p)
    return canvas


def make_sonar_ripple(
    w: int,
    h: int,
    center: tuple[float, float] = (0.5, 0.5),
    color: tuple[int, int, int] | tuple[int, int, int, int] | str = (220, 60, 90),
    rings: int = 4,
    max_radius_ratio: float = 0.46,
    alpha: int = 220,
    dashed_outer: bool = True,
    out_path: Path | str | None = None,
) -> Image.Image:
    """Concentric glowing acoustic / ruby-earring frequency / heartbeat resonance rings."""
    W, H = max(16, int(round(w))), max(16, int(round(h)))
    scale = 2
    SW, SH = W * scale, H * scale
    cx, cy = center[0] * SW, center[1] * SH
    max_r = min(SW, SH) * max(0.12, float(max_radius_ratio))
    rgb = _parse_rgb_fx(color)
    core_rgb = tuple(min(255, round(c * 0.35 + 255 * 0.65)) for c in rgb)
    n_rings = max(1, int(rings))

    glow = Image.new('RGBA', (SW, SH), (0, 0, 0, 0))
    dg = ImageDraw.Draw(glow)
    sharp = Image.new('RGBA', (SW, SH), (0, 0, 0, 0))
    ds = ImageDraw.Draw(sharp)

    # Central pulse glow dot
    pr = max(4.0, max_r * 0.055)
    dg.ellipse([cx - pr * 2.4, cy - pr * 2.4, cx + pr * 2.4, cy + pr * 2.4], fill=(*rgb, round(alpha * 0.85)))
    ds.ellipse([cx - pr * 0.75, cy - pr * 0.75, cx + pr * 0.75, cy + pr * 0.75], fill=(*core_rgb, min(255, alpha + 20)))

    for idx in range(n_rings):
        frac = (idx + 0.55) / (n_rings + 0.15)
        r = max_r * (frac ** 1.12)
        fade = max(0.24, 1.0 - (idx / max(1, n_rings)) * 0.72)
        a_glow = round(alpha * fade * 0.90)
        a_core = round(alpha * fade)
        gw = max(3, round((5.5 - idx * 0.7) * scale))
        cw = max(1, round((2.2 - idx * 0.25) * scale))
        bbox = [cx - r, cy - r, cx + r, cy + r]

        if dashed_outer and idx >= max(1, n_rings - 2):
            # Subtle segmented frequency/sonar arcs on outer rings
            n_arcs = 8 if idx == n_rings - 1 else 4
            span = 360.0 / n_arcs
            gap_deg = 12.0 if idx == n_rings - 1 else 10.0
            for k in range(n_arcs):
                a0 = k * span + idx * 17.0
                a1 = a0 + span - gap_deg
                dg.arc(bbox, start=a0, end=a1, fill=(*rgb, a_glow), width=gw)
                ds.arc(bbox, start=a0, end=a1, fill=(*core_rgb, a_core), width=cw)
        else:
            dg.ellipse(bbox, outline=(*rgb, a_glow), width=gw)
            ds.ellipse(bbox, outline=(*core_rgb, a_core), width=cw)

    glow = glow.filter(ImageFilter.GaussianBlur(4.2 * scale))
    sharp = sharp.filter(ImageFilter.GaussianBlur(0.45 * scale))
    im = Image.alpha_composite(glow, sharp)
    out = im.resize((W, H), Image.Resampling.LANCZOS)

    if out_path is not None:
        p = Path(out_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        out.save(p)
    return out


def make_chromatic_shock(
    img: Image.Image | Path | str,
    shift_px: int = 5,
    radial: bool = True,
    edge_strength: float = 1.0,
    vignette_dark: float = 0.18,
    out_path: Path | str | None = None,
) -> Image.Image:
    """Subtle cinema red-cyan chromatic aberration edge shock for explosion deafness, vertigo, or impact beats."""
    src = _load_img_fx(img)
    has_alpha = src.mode == 'RGBA'
    rgba = src.convert('RGBA')
    arr = np.array(rgba, dtype=np.uint8)
    H, W = arr.shape[:2]
    sh = float(shift_px) * max(0.0, float(edge_strength))

    if sh <= 1e-3:
        out = rgba if has_alpha else rgba.convert('RGB')
        if out_path is not None:
            p = Path(out_path)
            p.parent.mkdir(parents=True, exist_ok=True)
            out.save(p)
        return out

    if radial:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        cx, cy = (W - 1) * 0.5, (H - 1) * 0.5
        nx = (xx - cx) / max(1.0, cx)
        ny = (yy - cy) / max(1.0, cy)
        r = np.sqrt(nx * nx + ny * ny)
        # Keep center crisp (r^1.6 ramps cleanly toward outer edges)
        mag = sh * (np.clip(r, 0.0, 1.45) ** 1.6)
        inv_r = np.where(r > 1e-4, 1.0 / np.maximum(r, 1e-4), 0.0)
        dx = nx * inv_r * mag
        dy = ny * inv_r * mag

        try:
            import cv2
            r_ch = cv2.remap(arr[:, :, 0], (xx - dx).astype(np.float32), (yy - dy).astype(np.float32),
                             cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            b_ch = cv2.remap(arr[:, :, 2], (xx + dx).astype(np.float32), (yy + dy).astype(np.float32),
                             cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        except Exception:
            rx = np.clip(np.round(xx - dx).astype(np.int32), 0, W - 1)
            ry = np.clip(np.round(yy - dy).astype(np.int32), 0, H - 1)
            bx = np.clip(np.round(xx + dx).astype(np.int32), 0, W - 1)
            by = np.clip(np.round(yy + dy).astype(np.int32), 0, H - 1)
            r_ch = arr[ry, rx, 0]
            b_ch = arr[by, bx, 2]

        res = arr.copy()
        res[:, :, 0] = r_ch
        res[:, :, 2] = b_ch

        if vignette_dark > 0.0:
            vt = np.clip((r - 0.55) / 0.85, 0.0, 1.0)
            dark_mult = 1.0 - float(vignette_dark) * (vt ** 2.0)
            res[:, :, :3] = np.clip(res[:, :, :3].astype(np.float32) * dark_mult[:, :, None], 0, 255).astype(np.uint8)
    else:
        # Linear kinetic RGB split (R left, B right, G anchored)
        px_shift = max(1, int(round(sh)))
        res = arr.copy()
        r_pad = np.pad(arr[:, :, 0], ((0, 0), (px_shift, px_shift)), mode='edge')
        b_pad = np.pad(arr[:, :, 2], ((0, 0), (px_shift, px_shift)), mode='edge')
        res[:, :, 0] = r_pad[:, px_shift * 2:]
        res[:, :, 2] = b_pad[:, :W]

    out = Image.fromarray(res, mode='RGBA')
    if not has_alpha:
        out = out.convert('RGB')
    if out_path is not None:
        p = Path(out_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        out.save(p)
    return out


def make_gutter_connector(
    w: int,
    h: int,
    style: str = 'rain',  # 'rain' | 'smoke' | 'light_beam' | 'embers'
    color: tuple[int, int, int] | tuple[int, int, int, int] | str | None = None,
    fade_edges: bool = True,
    seed: int = 83,
    out_path: Path | str | None = None,
) -> Image.Image:
    """Atmospheric vertical bridge strip drawn across gutters between panels for seamless scroll cinema."""
    valid = ('rain', 'smoke', 'light_beam', 'embers')
    st = style.lower().strip()
    if st not in valid:
        raise ValueError(f"Unknown gutter connector style {style!r}; expected one of {valid}")

    W, H = max(16, int(round(w))), max(16, int(round(h)))
    rng = random.Random(seed)
    canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0))

    if st == 'rain':
        rgb = _parse_rgb_fx(color) if color is not None else (196, 220, 244)
        mist = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(mist).rectangle([0, 0, W, H], fill=(*rgb, 16))
        d = ImageDraw.Draw(canvas)
        ang = math.radians(78.0)
        dx, dy = math.cos(ang), math.sin(ang)
        n_drops = max(46, round(W * H / 1500.0))
        for _ in range(n_drops):
            x0 = rng.uniform(-W * 0.12, W * 1.08)
            y0 = rng.uniform(-H * 0.18, H * 0.96)
            ln = rng.uniform(H * 0.16, H * 0.48)
            thick = 1 if rng.random() < 0.68 else 2
            a = rng.randint(85, 205)
            d.line([(x0, y0), (x0 + dx * ln, y0 + dy * ln)], fill=(*rgb, a), width=thick)
        canvas = Image.alpha_composite(mist, canvas.filter(ImageFilter.GaussianBlur(0.55)))

    elif st == 'smoke':
        rgb = _parse_rgb_fx(color) if color is not None else (178, 192, 214)
        base_haze = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        db = ImageDraw.Draw(base_haze)
        wisps = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        dw = ImageDraw.Draw(wisps)
        # 4 sinuous curling volumetric smoke tendrils (soft outer haze + crisper ribbon core)
        for p_idx in range(4):
            base_x = W * (0.18 + p_idx * 0.21) + rng.uniform(-W * 0.04, W * 0.04)
            amp = rng.uniform(W * 0.07, W * 0.15)
            phase = rng.uniform(0, math.pi * 2)
            freq = rng.uniform(1.6, 2.8)
            pts = []
            steps = 34
            for k in range(steps):
                t = k / max(1, steps - 1)
                cy = t * H
                cx = base_x + math.sin(t * math.pi * freq + phase) * amp + math.cos(t * math.pi * 3.1 + p_idx) * (amp * 0.28)
                pts.append((cx, cy))
                rx = rng.uniform(W * 0.05, W * 0.11)
                ry = H * rng.uniform(0.05, 0.10)
                db.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(*rgb, rng.randint(14, 30)))
            dw.line(pts, fill=(*rgb, rng.randint(75, 118)), width=max(4, round(W * 0.038)), joint='curve')
            # Second finer inner smoke filament for genuine curling detail
            pts_f = [(x + 4 * math.sin(i * 0.5), y) for i, (x, y) in enumerate(pts)]
            dw.line(pts_f, fill=(226, 232, 240, rng.randint(55, 90)), width=max(2, round(W * 0.016)), joint='curve')
        base_haze = base_haze.filter(ImageFilter.GaussianBlur(max(9.0, min(W, H) * 0.045)))
        wisps = wisps.filter(ImageFilter.GaussianBlur(max(3.2, min(W, H) * 0.015)))
        canvas = Image.alpha_composite(base_haze, wisps)

    elif st == 'light_beam':
        rgb = _parse_rgb_fx(color) if color is not None else (253, 232, 168)
        beams_wide = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        dw = ImageDraw.Draw(beams_wide)
        beams_crisp = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        dc = ImageDraw.Draw(beams_crisp)
        # Diagonal volumetric god-rays sweeping cleanly from upper-left to lower-right
        slant_dx = W * 0.34
        rays = [
            (0.18, 0.14, 58, 95),
            (0.40, 0.20, 78, 130),
            (0.62, 0.11, 52, 88),
            (0.76, 0.07, 36, 72),
        ]
        for x_frac, w_frac, a_wide, a_crisp in rays:
            tx0 = W * (x_frac - w_frac * 0.5)
            tx1 = W * (x_frac + w_frac * 0.5)
            bx0 = tx0 + slant_dx - W * 0.03
            bx1 = tx1 + slant_dx + W * 0.07
            dw.polygon([(tx0, -12), (tx1, -12), (bx1, H + 12), (bx0, H + 12)], fill=(*rgb, a_wide))
            # Tighter inner luminous ray filament
            in_w = w_frac * 0.36
            cx_t = W * x_frac
            cx_b = cx_t + slant_dx + W * 0.02
            dc.polygon([
                (cx_t - W * in_w * 0.5, -12), (cx_t + W * in_w * 0.5, -12),
                (cx_b + W * in_w * 0.7, H + 12), (cx_b - W * in_w * 0.5, H + 12),
            ], fill=(255, 250, 224, a_crisp))
        beams_wide = beams_wide.filter(ImageFilter.GaussianBlur(max(9.0, W * 0.032)))
        beams_crisp = beams_crisp.filter(ImageFilter.GaussianBlur(max(3.5, W * 0.012)))

        # Crisp glowing dust motes sparkling inside the light shaft
        motes = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        dm = ImageDraw.Draw(motes)
        for _ in range(max(22, round(W * H / 5200.0))):
            my = rng.uniform(H * 0.08, H * 0.92)
            t = my / max(1, H)
            mx = rng.uniform(W * 0.10, W * 0.78) + slant_dx * t
            mr = rng.uniform(1.1, 3.2)
            ma = rng.randint(120, 235)
            dm.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(255, 253, 240, ma))
        motes = motes.filter(ImageFilter.GaussianBlur(0.6))
        canvas = Image.alpha_composite(beams_wide, beams_crisp)
        canvas = Image.alpha_composite(canvas, motes)

    else:  # 'embers'
        canvas = make_fire_embers_overlay(W, H, density=0.95, seed=seed, smoke_haze=True, heat_glow=False)

    if fade_edges:
        ys = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None]
        f_top = np.clip(ys / 0.22, 0.0, 1.0)
        f_bot = np.clip((1.0 - ys) / 0.22, 0.0, 1.0)
        edge_mask = (f_top * f_top * (3.0 - 2.0 * f_top)) * (f_bot * f_bot * (3.0 - 2.0 * f_bot))
        arr = np.array(canvas, dtype=np.float32)
        arr[:, :, 3] *= edge_mask
        canvas = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode='RGBA')

    if out_path is not None:
        p = Path(out_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        canvas.save(p)
    return canvas


# ==============================================================================
# webtoon_kit v2.8 — Sakuga Impact Frame, Directional Camera Shake & Anamorphic Flare
# ==============================================================================

IMPACT_STYLES = ('crimson_flash', 'gold_clash', 'ice_cyan', 'pure_bw')

_IMPACT_STYLE_DEFAULTS = {
    'crimson_flash': (220, 30, 45),
    'gold_clash': (245, 178, 22),
    'ice_cyan': (34, 211, 238),
    'pure_bw': (250, 251, 253),
}


def make_impact_frame(
    img: Image.Image | Path | str,
    accent_color: tuple[int, int, int] | tuple[int, int, int, int] | str = (220, 30, 45),
    threshold: int = 128,
    style: str = 'crimson_flash',  # 'crimson_flash' | 'gold_clash' | 'ice_cyan' | 'pure_bw'
    contrast: float = 2.2,
    out_path: Path | str | None = None,
) -> Image.Image:
    """High-contrast anime sakuga impact-frame posterizer (pitch-black ink + paper-white + 1 vivid accent flash).

    Preserves crisp facial/action silhouettes via Difference-of-Gaussians edge extraction so gunshots,
    explosions, and heavy strikes hit with theatrical anime punch instead of muddy naive thresholding.
    """
    st = style.lower().strip()
    if st not in IMPACT_STYLES:
        raise ValueError(f"Unknown impact frame style {style!r}; expected one of {IMPACT_STYLES}")

    src = _load_img_fx(img)
    has_alpha = src.mode == 'RGBA'
    rgba = src.convert('RGBA')
    arr = np.array(rgba, dtype=np.float32)
    H, W = arr.shape[:2]

    # Resolve accent color: if caller passed a named style like 'gold_clash'/'ice_cyan' with default crimson,
    # automatically switch to that style's signature accent; custom accent_color always overrides!
    default_crimson = (220, 30, 45)
    parsed_accent = _parse_rgb_fx(accent_color)
    if st != 'crimson_flash' and parsed_accent == default_crimson:
        acc_rgb = np.array(_IMPACT_STYLE_DEFAULTS[st], dtype=np.float32)
    else:
        acc_rgb = np.array(parsed_accent, dtype=np.float32)

    # 1. Perceptual luminance + chroma saturation (sparks, headlights, explosions carry high energy!)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    luma = 0.299 * r + 0.587 * g + 0.114 * b
    cmax = np.maximum(np.maximum(r, g), b)
    cmin = np.minimum(np.minimum(r, g), b)
    sat = (cmax - cmin) / np.maximum(cmax, 1.0)

    # 2. Extract crisp sakuga ink contours via multi-scale Difference-of-Gaussians + Sobel gradient
    luma_im = Image.fromarray(np.clip(luma, 0, 255).astype(np.uint8), mode='L')
    blur_fine = np.array(luma_im.filter(ImageFilter.GaussianBlur(0.85)), dtype=np.float32)
    blur_wide = np.array(luma_im.filter(ImageFilter.GaussianBlur(2.6)), dtype=np.float32)
    # Dark-edge valleys (lineart, eye lashes, jaw contours, folds) yield positive (blur_wide - blur_fine)
    dog_dark = np.clip((blur_wide - blur_fine - 4.5) / 14.0, 0.0, 1.0)

    # Sobel edge magnitude on fine-smoothed luminance for crisp silhouette reinforcement
    pad_l = np.pad(blur_fine, 1, mode='edge')
    gx = (
        -pad_l[:-2, :-2] + pad_l[:-2, 2:]
        - 2.0 * pad_l[1:-1, :-2] + 2.0 * pad_l[1:-1, 2:]
        - pad_l[2:, :-2] + pad_l[2:, 2:]
    ) * 0.25
    gy = (
        -pad_l[:-2, :-2] - 2.0 * pad_l[:-2, 1:-1] - pad_l[:-2, 2:]
        + pad_l[2:, :-2] + 2.0 * pad_l[2:, 1:-1] + pad_l[2:, 2:]
    ) * 0.25
    grad_mag = np.hypot(gx, gy)
    edge_ink = np.clip((grad_mag - 24.0) / 26.0, 0.0, 1.0)
    ink_lines = np.clip(np.maximum(dog_dark * 1.15, edge_ink * 0.92), 0.0, 1.0)

    # 3. Adaptive tone normalization anchored around caller's `threshold` & `contrast`
    # Blend absolute threshold with image distribution slightly so very dark night frames still pop cleanly!
    p15, p85 = float(np.percentile(blur_fine, 15)), float(np.percentile(blur_fine, 85))
    span = max(28.0, p85 - p15)
    # Center around `threshold` with mild auto-exposure lift for ultra-dark noir shots
    eff_thresh = float(threshold) * 0.68 + (p15 + span * 0.55) * 0.32
    ct = max(0.5, float(contrast))
    norm = (blur_fine - eff_thresh) / max(18.0, 68.0 / ct)

    # Smooth anti-aliased posterization masks (crisp anime ink transitions without jagged pixel noise)
    ink_black = np.array([7.0, 8.0, 12.0], dtype=np.float32)
    paper_white = np.array([251.0, 252.0, 254.0], dtype=np.float32)

    if st == 'pure_bw':
        # Pure two-tone stark black/white sakuga flash with preserved silhouette lines
        white_m = 1.0 / (1.0 + np.exp(-6.5 * norm))
        white_m = np.clip(white_m * (1.0 - ink_lines * 0.96), 0.0, 1.0)
        rgb_out = ink_black[None, None, :] * (1.0 - white_m[:, :, None]) + paper_white[None, None, :] * white_m[:, :, None]
    else:
        # Three-tone anime flash: Pitch-Black Ink -> Vivid Accent Energy Band -> Blinding Paper-White Peak
        # Boost energy score where source already glows (sparks, headlights, fire, neon)
        energy = norm + sat * 0.55 * np.clip((blur_fine - eff_thresh * 0.55) / 90.0, 0.0, 1.0)

        # Lower cut: black -> accent flash; Upper cut: accent flash -> crisp paper white
        accent_enter = 1.0 / (1.0 + np.exp(-6.2 * (energy + 0.12)))
        white_enter = 1.0 / (1.0 + np.exp(-6.2 * (norm - 0.62)))

        # Subtle organic non-uniform radial anime flash shimmer near outer edges (never repetitive stripes)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        nx = (xx - (W - 1) * 0.5) / max(1.0, W * 0.5)
        ny = (yy - (H - 1) * 0.5) / max(1.0, H * 0.5)
        rad = np.sqrt(nx * nx + ny * ny)
        ang = np.arctan2(ny, nx)
        ray_mix = (
            0.50 * np.sin(ang * 17.0 + 0.6)
            + 0.32 * np.sin(ang * 31.0 - 1.4)
            + 0.18 * np.cos(ang * 53.0 + 2.1)
        )
        # Sharp sparse accent rays only where spikes peak cleanly
        ray_tex = np.clip((ray_mix - 0.35) / 0.65, 0.0, 1.0) ** 1.8
        rim_flash = np.clip((rad - 0.80) / 0.55, 0.0, 1.0) * ray_tex * 0.24

        # Hot accent rim along the transition boundary + glowing mid-high regions
        accent_w = np.clip(accent_enter * (1.0 - white_enter) + rim_flash * (1.0 - white_enter) * 0.60, 0.0, 1.0)
        white_w = np.clip(white_enter, 0.0, 1.0)

        # Carve razor-sharp structural ink lines cleanly back over white & accent zones
        line_cut = np.clip(ink_lines * 0.94, 0.0, 1.0)
        white_w = white_w * (1.0 - line_cut)
        accent_w = accent_w * (1.0 - line_cut * 0.88)
        black_w = np.clip(1.0 - white_w - accent_w, 0.0, 1.0)

        # Normalize weights safely so brightness stays punchy
        wsum = np.maximum(1e-5, black_w + accent_w + white_w)
        black_w /= wsum
        accent_w /= wsum
        white_w /= wsum

        rgb_out = (
            ink_black[None, None, :] * black_w[:, :, None]
            + acc_rgb[None, None, :] * accent_w[:, :, None]
            + paper_white[None, None, :] * white_w[:, :, None]
        )

    res = np.zeros((H, W, 4), dtype=np.uint8)
    res[:, :, :3] = np.clip(rgb_out, 0, 255).astype(np.uint8)
    res[:, :, 3] = np.clip(arr[:, :, 3], 0, 255).astype(np.uint8)

    out = Image.fromarray(res, mode='RGBA')
    if not has_alpha:
        out = out.convert('RGB')

    if out_path is not None:
        p = Path(out_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        out.save(p)
    return out


def make_camera_shake(
    img: Image.Image | Path | str,
    angle_deg: float = 0.0,
    strength: int = 10,
    edge_safe: bool = True,
    out_path: Path | str | None = None,
) -> Image.Image:
    """Directional kinetic motion-blur camera shake with subtle ghosting along `angle_deg`.

    Uses reflect/edge padding when `edge_safe=True` so panel borders NEVER go black.
    - `angle_deg=0.0`: horizontal slam / drift / car impact.
    - `angle_deg=90.0`: vertical shockwave drop / explosion quake.
    - Diagonal angles: whip-pan strike or recoil jolt.
    """
    src = _load_img_fx(img)
    has_alpha = src.mode == 'RGBA'
    rgba = src.convert('RGBA')
    st = max(0.0, float(strength))

    if st < 0.5:
        out = rgba if has_alpha else rgba.convert('RGB')
        if out_path is not None:
            p = Path(out_path)
            p.parent.mkdir(parents=True, exist_ok=True)
            out.save(p)
        return out

    arr = np.array(rgba, dtype=np.float32)
    H, W = arr.shape[:2]
    rad = math.radians(float(angle_deg))
    ux, uy = math.cos(rad), math.sin(rad)

    # Pad generously using reflection so every offset sample stays inside valid image pixels!
    max_shift = int(math.ceil(st * 1.15)) + 2
    pad_mode = 'reflect' if (edge_safe and min(H, W) > max_shift + 1) else ('edge' if edge_safe else 'constant')
    if pad_mode == 'constant':
        padded = np.pad(arr, ((max_shift, max_shift), (max_shift, max_shift), (0, 0)), mode='constant', constant_values=0.0)
    else:
        padded = np.pad(arr, ((max_shift, max_shift), (max_shift, max_shift), (0, 0)), mode=pad_mode)

    def _sample_shifted(dx: float, dy: float) -> np.ndarray:
        """Bilinear subpixel shifted crop from `padded` with zero boundary artifacts."""
        x0 = max_shift + dx
        y0 = max_shift + dy
        ix = int(math.floor(x0))
        iy = int(math.floor(y0))
        fx = x0 - ix
        fy = y0 - iy
        # Clamp safely within padded bounds
        ix = max(0, min(padded.shape[1] - W - 1, ix))
        iy = max(0, min(padded.shape[0] - H - 1, iy))
        p00 = padded[iy:iy + H, ix:ix + W]
        p10 = padded[iy:iy + H, ix + 1:ix + 1 + W]
        p01 = padded[iy + 1:iy + 1 + H, ix:ix + W]
        p11 = padded[iy + 1:iy + 1 + H, ix + 1:ix + 1 + W]
        return (
            p00 * ((1.0 - fx) * (1.0 - fy))
            + p10 * (fx * (1.0 - fy))
            + p01 * ((1.0 - fx) * fy)
            + p11 * (fx * fy)
        )

    # 1. Directional motion-blur ribbon across [-st, +st]
    n_taps = max(7, min(25, int(round(st * 1.4)) | 1))
    offsets = np.linspace(-st, st, n_taps)
    blur_acc = np.zeros_like(arr)
    w_sum = 0.0
    for off in offsets:
        # Cosine-tapered directional blur weights
        w = 0.35 + 0.65 * math.cos(math.pi * 0.5 * (off / max(1e-4, st)))
        blur_acc += _sample_shifted(ux * off, uy * off) * w
        w_sum += w
    motion_blur = blur_acc / max(1e-4, w_sum)

    # 2. Crisp kinetic double-exposure camera-jolt ghosts (+0.78*st and -0.78*st) + sharp core anchor
    # This gives authentic manhwa "camera rattle" feel where eyes/silhouettes still bite sharply!
    ghost_pos = _sample_shifted(ux * st * 0.78, uy * st * 0.78)
    ghost_neg = _sample_shifted(-ux * st * 0.78, -uy * st * 0.78)
    result = arr * 0.36 + motion_blur * 0.42 + ghost_pos * 0.11 + ghost_neg * 0.11

    out = Image.fromarray(np.clip(result, 0, 255).astype(np.uint8), mode='RGBA')
    if not has_alpha:
        out = out.convert('RGB')

    if out_path is not None:
        p = Path(out_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        out.save(p)
    return out


def make_anamorphic_flare(
    w: int,
    h: int,
    center: tuple[float, float] = (0.5, 0.5),
    color: tuple[int, int, int] | tuple[int, int, int, int] | str = (90, 195, 255),
    intensity: float = 0.85,
    streak_len: float = 0.92,
    thickness: float = 1.0,
    out_path: Path | str | None = None,
) -> Image.Image:
    """Transparent RGBA cinema anamorphic horizontal lens flare streak.

    Combines an incandescent white-hot core, razor-sharp tapered horizontal light streak,
    lush colored anamorphic bloom, and delicate secondary oval lens halos — ideal for
    headlights, neon rain, muzzle flashes, and glasshouse sunbeams.
    """
    W, H = max(16, int(round(w))), max(16, int(round(h)))
    rgb = np.array(_parse_rgb_fx(color), dtype=np.float32)
    white = np.array([255.0, 255.0, 255.0], dtype=np.float32)
    # Subtle cooler/warmer secondary tint for optical glass ghost halos
    tint_shift = np.clip(rgb * 0.78 + np.array([45.0, 35.0, 65.0], dtype=np.float32), 0, 255)

    inten = max(0.0, min(1.5, float(intensity)))
    slen = max(0.10, float(streak_len))
    thick = max(0.25, float(thickness))

    cx = float(center[0]) * (W - 1)
    cy = float(center[1]) * (H - 1)

    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx = xx - cx
    dy = yy - cy

    min_dim = float(min(W, H))
    half_len = max(16.0, W * slen * 0.5)
    # Horizontal taper envelope: crisp near center, smoothly tapering to zero at tips
    u = np.abs(dx) / half_len
    h_env = np.exp(-(u ** 1.75) * 2.65) * np.clip(1.0 - np.maximum(0.0, u - 0.82) / 0.32, 0.0, 1.0)
    # Slight anamorphic hourglass waist: streak gets finer toward tips!
    taper_y = 0.55 + 0.45 * np.exp(-(u ** 1.4) * 1.8)

    # 1. Razor-sharp white-hot horizontal core filament
    sig_core_y = max(1.1, min_dim * 0.0052 * thick) * taper_y
    streak_core = np.exp(-0.5 * (dy / sig_core_y) ** 2) * np.exp(-(u ** 1.55) * 3.1)

    # 2. Mid-band luminous colored anamorphic blade
    sig_mid_y = max(2.8, min_dim * 0.0165 * thick) * taper_y
    streak_mid = np.exp(-0.5 * (dy / sig_mid_y) ** 2) * h_env

    # 3. Wide atmospheric horizontal bloom
    sig_wide_y = max(8.0, min_dim * 0.052 * thick)
    streak_wide = np.exp(-0.5 * (dy / sig_wide_y) ** 2) * np.exp(-(u ** 1.6) * 2.1)

    # 4. Hot incandescent central star point + soft circular glow + tiny subtle vertical diffraction glint
    r_core = max(3.5, min_dim * 0.022 * thick)
    r_bloom = max(12.0, min_dim * 0.095 * thick)
    dist2 = dx * dx + dy * dy
    star_hot = np.exp(-dist2 / (2.0 * r_core * r_core))
    star_bloom = np.exp(-dist2 / (2.0 * r_bloom * r_bloom))
    vert_glint = (
        np.exp(-0.5 * (dx / max(1.2, min_dim * 0.006 * thick)) ** 2)
        * np.exp(-0.5 * (dy / max(6.0, min_dim * 0.085 * thick)) ** 2)
    )

    # 5. Secondary anamorphic elongated oval lens halo + delicate optical ghost rings along the flare axis
    halo_rx = max(24.0, half_len * 0.38)
    halo_ry = max(10.0, min_dim * 0.082 * thick)
    halo_r = np.sqrt((dx / halo_rx) ** 2 + (dy / halo_ry) ** 2)
    oval_ring = np.exp(-((halo_r - 0.88) / 0.16) ** 2) * 0.22 + np.exp(-(halo_r ** 2) * 2.2) * 0.16

    ghost_acc = np.zeros((H, W), dtype=np.float32)
    for frac, gr_scale, g_amp in ((-0.36, 0.048, 0.14), (0.28, 0.036, 0.12), (0.56, 0.062, 0.10)):
        gx = dx - half_len * frac
        gr_x = max(8.0, min_dim * gr_scale * 1.45 * thick)
        gr_y = max(5.0, min_dim * gr_scale * 0.72 * thick)
        gr = np.sqrt((gx / gr_x) ** 2 + (dy / gr_y) ** 2)
        # Soft translucent bokeh disc with delicate bright glass rim
        disc = np.clip(1.0 - gr, 0.0, 1.0) ** 0.7 * 0.45 + np.exp(-((gr - 0.92) / 0.14) ** 2) * 0.55
        ghost_acc += disc * g_amp

    # Combine energy fields into cinema HDR-like color ramp (white-hot center -> vibrant `color` -> tinted halo)
    hot_energy = np.clip(star_hot * 1.15 + streak_core * 0.95 + vert_glint * 0.38, 0.0, 1.35)
    col_energy = np.clip(streak_mid * 0.85 + streak_wide * 0.42 + star_bloom * 0.65, 0.0, 1.25)
    halo_energy = np.clip(oval_ring + ghost_acc, 0.0, 0.85)

    total_e = np.clip((hot_energy * 0.95 + col_energy * 0.80 + halo_energy * 0.55) * inten, 0.0, 1.0)
    # Smoothly shift RGB toward pure incandescent white wherever `hot_energy` dominates
    white_mix = np.clip((hot_energy * inten) ** 1.15, 0.0, 1.0)
    halo_mix = np.clip(halo_energy / np.maximum(1e-4, col_energy + halo_energy + hot_energy), 0.0, 0.65)

    base_rgb = rgb[None, None, :] * (1.0 - halo_mix[:, :, None]) + tint_shift[None, None, :] * halo_mix[:, :, None]
    out_rgb = base_rgb * (1.0 - white_mix[:, :, None]) + white[None, None, :] * white_mix[:, :, None]

    # Alpha curve preserves crisp core + silky faint atmospheric tail without milky haze
    alpha = np.clip((total_e ** 0.88) * 255.0, 0.0, 255.0)

    arr_out = np.zeros((H, W, 4), dtype=np.uint8)
    arr_out[:, :, :3] = np.clip(out_rgb, 0, 255).astype(np.uint8)
    arr_out[:, :, 3] = alpha.astype(np.uint8)
    out = Image.fromarray(arr_out, mode='RGBA')

    if out_path is not None:
        p = Path(out_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        out.save(p)
    return out
