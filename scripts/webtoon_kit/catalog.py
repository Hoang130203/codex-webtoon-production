"""2-Page Master Component Specimen Catalog for webtoon_kit v2.6."""
from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw

from .backdrops import (
    AURA_PALETTES,
    make_aura_glow,
    make_bokeh_lights,
    make_glass_shatter,
    make_gradient_strip,
    make_impact_flash,
    make_motion_streaks,
    make_rain_overlay,
    make_screentone_gloom,
    make_snowfall_overlay,
    make_speed_lines,
    make_vignette,
)
from .balloons import (
    render_cloud_thought,
    render_connected_duo,
    render_editorial_tag,
    render_group_chorus,
    render_jagged_shout,
    render_manhwa_balloon,
    render_narration_card,
    render_ominous_dark,
    render_phone_voice,
    render_soft_whisper,
    render_starburst_monologue,
    render_system_hud,
    render_whisper_dashed,
    render_wobbly_nervous,
)
from .composer import WebtoonPage, render_page_image
from .frames import (
    detect_four_panels,
    make_diptych_diagonal,
    make_duo_staggered,
    make_frame,
    make_triple_reaction,
)
from .sfx import render_comic_sfx


def _inset_rect(rect: list[float], px: float = 5.0) -> list[float]:
    """Trim thin drawn outer panel strokes from a detected 4-panel demo strip."""
    x, y, w, h = rect
    return [x + px, y + px, max(10.0, w - 2 * px), max(10.0, h - 2 * px)]


