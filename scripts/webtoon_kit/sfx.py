"""Border-breaking manhwa comic SFX generator (9 styles + v2.7 curved motion-trajectory SFX)."""
from __future__ import annotations

import math
import unicodedata
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT_DIR = Path(__file__).resolve().parent / 'fonts'

_SFX_FONTS = {
    'title': FONT_DIR / 'BarlowCondensed-ExtraBold.ttf',
    'speech': FONT_DIR / 'BarlowCondensed-Bold.ttf',
    'monologue': FONT_DIR / 'BarlowCondensed-SemiBold.ttf',
    'hand': FONT_DIR / 'PatrickHand-Regular.ttf',
}


def _hex_rgba(code: str, alpha: int = 255) -> tuple[int, int, int, int]:
    c = code.lstrip('#')
    return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), alpha


def render_comic_sfx(
    name: str,
    text: str,
    size: int = 92,
    style: str = 'impact',  # 'impact' | 'neon_dark' | 'ambient' | 'fire_crimson' | 'ice_crystal' | 'vertical_stack' | 'heartbeat_crimson' | 'shatter_sharp' | 'whisper_soft'
    angle: float = -12.0,
    out_dir: Path | str = '.',
) -> dict:
    """Render high-res tilted Vietnamese comic SFX PNG (designed to break panel borders)."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    scale = 3

    shadow_rgba = (16, 25, 35, 95)
    if style == 'ambient':
        fp = FONT_DIR / 'PatrickHand-Regular.ttf'
        display_text = text
        fill = _hex_rgba('#233444', 240)
        stroke_fill = (255, 255, 255, 245)
        sw = 7 * scale
        glow_col = None
    elif style == 'whisper_soft':
        fp = FONT_DIR / 'PatrickHand-Regular.ttf'
        display_text = text
        fill = _hex_rgba('#475569', 210)
        stroke_fill = (255, 255, 255, 215)
        sw = 5 * scale
        glow_col = _hex_rgba('#CBD5E1', 110)
    elif style == 'heartbeat_crimson':
        fp = FONT_DIR / 'BarlowCondensed-ExtraBold.ttf'
        display_text = text.upper()
        fill = _hex_rgba('#991B1B', 255)
        stroke_fill = (255, 255, 255, 250)
        sw = 6 * scale
        glow_col = _hex_rgba('#DC2626', 165)
    elif style == 'shatter_sharp':
        fp = FONT_DIR / 'BarlowCondensed-ExtraBold.ttf'
        display_text = text.upper()
        fill = _hex_rgba('#090C12', 255)
        stroke_fill = (255, 255, 255, 255)
        sw = 7 * scale
        glow_col = None
        shadow_rgba = (220, 38, 38, 215)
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
        line_heights = [b[3] - b[1] for b in line_boxes]
        # Dynamic spacing per glyph bbox keeps stacked Vietnamese diacritics (Ý, Ế, Ặ, Ự) completely separate.
        v_gap = round(size * scale * 0.14)
        total_h = sum(line_heights) + v_gap * max(0, len(lines) - 1)
        tw = max_lw + pad * 2
        th = total_h + pad * 2
        im = Image.new('RGBA', (tw, th), (0, 0, 0, 0))
        sh = Image.new('RGBA', (tw, th), (0, 0, 0, 0))
        d_sh = ImageDraw.Draw(sh)
        fg = Image.new('RGBA', (tw, th), (0, 0, 0, 0))
        d_fg = ImageDraw.Draw(fg)
        cur_y = pad
        for ln, lb, lh in zip(lines, line_boxes, line_heights):
            lw = lb[2] - lb[0]
            px = pad + (max_lw - lw) / 2 - lb[0]
            py = cur_y - lb[1]
            d_sh.text((px + 4 * scale, py + 5 * scale), ln, font=font, fill=shadow_rgba, stroke_width=sw, stroke_fill=shadow_rgba)
            d_fg.text((px, py), ln, font=font, fill=fill, stroke_width=sw, stroke_fill=stroke_fill)
            cur_y += lh + v_gap
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(1.5 * scale)))
        im = Image.alpha_composite(im, fg)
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
        if style in ('impact', 'fire_crimson', 'shatter_sharp'):
            sh = Image.new('RGBA', (tw, th), (0, 0, 0, 0))
            dx, dy = (6 * scale, 5 * scale) if style == 'shatter_sharp' else (4 * scale, 5 * scale)
            ImageDraw.Draw(sh).text(
                (pos[0] + dx, pos[1] + dy),
                display_text,
                font=font,
                fill=shadow_rgba,
                stroke_width=sw,
                stroke_fill=shadow_rgba,
            )
            im = Image.alpha_composite(im, sh if style == 'shatter_sharp' else sh.filter(ImageFilter.GaussianBlur(1.8 * scale)))
        fg = Image.new('RGBA', (tw, th), (0, 0, 0, 0))
        ImageDraw.Draw(fg).text(pos, display_text, font=font, fill=fill, stroke_width=sw, stroke_fill=stroke_fill)
        im = Image.alpha_composite(im, fg)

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


# ==============================================================================
# webtoon_kit v2.7 — Curved Motion-Trajectory Vietnamese SFX
# ==============================================================================

def _parse_sfx_rgba(
    color: tuple[int, int, int] | tuple[int, int, int, int] | str,
    default_alpha: int = 255,
) -> tuple[int, int, int, int]:
    if isinstance(color, str):
        return _hex_rgba(color, default_alpha)
    if len(color) == 4:
        return int(color[0]), int(color[1]), int(color[2]), int(color[3])
    return int(color[0]), int(color[1]), int(color[2]), default_alpha


def _split_graphemes(text: str) -> list[str]:
    """Split NFC-normalized Vietnamese text into atomic grapheme clusters so diacritics never detach."""
    nfc = unicodedata.normalize('NFC', text)
    clusters: list[str] = []
    for ch in nfc:
        if clusters and unicodedata.combining(ch):
            clusters[-1] += ch
        else:
            clusters.append(ch)
    return clusters


def render_curved_sfx(
    text: str,
    font_size: int = 72,
    arc_deg: float = 24.0,
    slant_deg: float = -10.0,
    outline_color: tuple[int, int, int] | tuple[int, int, int, int] | str = (255, 255, 255),
    fill_color: tuple[int, int, int] | tuple[int, int, int, int] | str = (18, 22, 32),
    shadow: bool = True,
    shadow_color: tuple[int, int, int, int] | str = (10, 14, 22, 165),
    glow_color: tuple[int, int, int] | tuple[int, int, int, int] | str | None = None,
    stroke_width: int = 7,
    font_key: str = 'title',
    uppercase: bool | None = None,
    letter_spacing: float = 1.06,
    taper_scale: float = 0.0,
    italic_shear: float = -0.10,
    out_path: Path | str | None = None,
) -> Image.Image:
    """Dynamic arched & tilted brush-style Vietnamese SFX following movement trajectories.

    - `arc_deg > 0`: convex upward arch (drifting tires `KÉT!!`, shockwave `BÙM!!`).
    - `arc_deg < 0`: concave downward swoop (blade arc, ticking `TÍCH... TẮC...`).
    - `taper_scale`: `> 0` grows left-to-right (approaching impact), `< 0` shrinks (fading echo).
    - Separate shadow -> glow -> outline -> fill passes ensure adjacent outlines never cut into letter fills!
    """
    use_upper = (font_key != 'hand') if uppercase is None else uppercase
    disp = text.upper() if use_upper else text
    clusters = _split_graphemes(disp)
    if not clusters:
        out = Image.new('RGBA', (8, 8), (0, 0, 0, 0))
        if out_path is not None:
            out.save(Path(out_path))
        return out

    scale = 3
    fp = _SFX_FONTS.get(font_key, _SFX_FONTS['title'])
    base_fs = max(14, int(round(font_size))) * scale
    sw = max(1, int(round(stroke_width))) * scale

    fill_rgba = _parse_sfx_rgba(fill_color, 255)
    out_rgba = _parse_sfx_rgba(outline_color, 255)
    sh_rgba = _parse_sfx_rgba(shadow_color, 165)
    gl_rgba = _parse_sfx_rgba(glow_color, 185) if glow_color is not None else None

    # Pre-measure each grapheme with optional progressive taper scaling
    n = len(clusters)
    fonts: list[ImageFont.FreeTypeFont] = []
    advances: list[float] = []
    for i, g in enumerate(clusters):
        t = (i / max(1, n - 1)) - 0.5 if n > 1 else 0.0  # -0.5 .. +0.5
        sc = max(0.55, 1.0 + float(taper_scale) * t)
        f_i = ImageFont.truetype(str(fp), max(12, round(base_fs * sc)))
        fonts.append(f_i)
        adv = max(base_fs * 0.22, f_i.getlength(g)) * float(letter_spacing)
        advances.append(adv)

    total_len = sum(advances)
    # Compute canvas generous enough to hold full arch + stroke + glow + shadow
    arc_abs = min(150.0, abs(float(arc_deg)))
    arch_sag = (total_len * math.tan(math.radians(arc_abs) * 0.25) * 0.6) if arc_abs >= 1.0 else 0.0
    pad = round(base_fs * 1.45 + sw * 3.0)
    CW = max(64, int(math.ceil(total_len + pad * 2)))
    CH = max(64, int(math.ceil(base_fs * 2.2 + arch_sag * 2.0 + pad * 2)))
    cx = CW / 2.0
    cy = CH / 2.0 - (arch_sag * 0.35 if arc_deg >= 0 else -arch_sag * 0.35)

    shadow_l = Image.new('RGBA', (CW, CH), (0, 0, 0, 0))
    glow_l = Image.new('RGBA', (CW, CH), (0, 0, 0, 0))
    outline_l = Image.new('RGBA', (CW, CH), (0, 0, 0, 0))
    fill_l = Image.new('RGBA', (CW, CH), (0, 0, 0, 0))

    # Reference vertical anchor so all characters share one smooth baseline (including Vietnamese accents!)
    ref_font = ImageFont.truetype(str(fp), base_fs)
    ref_top = ref_font.getbbox('ẤỆỘỰgỵ')[1]
    ref_bot = ref_font.getbbox('ẤỆỘỰgỵ')[3]
    ref_mid_y = (ref_top + ref_bot) * 0.5

    def _render_glyph_patch(
        ch: str,
        fnt: ImageFont.FreeTypeFont,
        col: tuple[int, int, int, int],
        st_w: int,
        st_col: tuple[int, int, int, int] | None,
        rot_deg: float,
    ) -> Image.Image:
        b = fnt.getbbox(ch, stroke_width=st_w)
        gw = max(8, b[2] - b[0])
        gh = max(8, b[3] - b[1])
        # Build centered patch relative to baseline midpoint so accents don't shift vertical alignment
        g_pad = max(st_w + 18, round(base_fs * 0.55))
        pw = gw + g_pad * 2
        ph = max(gh, ref_bot - ref_top) + g_pad * 2
        patch = Image.new('RGBA', (pw, ph), (0, 0, 0, 0))
        d = ImageDraw.Draw(patch)
        tx = (pw - (b[2] - b[0])) / 2.0 - b[0]
        ty = ph / 2.0 - ref_mid_y
        if st_w > 0 and st_col is not None:
            d.text((tx, ty), ch, font=fnt, fill=col, stroke_width=st_w, stroke_fill=st_col)
        else:
            d.text((tx, ty), ch, font=fnt, fill=col)

        if abs(italic_shear) > 1e-3:
            sh = float(italic_shear)
            patch = patch.transform(
                patch.size,
                Image.Transform.AFFINE,
                (1.0, sh, -sh * ph * 0.5, 0.0, 1.0, 0.0),
                resample=Image.Resampling.BICUBIC,
            )
        if abs(rot_deg) > 1e-3:
            patch = patch.rotate(rot_deg, resample=Image.Resampling.BICUBIC, expand=True)
        return patch

    def _paste_center(dst: Image.Image, patch: Image.Image, px: float, py: float) -> None:
        x0 = round(px - patch.width / 2.0)
        y0 = round(py - patch.height / 2.0)
        # Safe clipped alpha composite
        dx0, dy0 = max(0, x0), max(0, y0)
        dx1, dy1 = min(dst.width, x0 + patch.width), min(dst.height, y0 + patch.height)
        if dx0 >= dx1 or dy0 >= dy1:
            return
        sub = patch.crop((dx0 - x0, dy0 - y0, dx1 - x0, dy1 - y0))
        dst.alpha_composite(sub, (dx0, dy0))

    R = (total_len / math.radians(arc_abs)) if arc_abs >= 1.0 else 0.0
    cur_s = -total_len / 2.0
    sh_dx, sh_dy = 5.0 * scale, 6.0 * scale

    for ch, fnt, adv in zip(clusters, fonts, advances):
        s_mid = cur_s + adv * 0.5
        cur_s += adv
        if ch.isspace():
            continue

        if arc_abs >= 1.0:
            theta = s_mid / R
            if arc_deg > 0:
                gx = cx + R * math.sin(theta)
                gy = cy + R * (1.0 - math.cos(theta))
                rot_pil = -math.degrees(theta)
            else:
                gx = cx + R * math.sin(theta)
                gy = cy - R * (1.0 - math.cos(theta))
                rot_pil = math.degrees(theta)
        else:
            gx = cx + s_mid
            gy = cy
            rot_pil = 0.0

        if shadow:
            p_sh = _render_glyph_patch(ch, fnt, sh_rgba, sw, sh_rgba, rot_pil)
            _paste_center(shadow_l, p_sh, gx + sh_dx, gy + sh_dy)
        if gl_rgba is not None:
            p_gl = _render_glyph_patch(ch, fnt, gl_rgba, sw + 5 * scale, gl_rgba, rot_pil)
            _paste_center(glow_l, p_gl, gx, gy)

        p_out = _render_glyph_patch(ch, fnt, out_rgba, sw, out_rgba, rot_pil)
        _paste_center(outline_l, p_out, gx, gy)

        p_fill = _render_glyph_patch(ch, fnt, fill_rgba, 0, None, rot_pil)
        _paste_center(fill_l, p_fill, gx, gy)

    im = Image.new('RGBA', (CW, CH), (0, 0, 0, 0))
    if shadow:
        im = Image.alpha_composite(im, shadow_l.filter(ImageFilter.GaussianBlur(2.0 * scale)))
    if gl_rgba is not None:
        im = Image.alpha_composite(im, glow_l.filter(ImageFilter.GaussianBlur(6.5 * scale)))
    im = Image.alpha_composite(im, outline_l)
    im = Image.alpha_composite(im, fill_l)

    if abs(slant_deg) > 1e-3:
        im = im.rotate(-float(slant_deg), resample=Image.Resampling.BICUBIC, expand=True)

    tb = im.getbbox()
    if tb:
        margin = 4 * scale
        im = im.crop((
            max(0, tb[0] - margin),
            max(0, tb[1] - margin),
            min(im.width, tb[2] + margin),
            min(im.height, tb[3] + margin),
        ))

    fw, fh = max(1, round(im.width / scale)), max(1, round(im.height / scale))
    out = im.resize((fw, fh), Image.Resampling.LANCZOS)
    if out_path is not None:
        p = Path(out_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        out.save(p)
    return out
