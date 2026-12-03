# `codex-webtoon-production` — Manhwa / Webtoon Production Skill & `webtoon_kit` v2.8

Agent Skill tái sử dụng cho **Codex CLI**, **Claude Code**, và **Antigravity** để chuyển thể chương tiểu thuyết thành **truyện tranh cuộn dọc chuẩn Manhwa Hàn Quốc** (hành động, đời thường, lẫn ngôn tình tâm lý – cẩu huyết cao cấp) theo nguyên tắc **Show, Don't Tell** (giãn `20–32` khung/chương, tối đa `<= 4` hộp dẫn truyện / `<= 150` từ dẫn truyện), tiếng Việt chuẩn 100%, quy trình **đa tác nhân (Multi-Agent Studio Pipeline)**, kiểm soát chủ thể lời thoại, góc máy điện ảnh dọc và thư viện đồ họa **`webtoon_kit` v2.8** tích hợp sẵn.

## Tính năng cốt lõi (`scripts/webtoon_kit/` & `scripts/`)

| Nhóm | Số lượng | Chi tiết |
|---|---|---|
| **Khung động (`frames.py`)** | **18 presets + 3 splits + 4 v2.7 frames** | `full_bleed`, `bordered_wide`, `slant_top/bottom_r/l`, `slant_slash`, `shard_diag_r/l`, `hero_tall`, `tall_poster`, `hero_closeup`, `cinema_slit`, `strobe_strip`, `inset_left/right`, `inset_overlap_br/bl`, `make_duo_staggered`, `make_diptych_diagonal`, `make_triple_reaction`, **`make_fade_bleed_frame`**, **`make_eye_clash_duo`**, **`make_gutter_inset`**, **`make_split_contrast`** |
| **Tách nền nhân vật xuyên khung (`cutouts.py`)** | **3 chế độ** | `extract_white_bg_cutout` (BFS flood-fill từ viền giữ nguyên áo sơ mi trắng bên trong, tùy chọn `sticker_halo_px`, `drop_shadow`, `bottom_fade_ratio`) + `make_spotlight_backdrop` (`vertical_band`, `radial_halo`, `diag_ribbon`) |
| **Bóng thoại, HUD & Chú thích (`balloons.py`)** | **19 bộ vẽ (24+ sắc thái)** | `classic`, `translucent`, `dark`, `soft`, `connected_duo`, `jagged_shout`, `whisper_dashed`, `wobbly_nervous`, `cloud_thought`, `group_chorus`, `starburst_monologue`, `system_hud`, `editorial_tag`, `phone_voice`, `narration_card`, `ominous_dark`, `soft_whisper`, **`render_floating_thought`**, **`render_mist_ominous`**, **`render_emotion_stamp`**, **`render_countdown_hud`**, **`render_margin_aside`** (chú thích lề viết tay v2.8) |
| **SFX tiếng Việt phá khung (`sfx.py`)** | **9 kiểu + SFX cong v2.8** | `impact`, `fire_crimson`, `neon_dark`, `ice_crystal`, `ambient`, `vertical_stack`, `heartbeat_crimson`, `shatter_sharp`, `whisper_soft` + **`render_curved_sfx`** (chữ SFX chạy theo quỹ đạo cong điện ảnh) |
| **Hiệu ứng điện ảnh & Hào quang (`backdrops.py`)** | **19 FX + 5 Auras** | `gradient`, `speed_lines`, `motion_streaks`, `vignette`, `impact_flash`, `screentone_gloom`, `snowfall`, `rain`, `bokeh_lights`, `glass_shatter`, `aura_glow` (`ice`/`spirit`/`void`/`gold`/`danger`), **`make_fire_embers_overlay`**, **`make_petals_overlay`**, **`make_sonar_ripple`**, **`make_chromatic_shock`**, **`make_gutter_connector`**, **`make_impact_frame`**, **`make_camera_shake`**, **`make_anamorphic_flare`** |
| **Khuôn mẫu cảnh (`layouts.py`)** | **12 Scene Archetypes** | `OPENING_ESTABLISH`, `DIALOGUE_BANTER`, `COMEDY_DEADPAN`, `ACTION_IMPACT`, `AURA_REVEAL_DARK`, `EMOTIONAL_QUIET`, `WHISPER_CONSPIRACY`, `CHARACTER_SPOTLIGHT_CUTOUT`, `MELODRAMA_TENSION`, **`PSYCHOLOGICAL_CONFRONTATION`**, **`COUNTDOWN_THRILLER`**, **`MEMORY_FLASHBACK`** |
| **Kiểm duyệt kịch bản tự động (`preflight_storyboard.py`)** | **Pre-Flight Linter** | Chặn tự động lỗi thiếu ref bối cảnh (`loc-*.png`), quên neo nhân vật (`char-*.png`), quên khóa xe tay lái nghịch (LHD), quên `CAMERA ANGLE OVERRIDE`, lỗi chữ cấm và từ khóa nhạy cảm trước khi sinh ảnh |
| **Font tiếng Việt (`fonts/`)** | **4 font SIL-OFL** | `BarlowCondensed-Bold`, `BarlowCondensed-ExtraBold`, `BarlowCondensed-SemiBold`, `PatrickHand-Regular` (kiểm định 100% dấu Việt, 0 lỗi ô vuông) |

