# Multi-Agent Webtoon Studio Pipeline

Never let a single long-running agent juggle Flow generation, visual QA, and page typesetting across multiple chapters — context fatigue degrades quality. Use this specialist assembly line via `define_subagent` + `invoke_subagent` for every multi-chapter webtoon run.

## 1. Core Specialist Roles

| Role | Tools | Sole Responsibility |
|---|---|---|
| **Coordinator (Parent)** | Full | Sets chapter scope, dispatches waves, routes QA findings to fixes, rebuilds `series-reader.html` & `PROGRESS.md`, verifies final audit. |
| **`flow-producer`** | `EnableMCPTools=true`, `EnableWriteTools=true` | Drives ALL connected `flow-bridge` Chrome profiles in parallel (1 active job per profile, zero idle time). Syncs `flow_settings` (`aspectRatio="16:9"`, `outputCount=1`, `autoDownloadImageQuality="1k"`, `imageModel="🍌 Nano Banana 2.1"`, `imageToImageMaxImagesPerPrompt=3`). Always uses `flow_wait(..., timeoutSec=45)`. Stages raw panels via `stage_flow_batch.py` (`--unsparkle` on Pro accounts). |
| **`visual-qa-critic`** | `EnableWriteTools=false`, `EnableMCPTools=false` (Read-Only) | Zero-bias art director inspecting EVERY raw panel (`episodes/epNN/raw/p*.png`) AND EVERY composed page (`episodes/epNN/pages/seg-*.png`) via `read_file` against the 3 Studio Directing Bibles (`action-camera-bible.md`, `scenery-lighting-bible.md`, `acting-pacing-bible.md`). Checks model fidelity against `refs/char-*.png`, spatial/architecture fidelity against `refs/loc-*.png` (including LHD single-wheel vehicle lock & enclosed interiors), 180° screen-direction lock, day/night lighting continuity, zero `✦` watermark remnants, zero split-panel/portrait glitches, top-to-bottom reading order, dynamic gutter rhythm + 2–3 silent breathing panels/ch, zero balloon/face overlaps, zero clipped bubbles/SFX, and Vietnamese faithfulness to `novel/c0NN.txt`. |
| **`webtoon-compositor`** | `EnableWriteTools=true`, `EnableMCPTools=false` | **First reads `SKILL.md`, `references/template-use-cases-v27.md` (incl. v2.8 section), `references/action-camera-bible.md`, `references/acting-pacing-bible.md`, `references/directing-bible-vi.md`, and `scripts/webtoon_kit/__init__.py`.** Reads `novel/c0NN.txt` + staged raw panels for exact `(x, y)` mouth/face anchors; enforces the **Show, Don't Tell Narration Diet** (`<= 4` narration boxes + `<= 3` floating gutter lines, `<= 16–18` words/caption, total prose `<= 150` words/chapter, ZERO play-by-play narration); assigns every page one of the 12 `SCENE_ARCHETYPES`, preserves 2–4 wordless silent breathing panels & dynamic gutter pacing (`35–70px` combat vs `140–200px` dialogue vs `260–380px` emotional pause), and uses the full **`webtoon_kit v2.8`** toolkit (18 frame presets + 3 splits + 4 v2.7 frames [`make_fade_bleed_frame`, `make_eye_clash_duo`, `make_gutter_inset`, `make_split_contrast`], 19 balloon/HUD/stamp/margin renderers [v2.8 `render_margin_aside`, v2.7 `render_floating_thought`, `render_mist_ominous`, `render_emotion_stamp`, `render_countdown_hud` + all 14 v2.6 renderers], 19 FX overlays [v2.8 `make_impact_frame`, `make_camera_shake`, `make_anamorphic_flare` + v2.7 `make_fire_embers_overlay`, `make_petals_overlay`, `make_sonar_ripple`, `make_chromatic_shock`, `make_gutter_connector` + all 11 v2.6 FX], and `render_curved_sfx` + 9 `render_comic_sfx` styles). Reports its page-by-page template manifest + renders `10–16` vertical pages, PDF, HTML reader, and distribution JPGs (`01.jpg..NN.jpg`), polishing until `visual-qa-critic` signs off 10/10. |

## 2. Mandatory Location & Environment Reference Sync (`refs/loc-*.png`)

Character consistency alone is NOT enough — background/room/vehicle drift breaks cinematic immersion across panels and chapters. Before generating any arc or multi-chapter batch:
1. **Audit Recurring Locations:** List every recurring interior, exterior, and vehicle across the upcoming chapters (e.g., `loc-cadillac-interior.png`, `loc-sheraton-conf.png`, `loc-sea-villa-bedroom.png`, `loc-ly-trang-glasshouse.png`).
2. **Generate Character-Free, Text-Free Location Refs First:** Create clean 16:9 Phong Cách D establishing sheets in `refs/loc-<slug>.png` (NO people, NO text) and QA them with `visual-qa-critic` before chapter generation begins.
3. **Attach `[char ref(s), loc ref]` on EVERY Panel:** Utilize `imageToImageMaxImagesPerPrompt=3`:
   - 0 characters (establishing shot): `[loc-*.png]`
   - 1 character: `[char-*.png, loc-*.png]`
   - 2 characters: `[char-A.png, char-B.png, loc-*.png]`
   - 3+ characters: `[char-main1.png, char-main2.png, loc-*.png]` (describe 3rd character/crowd in text) OR `[char-A, char-B, char-C]` only for tight close-ups where background is bokeh, still echoing the exact `loc-*.png` lighting/materials in the prompt!
