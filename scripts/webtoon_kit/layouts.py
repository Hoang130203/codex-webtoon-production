"""Scene-driven manhwa page composition archetypes & directing metadata."""
from __future__ import annotations

SCENE_ARCHETYPES = {
    'OPENING_ESTABLISH': {
        'use_when': 'Chapter openers, entering a new location, establishing mood & geography.',
        'backdrop': '#FFFFFF',
        'gutters_px': (130, 240),
        'frame_presets': ['full_bleed', 'cinema_slit', 'slant_top_r', 'hero_tall'],
        'layout_flow': ['full_bleed', 'cinema_slit', 'slant_top_r', 'hero_tall'],
        'bubble_styles': ['classic', 'connected_duo', 'editorial_tag'],
        'sfx_styles': ['ambient', 'impact'],
        'camera_grammar': 'ELS wide -> sensory ECU insert (clock/rain/prop) -> 3/4 medium -> low/eye-level hero reveal.',
        'art_direction': 'Crisp uniform ink weight, natural directional cel shading, generous negative space at top edge for straddling bubbles.',
    },
    'DIALOGUE_BANTER': {
        'use_when': 'Two-person rapid exchange, verbal sparring, teasing, tense negotiation.',
        'backdrop': '#FFFFFF',
        'gutters_px': (150, 230),
        'frame_presets': ['full_bleed', 'bordered_wide', 'hero_closeup'],
        'split_helpers': ['make_duo_staggered'],
        'layout_flow': ['full_bleed', 'make_duo_staggered', 'full_bleed', 'bordered_wide'],
        'bubble_styles': ['classic', 'translucent', 'dark', 'connected_duo', 'margin_aside'],
        'sfx_styles': ['ambient'],
        'camera_grammar': 'Two-shot establish -> staggered OTS/close-up duo -> reaction close-up -> quiet wide cool-down.',
        'art_direction': 'Soft expressive contours, clear eye-line continuity (180-deg rule), contrasting dark bubble for cold or deadpan one-liners.',
    },
    'COMEDY_DEADPAN': {
        'use_when': 'Absurd misunderstandings, deadpan punchlines, exaggerated panic, awkward social blunders, system fines.',
        'backdrop': '#FFFFFF',
        'gutters_px': (95, 190),
        'frame_presets': ['bordered_wide', 'inset_overlap_br', 'cinema_slit'],
        'split_helpers': ['make_triple_reaction'],
        'layout_flow': ['bordered_wide', 'inset_overlap_br', 'make_triple_reaction', 'cinema_slit'],
        'bubble_styles': ['wobbly_nervous', 'classic', 'system_hud', 'cloud_thought', 'margin_aside'],
        'sfx_styles': ['impact', 'ambient'],
        'fx_overlays': ['screentone_gloom', 'impact_flash'],
        'camera_grammar': 'Serious heroic low-angle setup -> abrupt compressed micro-panel / deadpan wide punchline -> gloom-lined reaction.',
        'art_direction': 'Drop background saturation or wash into halftone gloom during punchline; exaggerate brow/hand gesture silhouettes.',
    },
    'ACTION_IMPACT': {
        'use_when': 'Physical strikes, slaps, chases, crashes, sudden ambushes, combat clashes.',
        'backdrop': '#FFFFFF',
        'gutters_px': (30, 120),
        'frame_presets': ['slant_top_l', 'shard_diag_r', 'strobe_strip', 'hero_closeup'],
        'layout_flow': ['slant_top_l', 'shard_diag_r', 'strobe_strip', 'hero_closeup'],
        'bubble_styles': ['jagged_shout', 'translucent', 'dark'],
        'sfx_styles': ['impact', 'fire_crimson', 'vertical_stack'],
        'fx_overlays': ['speed_lines', 'motion_streaks', 'impact_flash', 'impact_frame', 'camera_shake', 'anamorphic_flare'],
        'camera_grammar': 'Dutch-tilt buildup -> tight diagonal shard or strobe strips -> extreme close-up impact with radial speed lines.',
        'art_direction': 'Heavy dynamic ink on foreground strike edge, high-contrast rim light, border-breaking giant SFX.',
    },
    'AURA_REVEAL_DARK': {
        'use_when': 'Traumatic flashbacks, shocking betrayals, dark awakening, overwhelming pressure, supernatural reveals.',
        'backdrop': '#090C12',
        'transitions': ('#FFFFFF -> #090C12', '#090C12 -> #FFFFFF'),
        'gutters_px': (80, 220),
        'frame_presets': ['tall_poster', 'slant_bottom_r', 'slant_slash', 'full_bleed'],
        'layout_flow': ['tall_poster', 'slant_bottom_r', 'slant_slash', 'full_bleed'],
        'bubble_styles': ['starburst_monologue', 'dark'],
        'sfx_styles': ['neon_dark', 'ice_crystal'],
        'fx_overlays': ['aura_glow', 'vignette'],
        'camera_grammar': 'Worm-eye monumental low angle -> sweeping diagonal slash -> glowing backlit silhouette -> quiet wide aftermath.',
        'art_direction': 'Chiaroscuro obsidian shadows, monochromatic dark base + single vibrant accent color (ice-cyan / void-violet / crimson / gold).',
    },
    'EMOTIONAL_QUIET': {
        'use_when': 'Heartbreak, silent recognition, lingering regret, quiet vows, tender confessions, chapter endings.',
        'backdrop': '#FFFFFF',
        'gutters_px': (220, 380),
        'frame_presets': ['inset_left', 'cinema_slit', 'full_bleed', 'hero_tall'],
        'layout_flow': ['inset_left', 'cinema_slit', 'full_bleed', 'hero_tall'],
        'bubble_styles': ['soft', 'whisper_dashed', 'connected_duo'],
        'sfx_styles': ['ambient', 'ice_crystal'],
        'fx_overlays': ['aura_glow', 'vignette'],
        'camera_grammar': 'Detail ECU (ring / tears / clasped hands) -> long silent vertical pause -> wide gaze across room -> soft close-up.',
        'art_direction': 'Delicate thin linework, warm golden rim light or soft frost bokeh, zero clutter, let silence carry emotional weight.',
    },
    'WHISPER_CONSPIRACY': {
        'use_when': 'Eavesdropping, secret plotting, scheming behind closed doors, uncovering hidden lies.',
        'backdrop': '#5D6470',
        'transitions': ('#FFFFFF -> #5D6470', '#5D6470 -> #FFFFFF'),
        'gutters_px': (110, 180),
        'frame_presets': ['bordered_wide', 'inset_right', 'full_bleed', 'inset_overlap_br'],
        'split_helpers': ['make_diptych_diagonal'],
        'layout_flow': ['bordered_wide', 'make_diptych_diagonal', 'inset_right', 'full_bleed'],
        'bubble_styles': ['whisper_dashed', 'translucent', 'cloud_thought', 'editorial_tag'],
        'sfx_styles': ['ambient'],
        'fx_overlays': ['vignette', 'screentone_gloom'],
        'camera_grammar': 'Wide stealth geography -> tight OTS conspiratorial two-shot -> diagonal rival/suspect split -> evidence sightline.',
        'art_direction': 'Slightly cooler desaturated mid-gray gutters, deeper shadow under brows, tight eye-line framing.',
    },
    'CHARACTER_SPOTLIGHT_CUTOUT': {
        'use_when': 'SPARINGLY (max 1-2 beats/chapter) ONLY for intense emotional close-ups (bust-up/face filling width with soft bottom dissolve) or mid-action kinetic pop-outs where a hand/weapon/hair breaks a panel edge. NEVER use stiff full-body standing reference poses floating alone on blank space.',
        'backdrop': '#FFFFFF',
        'gutters_px': (140, 240),
        'frame_presets': ['hero_tall', 'hero_closeup'],
        'cutout_modes': ['portrait_dissolve', 'kinetic_edge_break'],
        'layout_flow': ['extract_white_bg_cutout(portrait_dissolve)', 'hero_closeup'],
        'bubble_styles': ['dark', 'soft', 'starburst_monologue'],
        'sfx_styles': ['ambient', 'impact'],
        'fx_overlays': ['aura_glow', 'speed_lines'],
        'camera_grammar': 'Tight expressive close-up/bust-up cropped asymmetrically (filling 65-85% width, soft bottom fade) OR dynamic mid-motion limb/prop breaking the top border of its own panel. Strictly avoid isolated small standing figures in blank white space.',
        'art_direction': 'High-emotion facial acting, hair/clothing motion, soft bottom-edge feathering; never paste static character-sheet standing dolls.',
    },
    'MELODRAMA_TENSION': {
        'use_when': 'Dark-romance confrontations, toxic obsession, betrayal reveals, forced proximity, tearful standoffs, late-night phone threats.',
        'backdrop': '#0F131A',
        'transitions': ('#FFFFFF -> #0F131A', '#0F131A -> #FFFFFF'),
        'gutters_px': (120, 260),
        'frame_presets': ['tall_poster', 'cinema_slit', 'hero_closeup', 'full_bleed'],
        'split_helpers': ['make_diptych_diagonal', 'make_eye_clash_duo', 'make_split_contrast'],
        'layout_flow': ['tall_poster', 'cinema_slit', 'make_eye_clash_duo', 'hero_closeup'],
        'bubble_styles': ['mist_ominous', 'ominous_dark', 'soft_whisper', 'narration_card', 'phone_voice', 'classic'],
        'sfx_styles': ['heartbeat_crimson', 'shatter_sharp', 'whisper_soft', 'curved_sfx'],
        'fx_overlays': ['snowfall', 'rain', 'bokeh_lights', 'petals_overlay', 'glass_shatter', 'vignette', 'gutter_connector'],
        'camera_grammar': 'Gilded-cage wide establish -> razor-tight eye/hand ECU slit -> diagonal eye-clash duel -> slow lingering vertical heartbreak drop.',
        'art_direction': 'Prestige Korean romance manhwa painterly cel lighting: stark warm-gold chandelier vs cold winter-blue night, sharp expressive irises, atmospheric snow/rain/petal depth.',
    },
    'PSYCHOLOGICAL_CONFRONTATION': {
        'use_when': 'Silent power struggles, predator-vs-prey staredowns, interrogation rooms, cold bedroom/table standoffs, lethal unspoken warnings.',
        'backdrop': '#0A0C12',
        'transitions': ('#FFFFFF -> #0A0C12', '#0A0C12 -> #FFFFFF'),
        'gutters_px': (110, 220),
        'frame_presets': ['full_bleed', 'cinema_slit', 'hero_closeup', 'bordered_wide'],
        'split_helpers': ['make_eye_clash_duo', 'make_split_contrast', 'make_gutter_inset'],
        'layout_flow': ['full_bleed', 'make_gutter_inset', 'make_eye_clash_duo', 'hero_closeup'],
        'bubble_styles': ['mist_ominous', 'floating_thought', 'dark', 'whisper_dashed'],
        'sfx_styles': ['heartbeat_crimson', 'curved_sfx', 'whisper_soft'],
        'fx_overlays': ['vignette', 'chromatic_shock', 'sonar_ripple', 'gutter_connector'],
        'camera_grammar': 'Locked spatial establish -> floating gutter inset (rearview eye / hand on throat / trembling earring) -> razor eye-clash duo -> claustrophobic close-up.',
        'art_direction': 'Obsidian low-key lighting with single razor crimson/ice rim-light, tight pupil highlights, frameless thoughts floating in negative space so faces stay uncluttered.',
    },
    'COUNTDOWN_THRILLER': {
        'use_when': 'Ticking time-bombs, heist infiltrations, ambush shootouts, car chases, escape-before-detonation climaxes.',
        'backdrop': '#090C12',
        'transitions': ('#FFFFFF -> #090C12', '#090C12 -> #FFFFFF'),
        'gutters_px': (45, 130),
        'frame_presets': ['slant_top_l', 'shard_diag_r', 'strobe_strip', 'full_bleed'],
        'split_helpers': ['make_gutter_inset', 'make_split_contrast'],
        'layout_flow': ['slant_top_l', 'make_gutter_inset', 'shard_diag_r', 'full_bleed'],
        'bubble_styles': ['countdown_hud', 'phone_voice', 'jagged_shout', 'floating_thought'],
        'sfx_styles': ['curved_sfx', 'fire_crimson', 'shatter_sharp', 'impact'],
        'fx_overlays': ['fire_embers', 'chromatic_shock', 'sonar_ripple', 'speed_lines', 'gutter_connector', 'impact_frame', 'camera_shake', 'anamorphic_flare'],
        'camera_grammar': 'Tactical clock HUD establish -> tilted gutter inset (trigger/timer/mirror) -> diagonal shatter action -> chromatic-aberration blast shockwave with rising embers.',
        'art_direction': 'High-contrast orange/crimson blast glow against deep gunmetal night, arched trajectory SFX (`KÉT!!`, `BÙM!!`, `TÍCH... TẮC...`), zero static gutters.',
    },
    'MEMORY_FLASHBACK': {
        'use_when': 'Wistful flashbacks, quiet grief, night-to-morning emotional dissolves, tender dream fragments, lingering aftermath after violence.',
        'backdrop': '#0A0C12',
        'transitions': ('#FFFFFF -> #0A0C12', '#0A0C12 -> #FFFFFF'),
        'gutters_px': (180, 340),
        'frame_presets': ['full_bleed', 'cinema_slit', 'hero_tall', 'inset_left'],
        'split_helpers': ['make_fade_bleed_frame'],
        'layout_flow': ['make_fade_bleed_frame', 'cinema_slit', 'make_fade_bleed_frame', 'hero_tall'],
        'bubble_styles': ['floating_thought', 'soft_whisper', 'narration_card', 'soft'],
        'sfx_styles': ['whisper_soft', 'ambient'],
        'fx_overlays': ['petals_overlay', 'bokeh_lights', 'gutter_connector', 'vignette'],
        'camera_grammar': 'Soft vertical fade-bleed into memory -> delicate prop/hand detail -> petal-drifted atmospheric scroll bridge -> quiet lingering portrait.',
        'art_direction': 'Borderless smooth top/bottom fade transitions into dark or warm-white canvas, feathered depth-of-field petals or light beams, restrained poetic monologue with zero clutter.',
    },
}


