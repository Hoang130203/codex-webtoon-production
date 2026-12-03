"""Unit tests for webtoon_kit v2.8 (frames, backdrops, balloons, SFX, layouts, fonts, composer)."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from PIL import Image, ImageFont

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from webtoon_kit import (
    AURA_PALETTES,
    BOKEH_PALETTES,
    FRAME_PRESETS,
    IMPACT_STYLES,
    PETAL_PALETTES,
    SCENE_ARCHETYPES,
    WebtoonPage,
    auto_oval_size,
    extract_white_bg_cutout,
    full_panel_rect,
    make_anamorphic_flare,
    make_aura_glow,
    make_bokeh_lights,
    make_camera_shake,
    make_chromatic_shock,
    make_diptych_diagonal,
    make_duo_staggered,
    make_eye_clash_duo,
    make_fade_bleed_frame,
    make_fire_embers_overlay,
    make_frame,
    make_glass_shatter,
    make_gradient_strip,
    make_gutter_connector,
    make_gutter_inset,
    make_impact_flash,
    make_impact_frame,
    make_motion_streaks,
    make_petals_overlay,
    make_rain_overlay,
    make_screentone_gloom,
    make_snowfall_overlay,
    make_sonar_ripple,
    make_speed_lines,
    make_split_contrast,
    make_spotlight_backdrop,
    make_triple_reaction,
    make_vignette,
    map_raw_point,
    map_raw_rect,
    render_cloud_thought,
    render_comic_sfx,
    render_connected_duo,
    render_countdown_hud,
    render_curved_sfx,
    render_editorial_tag,
    render_emotion_stamp,
    render_floating_thought,
    render_group_chorus,
    render_jagged_shout,
    render_manhwa_balloon,
    render_margin_aside,
    render_mist_ominous,
    render_narration_card,
    render_ominous_dark,
    render_page_image,
    render_phone_voice,
    render_soft_whisper,
    render_starburst_monologue,
    render_system_hud,
    render_whisper_dashed,
    render_wobbly_nervous,
    suggest_archetype,
    wrap_manhwa,
)
from webtoon_kit.composer import FONTS


VIETNAMESE_PANGRAM = (
    'TIẾT TỰ NHIÊN Ở QUỲNH XUYÊN — Ắ Ằ Ẳ Ẵ Ặ Â Ấ Ầ Ẩ Ẫ Ậ Đ Ê Ế Ề Ể Ễ Ệ '
    'Ô Ố Ồ Ổ Ỗ Ộ Ơ Ớ Ờ Ở Ỡ Ợ Ư Ứ Ừ Ử Ữ Ự Ý Ỳ Ỷ Ỹ Ỵ '
    'ă ằ ẳ ẵ ặ â ấ ầ ẩ ẫ ậ đ ê ế ề ể ễ ệ ô ố ồ ổ ỗ ộ ơ ớ ờ ở ỡ ợ ư ứ ừ ử ữ ự ý ỳ ỷ ỹ ỵ'
)


class TestWebtoonKitV2(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.dummy_art = self.tmp / 'dummy.png'
        Image.new('RGB', (887, 1774), (180, 195, 215)).save(self.dummy_art)
        self.rect = [0, 0, 887, 435]
        self.img_size = (887, 1774)

    def tearDown(self):
        self._tmp.cleanup()

    def test_vietnamese_fonts_have_all_glyphs(self):
        self.assertEqual(len(FONTS), 4)
        for key, path in FONTS.items():
            self.assertTrue(path.exists(), f'Missing font {key}: {path}')
            font = ImageFont.truetype(str(path), 36)
            for ch in VIETNAMESE_PANGRAM:
                if ch in (' ', '—'):
                    continue
                bbox = font.getbbox(ch)
                self.assertIsNotNone(bbox, f'{key} missing bbox for {ch}')
                self.assertGreater(bbox[2] - bbox[0], 0, f'{key} zero-width glyph {ch}')

    def test_all_18_frame_presets_and_splits(self):
        self.assertEqual(len(FRAME_PRESETS), 18)
        for name in FRAME_PRESETS:
            fr = make_frame(f'f-{name}', self.dummy_art, self.img_size, self.rect, preset=name, y=100)
            self.assertEqual(len(fr['box']), 4)
            self.assertGreater(fr['box'][2], 0)
            self.assertGreater(fr['box'][3], 0)
            self.assertEqual(set(fr['corners'].keys()), {'tl', 'tr', 'br', 'bl'})
            # Coordinate round-trip sanity
            pt = map_raw_point(fr, [440, 210])
            rc = map_raw_rect(fr, [300, 100, 120, 140])
            self.assertEqual(len(pt), 2)
            self.assertEqual(len(rc), 4)

        fl, fr = make_duo_staggered('dl', 'dr', self.dummy_art, self.img_size, self.rect, self.rect, y=200)
        self.assertGreater(fr['box'][1], fl['box'][1])

        dl, dr = make_diptych_diagonal('dpl', 'dpr', self.dummy_art, self.dummy_art,
                                       self.img_size, self.img_size, self.rect, self.rect, y=300)
        self.assertEqual(dl['box'][3], dr['box'][3])
        self.assertLess(dl['corners']['br']['x'], 100)
        self.assertGreater(dr['corners']['tl']['x'], 0)

        tri = make_triple_reaction(
            ('t1', 't2', 't3'),
            (self.dummy_art, self.dummy_art, self.dummy_art),
            (self.img_size, self.img_size, self.img_size),
            (self.rect, self.rect, self.rect),
            (0.2, 0.5, 0.8),
            y=400,
        )
        self.assertEqual(len(tri), 3)
        self.assertLess(tri[0]['box'][0], tri[1]['box'][0])
        self.assertLess(tri[1]['box'][0], tri[2]['box'][0])

    def test_all_backdrops_and_fx(self):
        p_grad = make_gradient_strip(self.tmp / 'grad.png', 200, 120, '#FFFFFF', '#090C12')
        p_spd = make_speed_lines(self.tmp / 'spd.png', 240, 160)
        p_vig = make_vignette(self.tmp / 'vig.png', 240, 160)
        p_fl = make_impact_flash(self.tmp / 'flash.png', 180)
        p_gl1 = make_screentone_gloom(self.tmp / 'gl1.png', 240, 160, mode='gloom_bars')
        p_gl2 = make_screentone_gloom(self.tmp / 'gl2.png', 240, 160, mode='halftone_top')
        p_mot = make_motion_streaks(self.tmp / 'mot.png', 240, 160, angle_deg=-15)
        p_snow = make_snowfall_overlay(self.tmp / 'snow.png', 260, 180)
        p_rain = make_rain_overlay(self.tmp / 'rain.png', 260, 180)
        p_glass = make_glass_shatter(self.tmp / 'glass.png', 260, 180)
        for p in (p_grad, p_spd, p_vig, p_fl, p_gl1, p_gl2, p_mot, p_snow, p_rain, p_glass):
            self.assertTrue(p.exists())
            with Image.open(p) as im:
                self.assertGreater(im.width, 0)
        for elem in AURA_PALETTES:
            pa = make_aura_glow(self.tmp / f'aura-{elem}.png', 220, 160, element=elem)
            self.assertTrue(pa.exists())
        for pal in BOKEH_PALETTES:
            pb = make_bokeh_lights(self.tmp / f'bokeh-{pal}.png', 240, 160, palette=pal)
            self.assertTrue(pb.exists())

    def test_all_14_balloon_renderers(self):
        body = [100, 100, 280, 150]
        mouth = [260, 340]
        face = [210, 290, 100, 110]
        results = [
            render_manhwa_balloon('b-classic', body, mouth=mouth, face=face, style='classic', out_dir=self.tmp),
            render_manhwa_balloon('b-trans', body, mouth=mouth, face=face, style='translucent', out_dir=self.tmp),
            render_manhwa_balloon('b-dark', body, mouth=mouth, face=face, style='dark', out_dir=self.tmp),
            render_manhwa_balloon('b-soft', body, mouth=mouth, face=face, style='soft', out_dir=self.tmp),
            render_connected_duo('b-duo', [80, 80, 220, 120], [160, 180, 260, 130], mouth=[300, 380], out_dir=self.tmp),
            render_jagged_shout('b-shout', body, mouth=mouth, face=face, out_dir=self.tmp),
            render_whisper_dashed('b-whisp', body, mouth=mouth, face=face, out_dir=self.tmp),
            render_wobbly_nervous('b-wob', body, mouth=mouth, face=face, out_dir=self.tmp),
            render_cloud_thought('b-cloud', body, head_point=mouth, out_dir=self.tmp),
            render_group_chorus('b-grp', body, mouths=[[160, 340], [340, 340]], out_dir=self.tmp),
            render_starburst_monologue('b-star', body, out_dir=self.tmp, dark_mode=True),
            render_system_hud('b-hud', [100, 100, 500, 140], out_dir=self.tmp),
            render_editorial_tag('b-tag', [40, 40, 340, 56], out_dir=self.tmp),
            render_phone_voice('b-phone', body, mouth=mouth, face=face, out_dir=self.tmp),
            render_narration_card('b-narr-l', [80, 80, 360, 130], style='frosted_light', out_dir=self.tmp),
            render_narration_card('b-narr-d', [80, 80, 360, 130], style='frosted_dark', out_dir=self.tmp),
            render_narration_card('b-narr-p', [80, 80, 360, 130], style='letter_paper', out_dir=self.tmp),
            render_ominous_dark('b-omin', body, mouth=mouth, face=face, out_dir=self.tmp),
            render_soft_whisper('b-softw', body, mouth=mouth, face=face, out_dir=self.tmp),
        ]
        for r in results:
            p = Path(r['path'])
            self.assertTrue(p.exists())
            self.assertEqual(len(r['asset_box']), 4)
            with Image.open(p) as im:
                self.assertEqual(im.mode, 'RGBA')
                self.assertGreater(im.width, 50)
                self.assertGreater(im.height, 40)

    def test_all_9_sfx_styles(self):
        styles = [
            'impact', 'neon_dark', 'ambient', 'fire_crimson', 'ice_crystal',
            'vertical_stack', 'heartbeat_crimson', 'shatter_sharp', 'whisper_soft',
        ]
        for st in styles:
            r = render_comic_sfx(f'sfx-{st}', 'RẮC!!' if st != 'vertical_stack' else 'TUÝT!', style=st, out_dir=self.tmp)
            p = Path(r['path'])
            self.assertTrue(p.exists())
            self.assertGreater(r['size'][0], 10)
            self.assertGreater(r['size'][1], 10)

    def test_cutouts_and_spotlights(self):
        # White canvas with dark outline enclosing an INTERIOR pure white shirt!
        src = self.tmp / 'char-white.png'
        im = Image.new('RGB', (200, 260), (255, 255, 255))
        from PIL import ImageDraw
        d = ImageDraw.Draw(im)
        d.rectangle([50, 40, 150, 220], fill=(255, 255, 255), outline=(25, 30, 40), width=6)
        im.save(src)
        res = extract_white_bg_cutout(
            src, self.tmp / 'cutout.png',
            bottom_fade_ratio=0.15, sticker_halo_px=6, drop_shadow=True,
        )
        with Image.open(res['path']) as out:
            self.assertEqual(out.mode, 'RGBA')
            # Corner pixel (exterior) must be transparent!
            self.assertEqual(out.getpixel((0, 0))[3], 0)
            # Center pixel (interior white shirt!) must stay opaque!
            self.assertGreater(out.getpixel((out.width // 2, out.height // 2))[3], 240)

        for shape in ('vertical_band', 'radial_halo', 'diag_ribbon'):
            sp = make_spotlight_backdrop(self.tmp / f'spot-{shape}.png', 300, 400, shape=shape)
            self.assertTrue(sp.exists())

    def test_archetypes_and_page_composition(self):
        self.assertEqual(len(SCENE_ARCHETYPES), 12)
        for key, spec in SCENE_ARCHETYPES.items():
            self.assertIn('frame_presets', spec, f'{key} missing frame_presets')
            for preset_name in spec['frame_presets']:
                self.assertIn(preset_name, FRAME_PRESETS, f'{key} references unknown preset {preset_name}')

        self.assertEqual(suggest_archetype(['cutout', 'solo']), 'CHARACTER_SPOTLIGHT_CUTOUT')
        self.assertEqual(suggest_archetype(['melodrama', 'obsess']), 'MELODRAMA_TENSION')
        self.assertEqual(suggest_archetype(['cosmic', 'void', 'flashback']), 'AURA_REVEAL_DARK')
        self.assertEqual(suggest_archetype(['sprint', 'impact']), 'ACTION_IMPACT')
        self.assertEqual(suggest_archetype(['whisper', 'eavesdrop']), 'WHISPER_CONSPIRACY')
        self.assertEqual(suggest_archetype(['paranoia', 'gag']), 'COMEDY_DEADPAN')
        self.assertEqual(suggest_archetype(['quiet', 'vow']), 'EMOTIONAL_QUIET')
        self.assertEqual(suggest_archetype(['establish']), 'OPENING_ESTABLISH')
        self.assertEqual(suggest_archetype(['banter']), 'DIALOGUE_BANTER')
        # v2.7 new archetypes
        self.assertEqual(suggest_archetype(['countdown', 'bomb', 'timer']), 'COUNTDOWN_THRILLER')
        self.assertEqual(suggest_archetype(['eye_clash', 'staredown']), 'PSYCHOLOGICAL_CONFRONTATION')
        self.assertEqual(suggest_archetype(['memory', 'nostalgia', 'fade_bleed']), 'MEMORY_FLASHBACK')

        wrapped, bw, bh = auto_oval_size('Anh... anh nói thật lòng hay chỉ đang diễn thôi?', target_max_w=300, font_size=34)
        self.assertIn('\n', wrapped)
        self.assertGreaterEqual(bw, 210)
        self.assertGreaterEqual(bh, 145)

        preserved, _, _ = wrap_manhwa('Dòng một\nDòng hai', max_w=600, font_size=32)
        self.assertEqual(preserved, 'DÒNG MỘT\nDÒNG HAI')

        page = WebtoonPage('unit-test', width=1000, height=1200)
        page.add_backdrop(0, 1200, color='#FFFFFF', z=0)
        f1 = make_frame('p1', self.dummy_art, self.img_size, self.rect, preset='full_bleed', y=40)
        f2 = make_frame('p2', self.dummy_art, self.img_size, self.rect, preset='inset_overlap_br', y=360)
        page.add_frame(f1)
        page.add_frame(f2)
        page.add_text('Thì thầm nhẹ...', [40, 900, 300, 80], font_key='hand', font_size=30)
        page.add_text('Nói to lên!', [400, 900, 300, 80], font_key='speech', font_size=30)
        self.assertEqual(page.layers[-2]['text'], 'Thì thầm nhẹ...')
        self.assertEqual(page.layers[-1]['text'], 'NÓI TO LÊN!')
        im = render_page_image(page, scale=0.5)
        self.assertEqual(im.size, (500, 600))

    def test_balloons_avoid_obstacles_and_export_svg(self):
        body = [25, 60, 420, 220]
        mouth = [700, 260]
        face = [615, 140, 170, 220]
        hand = [465, 175, 85, 220]
        res = render_manhwa_balloon(
            'obs-clear', body, mouth=mouth, face=face, obstacles=[hand],
            out_dir=self.tmp, save_svg=True,
        )
        self.assertEqual(res['collisions'], [])
        tx, ty = res['tip']
        self.assertFalse(hand[0] <= tx <= hand[0] + hand[2] and hand[1] <= ty <= hand[1] + hand[3])
        self.assertFalse(face[0] <= tx <= face[0] + face[2] and face[1] <= ty <= face[1] + face[3])
        svg_path = Path(res['svg_path'])
        self.assertTrue(svg_path.exists())
        self.assertIn('<svg ', svg_path.read_text(encoding='utf-8'))

        # Completely blocking wall overlapping the entire speaker-facing side must raise ValueError.
        wall = [240, 0, 400, 500]
        with self.assertRaises(ValueError):
            render_manhwa_balloon('obs-blocked', body, mouth=mouth, face=face, obstacles=[wall], out_dir=self.tmp)

        res_shout = render_jagged_shout('shout-obs', body, mouth=mouth, face=face, obstacles=[hand], out_dir=self.tmp)
        self.assertEqual(res_shout['collisions'], [])

    def test_diptych_diagonal_preserves_aspect_ratio(self):
        dl, dr = make_diptych_diagonal(
            'dpl', 'dpr', self.dummy_art, self.dummy_art,
            self.img_size, self.img_size, self.rect, self.rect, y=100, height=470,
        )
        for fr in (dl, dr):
            _, _, cw, ch = fr['observed_source_bounds']
            _, _, bw, bh = fr['box']
            self.assertAlmostEqual(bh, 470.0, delta=2.0)
            self.assertAlmostEqual(cw / ch, bw / bh, delta=0.03)

        rect_full, sz_full = full_panel_rect(self.dummy_art)
        self.assertEqual(sz_full, self.img_size)
        self.assertEqual(rect_full, [0.0, 0.0, 887.0, 1774.0])

    def test_inset_overlap_shadow_is_soft_not_solid_black(self):
        page = WebtoonPage('shadow-test', width=1000, height=800, bg_color='#FFFFFF')
        fr = make_frame('ov', self.dummy_art, self.img_size, self.rect, preset='inset_overlap_br', y=120, knockout_halo=8)
        page.add_frame(fr)
        im = render_page_image(page, scale=1.0)
        bx, by, bw, bh = fr['box']
        # Sample right below the white knockout halo where the soft drop shadow falls.
        sx = round(bx + bw / 2)
        sy = round(by + bh + 8 + 4)
        r, g, b = im.getpixel((sx, sy))
        self.assertGreater(r, 150, f'Drop shadow turned solid black: {(r, g, b)}')
        self.assertLess(r, 250, f'Drop shadow missing: {(r, g, b)}')

    def test_starburst_monologue_wide_never_clips_spikes(self):
        res = render_starburst_monologue('wide-star', [100, 100, 640, 200], out_dir=self.tmp, dark_mode=True)
        with Image.open(res['path']) as im:
            w, h = im.size
            for x in range(w):
                self.assertEqual(im.getpixel((x, 0))[3], 0)
                self.assertEqual(im.getpixel((x, h - 1))[3], 0)
            for y in range(h):
                self.assertEqual(im.getpixel((0, y))[3], 0)
                self.assertEqual(im.getpixel((w - 1, y))[3], 0)

    def test_v27_frames(self):
        img_a = Image.new('RGB', (800, 450), (200, 80, 90))
        img_b = Image.new('RGB', (800, 450), (50, 120, 210))

        # 1. make_fade_bleed_frame (solid bg_color + transparent bg_color=None)
        fb_solid = make_fade_bleed_frame(
            img_a, 400, 260, fade_top=0.2, fade_bottom=0.2,
            bg_color=(10, 12, 18), out_path=self.tmp / 'fb_solid.png',
        )
        self.assertEqual(fb_solid.size, (400, 260))
        self.assertTrue((self.tmp / 'fb_solid.png').exists())
        self.assertEqual(fb_solid.getpixel((200, 0))[:3], (10, 12, 18))
        self.assertEqual(fb_solid.getpixel((200, 259))[:3], (10, 12, 18))
        self.assertGreater(fb_solid.getpixel((200, 130))[0], 170)

        fb_trans = make_fade_bleed_frame(self.dummy_art, 320, 200, fade_top=0.25, fade_bottom=0.25, bg_color=None)
        self.assertEqual(fb_trans.mode, 'RGBA')
        self.assertEqual(fb_trans.getpixel((160, 0))[3], 0)
        self.assertEqual(fb_trans.getpixel((160, 199))[3], 0)
        self.assertEqual(fb_trans.getpixel((160, 100))[3], 255)

        # 2. make_eye_clash_duo (glow=True and glow=False)
        ec_glow = make_eye_clash_duo(img_a, img_b, 500, 220, slant=28, divider_color=(230, 45, 65), glow=True)
        self.assertEqual(ec_glow.size, (500, 220))
        self.assertGreater(ec_glow.getpixel((250, 30))[0], 150)  # Top half is reddish img_a
        self.assertGreater(ec_glow.getpixel((250, 190))[2], 150)  # Bottom half is bluish img_b
        ec_flat = make_eye_clash_duo(img_a, img_b, 500, 220, slant=-24, glow=False, out_path=self.tmp / 'ec.png')
        self.assertTrue((self.tmp / 'ec.png').exists())
        self.assertEqual(ec_flat.size, (500, 220))

        # 3. make_gutter_inset (flat + tilted)
        gi = make_gutter_inset(img_a, 240, 150, radius=12, shadow_offset=(6, 10), shadow_blur=12, tilt_deg=-3.0)
        self.assertEqual(gi.mode, 'RGBA')
        self.assertGreater(gi.width, 240)
        self.assertGreater(gi.height, 150)
        self.assertEqual(gi.getpixel((0, 0))[3], 0)

        # 4. make_split_contrast
        sc = make_split_contrast(img_a, img_b, 500, 300, split_ratio=0.45, slant=28, out_path=self.tmp / 'sc.png')
        self.assertTrue((self.tmp / 'sc.png').exists())
        self.assertEqual(sc.size, (500, 300))
        self.assertGreater(sc.getpixel((50, 150))[0], 150)
        self.assertGreater(sc.getpixel((450, 150))[2], 150)

    def test_v27_balloons_stamps_and_hud(self):
        # 1. render_floating_thought
        ft = render_floating_thought(
            'Hắn thực sự đã biết… hay chỉ đang thử mình?',
            font_size=26, max_w=360, out_path=self.tmp / 'ft.png',
        )
        self.assertEqual(ft.mode, 'RGBA')
        self.assertTrue((self.tmp / 'ft.png').exists())
        self.assertGreater(ft.width, 80)
        self.assertGreater(ft.height, 30)

        # 2. render_mist_ominous across tail directions
        for td in ('bottom_left', 'bottom_right', 'top_left', 'right', 'none'):
            mo = render_mist_ominous('CÔ KHÔNG ĐƯỢC PHÉP TRỐN KHỎI TÔI.', tail_dir=td, max_w=280)
            self.assertEqual(mo.mode, 'RGBA')
            self.assertGreater(mo.width, 160)
            self.assertGreater(mo.height, 100)

        # 3. render_emotion_stamp all 5 kinds + invalid guard
        for kind in ('sweat', 'anger', 'gloom', 'shock', 'sparkle'):
            st = render_emotion_stamp(kind, size=72, out_path=self.tmp / f'st-{kind}.png')
            self.assertEqual(st.size, (72, 72))
            self.assertEqual(st.mode, 'RGBA')
            self.assertTrue((self.tmp / f'st-{kind}.png').exists())
            self.assertIsNotNone(st.getbbox())
        with self.assertRaises(ValueError):
            render_emotion_stamp('invalid_kind')

        # 4. render_countdown_hud (with and without Vietnamese label)
        hud1 = render_countdown_hud('07:00', label='CÒN 7 PHÚT', accent_color=(235, 55, 55), out_path=self.tmp / 'hud.png')
        hud2 = render_countdown_hud('00:03', label='', accent_color='#EF4444')
        self.assertEqual(hud1.mode, 'RGBA')
        self.assertTrue((self.tmp / 'hud.png').exists())
        self.assertGreater(hud1.height, hud2.height)

    def test_v27_backdrops_fx_and_curved_sfx(self):
        # 1. make_fire_embers_overlay
        fe = make_fire_embers_overlay(320, 240, density=1.1, seed=71, out_path=self.tmp / 'embers.png')
        self.assertEqual(fe.size, (320, 240))
        self.assertEqual(fe.mode, 'RGBA')
        self.assertIsNotNone(fe.getbbox())

        # 2. make_petals_overlay across all palettes
        for pal in PETAL_PALETTES:
            pt = make_petals_overlay(320, 240, palette=pal, density=1.0, seed=79)
            self.assertEqual(pt.size, (320, 240))
            self.assertEqual(pt.mode, 'RGBA')
            self.assertIsNotNone(pt.getbbox())

        # 3. make_sonar_ripple
        sr = make_sonar_ripple(300, 300, center=(0.5, 0.5), color=(220, 60, 90), rings=4)
        self.assertEqual(sr.size, (300, 300))
        self.assertIsNotNone(sr.getbbox())

        # 4. make_chromatic_shock (radial & directional)
        from PIL import ImageDraw
        stripe_src = Image.new('RGB', (240, 180), (16, 20, 28))
        ImageDraw.Draw(stripe_src).rectangle([15, 20, 45, 160], fill=(240, 240, 240))
        ImageDraw.Draw(stripe_src).rectangle([105, 20, 135, 160], fill=(240, 240, 240))
        cs_rad = make_chromatic_shock(stripe_src, shift_px=6, radial=True)
        cs_lin = make_chromatic_shock(stripe_src, shift_px=5, radial=False)
        self.assertEqual(cs_rad.size, (240, 180))
        self.assertEqual(cs_lin.size, (240, 180))
        # Verify linear split creates R/B separation right next to white bar edge
        px_edge = cs_lin.getpixel((13, 90))
        self.assertNotEqual(px_edge[0], px_edge[2])

        # 5. make_gutter_connector across all 4 styles + invalid guard
        for st in ('rain', 'smoke', 'light_beam', 'embers'):
            gc = make_gutter_connector(300, 180, style=st, seed=83)
            self.assertEqual(gc.size, (300, 180))
            self.assertEqual(gc.mode, 'RGBA')
            self.assertEqual(gc.getpixel((150, 0))[3], 0)
            self.assertEqual(gc.getpixel((150, 179))[3], 0)
        with self.assertRaises(ValueError):
            make_gutter_connector(200, 100, style='invalid_style')

        # 6. render_curved_sfx (convex, concave, straight + Vietnamese accents)
        s_arc = render_curved_sfx('KÉT!!', font_size=68, arc_deg=26, slant_deg=-12, out_path=self.tmp / 'sfx_ket.png')
        s_boom = render_curved_sfx('BÙM!!', font_size=76, arc_deg=22, fill_color='#DC2626', glow_color='#F59E0B', taper_scale=0.2)
        s_tick = render_curved_sfx('TÍCH... TẮC...', font_size=46, arc_deg=-16, slant_deg=4, font_key='hand')
        for s in (s_arc, s_boom, s_tick):
            self.assertEqual(s.mode, 'RGBA')
            self.assertGreater(s.width, 40)
            self.assertGreater(s.height, 25)

        # 7. Verify WebtoonPage seamlessly accepts live PIL.Image overlays & backdrops!
        page = WebtoonPage('v27-live-pil', width=600, height=500, bg_color='#0A0C12')
        page.add_backdrop(0, 180, image_path=make_gutter_connector(600, 180, style='light_beam'), z=2)
        page.add_overlay_image(s_arc, [40, 40, s_arc.width, s_arc.height], z=25)
        out_pg = render_page_image(page, scale=0.5)
        self.assertEqual(out_pg.size, (300, 250))

    def test_v28_cinema_fx_and_margin_aside(self):
        from PIL import ImageDraw

        # Build a realistic high-contrast synthetic test scene (dark bg, mid-tone silhouette, hot sparks)
        scene = Image.new('RGB', (360, 200), (18, 24, 36))
        d = ImageDraw.Draw(scene)
        d.rectangle([0, 120, 360, 200], fill=(42, 48, 62))
        d.ellipse([110, 40, 250, 175], fill=(145, 130, 125), outline=(10, 12, 16), width=5)
        d.ellipse([210, 60, 290, 135], fill=(248, 220, 110))
        d.ellipse([235, 80, 268, 115], fill=(255, 255, 255))

        # 1. make_impact_frame across all 4 styles + custom accent + RGBA preserve + invalid guard
        for st in IMPACT_STYLES:
            imp = make_impact_frame(scene, style=st, threshold=128, contrast=2.2, out_path=self.tmp / f'imp-{st}.png')
            self.assertEqual(imp.size, scene.size)
            self.assertEqual(imp.mode, 'RGB')
            self.assertTrue((self.tmp / f'imp-{st}.png').exists())
            # White peak area must be bright paper-white; deep dark corner must stay near pitch-black ink
            self.assertGreater(sum(imp.getpixel((250, 96))), 650)
            self.assertLess(sum(imp.getpixel((5, 5))), 120)

        # Pure BW must have near-zero channel chroma spread
        imp_bw = make_impact_frame(scene, style='pure_bw')
        r_bw, g_bw, b_bw = imp_bw.getpixel((180, 100))
        self.assertLessEqual(max(r_bw, g_bw, b_bw) - min(r_bw, g_bw, b_bw), 10)

        # RGBA input preserves RGBA mode
        imp_rgba = make_impact_frame(scene.convert('RGBA'), style='gold_clash')
        self.assertEqual(imp_rgba.mode, 'RGBA')
        with self.assertRaises(ValueError):
            make_impact_frame(scene, style='unknown_style')

        # 2. make_camera_shake (horizontal, vertical, diagonal, edge_safe=True never blackens bright borders!)
        bright_border = Image.new('RGB', (280, 160), (210, 220, 235))
        ImageDraw.Draw(bright_border).rectangle([110, 40, 170, 120], fill=(20, 25, 35))
        for ang in (0.0, 90.0, -28.0):
            sh = make_camera_shake(bright_border, angle_deg=ang, strength=12, edge_safe=True, out_path=self.tmp / f'sh-{int(ang)}.png')
            self.assertEqual(sh.size, bright_border.size)
            self.assertEqual(sh.mode, 'RGB')
            # Border pixels must remain bright (zero black edge leak!)
            self.assertGreater(sh.getpixel((0, 0))[0], 190)
            self.assertGreater(sh.getpixel((279, 159))[0], 190)
            # Motion blur must soften/shift edge of the dark center block
            self.assertLess(sh.getpixel((106, 80))[0] if ang == 0.0 else 100, 210)
        sh_zero = make_camera_shake(bright_border, strength=0)
        self.assertEqual(sh_zero.getpixel((140, 80)), (20, 25, 35))

        # 3. make_anamorphic_flare (transparent RGBA, bright hot core + horizontal streak + dark corners)
        fl_blue = make_anamorphic_flare(
            480, 240, center=(0.5, 0.5), color=(90, 195, 255),
            intensity=0.90, streak_len=0.92, thickness=1.0, out_path=self.tmp / 'flare_blue.png',
        )
        fl_amber = make_anamorphic_flare(480, 240, center=(0.3, 0.4), color='#F59E0B', intensity=0.85, streak_len=0.85, thickness=1.2)
        self.assertEqual(fl_blue.size, (480, 240))
        self.assertEqual(fl_blue.mode, 'RGBA')
        self.assertTrue((self.tmp / 'flare_blue.png').exists())
        # Center must be incandescent white-hot high alpha; far vertical corner must be near-transparent
        c_px = fl_blue.getpixel((240, 120))
        self.assertGreater(c_px[3], 220)
        self.assertGreater(min(c_px[:3]), 220)
        # Along horizontal axis away from center should still glow distinctly brighter than off-axis vertically
        h_px = fl_blue.getpixel((140, 120))
        v_px = fl_blue.getpixel((240, 20))
        self.assertGreater(h_px[3], v_px[3] + 30)
        self.assertEqual(fl_amber.mode, 'RGBA')

        # 4. render_margin_aside (light mode, dark mode, right pointer, Vietnamese diacritics)
        ma_light = render_margin_aside(
            'Hắn thật sự xem mình là gối ôm sao trời...',
            font_size=26, tilt_deg=-4.0, max_w=260, dark_mode=False,
            out_path=self.tmp / 'ma_light.png',
        )
        ma_dark = render_margin_aside(
            'Sống sót trước đã, tính sổ sau!',
            font_size=26, tilt_deg=3.5, max_w=240, dark_mode=True, pointer_side='right',
            out_path=self.tmp / 'ma_dark.png',
        )
        ma_none = render_margin_aside('Lại nữa à...', dark_mode=False, pointer_side='none', tilt_deg=0.0)
        for ma in (ma_light, ma_dark, ma_none):
            self.assertEqual(ma.mode, 'RGBA')
            self.assertGreater(ma.width, 60)
            self.assertGreater(ma.height, 30)
            self.assertIsNotNone(ma.getbbox())
        self.assertTrue((self.tmp / 'ma_light.png').exists())
        self.assertTrue((self.tmp / 'ma_dark.png').exists())

        # 5. Live WebtoonPage composition sanity with v2.8 outputs
        page = WebtoonPage('v28-live-pil', width=500, height=320, bg_color='#0A0C12')
        page.add_overlay_image(imp_rgba, [20, 20, 360, 200], z=10)
        page.add_overlay_image(fl_blue, [20, 20, 360, 200], z=15)
        page.add_overlay_image(ma_dark, [220, 180, ma_dark.width, ma_dark.height], z=25)
        pg_out = render_page_image(page, scale=0.5)
        self.assertEqual(pg_out.size, (250, 160))


if __name__ == '__main__':
    unittest.main(verbosity=2)
