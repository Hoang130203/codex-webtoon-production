# Scenery, Lighting, Color-Script & `loc-*.png` Spatial Lock Bible

> **Dành cho:** `storyboard-director`, `flow-producer`, `visual-qa-critic`, và `webtoon-compositor`.
> **Triết lý mỹ thuật:** Phong cách *Theatrical Anime Movie* (Makoto Shinkai × Kyoto Animation) — bối cảnh **không bao giờ là phông nền phẳng chết**, mà là **nhân vật thứ hai** khuếch đại tâm trạng, khóa địa lý tuyệt đối giữa các chương, và dẫn mắt tự nhiên qua chiều sâu 3 lớp.

---

## 1. Bố Cục Chiều Sâu 3 Lớp (`Foreground Bokeh – Midground Focal – Atmospheric Background`)

Tranh AI mặc định rất hay phẳng lì vì đặt nhân vật đứng trơ giữa nền rõ nét đều từ trước ra sau. Để mọi khung tranh trông như **cắt từ phim chiếu rạp 35mm**, hãy luôn cấu trúc 3 lớp rõ rệt:

```text
[LỚP 1: FOREGROUND BOKEH]      → Vật thể sát ống kính (mờ nhẹ f/1.8–f/2.2), tạo cảm giác người đọc đang "đứng trong cảnh"
         ▼
[LỚP 2: MIDGROUND FOCAL]       → Nhân vật chính / hành động cốt lõi (NÉT CĂNG 100%, tương phản ánh sáng cao nhất)
         ▼
[LỚP 3: ATMOSPHERIC BACKGROUND]→ Kiến trúc & môi trường từ loc-*.png (hạ nhẹ độ tương phản, có sương/bokeh/ánh đèn chiều sâu)
```

### Từ Điển 8 Mô-Típ Tiền Cảnh (Foreground Framing Motifs) Sẵn Dùng Cho Prompt

| Mô-típ tiền cảnh | Tác dụng tâm lý & thị giác | Prompt Keyword chuẩn Flow | Hợp nhất với bối cảnh |
|---|---|---|---|
| **1. Rèm voan bay gió** (*Sheer Curtains*) | Mềm mại, mong manh, bí mật phòng kín, ranh giới giữa đêm tối và bình minh. | `billowing translucent cream-ivory sheer balcony curtains drifting softly across right foreground edge in shallow bokeh` | Phòng ngủ biệt thự (`loc-sea-villa-bedroom`) |
| **2. Kính xe đọng mưa & ánh neon** (*Rain-Beaded Glass*) | Noir đô thị, bị vây hãm, cô độc bên trong lồng kính chống đạn. | `beaded rain droplets and streaked neon reflections clinging to tinted armored window glass in close foreground focus` | Xe bọc thép (`loc-cadillac-interior`), phố đêm |
| **3. Cành & đóa hoa xóa phông** (*Soft Poppy / Foliage Stems*) | Vẻ đẹp mê hoặc ẩn chứa nguy hiểm, chiều sâu hữu cơ tự nhiên. | `out-of-focus vivid crimson poppy blossoms and slender green stems framing lower foreground edges in lush f/2.0 bokeh` | Nhà kính Lý Trang (`loc-ly-trang-glasshouse`), vườn |
| **4. Ngưỡng cửa / khung cửa tối** (*Dark Doorway Sill*) | Nghe lén, rình rập, bước vào lãnh địa nguy hiểm (natural vignette). | `framed partially past dark carved-teak doorway jamb / heavy timber sill in deep foreground shadow, voyeuristic depth` | Hành lang, cửa phòng ngủ, cửa phòng họp |
| **5. Vai / vạt áo đối thủ mờ** (*Out-of-Focus Shoulder*) | Tạo chiều sâu OTS đối thoại, cảm giác bị áp đảo bởi vóc dáng khổng lồ (1m90). | `imposing dark-suited shoulder and edge of tailored black collar blurred softly across lower-left foreground framing subject` | Mọi cảnh đối chất 2 người |
| **6. Cạnh bàn kính / ly pha lê** (*Glass Edge / Crystal Rim*) | Sang trọng kiểu hào môn, tách biệt ranh giới thương thuyết lạnh lùng. | `softly blurred gleaming crystal wineglass / transparent glass coffee-table edge catching chandelier specular highlights in lower foreground` | Bàn tiệc (`loc-sea-villa-dining`), nhà kính |
| **7. Khe cửa chớp / nan rèm gỗ** (*Shutter Slats / Blinds*) | Cắt vệt sáng-tối noir cổ điển (film-noir venetian bars), âm mưu gián điệp. | `dramatic diagonal stripes of amber light slicing past dark wooden louver shutter slats across foreground shadows` | Phố cổ Đông Nam Á, phòng thẩm vấn |
| **8. Làn khói / hơi nước mỏng** (*Drifting Steam / Smoke Veil*) | Ấm cúng (món ăn nóng hổi, phòng tắm) hoặc chết chóc (khói súng, tro tàn bom). | `delicate translucent wisps of rising savory steam / curling pale gunsmoke drifting softly across foreground backlight` | Bàn ăn nóng, phòng tắm, sau vụ nổ |