## Bảng mẫu thành phần (Master Component Catalog)

| Khung động, Chia khung & Hiệu ứng FX | 14 Kiểu Bóng thoại & 9 Phong cách SFX |
|---|---|
| ![Catalog 1](assets/catalog-p1-frames-fx.png) | ![Catalog 2](assets/catalog-p2-balloons-sfx.png) |

## Cài đặt nhanh (Codex CLI / Claude Code / Antigravity)

Clone trực tiếp vào thư mục skills của công cụ bạn đang dùng:

```bash
# Codex CLI (cá nhân toàn máy)
git clone https://github.com/Hoang130203/codex-webtoon-production.git ~/.codex/skills/codex-webtoon-production

# Antigravity (trong workspace dự án)
git clone https://github.com/Hoang130203/codex-webtoon-production.git .agents/skills/codex-webtoon-production

# Claude Code (trong workspace dự án)
git clone https://github.com/Hoang130203/codex-webtoon-production.git .claude/skills/codex-webtoon-production
```

## Cấu trúc thư mục

```text
codex-webtoon-production/
├── SKILL.md                          # Điểm vào chính của skill (Show, Don't Tell + v2.8)
├── agents/openai.yaml                # Metadata cho Codex agent
├── references/
│   ├── cinematography.md             # Cẩm nang góc máy, 12 Archetype & công thức prompt (EN)
│   ├── directing-bible-vi.md         # Cẩm nang Đạo diễn, Góc máy & Mỹ thuật chi tiết (VI)
│   ├── action-camera-bible.md        # Cẩm nang quay hành động, 3-Beat & trục 180°
│   ├── scenery-lighting-bible.md     # Cẩm nang bối cảnh, ánh sáng & khóa không gian loc-*.png
│   ├── acting-pacing-bible.md        # Cẩm nang diễn xuất vi mô & nhịp cuộn dọc / khoảng thở
│   ├── template-use-cases-v27.md     # Sổ tay chọn mẫu v2.7/v2.8 & ngưỡng chống lạm dụng hiệu ứng
│   ├── multi-agent-pipeline.md       # Quy trình dây chuyền đa tác nhân (Flow/QA/Compositor)
│   ├── production.md                 # Schema storyboard & kiểm định nguồn
│   └── automanga.md                  # Tích hợp TT_AutoManga (tùy chọn)
├── scripts/
│   ├── preflight_storyboard.py       # Bộ lint kiểm duyệt prompt/workflow trước khi sinh ảnh
│   ├── balloon_geometry.py           # Bộ tính hình học đuôi bóng thoại tránh va chạm mặt/tay
│   ├── test_balloon_geometry.py      # Unit tests hình học đuôi & tránh vật cản
│   └── webtoon_kit/                  # Thư viện dựng trang manhwa v2.8 + 4 font Việt + unit tests
└── assets/                           # Ảnh bảng mẫu Catalog v2.8
```

## Chạy kiểm thử

Yêu cầu Python 3.10+ và `Pillow` (`pip install pillow`):

```bash
python scripts/test_balloon_geometry.py
python scripts/webtoon_kit/test_webtoon_kit.py
python scripts/preflight_storyboard.py --help
```
