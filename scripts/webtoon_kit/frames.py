"""Dynamic manhwa panel frame presets, focal re-cropping, diagonal cuts, and multi-panel splits (v2.7)."""
from __future__ import annotations

import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

DEFAULT_CORNERS = {
    'tl': {'x': 0, 'y': 0},
    'tr': {'x': 100, 'y': 0},
    'br': {'x': 100, 'y': 100},
    'bl': {'x': 0, 'y': 100},
}

FRAME_PRESETS = {
    # 1. Edge-to-edge full bleed with thick top/bottom cuts (Ragnarok standard)
    'full_bleed': {
        'x': 0, 'width': 1000, 'h_zoom': 1.0, 'v_zoom': 1.0,
        'corners': DEFAULT_CORNERS, 'border_width': 4.0, 'border_sides': 'tb',
    },
    # 2. Classic bordered inset panel with clean side margins
    'bordered_wide': {
        'x': 36, 'width': 928, 'h_zoom': 1.0, 'v_zoom': 1.0,
        'corners': DEFAULT_CORNERS, 'border_width': 3.0, 'border_sides': 'all',
    },
    # 3-6. Diagonal slanted top/bottom cuts (8-12 deg Dutch-tilt momentum)
    'slant_top_r': {
        'x': 0, 'width': 1000, 'h_zoom': 1.0, 'v_zoom': 1.0,
        'corners': {'tl': {'x': 0, 'y': 11}, 'tr': {'x': 100, 'y': 0}, 'br': {'x': 100, 'y': 100}, 'bl': {'x': 0, 'y': 100}},
        'border_width': 4.0, 'border_sides': 'tb',
    },
    'slant_top_l': {
        'x': 0, 'width': 1000, 'h_zoom': 1.0, 'v_zoom': 1.0,
        'corners': {'tl': {'x': 0, 'y': 0}, 'tr': {'x': 100, 'y': 11}, 'br': {'x': 100, 'y': 100}, 'bl': {'x': 0, 'y': 100}},
        'border_width': 4.0, 'border_sides': 'tb',
    },
    'slant_bottom_r': {
        'x': 0, 'width': 1000, 'h_zoom': 1.0, 'v_zoom': 1.0,
        'corners': {'tl': {'x': 0, 'y': 0}, 'tr': {'x': 100, 'y': 0}, 'br': {'x': 100, 'y': 100}, 'bl': {'x': 0, 'y': 89}},
        'border_width': 4.0, 'border_sides': 'tb',
    },
    'slant_bottom_l': {
        'x': 0, 'width': 1000, 'h_zoom': 1.0, 'v_zoom': 1.0,
        'corners': {'tl': {'x': 0, 'y': 0}, 'tr': {'x': 100, 'y': 0}, 'br': {'x': 100, 'y': 89}, 'bl': {'x': 0, 'y': 100}},
        'border_width': 4.0, 'border_sides': 'tb',
    },
    # 7. Full diagonal parallelogram impact slash
    'slant_slash': {
        'x': 0, 'width': 1000, 'h_zoom': 1.0, 'v_zoom': 1.0,
        'corners': {'tl': {'x': 0, 'y': 10}, 'tr': {'x': 100, 'y': 0}, 'br': {'x': 100, 'y': 90}, 'bl': {'x': 0, 'y': 100}},
        'border_width': 4.0, 'border_sides': 'tb',
    },
    # 8-9. Sharp asymmetrical battle shards (aggressive wedge for sudden strikes / eye glint)
    'shard_diag_r': {
        'x': 0, 'width': 1000, 'h_zoom': 0.92, 'v_zoom': 0.86,
        'corners': {'tl': {'x': 0, 'y': 18}, 'tr': {'x': 100, 'y': 0}, 'br': {'x': 100, 'y': 82}, 'bl': {'x': 0, 'y': 100}},
        'border_width': 4.5, 'border_sides': 'tb',
    },
    'shard_diag_l': {
        'x': 0, 'width': 1000, 'h_zoom': 0.92, 'v_zoom': 0.86,
        'corners': {'tl': {'x': 0, 'y': 0}, 'tr': {'x': 100, 'y': 18}, 'br': {'x': 100, 'y': 100}, 'bl': {'x': 0, 'y': 82}},
        'border_width': 4.5, 'border_sides': 'tb',
    },
    # 10-12. Vertical hero & close-up focal re-crops (turn 2:1 panels into tall dramatic manhwa frames)
    'hero_tall': {
        'x': 0, 'width': 1000, 'h_zoom': 0.68, 'v_zoom': 1.0,
        'corners': DEFAULT_CORNERS, 'border_width': 4.0, 'border_sides': 'tb',
    },
    'tall_poster': {
        'x': 0, 'width': 1000, 'h_zoom': 0.56, 'v_zoom': 1.0,
        'corners': DEFAULT_CORNERS, 'border_width': 4.0, 'border_sides': 'tb',
    },
    'hero_closeup': {
        'x': 44, 'width': 912, 'h_zoom': 0.62, 'v_zoom': 1.0,
        'corners': DEFAULT_CORNERS, 'border_width': 3.5, 'border_sides': 'all',
    },
    # 13-14. Ultra-slim horizontal slits & action strobe strips
    'cinema_slit': {
        'x': 60, 'width': 880, 'h_zoom': 1.0, 'v_zoom': 0.62,
        'corners': DEFAULT_CORNERS, 'border_width': 3.0, 'border_sides': 'all',
    },
    'strobe_strip': {
        'x': 0, 'width': 1000, 'h_zoom': 1.0, 'v_zoom': 0.48,
        'corners': DEFAULT_CORNERS, 'border_width': 3.5, 'border_sides': 'tb',
    },
    # 15-16. Floating smaller reaction insets
    'inset_left': {
        'x': 40, 'width': 580, 'h_zoom': 0.72, 'v_zoom': 1.0,
        'corners': DEFAULT_CORNERS, 'border_width': 3.2, 'border_sides': 'all',
    },
    'inset_right': {
        'x': 380, 'width': 580, 'h_zoom': 0.72, 'v_zoom': 1.0,
        'corners': DEFAULT_CORNERS, 'border_width': 3.2, 'border_sides': 'all',
    },
    # 17-18. Overlapping detail insets with crisp white knockout border (pop directly ON TOP of wide panel!)
    'inset_overlap_br': {
        'x': 540, 'width': 420, 'h_zoom': 0.60, 'v_zoom': 0.90,
        'corners': DEFAULT_CORNERS, 'border_width': 3.5, 'border_sides': 'all',
        'knockout_halo': 8, 'z': 18,
    },
    'inset_overlap_bl': {
        'x': 40, 'width': 420, 'h_zoom': 0.60, 'v_zoom': 0.90,
        'corners': DEFAULT_CORNERS, 'border_width': 3.5, 'border_sides': 'all',
        'knockout_halo': 8, 'z': 18,
    },
}


