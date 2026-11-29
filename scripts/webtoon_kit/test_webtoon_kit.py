"""Unit tests for webtoon_kit v2 (frames, backdrops, balloons, SFX, layouts, fonts, composer)."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from PIL import Image, ImageFont

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from webtoon_kit import (
    AURA_PALETTES,
    FRAME_PRESETS,
    SCENE_ARCHETYPES,
    WebtoonPage,
    auto_oval_size,
    extract_white_bg_cutout,
    make_aura_glow,
    make_diptych_diagonal,
    make_duo_staggered,
    make_frame,
    make_gradient_strip,
    make_impact_flash,
    make_motion_streaks,
    make_screentone_gloom,
    make_speed_lines,
    make_spotlight_backdrop,
    make_triple_reaction,
    make_vignette,
    map_raw_point,
    map_raw_rect,
    render_cloud_thought,
    render_comic_sfx,
    render_connected_duo,
    render_editorial_tag,
    render_group_chorus,
    render_jagged_shout,
    render_manhwa_balloon,
    render_page_image,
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
        for p in (p_grad, p_spd, p_vig, p_fl, p_gl1, p_gl2, p_mot):
            self.assertTrue(p.exists())
            with Image.open(p) as im:
                self.assertGreater(im.width, 0)
        for elem in AURA_PALETTES:
            pa = make_aura_glow(self.tmp / f'aura-{elem}.png', 220, 160, element=elem)
            self.assertTrue(pa.exists())

    def test_all_10_balloon_renderers(self):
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
        ]
        for r in results:
            p = Path(r['path'])
            self.assertTrue(p.exists())
            self.assertEqual(len(r['asset_box']), 4)
            with Image.open(p) as im:
                self.assertEqual(im.mode, 'RGBA')
                self.assertGreater(im.width, 50)
                self.assertGreater(im.height, 40)

    def test_all_6_sfx_styles(self):
        styles = ['impact', 'neon_dark', 'ambient', 'fire_crimson', 'ice_crystal', 'vertical_stack']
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
        self.assertEqual(len(SCENE_ARCHETYPES), 8)
        self.assertEqual(suggest_archetype(['cutout', 'solo']), 'CHARACTER_SPOTLIGHT_CUTOUT')
        self.assertEqual(suggest_archetype(['cosmic', 'void', 'flashback']), 'AURA_REVEAL_DARK')
        self.assertEqual(suggest_archetype(['sprint', 'impact']), 'ACTION_IMPACT')
        self.assertEqual(suggest_archetype(['whisper', 'trash']), 'WHISPER_CONSPIRACY')
        self.assertEqual(suggest_archetype(['paranoia', 'gag']), 'COMEDY_DEADPAN')
        self.assertEqual(suggest_archetype(['quiet', 'vow']), 'EMOTIONAL_QUIET')
        self.assertEqual(suggest_archetype(['establish']), 'OPENING_ESTABLISH')
        self.assertEqual(suggest_archetype(['banter']), 'DIALOGUE_BANTER')

        wrapped, bw, bh = auto_oval_size('Mi... mi mượn tẩy để làm chi?', target_max_w=300, font_size=34)
        self.assertIn('\n', wrapped)
        self.assertGreaterEqual(bw, 210)
        self.assertGreaterEqual(bh, 145)

        page = WebtoonPage('unit-test', width=1000, height=1200)
        page.add_backdrop(0, 1200, color='#FFFFFF', z=0)
        f1 = make_frame('p1', self.dummy_art, self.img_size, self.rect, preset='full_bleed', y=40)
        f2 = make_frame('p2', self.dummy_art, self.img_size, self.rect, preset='inset_overlap_br', y=360)
        page.add_frame(f1)
        page.add_frame(f2)
        im = render_page_image(page, scale=0.5)
        self.assertEqual(im.size, (500, 600))


if __name__ == '__main__':
    unittest.main(verbosity=2)