def build_master_catalog(out_dir: Path | str, sample_art: Path | str | None = None) -> tuple[Path, Path]:
    """Render 2-page Master Component Catalog (Page 1: Frames & FX, Page 2: Balloons & SFX)."""
    out = Path(out_dir)
    assets = out / 'catalog-v2-assets'
    assets.mkdir(parents=True, exist_ok=True)

    # Prepare a sample visual art image for panel frame previews
    if sample_art and Path(sample_art).exists():
        art_path = Path(sample_art)
        bounds, sz = detect_four_panels(art_path)
        rect0, rect1, rect2, rect3 = [_inset_rect(b, 6.0) for b in bounds]
    else:
        art_path = assets / 'sample-panel.png'
        im = Image.new('RGB', (887, 1774), '#334155')
        d = ImageDraw.Draw(im)
        for idx, col in enumerate(['#475569', '#334155', '#1E293B', '#64748B']):
            y0 = idx * 444
            d.rectangle([0, y0, 887, y0 + 436], fill=col)
            d.ellipse([280, y0 + 60, 600, y0 + 380], fill='#94A3B8')
        im.save(art_path)
        sz = (887, 1774)
        rect0, rect1, rect2, rect3 = [0, 0, 887, 436], [0, 444, 887, 436], [0, 888, 887, 436], [0, 1332, 887, 436]

    # =========================================================================
    # CATALOG PAGE 1: PANELS, MULTI-SPLITS & ATMOSPHERIC FX
    # =========================================================================
    p1 = WebtoonPage('catalog-p1', width=1240, height=2240, bg_color='#F1F5F9')
    p1.add_text('WEBTOON_KIT V2.6 — CATALOG 1/2: KHUNG TRUYỆN, CHIA KHUNG & HIỆU ỨNG',
                [36, 24, 1168, 52], font_key='title', font_size=40, color='#0D1117')
    p1.add_text('18 FRAME PRESETS · 3 MULTI-PANEL SPLITS · 11 ATMOSPHERIC FX · 5 ELEMENTAL AURAS',
                [36, 78, 1168, 28], font_key='monologue', font_size=21, color='#475569')

    # Row 1: Frame shape showcase (6 key presets on clean white card)
    p1.add_backdrop(122, 560, color='#FFFFFF', z=1)
    p1.add_text('A. CÁC KIỂU KHUNG ĐỘNG (DYNAMIC FRAME SHAPES)', [40, 136, 1160, 32],
                font_key='title', font_size=25, color='#0F172A', align='left', z=10)

    specs_r1 = [
        ('full_bleed', 'FULL BLEED (TRÀN MÉP)', 40, 185, 360, rect0, 0.5),
        ('slant_top_r', 'SLANT TOP R (CẮT XIÊN)', 440, 185, 360, rect1, 0.5),
        ('shard_diag_r', 'SHARD DIAG (MẢNH CHÉM)', 840, 185, 360, rect2, 0.55),
        ('cinema_slit', 'CINEMA SLIT (KHE CẬN)', 40, 445, 360, rect1, 0.5),
        ('hero_tall', 'HERO TALL (ZOOM DỌC)', 440, 405, 340, rect3, 0.50),
    ]
    for preset, lbl, x, y, w, r, fx in specs_r1:
        fr = make_frame(f'c1-{preset}', art_path, sz, r, preset=preset, y=y, x=x, width=w, focal_x=fx)
        p1.add_frame(fr)
        p1.add_text(lbl, [x, y + fr['box'][3] + 8, w, 28], font_key='speech', font_size=20, color='#334155', z=20)

    # Overlapping inset demo (wide panel + inset_overlap_br on top with soft alpha drop shadow!)
    base_f = make_frame('c1-ov-base', art_path, sz, rect0, preset='bordered_wide', y=410, x=840, width=355)
    ov_f = make_frame('c1-ov-top', art_path, sz, rect2, preset='inset_overlap_br',
                      y=478, x=1030, width=160, h_zoom=0.58, focal_x=0.54, knockout_halo=6, z=18)
    p1.add_frame(base_f)
    p1.add_frame(ov_f)
    p1.add_text('INSET OVERLAP (KHUNG LỒNG NỔI)', [840, 646, 360, 28], font_key='speech', font_size=20, color='#334155', z=20)

    # Row 2: Multi-panel splits (Duo Staggered, Diptych Diagonal, Triple Reaction)
    p1.add_backdrop(704, 395, color='#FFFFFF', z=1)
    p1.add_text('B. BỐ CỤC CHIA KHUNG ĐỐI THOẠI & PHẢN ỨNG (MULTI-PANEL SPLITS)', [40, 718, 1160, 32],
                font_key='title', font_size=25, color='#0F172A', align='left', z=10)

    # Mini duo staggered (left third)
    dl = make_frame('c1-duo-l', art_path, sz, rect1, preset='bordered_wide', y=768, x=44, width=164, h_zoom=0.52, focal_x=0.42)
    dr = make_frame('c1-duo-r', art_path, sz, rect2, preset='bordered_wide', y=818, x=224, width=164, h_zoom=0.52, focal_x=0.55)
    p1.add_frame(dl)
    p1.add_frame(dr)
    p1.add_text('DUO STAGGERED (2 CỘT SO LE)', [44, 1054, 344, 28], font_key='speech', font_size=20, color='#334155', z=20)

    # Mini diptych diagonal (middle third) — uses aspect-preserving make_diptych_diagonal!
    dpl, dpr = make_diptych_diagonal(
        'c1-dip-l', 'c1-dip-r',
        art_path, art_path, sz, sz,
        rect2, rect3,
        y=778, height=240,
        left_focal_x=0.52, right_focal_x=0.50,
        x=436, total_width=372,
    )
    p1.add_frame(dpl)
    p1.add_frame(dpr)
    p1.add_text('DIPTYCH DIAGONAL (CẮT CHÉO ĐỐI ĐẦU)', [436, 1054, 372, 28], font_key='speech', font_size=20, color='#334155', z=20)

    # Mini triple reaction (right third)
    for k, (fx, r) in enumerate([(0.50, rect0), (0.50, rect1), (0.54, rect2)]):
        tf = make_frame(f'c1-tri-{k}', art_path, sz, r, preset='bordered_wide', y=778, x=844 + k * 122, width=112, h_zoom=0.44, focal_x=fx)
        p1.add_frame(tf)
    p1.add_text('TRIPLE REACTION (3 KHUNG SỐC)', [844, 1054, 356, 28], font_key='speech', font_size=20, color='#334155', z=20)

    # Row 3: FX Overlays (Gradient, Speed Lines, Motion Streaks, Gloom Bars, Halftone, Impact Flash)
    p1.add_backdrop(1122, 360, color='#FFFFFF', z=1)
    p1.add_text('C. HIỆU ỨNG KHÔNG GIAN & NHỊP HÀNH ĐỘNG (FX OVERLAYS)', [40, 1136, 1160, 32],
                font_key='title', font_size=25, color='#0F172A', align='left', z=10)

    fx_w, fx_h, fx_y = 180, 230, 1185
    fx_specs = [
        ('GRADIENT', make_gradient_strip(assets / 'fx-grad.png', fx_w, fx_h, '#FFFFFF', '#090C12'), '#FFFFFF'),
        ('SPEED LINES', make_speed_lines(assets / 'fx-spd.png', fx_w, fx_h, rays=52, alpha=170), '#F8FAFC'),
        ('MOTION STREAKS', make_motion_streaks(assets / 'fx-mot.png', fx_w, fx_h, angle_deg=-18, color='#38BDF8', alpha=210), '#0F172A'),
        ('GLOOM BARS', make_screentone_gloom(assets / 'fx-gl1.png', fx_w, fx_h, mode='gloom_bars', max_alpha=180), '#F8FAFC'),
        ('HALFTONE', make_screentone_gloom(assets / 'fx-gl2.png', fx_w, fx_h, mode='halftone_top', max_alpha=180), '#F8FAFC'),
        ('IMPACT FLASH', make_impact_flash(assets / 'fx-fl.png', fx_w, color='#FEF08A', stroke_color='#0D1117'), '#1E293B'),
    ]
    for idx, (lbl, fpath, bg) in enumerate(fx_specs):
        x = 36 + idx * 196
        p1.add_backdrop(fx_y, fx_h, color=bg, z=3)
        p1.layers[-1]['box'] = [x, fx_y, fx_w, fx_h]
        p1.add_overlay_image(str(fpath), [x, fx_y + (25 if lbl == 'IMPACT FLASH' else 0), fx_w, fx_w if lbl == 'IMPACT FLASH' else fx_h], z=8)
        p1.add_text(lbl, [x, fx_y + fx_h + 10, fx_w, 28], font_key='speech', font_size=19, color='#334155', z=20)

    # Row 4: 5 Elemental Aura Glows on Dark Void Canvas
    p1.add_backdrop(1506, 340, color='#090C12', z=1)
    p1.add_text('D. HÀO QUANG NGUYÊN TỐ (5 ELEMENTAL AURAS — HÀN KHÍ / LINH KHÍ / HƯ VÔ / ÁNH KIM / SÁT KHÍ)',
                [40, 1524, 1160, 32], font_key='title', font_size=24, color='#F8FAFC', align='left', z=10)
    aura_labels = {
        'ice': 'ICE · HÀN KHÍ',
        'spirit': 'SPIRIT · LINH KHÍ',
        'void': 'VOID · HƯ VÔ',
        'gold': 'GOLD · ÁNH KIM / HUD',
        'danger': 'DANGER · SÁT KHÍ',
    }
    for idx, elem in enumerate(AURA_PALETTES):
        x = 36 + idx * 236
        aw, ah = 220, 210
        ap = make_aura_glow(assets / f'aura-{elem}.png', aw, ah, element=elem, edge='bottom', max_alpha=185, sparkles=28)
        p1.add_backdrop(1574, ah, color='#111827', z=3)
        p1.layers[-1]['box'] = [x, 1574, aw, ah]
        p1.add_overlay_image(str(ap), [x, 1574, aw, ah], z=8)
        p1.add_text(aura_labels[elem], [x, 1794, aw, 28], font_key='speech', font_size=19, color='#CBD5E1', z=20)

    # Row 5: Romance / Melodrama Atmospheric FX (Snowfall, Night Rain, Luxury Bokeh, Glass Shatter)
    p1.add_backdrop(1868, 344, color='#0F172A', z=1)
    p1.add_text('E. HIỆU ỨNG NGÔN TÌNH & TÂM LÝ ĐIỆN ẢNH (SNOWFALL · NIGHT RAIN · BOKEH · GLASS SHATTER)',
                [40, 1884, 1160, 32], font_key='title', font_size=24, color='#F8FAFC', align='left', z=10)
    rom_w, rom_h, rom_y = 274, 215, 1934
    rom_specs = [
        ('SNOWFALL (TUYẾT CHIỀU)', make_snowfall_overlay(assets / 'fx-snow.png', rom_w, rom_h), '#1E293B'),
        ('NIGHT RAIN (MƯA ĐÊM)', make_rain_overlay(assets / 'fx-rain.png', rom_w, rom_h), '#0B1120'),
        ('BOKEH LIGHTS (ĐÈN CHÙM)', make_bokeh_lights(assets / 'fx-bokeh.png', rom_w, rom_h, palette='warm_gold'), '#1C1917'),
        ('GLASS SHATTER (VỠ MỘNG)', make_glass_shatter(assets / 'fx-glass.png', rom_w, rom_h), '#1E293B'),
    ]
    for idx, (lbl, fpath, bg) in enumerate(rom_specs):
        x = 36 + idx * 298
        p1.add_backdrop(rom_y, rom_h, color=bg, z=3)
        p1.layers[-1]['box'] = [x, rom_y, rom_w, rom_h]
        p1.add_overlay_image(str(fpath), [x, rom_y, rom_w, rom_h], z=8)
        p1.add_text(lbl, [x, rom_y + rom_h + 12, rom_w, 28], font_key='speech', font_size=19, color='#E2E8F0', z=20)

    p1_path = out / 'webtoon-kit-catalog-p1.png'
    render_page_image(p1, scale=1.0).save(p1_path)

    # =========================================================================
    # CATALOG PAGE 2: ALL 14 BALLOON RENDERERS & 9 SFX STYLES
    # =========================================================================
    p2 = WebtoonPage('catalog-p2', width=1240, height=2380, bg_color='#F1F5F9')
    p2.add_text('WEBTOON_KIT V2.6 — CATALOG 2/2: 14 KIỂU BÓNG THOẠI & 9 PHONG CÁCH SFX',
                [36, 24, 1168, 52], font_key='title', font_size=40, color='#0D1117')
    p2.add_text('THOẠI THƯỜNG · TƯƠNG PHẢN · HÉT · THÌ THẦM · RUN · ĐIỆN THOẠI · TỰ SỰ · ÁP BỨC · MỜ SƯƠNG · 9 SFX TIẾNG VIỆT',
                [36, 78, 1168, 28], font_key='monologue', font_size=20, color='#475569')

    # Row 1: Classic, Connected Duo, Translucent, Dark
    p2.add_backdrop(122, 415, color='#FFFFFF', z=1)
    p2.add_backdrop(122, 415, color='#CBD5E1', z=2)
    p2.layers[-1]['box'] = [640, 122, 600, 415]

    b1 = render_manhwa_balloon('c2-classic', [32, 165, 250, 150], mouth=[195, 395], style='classic', out_dir=assets)
    p2.add_overlay_image(b1['path'], b1['asset_box'], z=20)
    p2.add_text('CLASSIC OVAL\nĐUÔI NHỌN THẲNG', [54, 190, 206, 100], font_size=26, z=30)

    b2 = render_connected_duo('c2-duo', [315, 145, 230, 120], [360, 258, 250, 130], mouth=[460, 465], style='classic', out_dir=assets)
    p2.add_overlay_image(b2['path'], b2['asset_box'], z=20)
    p2.add_text('CONNECTED DUO', [338, 170, 184, 70], font_size=25, z=30)
    p2.add_text('TÁCH THOẠI DÀI\nNHỊP NHANH HƠN!', [384, 282, 202, 82], font_size=25, z=30)

    b3 = render_manhwa_balloon('c2-trans', [668, 165, 255, 150], mouth=[790, 395], style='translucent', out_dir=assets)
    p2.add_overlay_image(b3['path'], b3['asset_box'], z=20)
    p2.add_text('TRANSLUCENT\nBÁN TRONG SUỐT', [690, 190, 210, 100], font_size=26, z=30)

    b4 = render_manhwa_balloon('c2-dark', [954, 165, 255, 150], mouth=[1070, 395], style='dark', out_dir=assets)
    p2.add_overlay_image(b4['path'], b4['asset_box'], z=20)
    p2.add_text('DARK CONTRAST\nKHÔNG ĐỜI NÀO.', [976, 190, 210, 100], font_size=26, color='#FFFFFF', z=30)

    # Row 2: Jagged Shout, Whisper Dashed, Wobbly Nervous, Cloud Thought
    p2.add_backdrop(560, 445, color='#FFFFFF', z=1)
    p2.add_backdrop(560, 445, color='#5D6470', z=2)
    p2.layers[-1]['box'] = [325, 560, 295, 445]

    b5 = render_jagged_shout('c2-shout', [45, 625, 240, 155], mouth=[180, 885], out_dir=assets)
    p2.add_overlay_image(b5['path'], b5['asset_box'], z=20)
    p2.add_text('JAGGED SHOUT\nHÉT / SỐC!!', [72, 654, 186, 98], font_size=27, z=30)

    b6 = render_whisper_dashed('c2-whisp', [345, 625, 255, 155], mouth=[465, 865], out_dir=assets)
    p2.add_overlay_image(b6['path'], b6['asset_box'], z=20)
    p2.add_text('WHISPER DASHED\nTHÌ THẦM BÍ MẬT...', [372, 654, 200, 98], font_size=25, color='#1E293B', z=30)

    b7 = render_wobbly_nervous('c2-wob', [645, 625, 260, 155], mouth=[775, 865], out_dir=assets)
    p2.add_overlay_image(b7['path'], b7['asset_box'], z=20)
    p2.add_text('WOBBLY NERVOUS\nANH... NÓI THẬT SAO?!', [670, 654, 210, 98], font_size=25, z=30)

    b8 = render_cloud_thought('c2-cloud', [945, 625, 255, 155], head_point=[1065, 885], out_dir=assets)
    p2.add_overlay_image(b8['path'], b8['asset_box'], z=20)
    p2.add_text('CLOUD THOUGHT\nSUY NGHĨ THẦM', [972, 654, 200, 98], font_size=25, color='#334155', z=30)

    # Row 3: Group Chorus, Starburst Monologue (Light & Dark), System HUD, Editorial Tag
    p2.add_backdrop(1028, 395, color='#1E293B', z=1)

    b9 = render_group_chorus('c2-grp', [38, 1082, 285, 148], mouths=[[95, 1320], [265, 1320]], out_dir=assets)
    p2.add_overlay_image(b9['path'], b9['asset_box'], z=20)
    p2.add_text('GROUP CHORUS\nĐỒNG THANH 2-3 ĐUÔI!', [64, 1106, 232, 98], font_size=25, z=30)

    b10 = render_starburst_monologue('c2-star', [375, 1080, 360, 165], out_dir=assets, dark_mode=True)
    p2.add_overlay_image(b10['path'], b10['asset_box'], z=20)
    p2.add_text('STARBURST MONOLOGUE\nĐỘC THOẠI NỘI TÂM!', [405, 1110, 300, 104], font_size=26, color='#F8FAFC', z=30)

    b11 = render_system_hud('c2-hud', [785, 1068, 420, 150], out_dir=assets)
    p2.add_overlay_image(b11['path'], b11['asset_box'], z=20)
    p2.add_text('[ THÔNG BÁO HỆ THỐNG ]\nNHIỆM VỤ MỚI ĐÃ MỞ KHÓA!', [812, 1096, 366, 94], font_size=26, color='#E0F2FE', z=30)

    b12 = render_editorial_tag('c2-tag', [785, 1265, 420, 62], accent_color='#0EA5E9', dark=False, out_dir=assets)
    p2.add_overlay_image(b12['path'], b12['asset_box'], z=20)
    p2.add_text('EDITORIAL TAG · SẢNH CHÍNH · 21:30', [805, 1277, 385, 38],
                font_key='speech', font_size=22, color='#0F172A', align='left', z=30)

    # Row 4: Romance / Melodrama Prestige Balloons (Phone Voice, Narration Cards, Ominous Dark, Soft Whisper)
    p2.add_backdrop(1446, 404, color='#FFFFFF', z=1)
    p2.add_backdrop(1446, 404, color='#1E293B', z=2)
    p2.layers[-1]['box'] = [620, 1446, 620, 404]

    b13 = render_phone_voice('c2-phone', [34, 1490, 255, 148], mouth=[170, 1735], out_dir=assets)
    p2.add_overlay_image(b13['path'], b13['asset_box'], z=20)
    p2.add_text('PHONE VOICE\nTỐI NAY VỀ SỚM.', [58, 1515, 206, 98], font_size=25, z=30)

    b14 = render_narration_card('c2-narr-p', [322, 1486, 270, 130], style='letter_paper', out_dir=assets)
    p2.add_overlay_image(b14['path'], b14['asset_box'], z=20)
    p2.add_text('NARRATION · LETTER\nMười năm gió tuyết...', [338, 1502, 238, 98], font_key='hand', font_size=24, color='#334155', z=30)

    b15 = render_narration_card('c2-narr-d', [322, 1656, 270, 130], style='frosted_dark', out_dir=assets)
    p2.add_overlay_image(b15['path'], b15['asset_box'], z=20)
    p2.add_text('FROSTED DARK\nTỰ SỰ NỘI TÂM', [338, 1672, 238, 98], font_key='monologue', font_size=24, color='#F1F5F9', z=30)

    b16 = render_ominous_dark('c2-omin', [652, 1490, 260, 148], mouth=[790, 1735], out_dir=assets)
    p2.add_overlay_image(b16['path'], b16['asset_box'], z=20)
    p2.add_text('OMINOUS DARK\nEM TRỐN ĐI ĐÂU?', [676, 1514, 212, 100], font_size=25, color='#F8FAFC', z=30)

    b17 = render_soft_whisper('c2-softw', [946, 1490, 260, 148], mouth=[1070, 1720], out_dir=assets)
    p2.add_overlay_image(b17['path'], b17['asset_box'], z=20)
    p2.add_text('Soft Whisper\nĐừng mà...', [970, 1514, 212, 100], font_key='hand', font_size=26, color='#1E293B', z=30)

    # Row 5: All 9 Comic SFX Styles
    p2.add_backdrop(1874, 480, color='#FFFFFF', z=1)
    p2.add_backdrop(1874, 480, color='#090C12', z=2)
    p2.layers[-1]['box'] = [620, 1874, 620, 480]

    p2.add_text('9 PHONG CÁCH SFX PHÁ KHUNG (BORDER-BREAKING VIETNAMESE SFX)', [36, 1890, 570, 32],
                font_key='title', font_size=22, color='#0F172A', align='left', z=10)

    s1 = render_comic_sfx('c2-s1', 'RẮC!!', size=68, style='impact', angle=-12, out_dir=assets)
    p2.add_overlay_image(s1['path'], [28, 1942, s1['size'][0], s1['size'][1]], z=25)
    p2.add_text('IMPACT', [28, 2054, 150, 24], font_size=18, color='#475569', align='left', z=20)

    s2 = render_comic_sfx('c2-s2', 'BỊCH!!', size=66, style='fire_crimson', angle=-10, out_dir=assets)
    p2.add_overlay_image(s2['path'], [205, 1940, s2['size'][0], s2['size'][1]], z=25)
    p2.add_text('FIRE CRIMSON', [205, 2054, 170, 24], font_size=18, color='#DC2626', align='left', z=20)

    s7 = render_comic_sfx('c2-s7', 'CHÁT!!', size=66, style='shatter_sharp', angle=-11, out_dir=assets)
    p2.add_overlay_image(s7['path'], [412, 1940, s7['size'][0], s7['size'][1]], z=25)
    p2.add_text('SHATTER SHARP', [412, 2054, 180, 24], font_size=18, color='#0F172A', align='left', z=20)

    s8 = render_comic_sfx('c2-s8', 'THÌNH THỊCH', size=60, style='heartbeat_crimson', angle=-6, out_dir=assets)
    p2.add_overlay_image(s8['path'], [36, 2116, s8['size'][0], s8['size'][1]], z=25)
    p2.add_text('HEARTBEAT CRIMSON', [36, 2224, 240, 24], font_size=18, color='#991B1B', align='left', z=20)

    s3 = render_comic_sfx('c2-s3', 'lách cách...', size=50, style='ambient', angle=-5, out_dir=assets)
    p2.add_overlay_image(s3['path'], [36, 2258, s3['size'][0], s3['size'][1]], z=25)
    p2.add_text('AMBIENT', [36, 2324, 150, 24], font_size=18, color='#475569', align='left', z=20)

    s9 = render_comic_sfx('c2-s9', 'nấc... xào xạc...', size=46, style='whisper_soft', angle=-4, out_dir=assets)
    p2.add_overlay_image(s9['path'], [310, 2254, s9['size'][0], s9['size'][1]], z=25)
    p2.add_text('WHISPER SOFT', [310, 2324, 180, 24], font_size=18, color='#475569', align='left', z=20)

    s4 = render_comic_sfx('c2-s4', 'XOẸT!!', size=80, style='neon_dark', angle=-11, out_dir=assets)
    p2.add_overlay_image(s4['path'], [655, 1936, s4['size'][0], s4['size'][1]], z=25)
    p2.add_text('NEON DARK (VOID)', [655, 2088, 220, 24], font_size=19, color='#C4B5FD', align='left', z=20)

    s5 = render_comic_sfx('c2-s5', 'LẠNH...', size=74, style='ice_crystal', angle=-8, out_dir=assets)
    p2.add_overlay_image(s5['path'], [655, 2138, s5['size'][0], s5['size'][1]], z=25)
    p2.add_text('ICE CRYSTAL (HÀN KHÍ)', [655, 2280, 260, 24], font_size=19, color='#7DD3FC', align='left', z=20)

    s6 = render_comic_sfx('c2-s6', 'TUÝT!', size=50, style='vertical_stack', angle=0, out_dir=assets)
    p2.add_overlay_image(s6['path'], [1045, 1906, s6['size'][0], s6['size'][1]], z=25)
    p2.add_text('VERTICAL STACK', [965, 2292, 220, 24], font_size=19, color='#E2E8F0', align='center', z=20)

    p2_path = out / 'webtoon-kit-catalog-p2.png'
    render_page_image(p2, scale=1.0).save(p2_path)
    return p1_path, p2_path
