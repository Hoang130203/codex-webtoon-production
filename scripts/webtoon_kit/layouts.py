"""Scene-driven manhwa page composition archetypes & directing metadata."""
from __future__ import annotations

SCENE_ARCHETYPES = {
    'OPENING_ESTABLISH': {
        'use_when': 'Chapter openers, entering a new location, establishing mood & geography.',
        'backdrop': '#FFFFFF',
        'gutters_px': (130, 240),
        'frame_sequence': ['full_bleed', 'cinema_slit', 'slant_top_r', 'hero_tall'],
        'bubble_styles': ['classic', 'connected_duo'],
        'sfx_styles': ['ambient', 'impact'],
        'camera_grammar': 'ELS wide -> sensory ECU insert (fan/watch/shoes) -> 3/4 medium -> low/eye-level hero reveal.',
        'art_direction': 'Crisp uniform ink weight, warm sunlit cel shading, generous negative space at top edge for straddling bubbles.',
    },
    'DIALOGUE_BANTER': {
        'use_when': 'Two-person rapid exchange, verbal sparring, teasing, tutoring confrontation.',
        'backdrop': '#FFFFFF',
        'gutters_px': (150, 230),
        'frame_sequence': ['full_bleed', 'duo_staggered', 'full_bleed', 'bordered_wide'],
        'bubble_styles': ['classic', 'translucent', 'dark'],
        'sfx_styles': ['ambient'],
        'camera_grammar': 'Two-shot establish -> staggered OTS/close-up duo -> reaction close-up -> quiet wide cool-down.',
        'art_direction': 'Soft expressive contours, clear eye-line continuity (180-deg rule), contrasting dark bubble for deadpan one-liners.',
    },
    'COMEDY_DEADPAN': {
        'use_when': 'Absurd cultivation flexes in class, paranoia gags (Han Dat), Kiet losing money, Hao Phong coughing.',
        'backdrop': '#FFFFFF',
        'gutters_px': (95, 190),
        'frame_sequence': ['bordered_wide', 'inset_overlap_br', 'triple_reaction', 'cinema_slit'],
        'bubble_styles': ['wobbly_nervous', 'classic', 'system_hud', 'cloud_thought'],
        'sfx_styles': ['impact', 'ambient'],
        'fx_overlays': ['screentone_gloom', 'impact_flash'],
        'camera_grammar': 'Serious heroic low-angle setup -> abrupt compressed micro-panel / deadpan wide punchline -> gloom-lined reaction.',
        'art_direction': 'Drop background saturation or wash into halftone gloom during punchline; exaggerate brow/hand gesture silhouettes.',
    },
    'ACTION_IMPACT': {
        'use_when': 'Physical strikes, Hoang Nam desk handprint, PE sprint/trip, chair scrape, beast combat.',
        'backdrop': '#FFFFFF',
        'gutters_px': (30, 120),
        'frame_sequence': ['slant_top_l', 'shard_diag_r', 'strobe_strip', 'hero_closeup'],
        'bubble_styles': ['jagged_shout', 'translucent', 'dark'],
        'sfx_styles': ['impact', 'fire_crimson', 'vertical_stack'],
        'fx_overlays': ['speed_lines', 'motion_streaks', 'impact_flash'],
        'camera_grammar': 'Dutch-tilt buildup -> tight diagonal shard or strobe strips -> extreme close-up impact with radial speed lines.',
        'art_direction': 'Heavy dynamic ink on foreground strike edge, high-contrast rim light, border-breaking giant SFX.',
    },
    'AURA_REVEAL_DARK': {
        'use_when': 'Cosmic void, Time River slash, past-life flashback, sudden Emperor/Immortal pressure.',
        'backdrop': '#090C12',
        'transitions': ('#FFFFFF -> #090C12', '#090C12 -> #FFFFFF'),
        'gutters_px': (80, 220),
        'frame_sequence': ['tall_poster', 'slant_bottom_r', 'slant_slash', 'full_bleed'],
        'bubble_styles': ['starburst_monologue', 'dark'],
        'sfx_styles': ['neon_dark', 'ice_crystal'],
        'fx_overlays': ['aura_glow', 'vignette'],
        'camera_grammar': 'Worm-eye monumental low angle -> sweeping diagonal slash -> glowing backlit silhouette -> quiet wide aftermath.',
        'art_direction': 'Chiaroscuro obsidian shadows, monochromatic cold base + single vibrant elemental accent (ice-cyan / void-violet / gold).',
    },
    'EMOTIONAL_QUIET': {
        'use_when': 'Nguyet Dao recognizing Da, secret vow ("den luot toi che cho"), milk carton lingering beat.',
        'backdrop': '#FFFFFF',
        'gutters_px': (220, 380),
        'frame_sequence': ['inset_left', 'cinema_slit', 'full_bleed', 'hero_tall'],
        'bubble_styles': ['soft', 'whisper_dashed', 'dark'],
        'sfx_styles': ['ambient', 'ice_crystal'],
        'fx_overlays': ['aura_glow', 'vignette'],
        'camera_grammar': 'Detail ECU (jade pendant / eyes / hands) -> long silent vertical pause -> wide gaze across room -> soft close-up.',
        'art_direction': 'Delicate thin linework, warm golden rim light or soft frost bokeh, zero clutter, let silence carry emotional weight.',
    },
    'WHISPER_CONSPIRACY': {
        'use_when': 'Han Dat & Mai Linh whispering by rear door, Thang asking Hao Phong about Kho Hai, secret plotting.',
        'backdrop': '#5D6470',
        'transitions': ('#FFFFFF -> #5D6470', '#5D6470 -> #FFFFFF'),
        'gutters_px': (110, 180),
        'frame_sequence': ['bordered_wide', 'diptych_diagonal', 'inset_right', 'full_bleed'],
        'bubble_styles': ['whisper_dashed', 'translucent', 'cloud_thought'],
        'sfx_styles': ['ambient'],
        'fx_overlays': ['vignette', 'screentone_gloom'],
        'camera_grammar': 'Wide stealth geography -> tight OTS conspiratorial two-shot -> diagonal rival/suspect split -> evidence sightline.',
        'art_direction': 'Slightly cooler desaturated mid-gray gutters, deeper shadow under brows, tight eye-line framing.',
    },
    'CHARACTER_SPOTLIGHT_CUTOUT': {
        'use_when': 'Hero entrance, aura flex, emotional pause, or deadpan reaction occupying 1-2 beats with ZERO background scenery (floating solo or popping across 1-2 frames).',
        'backdrop': '#FFFFFF',
        'gutters_px': (140, 260),
        'frame_sequence': ['popout_overlap', 'floating_cutout', 'spotlight_solo'],
        'bubble_styles': ['dark', 'soft', 'classic', 'starburst_monologue'],
        'sfx_styles': ['ice_crystal', 'ambient', 'impact'],
        'fx_overlays': ['spotlight_backdrop', 'aura_glow', 'screentone_gloom'],
        'camera_grammar': 'Isolated 3/4 or full-body pose on pure #FFFFFF white background (zero props/scenery) -> borderless floating beat or 3D cutout popping over 1-2 slanted panels.',
        'art_direction': 'Studio-crisp silhouette, soft bottom-edge feathering or crisp white sticker halo, zero background clutter to give reader eyes breathing space and eliminate BG continuity errors.',
    },
}


