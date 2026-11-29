---
name: codex-webtoon-production
description: Use when adapting novel chapters into illustrated comics or vertical webtoons with recurring characters, Vietnamese lettering, speech ownership, visual continuity, and editable AutoManga delivery. Also use when repairing misdirected speech tails in an existing comic. Not for isolated illustrations without sequential storytelling.
---

# Codex Webtoon Production

Deliver a readable comic whose images, dialogue and effects tell one continuous story. Existing user references and chapter canon govern identity and staging; a successful image-generation call is not visual approval.

## Scope and source

Read project instructions, the full requested chapters, character/location references and any existing production. Respect the user's chosen tool and authorization; do not reopen approved choices or introduce approval gates. For “full chapters,” map every source paragraph to visual beats or faithful concise narration and retain all spoken dialogue. Do not label an excerpt or a summary as a full adaptation.

Use a source-indexed storyboard before drawing. [Production schema](references/production.md) covers beats, references, dialogue types, anchor annotations and coverage checks. Let the scene determine panel count; enough panels are needed for actions, responses and quiet beats.

## References and drawing

- Inspect each relevant OC and costume-state reference before use. Build and inspect missing location, prop or costume anchors before their episode art; distinguish a proposed new design from established canon.
- Lock seating/architecture, relative positions, camera axis, light direction, hands, accessories and prop state. A reverse view reverses screen-side architecture; it does not move the chalkboard to the back wall.
- Use built-in Codex imagegen when requested. Generate sequential wordless art with deliberate negative space, then typeset separately. Do not replace requested raster artwork with diagram placeholders or silently switch to a paid API/local model.
- Parallelize independent segments within a shared style/reference bible, persist completed files immediately, and inspect every output. Reuse accepted material when it covers the actual source beat.

## Speech ownership

For each spoken unit record the actual speaker and a mouth anchor in final page coordinates after inspecting the art. Preserve explicit group, system, thought, narration and offscreen semantics; they are not interchangeable.

Use `scripts/balloon_geometry.py` for original vector/transparent balloon assets. It joins body and tail in one outline, aims the terminal tangent at the speaker anchor, keeps tails short, and rejects protected-art collisions. The tip indicates direction; it must not stretch all the way to a mouth as a long ribbon.

If a tail becomes a nub, turns backward, crosses a hand/eye, or appears to name another speaker, move the balloon body and re-render. Never “fix” this by changing dialogue ownership. A continued balloon can omit its tail only when its link to the same speaker is clear. Offscreen speech needs an explicit source panel and edge/directional anchor.

Inspect the final rendered page at reading size. Geometry checks cannot identify who a drawn face belongs to or prove the intended speaker is visually obvious.

## Layout and release

Keep text editable and art unaltered where native crop/layout suffices. Read [AutoManga integration](references/automanga.md) when using its HTTP API or native exporter, and follow [Cinematography & scene directing](references/cinematography.md) for camera angles, scene archetypes, linework/lighting shifts, and anti-monotony vertical scroll pacing. Store the final art, exact prompts/ref manifest, source coverage, layout, native project backup and verification evidence within the requested project.

Present pages like a modern commercial manhwa rather than a uniform 4-bar slideshow using the bundled `scripts/webtoon_kit/` library (18 dynamic frame presets, 3 multi-panel splits, 10 balloon styles, 6 Vietnamese SFX styles, 7 FX overlays + 5 elemental auras, backgroundless character cutout/pop-out tools, and 4 Vietnamese-verified fonts). Assign each segment one of the 8 scene archetypes (`OPENING_ESTABLISH`, `DIALOGUE_BANTER`, `COMEDY_DEADPAN`, `ACTION_IMPACT`, `AURA_REVEAL_DARK`, `EMOTIONAL_QUIET`, `WHISPER_CONSPIRACY`, `CHARACTER_SPOTLIGHT_CUTOUT`) and vary panel shapes, vertical scroll pauses, borderless character spotlight/pop-out beats, and mood backdrops (white, conspiracy mid-gray, dark void gradients) rather than stamping rectangular captions.

Check every final segment for identity, anatomy/contact, perspective, motion/light, prop/time continuity, text fit and reading order. Then inspect native PNGs, rasterized PDF pages and the actual reader at desktop and narrow reading width. Verify layer editability in the application. A failed material visual check needs a targeted repair and reinspection, not a caption explaining it away.

State specific residual limits honestly. Report completion only for the full requested scope with evidence covering that scope.

## Helper check

Run `python scripts/test_balloon_geometry.py` after changing the geometry helper. These tests cover direction, short-tail length, protected regions, quadrants, a continuous outline and narration without a tail; they do not replace visual inspection.