4. **Enforce in Visual QA:** `visual-qa-critic` MUST open the scene's `refs/loc-*.png` alongside `raw/p01..p20.png` and flag any panel where walls, furniture, car cabin, windows, or time-of-day lighting diverge from the locked location ref.

## 3. Optional Scale-Up Roles (Season-Scale / Large Batches)

- **`storyboard-director` (`EnableWriteTools=true`):** Reads upcoming novel chapters (`novel/c0NN.txt`) plus ALL 3 Studio Directing Bibles (`references/action-camera-bible.md`, `references/scenery-lighting-bible.md`, `references/acting-pacing-bible.md`), uses **flexible decompressed panel counts (`20–32` panels / chapter — expanding dense action, heist, or emotional chapters to `24–32` panels so every beat is shown visually instead of narrated!)**, crafts theatrical shot lists with 3-Beat combat pacing, 3-layer depth, micro-acting cues, explicit all-ref descriptions, `CAMERA ANGLE OVERRIDE` on tight shots over wide `loc-*.png`, strict LHD vehicle locks, and writes `wf_epNN_s1..sN.json`. **MANDATORY GATE:** Must run `python scripts/preflight_storyboard.py` on every generated batch and resolve all `ERROR`s + actionable `WARN`s before handing off to `flow-producer`!
- **`release-archivist` (`EnableWriteTools=true`, optional `EnableMCPTools=true`):** Updates `reference-bible.md`, creates new character sheets, runs the full-series deliverable & publishing constraint audit (`width <= 2000`, `height <= 8000`, `size <= 10MB`), rebuilds `series-reader.html`, updates `PROGRESS.md` / `progress.json` / `UPLOAD-SCHEDULE.md`, and handles external platform publishing ONLY when explicitly requested by the user.

## 4. Conveyor-Belt Execution Flow (Zero Idle Time)

```text
Wave N:
  [flow-producer]   Generates Ep N raw panels (20-32 panels) across ALL Flow profiles in parallel
                    -> runs stage_flow_batch.py (WebP->PNG + unsparkle on Pro)
                    -> IMMEDIATELY starts Ep N+1 on freed profiles before reporting Ep N done!
                           │
                           ▼
  [visual-qa-critic] Audits ALL raw panels of Ep N via read_file
                    -> REDO panels sent immediately back to [flow-producer]
                    -> Clean panels approved for composition
                           │
                           ▼
  [webtoon-compositor] Reads novel/c0NN.txt + raw panels -> builds compose_epNN.py
                    -> Applies Show-Don't-Tell Narration Diet (<=4 boxes, <=3 floating, <=150w)
                    -> Renders 10-16 dynamic pages + PDF + reader.html + distribution JPGs
                           │
                           ▼
  [visual-qa-critic] Audits ALL composed pages (seg-01..seg-NN) via read_file
                    -> Any micro-polish sent back to [webtoon-compositor] -> re-verified 10/10!
```

## 5. Flow Multi-Account & Watermark (`unsparkle`) Protocol

- **Always call `flow_status` first** and confirm `backgroundMode: true` on each profile.
- **Sync `flow_settings` on every newly connected profile** BEFORE pushing/running jobs (`aspectRatio="16:9"`, `outputCount=1`, `autoDownloadImageQuality="1k"`, `imageModel="🍌 Nano Banana 2.1"`, `imageToImageMaxImagesPerPrompt=3`).
- **Pro Watermark Removal (`unsparkle.exe`):**
  - Never crop away art to hide the corner logo!
  - Flow downloads WebP bytes inside `.jpg`-named files. Always convert to lossless `.png` first, then run `unsparkle.exe <folder>` (handled automatically by `scripts/stage_flow_batch.py --unsparkle`).
  - `unsparkle.exe` checks normalized high-pass correlation (`>= 0.12` Flow / `>= 0.25` Gemini app): clean images without a logo are preserved **byte-for-byte untouched** (zero blur), while watermarked images are restored via exact mathematical reverse alpha-blending `orig = (img - alpha*255) / (1 - alpha)`.
- **MCP Guardrails:**
  - `flow_wait`: ALWAYS `timeoutSec=45` (never `120`, which causes `-32001` timeout).
  - Never touch or close active Google Flow Chrome tabs via `chrome-devtools`.
