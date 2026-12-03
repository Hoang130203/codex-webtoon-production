---
name: codex-webtoon-production
description: Use when adapting novel chapters into illustrated comics or vertical webtoons with recurring characters, Vietnamese lettering, speech ownership, visual continuity, and editable AutoManga delivery. Also use when repairing misdirected speech tails in an existing comic. Not for isolated illustrations without sequential storytelling.
---

# Codex Webtoon Production

Deliver a readable comic whose images, dialogue and effects tell one continuous story. Existing user references and chapter canon govern identity and staging; a successful image-generation call is not visual approval.

## Scope and source

Read project instructions, the full requested chapters, character/location references and any existing production. Respect the user's chosen tool and authorization; do not reopen approved choices or introduce approval gates. For “full chapters,” adapt every narrative beat **visually ("Show, Don't Tell")** and retain all sharp spoken dialogue — **NEVER dump novel prose into narration boxes describing actions, glances, postures, or moods already visible in the artwork!**

## Mandatory "Show, Don't Tell" Visual Storytelling & Narration Budget
- **Panel Count Follows Density (`20–32` panels / chapter):** Do NOT force dense action, heist, or multi-beat emotional chapters into a rigid 20-panel box if that forces prose explanation. Let light dialogue chapters run `20–22` panels (`10–11` pages) and expand dense chapters freely to **`24–32` panels (`12–16` pages)** so every physical gesture, reaction beat, and visual reveal breathes on its own panel!
- **Hard Narration Diet (Commercial Naver/Kakao Manhwa Standard):**
  - **MAX `<= 4` narration boxes (`add_narration`/`render_narration_card`) AND MAX `<= 3` gutter floating text lines (`add_floating_text`/`render_floating_thought`) per chapter!**
  - **MAX `<= 15–18` words per caption**, **TOTAL prose narration `<= 150` words per chapter (`<= 25%` of chapter text — spoken dialogue, short `<= 12`-word `cloud_thought`, SFX, and silent visual acting MUST carry `75%+` of the storytelling!)**.
  - **ZERO redundant play-by-play narration:** Strictly FORBID captions that retell what the panel already shows (e.g. *"Hắn cúi xuống nhìn cô..."*, *"Cô ngồi im thin thít..."*, *"Chiếc xe lao đi trong mưa..."*). Leave empty breathing gutters (`100–220px`) + crisp SFX + visual insets (`make_gutter_inset`, `make_eye_clash_duo`) instead!
  - **ONLY use narration for:** (1) crisp time/place bridges (`ROME · 12 TIẾNG SAU`), (2) crucial unseen backstory/inner twist impossible to draw visually, or (3) 1 punchy lyrical closing hook!

Use a source-indexed storyboard before drawing. [Production schema](references/production.md) covers beats, references, dialogue types, anchor annotations and coverage checks. Let the scene determine panel count (`20–32` panels); enough panels are needed for actions, responses and quiet beats without leaning on prose walls.

## References and drawing

- Inspect each relevant OC and costume-state reference before use. Build and inspect missing location, prop or costume anchors before their episode art; distinguish a proposed new design from established canon.
- Lock seating/architecture, relative positions, camera axis, light direction, hands, accessories and prop state. A reverse view reverses screen-side architecture; it does not move the chalkboard to the back wall.
- Use the user's chosen or built-in image-generation tool when requested. Generate sequential wordless art with deliberate negative space, then typeset separately. Do not replace requested raster artwork with diagram placeholders or silently switch to an unauthorized paid API/local model.
- Parallelize independent segments within a shared style/reference bible, persist completed files immediately, and inspect every output. Reuse accepted material when it covers the actual source beat.

## Speech ownership

For each spoken unit record the actual speaker and a mouth anchor in final page coordinates after inspecting the art. Preserve explicit group, system, thought, narration and offscreen semantics; they are not interchangeable.

Use `scripts/webtoon_kit/balloons.py` for modern manhwa speech/monologue assets (19 renderers / 24+ styles in `webtoon_kit v2.8` covering classic/dark/translucent/soft ovals, connected duos, jagged shouts, dashed whispers, phone voices, literary narration cards, oppressive dark & feathered `render_mist_ominous` predator smoke balloons, frameless `render_floating_thought` monologues, 4x-supersampled `render_emotion_stamp` icons, tactical `render_countdown_hud` timers, and v2.8 Korean-manhwa handwritten `render_margin_aside` deadpan margin asides, with obstacle/face avoidance, uniform Euclidean outlines, and optional SVG export via `save_svg=True`), or `scripts/balloon_geometry.py` when curved cubic-Bézier vector tails (`PNG` + `SVG`) are preferred. Both aim the terminal direction at the speaker anchor, keep tails short, and reject protected-art collisions. The tip indicates direction; it must not stretch all the way to a mouth as a long ribbon.

If a tail becomes a nub, turns backward, crosses a hand/eye, or appears to name another speaker, move the balloon body and re-render. Never “fix” this by changing dialogue ownership. A continued balloon can omit its tail only when its link to the same speaker is clear. Offscreen speech needs an explicit source panel and edge/directional anchor.

Inspect the final rendered page at reading size. Geometry checks cannot identify who a drawn face belongs to or prove the intended speaker is visually obvious.

## Layout and release

Keep text editable and art unaltered where native crop/layout suffices. Read [AutoManga integration](references/automanga.md) when using its HTTP API or native exporter, follow [Cinematography & scene directing](references/cinematography.md), [Directing Bible VI](references/directing-bible-vi.md), plus the **3 Specialist Studio Directing Bibles** — [Action & Combat Camera Bible](references/action-camera-bible.md), [Scenery, Lighting & `loc-*.png` Spatial Lock Bible](references/scenery-lighting-bible.md), and [Character Acting & Vertical Pacing Bible](references/acting-pacing-bible.md) — and **ALWAYS consult [Template Use-Cases Playbook v2.7/v2.8](references/template-use-cases-v27.md)** (visual specimens: `references/demo_v27_templates.png` & `references/demo_v28_cinema.png`) to choose the exact template and anti-pattern budget for every narrative beat. Store the final art, exact prompts/ref manifest, source coverage, layout, native project backup and verification evidence within the requested project.