---

## 2. Vòng Cung Bảng Màu Chương (Chapter Color-Script Arcs) & Thời Tiết Kể Chuyện

Đừng để 20 khung của một chương dùng mãi 1 tông sáng nhạt nhẽo! Trước khi viết `build_epNN_wfs.py`, `storyboard-director` phải vẽ **Color-Script Arc gồm 3–4 bảng màu ánh sáng** bám đúng cung cảm xúc của chương:

### 4 Bảng Màu Mẫu (Prestige Noir-Romance & Action Palettes)

| Giai đoạn cảm xúc | Key Light (Ánh sáng chính) | Rim / Fill Light (Ánh viền) | Tông nền `WebtoonPage` | Phối FX `webtoon_kit v2.8` |
|---|---|---|---|---|
| **1. Đêm Quyền Lực / Áp Bức** (*Obsidian Indigo Noir*) | Đèn tường / đèn ngủ vàng hổ phách dịu (`#D97706`) | Ánh trăng xanh thép / đèn phố lạnh (`#38BDF8` / `#1E3A8A`) | `#090C12` – `#0F131A` | `make_vignette`, `make_gutter_connector('smoke')`, `render_mist_ominous` |
| **2. Phục Kích / Bom Nổ / Cháy Đêm** (*Crimson-Amber Inferno*) | Lửa nổ cam-đỏ gắt (`#EA580C` / `#DC2626`) | Đèn pha xanh điện (`#38BDF8`) hoặc phản chiếu neon ướt | `#090C12` | `make_impact_frame('crimson_flash'|'gold_clash')`, `make_anamorphic_flare`, `make_fire_embers_overlay`, `make_chromatic_shock` |
| **3. Bẫy Hoa Giữa Ban Ngày** (*Luminous Daylight Trap*) | Nắng nhiệt đới rực rỡ trong vắt (`#FEF3C7` / `#FFFBEB`) | Đỏ anh túc rực (`#DC2626`) + xanh ngọc núi mù (`#10B981`) | `#FFFFFF` → `#0A0C12` (khi lộ bẫy!) | `make_petals_overlay('crimson_poppy')`, `make_anamorphic_flare` (nắng kính), `make_sonar_ripple` |
| **4. Lắng Đọng / Bình Minh Mềm Lòng** (*Silver-Gold Dawn*) | Nắng sớm vàng trắng xuyên rèm (`#FDE68A`) + hạt bụi sáng | Bóng đổ xanh lam nhạt dịu (`#94A3B8`) | `#FFFFFF` (gutter rộng `240–360px`) | `make_fade_bleed_frame`, `make_gutter_connector('light_beam')`, `make_bokeh_lights('warm_gold')` |