def detect_four_panels(art_path: Path | str):
    """Detect actual 4 horizontal panels inside a wordless 4-panel strip."""
    path = Path(art_path)
    with Image.open(path) as original:
        im = original.convert('RGB')
    w, h = im.size
    bands, start = [], None
    for y in range(h):
        xs = range(10, w - 10, 9)
        blank = sum(min(im.getpixel((x, y))) > 238 for x in xs) / len(xs) > 0.97
        if blank and start is None:
            start = y
        if not blank and start is not None:
            bands.append([start, y - 1])
            start = None
    if start is not None:
        bands.append([start, h - 1])
    merged = []
    for a, b in bands:
        if merged and a - merged[-1][1] <= 8:
            merged[-1][1] = b
        else:
            merged.append([a, b])
    interior = [b for b in merged if b[0] > h * 0.08 and b[1] < h * 0.94 and b[1] - b[0] >= 1]
    if len(interior) != 3:
        raise ValueError(f'{path.name}: expected 3 interior white bands, found {interior}')
    top = merged[0][1] + 1 if merged and merged[0][0] == 0 else 0
    bottom = merged[-1][0] if merged and merged[-1][1] == h - 1 else h
    edges = [top] + [v for b in interior for v in (b[0], b[1] + 1)] + [bottom]
    x0, x1 = 0, w
    for x in range(30):
        ys = range(20, h - 20, 15)
        if sum(min(im.getpixel((x, y))) > 238 for y in ys) / len(ys) > 0.95:
            x0 = x + 1
        else:
            break
    for x in range(w - 1, w - 31, -1):
        ys = range(20, h - 20, 15)
        if sum(min(im.getpixel((x, y))) > 238 for y in ys) / len(ys) > 0.95:
            x1 = x
        else:
            break
    return [[x0, edges[i], x1 - x0, edges[i + 1] - edges[i]] for i in range(0, 8, 2)], (w, h)