def suggest_archetype(tags: list[str]) -> str:
    """Return the best scene archetype key from descriptive beat tags."""
    s = ' '.join(t.lower() for t in tags)
    if any(k in s for k in ('cutout', 'spotlight', 'popout', 'solo', 'entrance', 'nobg')):
        return 'CHARACTER_SPOTLIGHT_CUTOUT'
    if any(k in s for k in ('countdown', 'bomb', 'timer', 'ticking', 'thriller', 'detonat', 'heist', 'shootout')):
        return 'COUNTDOWN_THRILLER'
    if any(k in s for k in ('eye_clash', 'staredown', 'confrontation', 'interrogat', 'psychological', 'predator', 'standoff')):
        return 'PSYCHOLOGICAL_CONFRONTATION'
    if any(k in s for k in ('melodrama', 'obsess', 'divorce', 'phone', 'shatter', 'jealous', 'captive', 'gilded')):
        return 'MELODRAMA_TENSION'
    if any(k in s for k in ('void', 'cosmic', 'aura', 'betrayal', 'dark', 'emperor', 'trauma')):
        return 'AURA_REVEAL_DARK'
    if any(k in s for k in ('memory', 'reminisce', 'nostalgia', 'childhood', 'dream', 'fade_bleed', 'flashback')):
        return 'MEMORY_FLASHBACK'
    if any(k in s for k in ('impact', 'punch', 'slap', 'strike', 'sprint', 'trip', 'fight', 'collapse', 'crash')):
        return 'ACTION_IMPACT'
    if any(k in s for k in ('whisper', 'secret', 'conspiracy', 'eavesdrop', 'scheme', 'plot', 'spy')):
        return 'WHISPER_CONSPIRACY'
    if any(k in s for k in ('comedy', 'gag', 'system', 'panic', 'paranoia', 'deadpan', 'blunder')):
        return 'COMEDY_DEADPAN'
    if any(k in s for k in ('emotional', 'vow', 'quiet', 'recognize', 'tears', 'confession', 'heartbreak', 'ending')):
        return 'EMOTIONAL_QUIET'
    if any(k in s for k in ('open', 'establish', 'intro', 'arrival')):
        return 'OPENING_ESTABLISH'
    return 'DIALOGUE_BANTER'
