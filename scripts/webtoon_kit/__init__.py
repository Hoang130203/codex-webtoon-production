"""Reusable Manhwa / Webtoon Design System Library (webtoon_kit v2)."""
from .frames import (
    FRAME_PRESETS,
    make_frame,
    make_duo_staggered,
    make_diptych_diagonal,
    make_triple_reaction,
    map_raw_point,
    map_raw_rect,
    detect_four_panels,
)
from .backdrops import (
    AURA_PALETTES,
    make_gradient_strip,
    make_speed_lines,
    make_vignette,
    make_aura_glow,
    make_impact_flash,
    make_screentone_gloom,
    make_motion_streaks,
)
from .balloons import (
    render_manhwa_balloon,
    render_connected_duo,
    render_jagged_shout,
    render_whisper_dashed,
    render_wobbly_nervous,
    render_cloud_thought,
    render_group_chorus,
    render_starburst_monologue,
    render_system_hud,
    render_editorial_tag,
)
from .sfx import render_comic_sfx
from .layouts import SCENE_ARCHETYPES, suggest_archetype
from .cutouts import extract_white_bg_cutout, make_spotlight_backdrop
from .composer import WebtoonPage, render_page_image, auto_oval_size, wrap_manhwa, build_catalog_sheet
from .catalog import build_master_catalog

__all__ = [
    'FRAME_PRESETS', 'SCENE_ARCHETYPES', 'AURA_PALETTES',
    'make_frame', 'make_duo_staggered', 'make_diptych_diagonal', 'make_triple_reaction',
    'map_raw_point', 'map_raw_rect', 'detect_four_panels',
    'make_gradient_strip', 'make_speed_lines', 'make_vignette', 'make_aura_glow',
    'make_impact_flash', 'make_screentone_gloom', 'make_motion_streaks',
    'extract_white_bg_cutout', 'make_spotlight_backdrop',
    'render_manhwa_balloon', 'render_connected_duo', 'render_jagged_shout',
    'render_whisper_dashed', 'render_wobbly_nervous', 'render_cloud_thought',
    'render_group_chorus', 'render_starburst_monologue', 'render_system_hud', 'render_editorial_tag',
    'render_comic_sfx', 'suggest_archetype',
    'WebtoonPage', 'render_page_image', 'auto_oval_size', 'wrap_manhwa', 'build_catalog_sheet', 'build_master_catalog',
]