def full_panel_rect(art_path: Path | str) -> tuple[list[float], tuple[int, int]]:
    """Return full-image panel rect and (width, height) for single-panel vertical/cinematic art."""
    with Image.open(Path(art_path)) as im:
        w, h = im.size
    return [0.0, 0.0, float(w), float(h)], (w, h)


def _aspect_locked_zoom(panel_rect: list[float], target_width: float, target_height: float) -> tuple[float, float]:
    """Compute (h_zoom, v_zoom) inside `panel_rect` whose crop matches `target_width / target_height`."""
    _, _, pw, ph = panel_rect
    target_ar = max(1e-4, target_width / max(1e-4, target_height))
    src_ar = pw / max(1e-4, ph)
    if src_ar >= target_ar:
        return max(0.30, min(1.0, target_ar / src_ar)), 1.0
    return 1.0, max(0.30, min(1.0, src_ar / target_ar))


def _subcrop(panel_rect, h_zoom=1.0, v_zoom=1.0, focal_x=0.5, focal_y=0.5):
    px, py, pw, ph = panel_rect
    cw = pw * max(0.25, min(1.0, h_zoom))
    ch = ph * max(0.25, min(1.0, v_zoom))
    cx = px + focal_x * pw - cw / 2
    cy = py + focal_y * ph - ch / 2
    cx = max(px, min(px + pw - cw, cx))
    cy = max(py, min(py + ph - ch, cy))
    return [cx, cy, cw, ch]


def make_frame(
    frame_id: str,
    art_path: Path | str,
    img_size: tuple[int, int],
    panel_rect: list[float],
    preset: str = 'full_bleed',
    y: float = 0,
    x: float | None = None,
    width: float | None = None,
    h_zoom: float | None = None,
    v_zoom: float | None = None,
    focal_x: float = 0.5,
    focal_y: float = 0.5,
    border_width: float | None = None,
    border_sides: str | None = None,
    border_color: str = '#0D1117',
    corners: dict | None = None,
    knockout_halo: int | None = None,
    z: int | None = None,
):
    """Build a TT_AutoManga-compatible frame dict with aspect-preserving focal crop."""
    spec = FRAME_PRESETS[preset]
    rw, rh = img_size
    hz = spec['h_zoom'] if h_zoom is None else h_zoom
    vz = spec['v_zoom'] if v_zoom is None else v_zoom
    crop_px = _subcrop(panel_rect, hz, vz, focal_x, focal_y)
    fw = spec['width'] if width is None else width
    fx = spec['x'] if x is None else x
    fh = fw * crop_px[3] / crop_px[2]
    return {
        'id': frame_id,
        'art': str(Path(art_path).resolve()),
        'preset': preset,
        'box': [round(fx, 2), round(y, 2), round(fw, 2), round(fh, 2)],
        'crop': {
            'x': crop_px[0] / rw,
            'y': crop_px[1] / rh,
            'width': crop_px[2] / rw,
            'height': crop_px[3] / rh,
        },
        'observed_source_bounds': [round(v, 2) for v in crop_px],
        'corners': corners if corners is not None else spec['corners'],
        'border_width': spec['border_width'] if border_width is None else border_width,
        'border_sides': spec['border_sides'] if border_sides is None else border_sides,
        'border_color': border_color,
        'knockout_halo': spec.get('knockout_halo', 0) if knockout_halo is None else knockout_halo,
        'z': spec.get('z', 10) if z is None else z,
    }


def make_duo_staggered(
    left_id: str,
    right_id: str,
    art_path: Path | str,
    img_size: tuple[int, int],
    left_panel_rect: list[float],
    right_panel_rect: list[float],
    y: float,
    left_focal_x: float = 0.5,
    right_focal_x: float = 0.5,
    stagger_y: float = 115,
    h_zoom: float = 0.56,
    border_color: str = '#0D1117',
):
    """Create a staggered 2-column vertical duo from two panel rects (or left/right crops of one panel)."""
    f_left = make_frame(
        left_id, art_path, img_size, left_panel_rect,
        preset='bordered_wide', y=y, x=24, width=462,
        h_zoom=h_zoom, focal_x=left_focal_x, border_width=3.2, border_sides='all',
        border_color=border_color,
    )
    f_right = make_frame(
        right_id, art_path, img_size, right_panel_rect,
        preset='bordered_wide', y=y + stagger_y, x=514, width=462,
        h_zoom=h_zoom, focal_x=right_focal_x, border_width=3.2, border_sides='all',
        border_color=border_color,
    )
    return f_left, f_right


