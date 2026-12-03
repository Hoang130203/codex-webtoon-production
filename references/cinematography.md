# Manhwa Cinematography, Camera Angles, Layout & Art Direction

Reusable visual directing rules for adapting novel chapters into modern vertical-scroll webtoons/manhwa (Solo Leveling: Ragnarok / Korean commercial standard).

## 1. Anti-Monotony Rule (Never Repeat Uniform 4-Bar Grids)

- Never render an entire chapter as identical 2:1 horizontal bars stacked with uniform gutters.
- Every page/segment must be assigned a **Scene Archetype** that dictates panel silhouette, vertical gutter rhythm, backdrop color, linework weight, lighting, balloon style, and SFX style.
- For **new art generation**, avoid forcing 4 equal horizontal panels into one tall strip. Generate:
  - **1 vertical hero keyframe (`2:3` or `3:4`)** for epic reveals, aura drops, emotional portraits, and vertical scroll-reveals.
  - **1–2 varied-aspect panels** (e.g., `4:5` character shot + `21:9` sensory ECU slit) rather than four flat bars.
- When adapting **existing 4-panel art**, break uniformity through focal re-cropping (`hero_tall`, `tall_poster`, `cinema_slit`, `strobe_strip`), diagonal cuts (`slant_*`, `shard_diag_*`), overlapping detail insets (`inset_overlap_br/bl` with white knockout halo), and multi-panel splits (`make_duo_staggered`, `make_diptych_diagonal`, `make_triple_reaction`).

## 2. Camera Angle Grammar for Vertical Scroll

| Angle / Shot | Narrative Function | Layout Pairing |
|---|---|---|
| **ELS (Extreme Long Shot)** | Establish room/campus/cosmic geography; scale contrast. | `full_bleed`, `tall_poster` |
| **Low-Angle / Worm's-Eye** | Power, intimidation, immortal/emperor pressure, epic arrival. | `hero_tall`, `tall_poster`, `slant_top_r` |
| **High-Angle / Bird's-Eye** | Vulnerability, isolation, comic defeat, tactical room overview. | `bordered_wide`, `full_bleed` |
| **Dutch Tilt (10–20°)** | Unease, sudden ambush, sprinting momentum, rising paranoia. | `slant_top_l`, `slant_slash`, `shard_diag_r/l` |
| **Over-the-Shoulder (OTS)** | Conversational depth, eavesdropping, stealth sightlines. | `full_bleed`, `hero_tall` |
| **Extreme Close-Up (ECU)** | Isolate 1 story clue (eyes, snapped pen, dent in milk carton, handprint). | `cinema_slit`, `strobe_strip`, `inset_overlap_br/bl` |
| **Scroll-Reveal Drop** | Tall vertical composition revealing surprise as reader scrolls down. | `tall_poster` (new `2:3`/`9:16` art) |
| **Face-Off Split** | Direct tension or verbal ping-pong between two characters. | `duo_staggered`, `diptych_diagonal` |
| **Strobe / Triple Beat** | High-speed motion sequence or deadpan triple shock reaction. | `strobe_strip`, `triple_reaction` |
| **180° Axis & Eyeline Lock** | Keep left/right seating and gaze direction consistent across cuts. | Mandatory across all presets |

## 3. Scene-Type Directing Matrix (9 Archetypes)

