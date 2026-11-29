"""Backgroundless character cutouts, pop-out frame-breakers, and editorial spotlight backdrops.

Uses perimeter BFS flood-fill (NOT naive global thresholding) so exterior white/solid
backgrounds become transparent while interior white clothing (e.g., school shirts,
white hair clips, eyes) remains 100% opaque.
"""
from __future__ import annotations

from collections import deque
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter


def _hex_rgba(code: str, alpha: int = 255) -> tuple[int, int, int, int]:
    c = code.lstrip('#')
    return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), alpha


def extract_white_bg_cutout(
    src_path: Path | str,
    out_path: Path | str,
    crop_frac: tuple[float, float, float, float] | None = None,  # (x0, y0, x1, y1) in 0..1
    white_threshold: int = 242,
    chroma_tol: int = 16,
    bottom_fade_ratio: float = 0.0,
    sticker_halo_px: int = 0,
    halo_color: str = '#FFFFFF',
    drop_shadow: bool = False,
    max_width: int = 900,
) -> dict:
    """Extract a clean RGBA character cutout from a solid white-background illustration.

    - Preserves interior white garments via perimeter-only BFS flood fill.
    - Supports soft bottom-edge feathering for floating waist-up/portrait beats.
    - Supports crisp comic knockout halo + subtle shadow for popping across 1-2 frames.
    """
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    with Image.open(src_path) as raw:
        im = raw.convert('RGBA')
    if crop_frac is not None:
        iw, ih = im.size
        x0, y0, x1, y1 = crop_frac
        im = im.crop((int(iw * x0), int(ih * y0), int(iw * x1), int(ih * y1)))

    if im.width > max_width:
        nh = max(1, round(im.height * max_width / im.width))
        im = im.resize((max_width, nh), Image.Resampling.LANCZOS)

    w, h = im.size
    px = im.load()
    # Perimeter BFS flood-fill to mark ONLY exterior background pixels
    visited = bytearray(w * h)
    q = deque()

    def is_bg(r: int, g: int, b: int, a: int) -> bool:
        if a < 20:
            return True
        mn = min(r, g, b)
        mx = max(r, g, b)
        return mn >= white_threshold and (mx - mn) <= chroma_tol

    def try_push(x: int, y: int):
        idx = y * w + x
        if visited[idx]:
            return
        r, g, b, a = px[x, y]
        if is_bg(r, g, b, a):
            visited[idx] = 1
            q.append((x, y))

    for x in range(w):
        try_push(x, 0)
        try_push(x, h - 1)
    for y in range(h):
        try_push(0, y)
        try_push(w - 1, y)

    while q:
        cx, cy = q.popleft()
        if cx > 0:
            try_push(cx - 1, cy)
        if cx + 1 < w:
            try_push(cx + 1, cy)
        if cy > 0:
            try_push(cx, cy - 1)
        if cy + 1 < h:
            try_push(cx, cy + 1)

    # Build crisp foreground alpha mask (0 for exterior bg, 255 for character)
    fg_mask = Image.new('L', (w, h), 255)
    mpx = fg_mask.load()
    for y in range(h):
        row = y * w
        for x in range(w):
            if visited[row + x]:
                mpx[x, y] = 0

    # Gently erode 1px + anti-alias fringe to remove white halo specks along hair/edges
    fg_mask = fg_mask.filter(ImageFilter.MinFilter(3))
    fg_mask = fg_mask.filter(ImageFilter.GaussianBlur(0.65))
    # Crop tightly around foreground subject
    tb = fg_mask.point(lambda v: 255 if v > 20 else 0).getbbox()
    if tb:
        im = im.crop(tb)
        fg_mask = fg_mask.crop(tb)
        w, h = im.size

    # Optional smooth bottom fade for waist-up/portrait floating panels
    if bottom_fade_ratio > 0:
        fade_h = max(4, round(h * min(0.6, bottom_fade_ratio)))
        grad = Image.new('L', (1, h), 255)
        gpx = grad.load()
        start_y = h - fade_h
        for y in range(start_y, h):
            t = 1.0 - (y - start_y) / max(1, fade_h - 1)
            gpx[0, y] = round(255 * t * t * (3 - 2 * t))
        fg_mask = ImageChops.multiply(fg_mask, grad.resize((w, h), Image.Resampling.NEAREST))

    im.putalpha(ImageChops.multiply(im.getchannel('A'), fg_mask))

    # Optional crisp knockout sticker halo + subtle drop shadow for popping across frames!
    pad = sticker_halo_px + (16 if drop_shadow else 4)
    if sticker_halo_px > 0 or drop_shadow:
        cw, ch = w + pad * 2, h + pad * 2
        canvas = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
        alpha_padded = Image.new('L', (cw, ch), 0)
        alpha_padded.paste(im.getchannel('A'), (pad, pad))

        if drop_shadow:
            sh_mask = alpha_padded.filter(ImageFilter.GaussianBlur(8))
            sh_layer = Image.new('RGBA', (cw, ch), (13, 17, 23, 82))
            sh_layer.putalpha(sh_mask.point(lambda v: round(v * 0.45)))
            canvas.alpha_composite(sh_layer, (8, 10))

        if sticker_halo_px > 0:
            k = max(3, sticker_halo_px * 2 + 1)
            if k % 2 == 0:
                k += 1
            outer = alpha_padded.filter(ImageFilter.MaxFilter(k)).filter(ImageFilter.GaussianBlur(0.8))
            halo_layer = Image.new('RGBA', (cw, ch), _hex_rgba(halo_color, 255))
            halo_layer.putalpha(outer)
            canvas = Image.alpha_composite(canvas, halo_layer)

        canvas.alpha_composite(im, (pad, pad))
        im = canvas

    im.save(out)
    return {'path': str(out), 'size': [im.width, im.height]}


def make_spotlight_backdrop(
    out_path: Path | str,
    width: int,
    height: int,
    tint_hex: str = '#DBEAFE',
    bg_hex: str = '#FFFFFF',
    shape: str = 'vertical_band',  # 'vertical_band' | 'radial_halo' | 'diag_ribbon'
) -> Path:
    """Minimalist editorial backdrop behind a backgroundless solo character beat."""
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    bg_rgb = _hex_rgba(bg_hex, 255)[:3]
    tint_rgb = _hex_rgba(tint_hex, 255)[:3]
    im = Image.new('RGB', (width, height), bg_rgb)
    d = ImageDraw.Draw(im)

    if shape == 'diag_ribbon':
        pts = [(0, height * 0.22), (width, height * 0.04), (width, height * 0.78), (0, height * 0.96)]
        d.polygon(pts, fill=tint_rgb)
    elif shape == 'radial_halo':
        cx, cy = width * 0.5, height * 0.45
        rx, ry = width * 0.42, height * 0.38
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=tint_rgb)
        im = im.filter(ImageFilter.GaussianBlur(max(18, width // 14)))
    else:  # vertical_band (pure RGB blur -> zero dark fringe!)
        bw = width * 0.54
        x0 = (width - bw) / 2
        d.rectangle([x0, height * 0.04, x0 + bw, height * 0.96], fill=tint_rgb)
        im = im.filter(ImageFilter.GaussianBlur(max(14, width // 26)))

    im.save(out)
    return out