def make_diptych_diagonal(
    left_id: str,
    right_id: str,
    art_path_l: Path | str,
    art_path_r: Path | str,
    img_size_l: tuple[int, int],
    img_size_r: tuple[int, int],
    rect_l: list[float],
    rect_r: list[float],
    y: float,
    height: float = 470,
    left_focal_x: float = 0.35,
    right_focal_x: float = 0.65,
    border_color: str = '#0D1117',
    x: float = 0,
    total_width: float = 1000,
):
    """Two rival face-off panels split by a sharp diagonal seam with zero aspect-ratio distortion."""
    wl = round(total_width * 0.575, 2)
    xr = round(x + total_width * 0.450, 2)
    wr = round(total_width * 0.550, 2)
    hz_l, vz_l = _aspect_locked_zoom(rect_l, wl, height)
    hz_r, vz_r = _aspect_locked_zoom(rect_r, wr, height)
    f_l = make_frame(
        left_id, art_path_l, img_size_l, rect_l,
        preset='bordered_wide', y=y, x=x, width=wl,
        h_zoom=hz_l, v_zoom=vz_l, focal_x=left_focal_x, border_width=4.0, border_sides='all',
        border_color=border_color,
        corners={'tl': {'x': 0, 'y': 0}, 'tr': {'x': 100, 'y': 0}, 'br': {'x': 76, 'y': 100}, 'bl': {'x': 0, 'y': 100}},
    )
    f_r = make_frame(
        right_id, art_path_r, img_size_r, rect_r,
        preset='bordered_wide', y=y, x=xr, width=wr,
        h_zoom=hz_r, v_zoom=vz_r, focal_x=right_focal_x, border_width=4.0, border_sides='all',
        border_color=border_color,
        corners={'tl': {'x': 27, 'y': 0}, 'tr': {'x': 100, 'y': 0}, 'br': {'x': 100, 'y': 100}, 'bl': {'x': 0, 'y': 100}},
    )
    return f_l, f_r


def make_triple_reaction(
    ids: tuple[str, str, str],
    art_paths: tuple[Path | str, Path | str, Path | str],
    img_sizes: tuple[tuple[int, int], tuple[int, int], tuple[int, int]],
    rects: tuple[list[float], list[float], list[float]],
    focals: tuple[float, float, float],
    y: float,
    h_zoom: float = 0.44,
    border_color: str = '#0D1117',
):
    """Three narrow vertical reaction strips side-by-side (classic comedy/shock triple beat)."""
    xs = [24, 344, 664]
    w = 312
    out = []
    for fid, ap, sz, r, fx, x in zip(ids, art_paths, img_sizes, rects, focals, xs):
        out.append(make_frame(
            fid, ap, sz, r, preset='bordered_wide', y=y, x=x, width=w,
            h_zoom=h_zoom, focal_x=fx, border_width=3.0, border_sides='all',
            border_color=border_color,
        ))
    return tuple(out)


def map_raw_point(frame: dict, raw_pt: list[float]) -> list[float]:
    cx, cy, cw, ch = frame['observed_source_bounds']
    bx, by, bw, bh = frame['box']
    return [round(bx + (raw_pt[0] - cx) * bw / cw, 2), round(by + (raw_pt[1] - cy) * bh / ch, 2)]


def map_raw_rect(frame: dict, raw_rect: list[float]) -> list[float]:
    cx, cy, cw, ch = frame['observed_source_bounds']
    bx, by, bw, bh = frame['box']
    return [
        round(bx + (raw_rect[0] - cx) * bw / cw, 2),
        round(by + (raw_rect[1] - cy) * bh / ch, 2),
        round(raw_rect[2] * bw / cw, 2),
        round(raw_rect[3] * bh / ch, 2),
    ]


# ==============================================================================
# webtoon_kit v2.7 — Cinematic Raster Framing & Scroll Transition Compositors
# ==============================================================================

def _load_rgba(img: Image.Image | Path | str) -> Image.Image:
    if isinstance(img, Image.Image):
        return img.convert('RGBA')
    with Image.open(Path(img)) as src:
        return src.convert('RGBA')