| Archetype | Backdrop & Gutters | Panel Flow | Camera & Linework | Color / Lighting / FX | Balloons & SFX |
|---|---|---|---|---|---|
| **OPENING_ESTABLISH** | `#FFFFFF` · 130–240px | `full_bleed` → `cinema_slit` → `slant_top_r` → `hero_tall` | ELS → sensory ECU → medium → reveal; crisp uniform ink | Warm natural cel light, clean headroom for straddling bubbles | `classic`, `connected_duo`, `editorial_tag`, `ambient` SFX |
| **DIALOGUE_BANTER** | `#FFFFFF` · 150–230px | `full_bleed` → `duo_staggered` → `full_bleed` → `bordered_wide` | 2-shot → OTS/CU alternating on locked 180° axis; clean expressive faces | Soft background depth-of-field; bright natural palette | `classic`, `translucent`, `dark` (for deadpan one-liners), `connected_duo` |
| **COMEDY_DEADPAN** | `#FFFFFF` · 95–190px | `bordered_wide` + `inset_overlap_br` → `triple_reaction` → `cinema_slit` | Serious low-angle setup → abrupt flat punchline / prop ECU; exaggerated brows/sweat | Drop bg saturation, overlay `screentone_gloom` (`gloom_bars` / `halftone_top`) + `impact_flash` | `wobbly_nervous`, `cloud_thought`, `system_hud`, `impact` SFX |
| **ACTION_IMPACT** | `#FFFFFF` · 30–120px | `slant_top_l` → `shard_diag_r` → `strobe_strip` → `hero_closeup` | Dutch tilt → foreshortened strike → ECU impact; heavy variable foreground ink | High-contrast rim light, hard shadows, `speed_lines`, `motion_streaks`, `impact_flash` | `jagged_shout`, border-breaking `fire_crimson` / `impact` / `vertical_stack` SFX |
| **AURA_REVEAL_DARK** | `#090C12` (gradient in/out) · 80–220px | `tall_poster` → `slant_bottom_r` → `slant_slash` → `full_bleed` (`border=0`) | Worm's-eye monumental shot, backlit silhouette; deep chiaroscuro blacks | Monochromatic dark base + 1 elemental accent (`aura_glow`: ice/void/spirit/gold/danger) + `vignette` | `starburst_monologue(dark_mode=True)`, borderless glowing void text, `neon_dark` / `ice_crystal` SFX |
| **WHISPER_CONSPIRACY** | `#5D6470` (gradient in/out) · 110–180px | `bordered_wide` → `hero_tall` → `diptych_diagonal` → `full_bleed` + `inset_overlap_br` | Stealth OTS, corner vantage, detective zoom inset; sharp thin ink + under-brow shadow | Cool desaturated tint + `vignette` | `whisper_dashed`, `cloud_thought`, `editorial_tag`, `dark` sting |
| **EMOTIONAL_QUIET** | `#FFFFFF` · 220–380px | `inset_left` → `cinema_slit` → `full_bleed` → `hero_tall` | Prop/eye ECU → long silent scroll pause → soft eye-level portrait; fine delicate ink | Golden-hour rim light or gentle frost bokeh (`aura_glow` low alpha) | `soft`, `connected_duo`, tailless handwritten (`PatrickHand`) closing beat |
| **CHARACTER_SPOTLIGHT_CUTOUT** | `#FFFFFF` (use SPARINGLY: max 1–2 beats/chapter!) | Asymmetric large bust-up/face close-up (`bottom_fade_ratio=0.22–0.28`, filling 65–85% width) OR mid-action hand/head breaking its own panel top edge | High-emotion facial acting or kinetic motion ONLY. **NEVER** drop a stiff full-body standing figure alone in blank white space (looks like a paper doll / character bio card) | Minimal subtle wash or pure white/black negative space + light motion/aura | `dark`, `soft`, `starburst_monologue` |
| **MELODRAMA_TENSION** | `#0F131A` or `#FFFFFF` · 120–260px | `tall_poster` → `cinema_slit` → `diptych_diagonal` → `hero_closeup` | Gilded-cage establish → eye/hand ECU → diagonal standoff → slow heartbreak drop; refined adult proportions & sharp expressive eyes | Warm chandelier gold vs icy winter-blue night, `snowfall`, `rain`, `bokeh_lights`, `glass_shatter`, `vignette` | `ominous_dark`, `soft_whisper`, `narration_card`, `phone_voice`, `heartbeat_crimson` / `shatter_sharp` / `whisper_soft` SFX |

## 4. Directing Prompt Formula for `image_generation`

Always encode cinematography directly into each wordless generation prompt:

1. **Framing & Aspect**: Name the exact shot (`worm's-eye vertical 2:3`, `15-degree Dutch tilt`, `eye-level OTS medium close-up`, `21:9 ECU slit`).
2. **Lettering Space**: Reserve clean uncluttered headroom/edge space where bubbles will straddle borders.
3. **Character & Geography Lock**: Preserve exact character ref face/hair/uniform/props, 1 instance per person, and locked seating/eyeline direction.
4. **Linework & Lighting**: Specify ink weight (`heavy dynamic foreground ink` vs `delicate fine linework`), shadow type (`chiaroscuro backlit rim` vs `warm cel light`), and palette mood.
5. **Wordless Rule**: Strictly no embedded bubbles, letters, captions, or SFX inside generated artwork.
