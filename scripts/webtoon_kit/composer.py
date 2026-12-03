"""Manhwa page composer & visual component catalog renderer.

Supports:
- Full-bleed edge-to-edge panels (top/bottom borders only) + quadrilateral diagonal `corners`
- Multi-segment atmospheric backdrops (white, dark void, gray, smooth gradients)
- Ragnarok-style ALL-CAPS condensed bold Vietnamese lettering (`BarlowCondensed-Bold`)
- Tight oval wrapping (3-5 words/line), border-straddling bubbles, and border-breaking SFX
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

FONT_DIR = Path(__file__).resolve().parent / 'fonts'

FONTS = {
    'speech': FONT_DIR / 'BarlowCondensed-Bold.ttf',
    'title': FONT_DIR / 'BarlowCondensed-ExtraBold.ttf',
    'monologue': FONT_DIR / 'BarlowCondensed-SemiBold.ttf',
    'hand': FONT_DIR / 'PatrickHand-Regular.ttf',
}


def _hex_rgba(code: str, alpha: int = 255) -> tuple[int, int, int, int]:
    c = code.lstrip('#')
    return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), alpha


def wrap_manhwa(
    text: str,
    max_w: float,
    font_key: str = 'speech',
    font_size: int = 36,
    uppercase: bool | None = None,
) -> tuple[str, float, float]:
    """Wrap Vietnamese dialogue into tight, balanced manhwa lines while preserving explicit `\\n` breaks."""
    use_upper = (font_key != 'hand') if uppercase is None else uppercase
    s = text.upper() if use_upper else text
    font = ImageFont.truetype(str(FONTS[font_key]), font_size)

    all_lines: list[list[str]] = []
    for para in s.split('\n'):
        words = para.split()
        if not words:
            all_lines.append([])
            continue
        lines: list[list[str]] = []
        cur: list[str] = []
        for w in words:
            if cur and font.getlength(' '.join(cur + [w])) > max_w:
                lines.append(cur)
                cur = []
            cur.append(w)
        if cur:
            lines.append(cur)
        # Rebalance orphan short last line within this paragraph.
        if len(lines) > 1:
            while len(lines[-2]) >= 3 and font.getlength(' '.join(lines[-1])) < max_w * 0.44:
                cand = [lines[-2][-1]] + lines[-1]
                if font.getlength(' '.join(cand)) > max_w:
                    break
                lines[-1] = cand
                lines[-2].pop()
        all_lines.extend(lines)

    joined = '\n'.join(' '.join(l) for l in all_lines)
    actual_w = max((font.getlength(' '.join(l)) for l in all_lines), default=0)
    line_h = font_size * 1.18
    actual_h = len(all_lines) * line_h
    return joined, actual_w, actual_h


def auto_oval_size(
    text: str,
    target_max_w: float = 340,
    font_size: int = 36,
    uppercase: bool | None = None,
    font_key: str = 'speech',
):
    """Compute a compact, pleasing round/tall manhwa oval box sized tightly to wrapped text."""
    wrapped, aw, ah = wrap_manhwa(text, target_max_w, font_key=font_key, font_size=font_size, uppercase=uppercase)
    # Oval needs ~1.36x horizontal and ~1.52x vertical breathing room so text sits cleanly inside curve
    bw = max(210, math.ceil(aw * 1.38 + 38))
    bh = max(145, math.ceil(ah * 1.50 + 46))
    # Prevent overly flat wide pancake: enforce reasonable aspect ratio
    if bw > bh * 2.15 and len(wrapped.split('\n')) >= 2:
        wrapped, aw, ah = wrap_manhwa(text, target_max_w * 0.78, font_key=font_key, font_size=font_size, uppercase=uppercase)
        bw = max(210, math.ceil(aw * 1.38 + 38))
        bh = max(145, math.ceil(ah * 1.50 + 46))
    return wrapped, bw, bh


@dataclass
class WebtoonPage:
    page_id: str
    width: int = 1000
    height: int = 3200
    bg_color: str = '#FFFFFF'
    layers: list[dict] = field(default_factory=list)

    def add_backdrop(
        self,
        y: float,
        height: float,
        color: str | None = None,
        image_path: str | Path | Image.Image | None = None,
        z: int = 0,
    ):
        self.layers.append({'kind': 'backdrop', 'box': [0, y, self.width, height], 'color': color, 'src': image_path, 'z': z})

    def add_frame(self, frame: dict):
        self.layers.append({'kind': 'frame', 'frame': frame, 'z': frame.get('z', 10)})

    def add_overlay_image(
        self,
        src: str | Path | Image.Image,
        box: list[float],
        z: int = 20,
        clip_corners: dict | None = None,
    ):
        self.layers.append({'kind': 'image', 'src': src, 'box': box, 'z': z, 'clip_corners': clip_corners})

    def add_text(
        self,
        text: str,
        box: list[float],
        font_key: str = 'speech',
        font_size: int = 36,
        color: str = '#0D1117',
        align: str = 'center',
        uppercase: bool | None = None,
        stroke_width: int = 0,
        stroke_color: str = '#FFFFFF',
        z: int = 30,
    ):
        use_upper = (font_key != 'hand') if uppercase is None else uppercase
        self.layers.append({
            'kind': 'text',
            'text': text.upper() if use_upper else text,
            'box': box,
            'font_key': font_key,
            'font_size': font_size,
            'color': color,
            'align': align,
            'stroke_width': stroke_width,
            'stroke_color': stroke_color,
            'z': z,
        })


def _alpha_paste_clipped(canvas: Image.Image, src: Image.Image, x: int, y: int) -> None:
    """Alpha-composite `src` onto `canvas` at `(x, y)` using only the intersecting sub-box."""
    W, H = canvas.size
    sw, sh = src.size
    dx0 = max(0, x)
    dy0 = max(0, y)
    dx1 = min(W, x + sw)
    dy1 = min(H, y + sh)
    if dx0 >= dx1 or dy0 >= dy1:
        return
    sx0, sy0 = dx0 - x, dy0 - y
    sx1, sy1 = dx1 - x, dy1 - y
    patch = src if (sx0 == 0 and sy0 == 0 and sx1 == sw and sy1 == sh) else src.crop((sx0, sy0, sx1, sy1))
    canvas.alpha_composite(patch, (dx0, dy0))


def _is_default_rect(corners: dict | None) -> bool:
    if not corners:
        return True
    return (
        corners['tl']['x'] == 0 and corners['tl']['y'] == 0
        and corners['tr']['x'] == 100 and corners['tr']['y'] == 0
        and corners['br']['x'] == 100 and corners['br']['y'] == 100
        and corners['bl']['x'] == 0 and corners['bl']['y'] == 100
    )


def _render_knockout_halo(fr: dict, scale: float) -> tuple[Image.Image, int, int]:
    """Render soft alpha-blended drop shadow + crisp white knockout halo following frame corners."""
    bx, by, bw, bh = fr['box']
    ew, eh = max(1, round(bw * scale)), max(1, round(bh * scale))
    hpx = max(1, round(fr['knockout_halo'] * scale))
    sh_dx, sh_dy = round(5 * scale), round(6 * scale)
    blur_r = max(1.0, 4.0 * scale)
    pad = hpx + max(abs(sh_dx), abs(sh_dy)) + math.ceil(blur_r * 3) + 4
    pw, ph = ew + pad * 2, eh + pad * 2
    corners = fr.get('corners')

    halo_mask = Image.new('L', (pw, ph), 0)
    dm = ImageDraw.Draw(halo_mask)
    if _is_default_rect(corners):
        dm.rectangle([pad - hpx, pad - hpx, pad + ew - 1 + hpx, pad + eh - 1 + hpx], fill=255)
    else:
        poly = [(pad + corners[k]['x'] / 100 * (ew - 1), pad + corners[k]['y'] / 100 * (eh - 1))
                for k in ('tl', 'tr', 'br', 'bl')]
        dm.polygon(poly, fill=255)
        dm.line(poly + [poly[0]], fill=255, width=hpx * 2, joint='curve')

    patch = Image.new('RGBA', (pw, ph), (0, 0, 0, 0))
    # Soft semi-transparent drop shadow properly alpha-composited onto page.
    sh_mask = Image.new('L', (pw, ph), 0)
    sh_mask.paste(halo_mask, (sh_dx, sh_dy))
    sh_mask = sh_mask.filter(ImageFilter.GaussianBlur(blur_r))
    sh_layer = Image.new('RGBA', (pw, ph), (13, 17, 23, 255))
    sh_layer.putalpha(sh_mask.point(lambda v: round(v * 72 / 255)))
    patch = Image.alpha_composite(patch, sh_layer)

    white_layer = Image.new('RGBA', (pw, ph), (255, 255, 255, 255))
    white_layer.putalpha(halo_mask)
    patch = Image.alpha_composite(patch, white_layer)
    return patch, round(bx * scale) - pad, round(by * scale) - pad


def _render_frame(frame: dict, scale: float) -> Image.Image:
    bx, by, bw, bh = frame['box']
    ew, eh = max(1, round(bw * scale)), max(1, round(bh * scale))
    with Image.open(frame['art']) as src:
        img = src.convert('RGBA')
    iw, ih = img.size
    ca = frame['crop']
    sx, sy = ca['x'] * iw, ca['y'] * ih
    sw, sh = ca['width'] * iw, ca['height'] * ih
    crop = img.crop((int(sx), int(sy), max(1, int(sx + sw)), max(1, int(sy + sh))))
    crop = crop.resize((ew, eh), Image.Resampling.LANCZOS)

    corners = frame.get('corners') or {
        'tl': {'x': 0, 'y': 0}, 'tr': {'x': 100, 'y': 0},
        'br': {'x': 100, 'y': 100}, 'bl': {'x': 0, 'y': 100},
    }
    poly = [(corners[k]['x'] / 100 * (ew - 1), corners[k]['y'] / 100 * (eh - 1)) for k in ('tl', 'tr', 'br', 'bl')]
    mask = Image.new('L', (ew, eh), 0)
    ImageDraw.Draw(mask).polygon(poly, fill=255)
    out = Image.new('RGBA', (ew, eh), (0, 0, 0, 0))
    out.paste(crop, (0, 0))
    out.putalpha(ImageChops.multiply(out.getchannel('A'), mask))

    bw_px = frame.get('border_width', 3.5)
    if bw_px and bw_px > 0:
        w = max(1, round(bw_px * scale))
        half = w / 2.0
        bpoly = [
            (min(ew - 1 - half, max(half, px)), min(eh - 1 - half, max(half, py)))
            for px, py in poly
        ]
        col = _hex_rgba(frame.get('border_color', '#0D1117'), 255)
        d = ImageDraw.Draw(out)
        sides = frame.get('border_sides', 'all')
        if sides == 'tb':
            # Top & bottom only for full-bleed Ragnarok look!
            d.line([bpoly[0], bpoly[1]], fill=col, width=w)
            d.line([bpoly[3], bpoly[2]], fill=col, width=w)
        else:
            d.line(bpoly + [bpoly[0]], fill=col, width=w, joint='curve')
    return out


def render_page_image(page: WebtoonPage, scale: float = 1.0) -> Image.Image:
    W, H = round(page.width * scale), round(page.height * scale)
    canvas = Image.new('RGBA', (W, H), _hex_rgba(page.bg_color, 255))
    ordered = sorted(page.layers, key=lambda item: item.get('z', 0))

    for item in ordered:
        kind = item['kind']
        if kind == 'backdrop':
            x, y, w, h = [round(v * scale) for v in item['box']]
            src_bg = item.get('src')
            if src_bg is not None:
                if isinstance(src_bg, Image.Image):
                    bg = src_bg.convert('RGBA').resize((max(1, w), max(1, h)), Image.Resampling.LANCZOS)
                else:
                    with Image.open(src_bg) as im:
                        bg = im.convert('RGBA').resize((max(1, w), max(1, h)), Image.Resampling.LANCZOS)
                _alpha_paste_clipped(canvas, bg, x, y)
            elif item.get('color'):
                blk = Image.new('RGBA', (max(1, w), max(1, h)), _hex_rgba(item['color'], 255))
                _alpha_paste_clipped(canvas, blk, x, y)
        elif kind == 'frame':
            fr = item['frame']
            halo = fr.get('knockout_halo', 0)
            if halo and halo > 0:
                patch, px0, py0 = _render_knockout_halo(fr, scale)
                _alpha_paste_clipped(canvas, patch, px0, py0)
            layer = _render_frame(fr, scale)
            _alpha_paste_clipped(canvas, layer, round(fr['box'][0] * scale), round(fr['box'][1] * scale))
        elif kind == 'image':
            x, y, w, h = [round(v * scale) for v in item['box']]
            src_ov = item['src']
            if isinstance(src_ov, Image.Image):
                ov = src_ov.convert('RGBA').resize((max(1, w), max(1, h)), Image.Resampling.LANCZOS)
            else:
                with Image.open(src_ov) as im:
                    ov = im.convert('RGBA').resize((max(1, w), max(1, h)), Image.Resampling.LANCZOS)
            cc = item.get('clip_corners')
            if cc:
                poly = [(cc[k]['x'] / 100 * (ov.width - 1), cc[k]['y'] / 100 * (ov.height - 1)) for k in ('tl', 'tr', 'br', 'bl')]
                cmask = Image.new('L', ov.size, 0)
                ImageDraw.Draw(cmask).polygon(poly, fill=255)
                ov.putalpha(ImageChops.multiply(ov.getchannel('A'), cmask))
            _alpha_paste_clipped(canvas, ov, x, y)
        elif kind == 'text':
            x, y, w, h = [v * scale for v in item['box']]
            font = ImageFont.truetype(str(FONTS[item['font_key']]), round(item['font_size'] * scale))
            lines = item['text'].split('\n')
            line_h = item['font_size'] * 1.18 * scale
            total_h = len(lines) * line_h
            start_y = y + (h - total_h) / 2
            d = ImageDraw.Draw(canvas)
            col = _hex_rgba(item['color'], 255)
            sw = round(item.get('stroke_width', 0) * scale)
            scol = _hex_rgba(item.get('stroke_color', '#FFFFFF'), 255) if sw > 0 else None
            for idx, line in enumerate(lines):
                lw = font.getlength(line)
                if item['align'] == 'left':
                    tx = x
                elif item['align'] == 'right':
                    tx = x + w - lw
                else:
                    tx = x + (w - lw) / 2
                ty = start_y + idx * line_h
                if sw > 0:
                    d.text((tx, ty), line, font=font, fill=col, stroke_width=sw, stroke_fill=scol)
                else:
                    d.text((tx, ty), line, font=font, fill=col)

    return canvas.convert('RGB')


def build_catalog_sheet(out_dir: Path | str) -> Path:
    """Render a visual component specimen sheet showing every preset in webtoon_kit."""
    from .balloons import render_manhwa_balloon, render_connected_duo, render_starburst_monologue, render_system_hud
    from .sfx import render_comic_sfx
    from .backdrops import make_gradient_strip, make_speed_lines

    out = Path(out_dir)
    assets = out / 'catalog-assets'
    assets.mkdir(parents=True, exist_ok=True)

    page = WebtoonPage('webtoon-kit-catalog', width=1200, height=1500, bg_color='#F4F6F8')
    # Header
    page.add_text('WEBTOON_KIT — COMPONENT SPECIMEN CATALOG', [40, 24, 1120, 56], font_key='title', font_size=44, color='#0D1117')
    page.add_text('KHUNG ĐỘNG · BÓNG THOẠI RAGNAROK · ĐỘC THOẠI · SYSTEM HUD · SFX PHÁ KHUNG · NỀN CHUYỂN CẢNH',
                  [40, 82, 1120, 30], font_key='monologue', font_size=22, color='#52606D')

    # Section 1: Balloons (light side + dark side)
    page.add_backdrop(135, 430, color='#FFFFFF', z=1)
    page.add_backdrop(135, 430, color='#0B0F15', z=2)
    # Split backdrop: left 780 white, right 420 dark
    page.layers[-1]['box'] = [780, 135, 420, 430]

    b1 = render_manhwa_balloon('cat-classic', [40, 170, 310, 175], mouth=[230, 415], style='classic', out_dir=assets)
    page.add_overlay_image(b1['path'], b1['asset_box'], z=20)
    page.add_text('BÓNG OVAL CLASSIC\nĐUÔI NHỌN THẲNG!', [70, 195, 250, 125], font_size=30, z=30)

    b2 = render_connected_duo('cat-duo', [390, 160, 260, 140], [450, 285, 290, 150], mouth=[520, 505], style='classic', out_dir=assets)
    page.add_overlay_image(b2['path'], b2['asset_box'], z=20)
    page.add_text('TÁCH THOẠI DÀI', [415, 185, 210, 90], font_size=28, z=30)
    page.add_text('THÀNH 2 BÓNG NỐI\nNHỊP NHANH HƠN!', [475, 310, 240, 100], font_size=28, z=30)

    b3 = render_manhwa_balloon('cat-dark', [820, 175, 340, 180], mouth=[930, 425], style='dark', out_dir=assets)
    # Give dark bubble a subtle white border preview frame by putting it over a light strip
    page.add_backdrop(155, 390, color='#CBD5E1', z=3)
    page.layers[-1]['box'] = [795, 155, 385, 390]
    page.add_overlay_image(b3['path'], b3['asset_box'], z=20)
    page.add_text('BÓNG NỀN ĐEN\nCHỮ TRẮNG TƯƠNG PHẢN!', [850, 200, 280, 130], font_size=30, color='#FFFFFF', z=30)

    # Section 2: Monologues & System HUD
    page.add_backdrop(590, 350, color='#6B7280', z=1)
    sb = render_starburst_monologue('cat-star', [60, 650, 460, 210], out_dir=assets, dark_mode=False)
    page.add_overlay_image(sb['path'], sb['asset_box'], z=20)
    page.add_text('ĐỘC THOẠI NỘI TÂM\nKIỂU TIA GAI MANHWA\n(BỎ HỘP CHỮ NHẬT!)', [110, 680, 360, 150], font_key='monologue', font_size=30, z=30)

    hud = render_system_hud('cat-hud', [610, 655, 530, 200], out_dir=assets)
    page.add_overlay_image(hud['path'], hud['asset_box'], z=20)
    page.add_text('[ THÔNG BÁO HỆ THỐNG ]\nNHIỆM VỤ MỚI ĐÃ ĐƯỢC KÍCH HOẠT!', [640, 685, 470, 140], font_key='speech', font_size=30, color='#E0F2FE', z=30)

    # Section 3: Comic SFX & Atmospheric Overlays
    grad = make_gradient_strip(assets / 'cat-grad.png', 560, 480, '#FFFFFF', '#0B0F17')
    page.add_backdrop(970, 480, image_path=str(grad), z=1)
    page.layers[-1]['box'] = [20, 970, 560, 480]
    page.add_text('GRADIENT CHUYỂN CẢNH\nTRẮNG - HƯ VÔ ĐEN', [60, 1180, 480, 90], font_key='title', font_size=30, color='#FFFFFF', z=15)

    spd = make_speed_lines(assets / 'cat-speed.png', 580, 480, focal_xy=(0.5, 0.5), color='#0D121A', alpha=150)
    page.add_backdrop(970, 480, color='#FFFFFF', z=1)
    page.layers[-1]['box'] = [600, 970, 580, 480]
    page.add_overlay_image(str(spd), [600, 970, 580, 480], z=5)

    s1 = render_comic_sfx('cat-sfx1', 'KÉT!', size=86, style='impact', angle=-14, out_dir=assets)
    page.add_overlay_image(s1['path'], [650, 1020, s1['size'][0], s1['size'][1]], z=25)
    s2 = render_comic_sfx('cat-sfx2', 'RẮC!!', size=80, style='neon_dark', angle=9, out_dir=assets)
    page.add_overlay_image(s2['path'], [870, 1150, s2['size'][0], s2['size'][1]], z=25)
    s3 = render_comic_sfx('cat-sfx3', 'lách cách...', size=56, style='ambient', angle=-6, out_dir=assets)
    page.add_overlay_image(s3['path'], [660, 1300, s3['size'][0], s3['size'][1]], z=25)

    out_path = out / 'webtoon-kit-catalog.png'
    render_page_image(page, scale=1.0).save(out_path)
    return out_path
