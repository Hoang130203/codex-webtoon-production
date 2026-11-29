# `codex-webtoon-production` — Manhwa / Webtoon Production Skill & `webtoon_kit` v2.5

Agent Skill tái sử dụng cho **Codex CLI**, **Claude Code**, và **Antigravity** để chuyển thể chương tiểu thuyết thành **truyện tranh cuộn dọc chuẩn Manhwa Hàn Quốc** (*Solo Leveling: Ragnarok* aesthetic) với tiếng Việt chuẩn 100%, kiểm soát chủ thể lời thoại, góc máy điện ảnh dọc và thư viện đồ họa `webtoon_kit` v2.5 tích hợp sẵn.

## Tính năng cốt lõi (`scripts/webtoon_kit/`)

| Nhóm | Số lượng | Chi tiết |
|---|---|---|
| **Khung động (`frames.py`)** | **18 presets + 3 splits** | `full_bleed`, `bordered_wide`, `slant_top/bottom_r/l`, `slant_slash`, `shard_diag_r/l`, `hero_tall`, `tall_poster`, `hero_closeup`, `cinema_slit`, `strobe_strip`, `inset_left/right`, `inset_overlap_br/bl` (`knockout_halo`), `make_duo_staggered`, `make_diptych_diagonal`, `make_triple_reaction` |
| **Tách nền nhân vật xuyên khung (`cutouts.py`)** | **3 chế độ** | `extract_white_bg_cutout` (BFS flood-fill từ viền giữ nguyên áo sơ mi trắng bên trong, tùy chọn `sticker_halo_px`, `drop_shadow`, `bottom_fade_ratio`) + `make_spotlight_backdrop` (`vertical_band`, `radial_halo`, `diag_ribbon`) |
| **Bóng thoại (`balloons.py`)** | **10 bộ vẽ (13 sắc thái)** | `classic`, `translucent`, `dark`, `soft`, `connected_duo`, `jagged_shout`, `whisper_dashed`, `wobbly_nervous`, `cloud_thought`, `group_chorus`, `starburst_monologue`, `system_hud`, `editorial_tag` |
| **SFX tiếng Việt phá khung (`sfx.py`)** | **6 phong cách** | `impact`, `fire_crimson`, `neon_dark`, `ice_crystal`, `ambient`, `vertical_stack` |
| **Hiệu ứng & Hào quang (`backdrops.py`)** | **7 FX + 5 Auras** | `gradient`, `speed_lines`, `motion_streaks`, `vignette`, `impact_flash`, `screentone_gloom` (`gloom_bars`/`halftone_top`), `aura_glow` (`ice`, `spirit`, `void`, `gold`, `danger`) — hỗ trợ cắt khít mép nghiêng (`clip_corners`) |
| **Khuôn mẫu cảnh (`layouts.py`)** | **8 Scene Archetypes** | `OPENING_ESTABLISH`, `DIALOGUE_BANTER`, `COMEDY_DEADPAN`, `ACTION_IMPACT`, `AURA_REVEAL_DARK`, `EMOTIONAL_QUIET`, `WHISPER_CONSPIRACY`, `CHARACTER_SPOTLIGHT_CUTOUT` |
| **Font tiếng Việt (`fonts/`)** | **4 font SIL-OFL** | `BarlowCondensed-Bold`, `BarlowCondensed-ExtraBold`, `BarlowCondensed-SemiBold`, `PatrickHand-Regular` (kiểm định 100% dấu Việt, 0 lỗi ô vuông) |

## Bảng mẫu thành phần (Master Component Catalog)

| Khung động, Chia khung & Hiệu ứng FX | 10 Kiểu Bóng thoại & 6 Phong cách SFX |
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
├── SKILL.md                          # Điểm vào chính của skill
├── agents/openai.yaml                # Metadata cho Codex agent
├── references/
│   ├── cinematography.md             # Cẩm nang góc máy, 8 Archetype & công thức prompt (EN)
│   ├── directing-bible-vi.md         # Cẩm nang Đạo diễn, Góc máy & Mỹ thuật chi tiết (VI)
│   ├── production.md                 # Schema storyboard & kiểm định nguồn
│   └── automanga.md                  # Tích hợp TT_AutoManga (tùy chọn)
├── scripts/
│   ├── balloon_geometry.py           # Bộ tính hình học đuôi bóng thoại tránh va chạm mặt/tay
│   ├── test_balloon_geometry.py      # 6 unit tests hình học đuôi
│   └── webtoon_kit/                  # Thư viện dựng trang manhwa v2.5 + 4 font Việt + 7 unit tests
└── assets/                           # Ảnh bảng mẫu Catalog v2
```

## Chạy kiểm thử

Yêu cầu Python 3.10+ và `Pillow` (`pip install pillow`):

```bash
python scripts/test_balloon_geometry.py
python scripts/webtoon_kit/test_webtoon_kit.py
```