### Thời Tiết & Ánh Sáng Kể Chuyện (Weather-as-Emotion)
- **Mưa đêm xiên góc (`rain`)**: Không chỉ để đẹp — dùng khi nhân vật bị dồn vào đường cùng, đang truy đuổi, hoặc che giấu cảm xúc dưới lớp vỏ lạnh.
- **Nắng sáng cực gắt trong nhà kính (`glaring daylight`)**: Tạo hiệu ứng *tương phản ngược (ironic beauty)* — cạm bẫy chết người diễn ra giữa ánh sáng trong veo rực rỡ càng khiến nỗi bất an sắc lẹm hơn bóng tối!
- **Ánh đèn chùm ấm vs ánh trăng lạnh (Warm/Cold Split)**: Khi 2 nhân vật ở 2 cực cảm xúc trong cùng một phòng (ví dụ Tề Mặc lạnh như băng ở nửa xanh-tối ↔ Ly Tâm ăn ngon lành ở nửa vàng-ấm — kết hợp cực mượt với `make_split_contrast`!).
- **Tia nắng lóe ngang qua mặt kính (`make_anamorphic_flare`)**: Dùng ở đúng 1–2 khoảnh khắc "mở sáng nhận thức" (epiphany) hoặc ánh đèn pha xe lao xuyên màn đêm.

---

## 3. Giao Thức Khóa Không Gian & Nhân Vật `loc-*.png` Thực Chiến (Battle-Tested Flow Lock Protocol)

Sáu quy tắc thép dưới đây được đúc kết trực tiếp từ các lỗi thực tế trên Google Flow (`Nano Banana 2.1`) trong quá trình sản xuất *Đạo Tình* Season 5–6. **Vi phạm bất kỳ quy tắc nào sẽ bị `scripts/preflight_storyboard.py` chặn ngay trước khi sinh ảnh!**

### Quy tắc 1 — Khóa Tên & Mô Tả ĐẦY ĐỦ Mọi Ref Đính Kèm (`ZERO UNANCHORED REFS`)
- Google Flow có xu hướng **bỏ quên ref nhân vật** (rồi vẽ mặt người lạ) nếu prompt chỉ tập trung mô tả `loc-*.png`, HOẶC **tự ý nhét nhân vật thừa vào khung solo** nếu batch đính `[char-A, char-B, loc-*]` mà prompt đó chỉ có mình A!
- **BẮT BUỘC:**
  1. Mọi prompt trong batch phải gọi đích danh **TẤT CẢ** ref filename được đính kèm (`ref_ly_tam_casual.jpg`, `ref_te_mac.jpg`, `ref_loc_*.jpg`) **kèm mô tả ngắn đặc điểm nhận dạng cốt lõi** (kiểu tóc, màu mắt, trang phục) ngay đầu prompt!
  2. Nếu 1–2 khung chỉ có mình Ly Tâm (ví dụ cảnh phòng tắm solo hoặc cúi cận dò máy phát sóng), **TÁCH RIÊNG THÀNH BATCH CHỈ ĐÍNH `[LY_CASUAL, LOC_*]`** — tuyệt đối không để `TE_MAC` treo lơ lửng trong danh sách ref của batch!

### Quy tắc 2 — Mở Đầu Bằng `CAMERA ANGLE OVERRIDE` Cho Mọi Góc Cận / OTS / Đảo Góc
- Vì `loc-*.png` luôn là ảnh toàn cảnh trống không người (wide establishing sheet), nếu bạn chỉ viết *"close-up inside ref_loc_sea_villa_bedroom.jpg"*, Flow rất hay **lì lợm giữ nguyên góc toàn cảnh rộng của `loc-*.png`** rồi nhét 2 nhân vật bé xíu vào xa tít!
- **BẮT BUỘC:** Mọi khung `close-up`, `ECU`, `macro`, `over-the-shoulder (OTS)`, `rearview-mirror POV`, hoặc `reverse-angle` dùng chung với `loc-*.png` phải mở đầu phần đạo diễn bằng công thức:
  ```text
  CAMERA ANGLE OVERRIDE — DO NOT reuse the empty wide angle of ref_loc_<slug>.jpg;
  move camera tightly to [exact lens / close-up / OTS / reverse angle on subject],
  retaining ONLY the exact wall materials, lighting palette, and architectural continuity of ref_loc_<slug>.jpg.
  ```