def _parse_rgba(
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


def _fit_cover(
    img: Image.Image,
    target_w: int,
    target_h: int,
    focal_x: float = 0.5,
    focal_y: float = 0.5,
    zoom: float = 1.0,
) -> Image.Image:
    """Aspect-preserving cover crop centered around (focal_x, focal_y) with optional zoom >= 1.0."""
    tw, th = max(1, int(round(target_w))), max(1, int(round(target_h)))
    iw, ih = img.size
    z = max(1.0, float(zoom))
    target_ar = tw / th
    src_ar = iw / max(1, ih)
    if src_ar >= target_ar:
        ch = ih / z
        cw = ch * target_ar
    else:
        cw = iw / z
        ch = cw / target_ar
    cw = min(float(iw), cw)
    ch = min(float(ih), ch)
    fx = max(0.0, min(1.0, focal_x))
    fy = max(0.0, min(1.0, focal_y))
    x0 = max(0.0, min(iw - cw, fx * iw - cw / 2.0))
    y0 = max(0.0, min(ih - ch, fy * ih - ch / 2.0))
    crop = img.crop((int(round(x0)), int(round(y0)), max(1, int(round(x0 + cw))), max(1, int(round(y0 + ch)))))
    return crop.resize((tw, th), Image.Resampling.LANCZOS)


def _smootherstep(t: np.ndarray) -> np.ndarray:
    t = np.clip(t, 0.0, 1.0)
    return t * t * t * (t * (t * 6.0 - 15.0) + 10.0)


def make_fade_bleed_frame(
    img: Image.Image | Path | str,
    width: int,
    height: int,
    fade_top: float = 0.18,
    fade_bottom: float = 0.18,
    bg_color: tuple[int, int, int] | tuple[int, int, int, int] | str | None = (10, 12, 18),
    focal_x: float = 0.5,
    focal_y: float = 0.5,
    zoom: float = 1.0,
    fade_left: float = 0.0,
    fade_right: float = 0.0,
    out_path: Path | str | None = None,
) -> Image.Image:
    """Soft smooth vertical (and optional horizontal) alpha-fade frame melting into canvas background.

    Pass `bg_color=None` to return pure alpha-faded RGBA (ideal over gradients or gutter connectors),
    or pass an RGB/hex `bg_color` (default `(10, 12, 18)`) to melt seamlessly into that solid backdrop.
    """
    w, h = max(2, int(round(width))), max(2, int(round(height)))
    fitted = _fit_cover(_load_rgba(img), w, h, focal_x=focal_x, focal_y=focal_y, zoom=zoom)

    y = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
    mask = np.ones((h, w), dtype=np.float32)

    if fade_top > 0.0:
        mask *= _smootherstep(y / max(1e-4, float(fade_top)))
    if fade_bottom > 0.0:
        mask *= _smootherstep((1.0 - y) / max(1e-4, float(fade_bottom)))

    if fade_left > 0.0 or fade_right > 0.0:
        x = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :]
        if fade_left > 0.0:
            mask *= _smootherstep(x / max(1e-4, float(fade_left)))
        if fade_right > 0.0:
            mask *= _smootherstep((1.0 - x) / max(1e-4, float(fade_right)))

    arr = np.array(fitted, dtype=np.float32)
    arr[:, :, 3] = arr[:, :, 3] * mask
    faded = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode='RGBA')

    if bg_color is not None:
        bg_rgba = _parse_rgba(bg_color, 255)
        base = Image.new('RGBA', (w, h), bg_rgba)
        out = Image.alpha_composite(base, faded)
    else:
        out = faded

    if out_path is not None:
        p = Path(out_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        out.save(p)
    return out


def make_eye_clash_duo(
    img_top: Image.Image | Path | str,
    img_bot: Image.Image | Path | str,
    width: int,
    height: int,
    slant: int = 34,
    divider_color: tuple[int, int, int] | tuple[int, int, int, int] | str = (225, 45, 65),
    glow: bool = True,
    top_focal: tuple[float, float] = (0.5, 0.36),
    bot_focal: tuple[float, float] = (0.5, 0.36),
    top_zoom: float = 1.0,
    bot_zoom: float = 1.0,
    gap_px: int = 6,
    border_color: tuple[int, int, int] | tuple[int, int, int, int] | str = (10, 12, 18),
    border_width: int = 4,
    out_path: Path | str | None = None,
) -> Image.Image:
    """Opposing narrow horizontal eye-to-eye confrontation strips split by a glowing diagonal tension slash."""
    w, h = max(16, int(round(width))), max(16, int(round(height)))
    scale = 2
    W, H = w * scale, h * scale
    sl = max(-int(H * 0.28), min(int(H * 0.28), int(round(slant * scale))))
    mid = H / 2.0
    y_left = mid + sl / 2.0
    y_right = mid - sl / 2.0
    half_gap = max(1.5, gap_px * scale / 2.0)

    top_h = max(4, int(math.ceil(max(y_left, y_right))))
    bot_y0 = max(0, int(math.floor(min(y_left, y_right))))
    bot_h = max(4, H - bot_y0)

    top_art = _fit_cover(_load_rgba(img_top), W, top_h, focal_x=top_focal[0], focal_y=top_focal[1], zoom=top_zoom)
    bot_art = _fit_cover(_load_rgba(img_bot), W, bot_h, focal_x=bot_focal[0], focal_y=bot_focal[1], zoom=bot_zoom)

    canvas = Image.new('RGBA', (W, H), (8, 10, 16, 255))

    # Mask and paste upper eye strip
    top_layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    top_layer.paste(top_art, (0, 0))
    top_mask = Image.new('L', (W, H), 0)
    ImageDraw.Draw(top_mask).polygon(
        [(0, 0), (W, 0), (W, y_right - half_gap), (0, y_left - half_gap)],
        fill=255,
    )
    top_layer.putalpha(ImageChops.multiply(top_layer.getchannel('A'), top_mask))
    canvas = Image.alpha_composite(canvas, top_layer)

    # Mask and paste lower eye strip
    bot_layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    bot_layer.paste(bot_art, (0, bot_y0))
    bot_mask = Image.new('L', (W, H), 0)
    ImageDraw.Draw(bot_mask).polygon(
        [(0, y_left + half_gap), (W, y_right + half_gap), (W, H), (0, H)],
        fill=255,
    )
    bot_layer.putalpha(ImageChops.multiply(bot_layer.getchannel('A'), bot_mask))
    canvas = Image.alpha_composite(canvas, bot_layer)

    # Diagonal tension slash + cinema glow
    div_rgba = _parse_rgba(divider_color, 255)
    p0 = (-8.0, y_left + (y_left - y_right) * (8.0 / max(1, W)))
    p1 = (W + 8.0, y_right - (y_left - y_right) * (8.0 / max(1, W)))

    if glow:
        outer_glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(outer_glow).line([p0, p1], fill=(*div_rgba[:3], 185), width=max(8, round(18 * scale)))
        outer_glow = outer_glow.filter(ImageFilter.GaussianBlur(11 * scale))
        canvas = Image.alpha_composite(canvas, outer_glow)

        mid_glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(mid_glow).line([p0, p1], fill=(*div_rgba[:3], 235), width=max(4, round(7 * scale)))
        mid_glow = mid_glow.filter(ImageFilter.GaussianBlur(3.2 * scale))
        canvas = Image.alpha_composite(canvas, mid_glow)

        # Hot bright center spark + crisp tinted-white tension filament
        core_rgb = tuple(min(255, round(c * 0.30 + 255 * 0.70)) for c in div_rgba[:3])
        slash = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ds = ImageDraw.Draw(slash)
        ds.line([p0, p1], fill=(*core_rgb, 250), width=max(2, round(2.6 * scale)))
        # Subtle specular flare right at center of clash
        cx, cy = W / 2.0, mid
        flare = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(flare).ellipse([cx - 55 * scale, cy - 12 * scale, cx + 55 * scale, cy + 12 * scale], fill=(255, 255, 255, 130))
        flare = flare.rotate(math.degrees(math.atan2(-(y_right - y_left), W)), center=(cx, cy), resample=Image.Resampling.BICUBIC)
        flare = flare.filter(ImageFilter.GaussianBlur(5 * scale))
        canvas = Image.alpha_composite(canvas, flare)
        canvas = Image.alpha_composite(canvas, slash)
    else:
        d = ImageDraw.Draw(canvas)
        d.line([p0, p1], fill=div_rgba, width=max(2, round(max(3, gap_px) * scale)))

    # Crisp outer frame border
    if border_width and border_width > 0:
        bw = max(1, round(border_width * scale))
        bcol = _parse_rgba(border_color, 255)
        d = ImageDraw.Draw(canvas)
        d.rectangle([0, 0, W - 1, H - 1], outline=bcol, width=bw)

    out = canvas.resize((w, h), Image.Resampling.LANCZOS)
    if out_path is not None:
        p = Path(out_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        out.save(p)
    return out


def make_gutter_inset(
    img: Image.Image | Path | str,
    width: int,
    height: int,
    radius: int = 10,
    border_color: tuple[int, int, int] | tuple[int, int, int, int] | str = (242, 246, 252),
    shadow_offset: tuple[int, int] = (6, 10),
    shadow_blur: int = 14,
    tilt_deg: float = 0.0,
    border_width: int = 3,
    inner_border_color: tuple[int, int, int] | tuple[int, int, int, int] | str | None = (13, 17, 23),
    shadow_alpha: int = 140,
    focal_x: float = 0.5,
    focal_y: float = 0.5,
    zoom: float = 1.0,
    out_path: Path | str | None = None,
) -> Image.Image:
    """Floating drop-shadow detail inset card designed to bridge gutters or overlap panel corners."""
    w, h = max(16, int(round(width))), max(16, int(round(height)))
    scale = 2
    W, H = w * scale, h * scale
    rad = max(0, min(min(W, H) // 2, round(radius * scale)))
    bw = max(0, round(border_width * scale))

    art = _fit_cover(_load_rgba(img), W, H, focal_x=focal_x, focal_y=focal_y, zoom=zoom)

    # Rounded clip mask at 2x
    card_mask = Image.new('L', (W, H), 0)
    ImageDraw.Draw(card_mask).rounded_rectangle([0, 0, W - 1, H - 1], radius=rad, fill=255)

    card = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    card.paste(art, (0, 0))
    card.putalpha(ImageChops.multiply(card.getchannel('A'), card_mask))

    dc = ImageDraw.Draw(card)
    # Crisp outer framing stroke + optional thin inner hairline for contrast on both light/dark pages
    if bw > 0:
        bcol = _parse_rgba(border_color, 255)
        dc.rounded_rectangle([0, 0, W - 1, H - 1], radius=rad, outline=bcol, width=bw)
        if inner_border_color is not None:
            ib = _parse_rgba(inner_border_color, 235)
            inset = bw
            dc.rounded_rectangle(
                [inset, inset, W - 1 - inset, H - 1 - inset],
                radius=max(0, rad - inset),
                outline=ib,
                width=max(1, round(1.2 * scale)),
            )

    if abs(tilt_deg) > 1e-3:
        card = card.rotate(-tilt_deg, resample=Image.Resampling.BICUBIC, expand=True)

    cw, ch = card.size
    ox, oy = round(shadow_offset[0] * scale), round(shadow_offset[1] * scale)
    sblur = max(0, round(shadow_blur * scale))
    pad = sblur * 3 + max(abs(ox), abs(oy)) + 8 * scale
    tw, th = cw + pad * 2, ch + pad * 2

    canvas = Image.new('RGBA', (tw, th), (0, 0, 0, 0))

    # Build diffused drop shadow matching the exact (possibly tilted) card alpha
    if shadow_alpha > 0 and (sblur > 0 or ox != 0 or oy != 0):
        sh_mask = Image.new('L', (tw, th), 0)
        sh_mask.paste(card.getchannel('A'), (pad + ox, pad + oy))
        if sblur > 0:
            sh_mask = sh_mask.filter(ImageFilter.GaussianBlur(sblur))
        sh_layer = Image.new('RGBA', (tw, th), (8, 12, 20, 255))
        s_ratio = max(0, min(255, int(shadow_alpha))) / 255.0
        sh_layer.putalpha(sh_mask.point(lambda v: round(v * s_ratio)))
        canvas = Image.alpha_composite(canvas, sh_layer)

    canvas.alpha_composite(card, (pad, pad))

    # Trim excess transparent margin while keeping soft shadow intact
    tb = canvas.getbbox()
    if tb:
        x0 = max(0, tb[0] - 2 * scale)
        y0 = max(0, tb[1] - 2 * scale)
        x1 = min(tw, tb[2] + 2 * scale)
        y1 = min(th, tb[3] + 2 * scale)
        canvas = canvas.crop((x0, y0, x1, y1))

    final_w = max(1, round(canvas.width / scale))
    final_h = max(1, round(canvas.height / scale))
    out = canvas.resize((final_w, final_h), Image.Resampling.LANCZOS)
    if out_path is not None:
        p = Path(out_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        out.save(p)
    return out


def make_split_contrast(
    img_left: Image.Image | Path | str,
    img_right: Image.Image | Path | str,
    width: int,
    height: int,
    split_ratio: float = 0.5,
    slant: int = 28,
    divider_color: tuple[int, int, int] | tuple[int, int, int, int] | str = (245, 247, 250),
    divider_width: int = 6,
    left_focal: tuple[float, float] = (0.5, 0.42),
    right_focal: tuple[float, float] = (0.5, 0.42),
    left_zoom: float = 1.0,
    right_zoom: float = 1.0,
    border_color: tuple[int, int, int] | tuple[int, int, int, int] | str = (13, 17, 23),
    border_width: int = 4,
    glow: bool = False,
    out_path: Path | str | None = None,
) -> Image.Image:
    """Asymmetric vertical contrasting-mood split panel (two opposing worlds separated by a slanted seam)."""
    w, h = max(24, int(round(width))), max(24, int(round(height)))
    scale = 2
    W, H = w * scale, h * scale
    ratio = max(0.18, min(0.82, float(split_ratio)))
    split_x = W * ratio
    sl = max(-int(W * 0.25), min(int(W * 0.25), int(round(slant * scale))))
    x_top = max(8.0, min(W - 8.0, split_x + sl / 2.0))
    x_bot = max(8.0, min(W - 8.0, split_x - sl / 2.0))

    left_w = max(8, int(math.ceil(max(x_top, x_bot))))
    right_x0 = max(0, int(math.floor(min(x_top, x_bot))))
    right_w = max(8, W - right_x0)

    art_l = _fit_cover(_load_rgba(img_left), left_w, H, focal_x=left_focal[0], focal_y=left_focal[1], zoom=left_zoom)
    art_r = _fit_cover(_load_rgba(img_right), right_w, H, focal_x=right_focal[0], focal_y=right_focal[1], zoom=right_zoom)

    canvas = Image.new('RGBA', (W, H), (10, 12, 18, 255))

    # Left half masked cleanly along slanted cut
    layer_l = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    layer_l.paste(art_l, (0, 0))
    mask_l = Image.new('L', (W, H), 0)
    ImageDraw.Draw(mask_l).polygon([(0, 0), (x_top, 0), (x_bot, H), (0, H)], fill=255)
    layer_l.putalpha(ImageChops.multiply(layer_l.getchannel('A'), mask_l))
    canvas = Image.alpha_composite(canvas, layer_l)

    # Right half masked cleanly along slanted cut
    layer_r = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    layer_r.paste(art_r, (right_x0, 0))
    mask_r = Image.new('L', (W, H), 0)
    ImageDraw.Draw(mask_r).polygon([(x_top, 0), (W, 0), (W, H), (x_bot, H)], fill=255)
    layer_r.putalpha(ImageChops.multiply(layer_r.getchannel('A'), mask_r))
    canvas = Image.alpha_composite(canvas, layer_r)

    # Slanted divider seam with crisp dark flanking edge so light dividers read on bright art
    div_rgba = _parse_rgba(divider_color, 255)
    dw = max(2, round(divider_width * scale))
    p_top = (x_top + (x_top - x_bot) * 0.03, -H * 0.03)
    p_bot = (x_bot - (x_top - x_bot) * 0.03, H * 1.03)

    if glow:
        gl = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(gl).line([p_top, p_bot], fill=(*div_rgba[:3], 180), width=dw + 10 * scale)
        gl = gl.filter(ImageFilter.GaussianBlur(6 * scale))
        canvas = Image.alpha_composite(canvas, gl)

    d = ImageDraw.Draw(canvas)
    d.line([p_top, p_bot], fill=(10, 14, 22, 235), width=dw + 4 * scale)
    d.line([p_top, p_bot], fill=div_rgba, width=dw)

    if border_width and border_width > 0:
        bw = max(1, round(border_width * scale))
        d.rectangle([0, 0, W - 1, H - 1], outline=_parse_rgba(border_color, 255), width=bw)

    out = canvas.resize((w, h), Image.Resampling.LANCZOS)
    if out_path is not None:
        p = Path(out_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        out.save(p)
    return out
