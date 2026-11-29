"""Dynamic manhwa panel frame presets, focal re-cropping, diagonal cuts, and multi-panel splits."""
from __future__ import annotations

from pathlib import Path
from PIL import Image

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


def _subcrop(panel_rect, h_zoom=1.0, v_zoom=1.0, focal_x=0.5, focal_y=0.5):
    px, py, pw, ph = panel_rect
    cw = pw * max(0.30, min(1.0, h_zoom))
    ch = ph * max(0.30, min(1.0, v_zoom))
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
):
    """Two rival face-off panels split by a sharp diagonal seam (1000px full width)."""
    # Left polygon: x=0..565 top, x=0..435 bottom -> diagonal slash!
    # Right polygon: x=595..1000 top, x=465..1000 bottom (30px crisp white diagonal gap!)
    f_l = make_frame(
        left_id, art_path_l, img_size_l, rect_l,
        preset='bordered_wide', y=y, x=0, width=575,
        h_zoom=0.58, focal_x=left_focal_x, border_width=4.0, border_sides='all',
        border_color=border_color,
        corners={'tl': {'x': 0, 'y': 0}, 'tr': {'x': 100, 'y': 0}, 'br': {'x': 76, 'y': 100}, 'bl': {'x': 0, 'y': 100}},
    )
    f_l['box'][3] = height
    f_r = make_frame(
        right_id, art_path_r, img_size_r, rect_r,
        preset='bordered_wide', y=y, x=450, width=550,
        h_zoom=0.58, focal_x=right_focal_x, border_width=4.0, border_sides='all',
        border_color=border_color,
        corners={'tl': {'x': 27, 'y': 0}, 'tr': {'x': 100, 'y': 0}, 'br': {'x': 100, 'y': 100}, 'bl': {'x': 0, 'y': 100}},
    )
    f_r['box'][3] = height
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