def suggest_archetype(tags: list[str]) -> str:
    """Return the best scene archetype key from descriptive beat tags."""
    s = ' '.join(t.lower() for t in tags)
    if any(k in s for k in ('cutout', 'spotlight', 'popout', 'solo', 'entrance', 'nobg')):
        return 'CHARACTER_SPOTLIGHT_CUTOUT'
    if any(k in s for k in ('void', 'flashback', 'cosmic', 'aura', 'beast', 'emperor')):
        return 'AURA_REVEAL_DARK'
    if any(k in s for k in ('impact', 'punch', 'handprint', 'sprint', 'trip', 'fight', 'collapse')):
        return 'ACTION_IMPACT'
    if any(k in s for k in ('whisper', 'secret', 'conspiracy', 'trash', 'plot')):
        return 'WHISPER_CONSPIRACY'
    if any(k in s for k in ('comedy', 'gag', 'system', 'cough', 'paranoia', 'deadpan')):
        return 'COMEDY_DEADPAN'
    if any(k in s for k in ('emotional', 'vow', 'quiet', 'recognize', 'jade', 'ending')):
        return 'EMOTIONAL_QUIET'
    if any(k in s for k in ('open', 'establish', 'intro')):
        return 'OPENING_ESTABLISH'
    return 'DIALOGUE_BANTER'
