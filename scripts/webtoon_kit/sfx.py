"""Border-breaking manhwa comic SFX generator (6 Vietnamese-safe styles)."""
from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT_DIR = Path(__file__).resolve().parent / 'fonts'


def _hex_rgba(code: str, alpha: int = 255) -> tuple[int, int, int, int]:
    c = code.lstrip('#')
    return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), alpha


def render_comic_sfx(
    name: str,
    text: str,
    size: int = 92,
    style: str = 'impact',  # 'impact' | 'neon_dark' | 'ambient' | 'fire_crimson' | 'ice_crystal' | 'vertical_stack'
    angle: float = -12.0,
    out_dir: Path | str = '.',
) -> dict:
    """Render high-res tilted Vietnamese comic SFX PNG (designed to break panel borders)."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    scale = 3

    if style == 'ambient':
        fp = FONT_DIR / 'PatrickHand-Regular.ttf'
        display_text = text
        fill = _hex_rgba('#233444', 240)
        stroke_fill = (255, 255, 255, 245)
        sw = 7 * scale
        glow_col = None
    elif style == 'neon_dark':
        fp = FONT_DIR / 'BarlowCondensed-ExtraBold.ttf'
        display_text = text.upper()
        fill = _hex_rgba('#0B0F17', 255)
        stroke_fill = _hex_rgba('#F4F8FF', 255)
        sw = 7 * scale
        glow_col = _hex_rgba('#7C5CFF', 190)
    elif style == 'fire_crimson':
        fp = FONT_DIR / 'BarlowCondensed-ExtraBold.ttf'
        display_text = text.upper()
        fill = _hex_rgba('#DC2626', 255)
        stroke_fill = (255, 255, 255, 255)
        sw = 9 * scale
        glow_col = _hex_rgba('#F59E0B', 150)
    elif style == 'ice_crystal':
        fp = FONT_DIR / 'BarlowCondensed-ExtraBold.ttf'
        display_text = text.upper()
        fill = _hex_rgba('#0284C7', 255)
        stroke_fill = _hex_rgba('#F0F9FF', 255)
        sw = 8 * scale
        glow_col = _hex_rgba('#38BDF8', 185)
    elif style == 'vertical_stack':
        fp = FONT_DIR / 'BarlowCondensed-ExtraBold.ttf'
        # Stack words/tokens vertically along tall panel margin
        parts = text.upper().split()
        display_text = '\n'.join(parts) if len(parts) > 1 else '\n'.join(list(text.upper()))
        fill = _hex_rgba('#101923', 255)
        stroke_fill = (255, 255, 255, 255)
        sw = 8 * scale
        glow_col = None
        angle = 0.0
    else:  # impact (Ragnarok / V2 bold cutout)
        fp = FONT_DIR / 'BarlowCondensed-ExtraBold.ttf'
        display_text = text.upper()
        fill = _hex_rgba('#101923', 255)
        stroke_fill = (255, 255, 255, 255)
        sw = 9 * scale
        glow_col = None

    font = ImageFont.truetype(str(fp), size * scale)
    pad = 36 * scale
    if '\n' in display_text:
        lines = display_text.split('\n')
        line_boxes = [font.getbbox(ln, stroke_width=sw) for ln in lines]
        max_lw = max(b[2] - b[0] for b in line_boxes)
        line_h = round(size * scale * 1.05)
        tw = max_lw + pad * 2
        th = line_h * len(lines) + pad * 2
        im = Image.new('RGBA', (tw, th), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        for i, (ln, lb) in enumerate(zip(lines, line_boxes)):
            lw = lb[2] - lb[0]
            px = pad + (max_lw - lw) / 2 - lb[0]
            py = pad + i * line_h - lb[1]
            d.text((px + 3 * scale, py + 4 * scale), ln, font=font, fill=(16, 25, 35, 85), stroke_width=sw, stroke_fill=stroke_fill)
            d.text((px, py), ln, font=font, fill=fill, stroke_width=sw, stroke_fill=stroke_fill)
    else:
        bbox = font.getbbox(display_text, stroke_width=sw)
        tw = bbox[2] - bbox[0] + pad * 2
        th = bbox[3] - bbox[1] + pad * 2
        im = Image.new('RGBA', (tw, th), (0, 0, 0, 0))
        pos = (pad - bbox[0], pad - bbox[1])
        if glow_col:
            gl = Image.new('RGBA', (tw, th), (0, 0, 0, 0))
            ImageDraw.Draw(gl).text(pos, display_text, font=font, fill=glow_col, stroke_width=sw + 6 * scale, stroke_fill=glow_col)
            gl = gl.filter(ImageFilter.GaussianBlur(7 * scale))
            im = Image.alpha_composite(im, gl)
        d = ImageDraw.Draw(im)
        if style in ('impact', 'fire_crimson'):
            d.text((pos[0] + 4 * scale, pos[1] + 5 * scale), display_text, font=font,
                   fill=(16, 25, 35, 95), stroke_width=sw, stroke_fill=stroke_fill)
        d.text(pos, display_text, font=font, fill=fill, stroke_width=sw, stroke_fill=stroke_fill)

    if angle:
        im = im.rotate(-angle, resample=Image.Resampling.BICUBIC, expand=True)

    tb = im.getbbox()
    if tb:
        im = im.crop(tb)
    final_w, final_h = max(1, round(im.width / scale)), max(1, round(im.height / scale))
    im = im.resize((final_w, final_h), Image.Resampling.LANCZOS)
    path = out / f'{name}.png'
    im.save(path)
    return {'path': str(path), 'size': [final_w, final_h]}