### Quy tắc 3 — Khóa Hình Học Nội Thất Xe Hơi (`STRICT LHD VEHICLE LOCK`)
- Khi dùng `loc-cadillac-interior.png` (hoặc bất kỳ nội thất ô tô nào), model sinh ảnh cực dễ mắc 3 lỗi kinh điển: vẽ **2 vô-lăng** (mỗi ghế trước 1 cái!), đổi nhầm sang tay lái nghịch (RHD), hoặc vẽ hành khách ghế sau **ngồi quay ngược lưng về kính chắn gió**!
- **BẮT BUỘC:** Dán thẳng khối khóa sau vào hằng số `CADILLAC_*_ENV` của mọi chương có cảnh trong xe:
  ```text
  STRICT VEHICLE GEOMETRY LOCK: Left-Hand-Drive (LHD) luxury sedan cabin with strictly ONE single steering wheel
  on the front-left driver side only (zero duplicate steering wheels), all front and rear occupants seated
  naturally forward-facing in the direction of travel, prominent centered rectangular rearview mirror at top of windshield.
  ```

### Quy tắc 4 — Khóa Đám Đông Cho Hội Trường / Phòng Họp (`POPULATED CROWD LOCK`)
- Vì `loc-sheraton-conf.png` hay `loc-sea-villa-dining.png` là bản tham chiếu **không có người**, nếu prompt chỉ nhắc nhẹ *"during the summit"*, Flow sẽ giữ nguyên căn phòng trống hoác chỉ có đúng 2 nhân vật chính!
- **BẮT BUỘC:** Với mọi cảnh hội nghị, tiệc, sảnh đông người, phải mô tả rõ **số lượng, tư thế và trang phục quần chúng ở tiền/hậu cảnh**:
  > *"POPULATED ROOM LOCK: Override the empty seats of ref_loc_sheraton_conf.jpg — populate the long mahogany table with 12–14 tense seated Southeast Asian syndicate bosses in dark tailored suits and guards standing along the perimeter walls."*

### Quy tắc 5 — Kỷ Luật Khóa Nội Thất Kín (`ENCLOSED INTERIOR REF LOCK`)
- **KHÔNG BAO GIỜ** đính `loc-*-ext.png` (ngoại thất sân vườn/mặt tiền) để vẽ cảnh **hành lang trong nhà / cầu thang kín / sảnh nội bộ** — Flow sẽ tự động biến tường hành lang thành ban công ngoài trời lộ cây cối hoặc mái hiên!
- Luôn đính `loc-*.png` **nội thất kín** tương ứng (ví dụ cánh hành lang đá cẩm thạch trong `loc-sea-villa-dining.png`, hoặc tạo riêng `loc-hotel-corridor.png` trước khi vào đợt vẽ).

### Quy tắc 6 — Kiểm Duyệt Tự Động Trước Khi Bấm Chạy (`Pre-Flight Gate`)
Trước khi gửi bất kỳ `wf_epNN_*.json` nào cho `flow-producer`, **BẮT BUỘC** chạy:
```bash
python "G:\My Drive\MangaStudio\codex-webtoon-production\scripts\preflight_storyboard.py" "D:\VideoImageAI\dao-tinh-styleD" --glob "wf_epNN_*.json"
```
- `0 ERRORS` là điều kiện cứng để khởi chạy Flow.
- Đồng thời thay mọi từ nhạy cảm bộ lọc an toàn (`opium` → `crimson poppies`, `strangle` → `grip collar/wrist`, `naked/nude` → `100% fully and modestly clothed in buttoned lounge shirt`).