Present pages like a modern commercial manhwa rather than a uniform 4-bar slideshow using the bundled `scripts/webtoon_kit/` library (**`webtoon_kit v2.8`**: 18 dynamic frame presets + 3 multi-panel splits + 4 cinematic v2.7 frame compositors [`make_fade_bleed_frame`, `make_eye_clash_duo`, `make_gutter_inset`, `make_split_contrast`], 19 balloon/HUD/stamp/margin renderers [v2.8 `render_margin_aside`, v2.7 `render_floating_thought`, `render_mist_ominous`, `render_emotion_stamp`, `render_countdown_hud` + all 14 v2.6 renderers], 9 Vietnamese SFX styles + curved trajectory `render_curved_sfx`, 19 atmospheric/cinema/physics FX overlays + 5 elemental auras [v2.8 `make_impact_frame`, `make_camera_shake`, `make_anamorphic_flare` + v2.7 `make_fire_embers_overlay`, `make_petals_overlay`, `make_sonar_ripple`, `make_chromatic_shock`, `make_gutter_connector` + all 11 v2.6 FX], backgroundless character cutout/pop-out tools, and 4 Vietnamese-verified fonts). Assign each segment one of the 12 scene archetypes (`OPENING_ESTABLISH`, `DIALOGUE_BANTER`, `COMEDY_DEADPAN`, `ACTION_IMPACT`, `AURA_REVEAL_DARK`, `EMOTIONAL_QUIET`, `WHISPER_CONSPIRACY`, `CHARACTER_SPOTLIGHT_CUTOUT`, `MELODRAMA_TENSION`, `PSYCHOLOGICAL_CONFRONTATION`, `COUNTDOWN_THRILLER`, `MEMORY_FLASHBACK`), include 2–3 wordless silent breathing panels per chapter with dynamic gutter pacing (`35–70px` combat vs `140–200px` dialogue vs `260–380px` emotional pause), and vary panel shapes, vertical scroll bridges, borderless character spotlight/pop-out beats, and mood backdrops rather than stamping rectangular captions.

Check every final segment for identity, anatomy/contact, perspective, motion/light, prop/time continuity, text fit and reading order. Then inspect native PNGs, rasterized PDF pages and the actual reader at desktop and narrow reading width. Verify layer editability in the application. A failed material visual check needs a targeted repair and reinspection, not a caption explaining it away.

State specific residual limits honestly. Report completion only for the full requested scope with evidence covering that scope.

## Multi-agent studio pipeline (MANDATORY for multi-chapter runs)

For any production of 2+ chapters or multi-account Flow batches, NEVER run generation, QA, and page composition inside one monolithic agent context (long runs degrade visual attention). Split into focused specialist subagents via `define_subagent` + `invoke_subagent` — see [Multi-agent studio pipeline](references/multi-agent-pipeline.md):

1. **Coordinator (Parent / Showrunner):** Dispatches waves, enforces continuity/canon, merges repairs, rebuilds `series-reader.html`, and signs off final deliverables.
2. **`flow-producer` (`EnableMCPTools=true, EnableWriteTools=true`):** Owns all `flow-bridge` profiles in parallel (1 job per profile, `flow_wait` `timeoutSec=45`, `16:9` `1k` `Nano Banana 2.1`), converts WebP-in-JPG to lossless PNG, and runs `unsparkle.exe` (reverse alpha-blending; byte-identical on logo-free images) on all Pro accounts before staging to `episodes/epNN/raw/`.
3. **`visual-qa-critic` (`EnableWriteTools=false`, read-only):** Independent zero-bias visual inspector via `read_file` for BOTH raw panels (character fidelity vs `refs/`, lighting continuity, zero `✦` watermarks, zero AI gibberish) and composed vertical pages (top-to-bottom reading order, zero face/bubble collision, zero clipped SFX, Vietnamese fidelity to `novel/c0NN.txt`).
4. **`webtoon-compositor` (`EnableWriteTools=true`):** Reads `novel/c0NN.txt`, **`references/template-use-cases-v27.md`**, `references/action-camera-bible.md`, `references/acting-pacing-bible.md`, and staged raw panels to measure real mouth/face anchors, writes `compose_epNN.py` (`webtoon_kit v2.8`), renders 10+ vertical pages, PDF, HTML reader, and MangaToon JPGs, and applies every micro-polish requested by `visual-qa-critic` until 10/10.
5. **Optional Season-Scale Roles:** `storyboard-director` (reads all 3 Studio Directing Bibles, designs flexible `20–32`-panel shot lists + lighting-locked Flow workflows so beats are shown visually instead of narrated, and **MUST pass `python scripts/preflight_storyboard.py`** ahead of `flow-producer`) and `release-archivist` (maintains `reference-bible.md`, audit checks, and platform upload scheduling when requested).

## Helper check

Run `python scripts/test_balloon_geometry.py` and `python scripts/webtoon_kit/test_webtoon_kit.py` after changing any geometry or kit helper. Run `python scripts/preflight_storyboard.py <wf_dir_or_build_script>` BEFORE launching any Flow batch to catch missing `loc-*.png` refs, unanchored `char-*.png` refs, missing LHD vehicle locks, missing `CAMERA ANGLE OVERRIDE` on tight shots, forbidden blank-strip phrases, and safety triggers. These automated checks do not replace visual inspection.
