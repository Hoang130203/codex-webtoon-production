# Cẩm Nang Đạo Diễn, Góc Máy & Mỹ Thuật Webtoon / Manhwa (`webtoon_kit` v2)

Tài liệu tiêu chuẩn hóa **ngôn ngữ điện ảnh dọc (vertical-scroll cinematography)**, **bố cục khung**, **nét vẽ**, **ánh sáng/bảng màu**, **bóng thoại** và **công thức prompt vẽ tranh** cho dự án *Nam Lạc 2020: Lớp 11A Toàn Trùng Sinh, Riêng Tôi Giấu Nghề* (tham chiếu chuẩn *Solo Leveling: Ragnarok* & manhwa hành động/đời thường Hàn Quốc hiện đại).

> **Nguyên tắc gốc:** Phá bỏ hoàn toàn lỗi "4 khung chữ nhật ngang 2:1 đều nhau" kiểu truyện cắt ghép. Mỗi cảnh phải có **một mục tiêu cảm xúc duy nhất**, và **góc máy + hình dáng khung + khoảng nghỉ cuộn dọc + nét vẽ + màu sắc** phải phục vụ chung mục tiêu đó.

---

## 1. Từ Điển 10 Góc Máy (Camera Angles) Cho Truyện Cuộn Dọc

| Góc máy (Shot / Angle) | Hiệu quả tâm lý & kể chuyện | Khi nào dùng trong *Lớp 11A* | Khung `webtoon_kit` tương ứng |
|---|---|---|---|
| **1. ELS — Toàn cảnh cực rộng** (*Extreme Long Shot*) | Đặt địa lý, quy mô, sự nhỏ bé của nhân vật giữa không gian hoặc thời không. | Mở chương lớp 11A, toàn sân thể dục, Dòng Sông Thời Không. | `full_bleed` hoặc `tall_poster` |
| **2. Low-Angle / Worm's-Eye** (*Góc hất từ dưới lên*) | Thần hóa sức mạnh, áp lực uy hiếp, khí thế Đế Vương/Tu Tiên. | Trần Dạ chém sông thời gian, Hoàng Nam ép Kiệt, Nguyệt Dao lộ Hàn Khí. | `hero_tall`, `tall_poster`, `slant_top_r` |
| **3. High-Angle / Bird's-Eye** (*Góc chúi từ trên xuống*) | Cô lập, yếu thế, bị bao vây, hoặc cái nhìn toàn cảnh kiểu thám tử/điều tra. | Kiệt ngã sấp mặt trên đường chạy, lớp 11A hoảng loạn khi linh khí rò rỉ. | `bordered_wide`, `full_bleed` |
| **4. Dutch Tilt** (*Nghiêng trục 10°–20°*) | Bất ổn, nguy hiểm sắp nổ, hoang tưởng, hoặc đà lao vọt. | Kiệt lao bứt tốc vòng hai, Dật nghi ngờ bánh mì có độc, giây trước khi đập bàn. | `slant_top_l`, `slant_slash`, `shard_diag_r/l` |
| **5. OTS — Qua vai** (*Over-the-Shoulder*) | Đưa người đọc đứng sau vai nhân vật, tạo chiều sâu đối thoại và góc nhìn lén lút. | Dật & Linh thì thầm sau cửa lớp nhìn xuống bàn cuối, Dạ & Dao nói chuyện ở hàng chờ. | `full_bleed`, `hero_tall` |
| **6. ECU — Cận cảnh cực đại** (*Extreme Close-Up*) | Dồn 100% sự chú ý vào 1 tín hiệu nhỏ: ánh mắt, tay run, vết lõm hộp sữa, ngòi bút gãy. | Vết hằn 5 ngón tay trên bàn gỗ, kẹp hoa trắng, compa bật lưỡi, ánh mắt lạnh của Dao. | `cinema_slit`, `strobe_strip`, `inset_overlap_br/bl` |
| **7. Scroll-Reveal Drop** (*Khung cao kéo dọc*) | Tận dụng thao tác vuốt điện thoại: từ đầu xuống chân hoặc từ bầu trời xuống mặt đất, mở lộ bất ngờ ở cuối khung. | Xuất hiện của Trần Dạ Bản Nguyên, thú 3 đầu trong hồi ức, toàn thân Nguyệt Dao đứng cạnh bàn cuối. | `tall_poster` (với tranh sinh mới tỉ lệ `2:3` hoặc `9:16`) |
| **8. Face-Off Split** (*Cắt đôi đối đầu*) | Đặt 2 luồng cảm xúc/2 nhân vật đối lập va chạm trực tiếp trong cùng một nhịp mắt. | Dạ vs Dao ở sân thể dục, Dạ vs Tùng tranh hộp sữa, Dật vs Linh tranh luận. | `duo_staggered`, `diptych_diagonal` |
| **9. Strobe Cut / Triple Beat** (*Cắt nhịp liên hoàn*) | Tăng tốc nhịp hành động (3 khung siêu mảnh liên tiếp) hoặc tạo cú "sốc đồng thanh" hài hước. | 3 gương mặt học sinh quay phắt lại nhìn, chuỗi bước chạy — vấp vạch vôi — ngã. | `strobe_strip` (xếp sát 25–40px), `triple_reaction` |
| **10. Trục 180° & Sightline Lock** (*Khóa hướng nhìn*) | Nếu A ở trái nhìn sang phải, B ở phải nhìn sang trái thì **giữ nguyên suốt cảnh** (VD: trong lớp 11A, Tùng luôn ngồi ghế **lối đi**, Dạ luôn ngồi ghế **cửa sổ**). | Mọi cảnh đối thoại hai người, cảnh đảo góc trong lớp học. | Áp dụng xuyên suốt mọi preset |

---

## 2. Ma Trận Đạo Diễn Theo 7 Thể Loại Cảnh (Scene-Type Directing Matrix)

Mỗi phân đoạn trong kịch bản phải gán **1 Archetype** trong `webtoon_kit.SCENE_ARCHETYPES` để đồng bộ từ bố cục khung đến nét vẽ và màu sắc:

### A. Cảnh Hành Động & Va Chạm (`ACTION_IMPACT`)
*Ví dụ: Hoàng Nam ấn nứt bàn gỗ, Kiệt lao nước rút rồi ngã sấp mặt, rút ghế đánh động, giao chiến linh thú.*
- **Bố cục khung:** Đổi từ rộng sang góc nghiêng nhọn rồi bùng nổ — `slant_top_l` → `shard_diag_r` → `strobe_strip` → `hero_closeup` / `full_bleed`.
- **Khoảng nghỉ (Gutter):** Rất hẹp (**30–110px**) để tăng tốc độ vuốt và tạo cảm giác dồn dập.
- **Góc máy:** Dutch tilt 15° → foreshortening (phóng đại nắm đấm/bàn chân sát ống kính) → ECU điểm va chạm.
- **Nét vẽ (Linework):** Nét đậm-nhạt tương phản mạnh (**thick foreground contour** cho tay/vũ khí/vật thể lao tới, nét mảnh vỡ/speed-stroke ở nền).
- **Ánh sáng & Màu sắc:** Rim-light gắt (viền sáng trắng/cam/đỏ), bóng đổ cứng (hard cel shadow), nền tối hoặc làm mờ chuyển động (*motion blur*) để bật chủ thể.
- **Bóng thoại & SFX:** `jagged_shout`, `impact_flash`, `speed_lines`, `motion_streaks`, SFX phá mép khung `fire_crimson` / `impact` / `vertical_stack`.

### B. Cảnh Đối Thoại Nhanh / Đấu Khẩu (`DIALOGUE_BANTER`)
*Ví dụ: Dạ và Tùng giành hộp sữa không đường, Cô Phương nhắc kiểm tra, Dạ trò chuyện cùng Dao.*
- **Bố cục khung:** Tránh xếp 4 khung ngang giống hệt nhau! Dùng `full_bleed` (2-shot) → **`duo_staggered`** (2 cột dọc so le trái/phải) → `full_bleed` (reaction) → `bordered_wide` (hạ nhịp).
- **Khoảng nghỉ (Gutter):** Trung bình (**150–230px**), cho bóng thoại **đè qua mép khung** (border-straddling) để dẫn mắt tự nhiên theo đường ziczac trái → phải.
- **Góc máy:** Establish 2-shot → OTS / Medium Close-Up luân phiên (giữ chặt trục 180°) → Close-up đòn kết.
- **Nét vẽ:** Nét đều, sạch, mượt (tập trung độ biểu cảm lông mày, khóe miệng, ánh mắt và ngôn ngữ tay).
- **Ánh sáng & Màu sắc:** Sáng tự nhiên, ấm áp học đường; hạ chi tiết phông nền phía sau nhân vật đang nói (soft depth-of-field) để gương mặt sạch và dễ đọc.
- **Bóng thoại & SFX:** `classic` oval nhỏ gọn (3–5 từ/dòng), `connected_duo` tách câu dài thành 2 bóng nối số 8, **`dark` (nền đen chữ trắng)** cho câu chốt lạnh lùng kiểu *"KHÔNG CHO."* hoặc *"KHÁT TỪ LÂU LẮM RỒI."*

### C. Cảnh Hài Hước / Tỉnh Bơ / Hoang Tưởng (`COMEDY_DEADPAN`)
*Ví dụ: Thắng bóp gãy bút bi, Hàn Lập Dật rút compa phòng vệ chỉ vì bị mượn tẩy, Kiệt bị Hệ Thống trừ tiền, Hạo Phong ho khục.*
- **Bố cục khung:** Tạo độ tương phản "nghiêm túc → vỡ trận" bằng **`bordered_wide` + `inset_overlap_br`** (khung phóng to vật thể gây hài nổi hẳn lên trên với viền trắng knockout), **`triple_reaction`** (3 khuôn mặt sững sờ), hoặc **`cinema_slit`** cắt ngang đôi mắt vô hồn.
- **Khoảng nghỉ (Gutter):** Gọn và giật nhịp (**95–180px**); để 1 khung dài xây kỳ vọng rồi cắt đột ngột sang khung nhỏ/khung lồng để đánh "punchline".
- **Góc máy:** Bắt đầu bằng góc nghiêm trọng giả tạo (low-angle, cận mặt đầy kịch tính) → cắt sang góc thẳng đơ (flat deadpan front view) hoặc cận vật thể vô lý (cục tẩy, ngòi bút gãy).
- **Nét vẽ:** Có thể phóng đại nhẹ nét biểu cảm (giọt mồ hôi, nét run ở tay, mắt trợn/mắt cá chết) và tối giản phông nền thành mảng màu phẳng hoặc họa tiết comic.
- **Ánh sáng & Màu sắc:** Giảm bão hòa nền sang xám lạnh khi đánh cú sốc tâm lý, phủ **`screentone_gloom`** (`gloom_bars` sọc u ám hoặc `halftone_top` chấm bi) lên đầu nhân vật hoang tưởng.
- **Bóng thoại & SFX:** `wobbly_nervous` (viền run rẩy cho giọng lắp bắp), `cloud_thought` (đám mây suy nghĩ), `system_hud` (bảng phạt tiền), SFX `impact` / `ambient` nhỏ tinh tế.

### D. Cảnh Hào Quang / Hồi Ức / Áp Lực Tu Tiên (`AURA_REVEAL_DARK`)
*Ví dụ: Dạ bước chứng Đạo Bản Nguyên, chém Dòng Sông Thời Không, ký ức Thú 3 Đầu, áp lực Đế Vương.*
- **Bố cục khung:** **Đổi màu nền toàn trang sang Đen Hư Vô (`#090C12`)** bằng dải chuyển mượt `make_gradient_strip('#FFFFFF', '#090C12')`. Khung bỏ viền đen hoặc không viền (`border_width=0`), dùng `tall_poster` → `slant_bottom_r` → `slant_slash` → `full_bleed`.
- **Khoảng nghỉ (Gutter):** Rộng và giàu khí quyển (**100–240px**), để lời độc thoại không khung trôi thẳng trên nền đen như điện ảnh.
- **Góc máy:** Worm's-eye hất ngược khổng lồ, bóng ngược sáng (backlit silhouette), góc chém chéo toàn khung.
- **Nét vẽ:** Đậm mảng tối (*chiaroscuro / heavy blacks*), ít nét thừa, chỉ vẽ sáng viền tóc, viền vai và nguồn năng lượng.
- **Ánh sáng & Màu sắc:** Bảng màu **đơn sắc tối + đúng 1 màu điểm nhấn nguyên tố** (`AURA_PALETTES`):
  - Trần Dạ (Bản Nguyên): Tím hư vô `#8B5CF6` / Trắng ánh sao
  - Nguyệt Dao (Hàn Khí): Xanh băng `#7DD3FC` / Trắng tuyết
  - Linh khí rò rỉ: Xanh ngọc `#34D399`
  - Hệ thống / Thần uy: Xanh cyan `#38BDF8` / Vàng kim `#FBBF24`
  - Sát khí / Hoàng Nam: Đỏ thẫm `#EF4444`
- **Bóng thoại & SFX:** `starburst_monologue(dark_mode=True)` (tuyệt đối KHÔNG dùng hộp chữ nhật trắng!), bóng `dark`, SFX `neon_dark` hoặc `ice_crystal`, lớp phủ `aura_glow` + `vignette`.

### E. Cảnh Thì Thầm / Âm Mưu / Theo Dõi (`WHISPER_CONSPIRACY`)
*Ví dụ: Dật & Linh nép cạnh sọt rác cửa sau bàn về Trần Dạ, Thắng hỏi Hạo Phong về Khổ Hải.*
- **Bố cục khung:** Chuyển nền sang **Xám Điệp Viên (`#5D6470`)** để tách biệt hẳn với không khí vui vẻ ngoài lớp. Dùng `bordered_wide` (toàn cảnh góc khuất) → `hero_tall` (chụm đầu) → `diptych_diagonal` (đối lập quan điểm) → `full_bleed` + **`inset_overlap_br`** (zoom thám tử thẳng vào mục tiêu ở bàn cuối!).
- **Khoảng nghỉ (Gutter):** Chặt và kín đáo (**110–180px**).
- **Góc máy:** OTS nhìn xuyên qua kẽ vai/dây balo, góc khuất cạnh tường, ánh mắt liếc ngang sắc bén.
- **Nét vẽ:** Nét mảnh sắc, đổ bóng tối mạnh dưới hốc mắt và dưới cằm (under-brow shadow).
- **Ánh sáng & Màu sắc:** Giảm độ ấm ánh nắng xuống tông lạnh/xám rêu nhẹ, phủ `vignette` bo tối bốn góc khung.
- **Bóng thoại & SFX:** **`whisper_dashed`** (viền nét đứt đặc trưng của thì thầm), `cloud_thought`, `editorial_tag` ghi địa điểm/thời gian, `ambient` SFX (`sột soạt...`).

### F. Cảnh Cảm Xúc Sâu Lắng / Lặng Người (`EMOTIONAL_QUIET`)
*Ví dụ: Nguyệt Dao nhận ra Trần Dạ, lời thề "đến lượt tôi che chở", khoảnh khắc yên tĩnh bên hộp sữa cuối chương 2.*
- **Bố cục khung:** Chậm và thoáng — `inset_left` (nhỏ, cô đọng) → `cinema_slit` (ánh mắt / bàn tay) → `full_bleed` → `hero_tall` (chân dung tĩnh).
- **Khoảng nghỉ (Gutter):** Rất rộng (**220–380px**). Trong webtoon, **khoảng trắng chính là nhịp thở và sự im lặng**. Đừng nhồi chữ vào khoảng nghỉ!
- **Góc máy:** Cận cảnh vật kỷ niệm (ngọc bội, hoa cài tóc, hộp sữa) → góc máy ngang tầm mắt dịu dàng → góc hơi lùi rộng để nhân vật "thở".
- **Nét vẽ:** Nét cực mảnh, mềm, nhấn độ trong của tròng mắt và sợi tóc bay.
- **Ánh sáng & Màu sắc:** Ánh nắng chiều vàng nhạt (*golden-hour rim light*) hoặc sương sáng bokeh nhẹ (`aura_glow('ice', max_alpha=90)`), tương phản dịu.
- **Bóng thoại & SFX:** `soft` oval, `connected_duo` ngắn ngắt nhịp xúc động, hoặc **chữ viết tay không khung** (`font_key='hand'`) cho câu kết chương.

### G. Cảnh Mở Chương / Thiết Lập Không Gian (`OPENING_ESTABLISH`)
*Ví dụ: Trang 1 chương 1 — lớp 11A, quạt trần, bảng xanh, Cô Phương.*
- **Bố cục khung:** `full_bleed` (toàn cảnh) → `cinema_slit` (chi tiết âm thanh/thị giác: quạt trần, đồng hồ) → `slant_top_r` (dẫn nhịp vào chủ thể) → `hero_tall` (nhân vật mở thoại đầu tiên).
- **Bóng thoại & SFX:** Tiêu đề chữ in đậm thoáng không khung (`BarlowCondensed-ExtraBold`), `editorial_tag` nhỏ nếu cần mốc thời gian, SFX `ambient` phá mép khung.

### H. Cảnh Nhân Vật Không Cảnh / Phá Mép Khung (`CHARACTER_SPOTLIGHT_CUTOUT` — DÙNG CÓ CHỌN LỌC!)
*Lưu ý quan trọng: Chỉ dùng **tối đa 1–2 nhịp đắt giá/chương** (cao trào cảm xúc, cận mặt biểu cảm mạnh, hoặc cú ra đòn phá mép khung). **Không áp dụng cho cảnh sinh hoạt/đối thoại bình thường.***
- **QUY TẮC CẤM (Tránh lỗi "búp bê giấy lạc lõng"):**
  - **CẤM** lấy dáng đứng thẳng đơ toàn thân (kiểu ảnh character reference sheet) thu nhỏ rồi thả trơ trọi giữa khoảng trắng trống rỗng — nhìn cực kỳ lạc lõng và giống thẻ nhân vật game hơn là truyện tranh!
- **2 cách dùng ĐÚNG chuẩn manhwa:**
  1. **Cận mặt / Bán thân phóng lớn hòa nền (*Large Asymmetric Portrait Dissolve*):** Phóng lớn gương mặt/bán thân giàu biểu cảm chiếm **65–85% chiều ngang trang**, đặt lệch tâm, hòa mượt mép dưới (`bottom_fade_ratio=0.22–0.28`) vào khoảng trắng/đen + 1 câu độc thoại đắt giá.
  2. **Phá mép động (*Kinetic Edge Break*):** Chỉ dùng khi nhân vật đang có **chuyển động thật** (quay phắt đầu, giơ tay, vung vật thể, bùng aura) để đầu/tay/vũ khí trồi nhẹ vượt mép trên của **chính khung tranh đó**, không dán đè kiểu sticker lên khung không liên quan.
- **Công thức Prompt cho `image_generation`:**
  > *"Tight dramatic bust-up / close-up Korean manhwa character portrait on pure solid `#FFFFFF` white background, asymmetric angle, expressive eyes and wind-swept hair/dynamic gesture (NEVER a stiff front-facing standing pose), soft atmospheric rim light, strictly wordless."*

---

## 3. Quy Tắc Vàng Khi Vẽ Tranh Mới Bằng Codex Imagegen (Tránh Lỗi "4 Thanh Ngang Bằng Nhau")

Lý do bản cũ Chương 1–3 bị "đều đều" ở tầng tranh gốc là vì mỗi ảnh `887x1774` bị chia làm **4 khung ngang 2:1 giống hệt nhau**. Với các chương mới (từ Chương 4 trở đi hoặc khi vẽ lại cảnh đinh):

1. **KHÔNG ép 4 khung ngang đều trong 1 ảnh nữa.** Hãy sinh tranh theo **tỉ lệ khung thực của đạo diễn**:
   - **Cảnh đinh / Hero / Hào quang / Scroll-Reveal:** Sinh **1 ảnh đơn dọc (`2:3` hoặc `3:4`)** cho duy nhất 1 khung `tall_poster` hoặc `hero_tall`!
   - **Cảnh đối thoại / nhịp nhanh:** Sinh **2 khung tỉ lệ khác nhau** (ví dụ: 1 khung vuông/dọc `4:5` + 1 khe cận cảnh `21:9`), hoặc 2 ảnh tách biệt để `webtoon_kit` ghép `duo_staggered` / `diptych_diagonal`.
2. **Công thức Prompt Đạo Diễn (Directing Prompt Formula) cho `image_generation`:**
   ```text
   [SHOT & CAMERA ANGLE] + [COMPOSITION & NEGATIVE SPACE FOR BUBBLES] +
   [CHARACTER IDENTITY FROM REF + EXACT POSE/EXPRESSION/EYELINE] +
   [LIGHTING, LINEWORK & COLOR PALETTE FOR SCENE ARCHETYPE] +
   [STRICT WORDLESS RULE]
   ```
   - **Mẫu Prompt Cảnh Hành Động (`ACTION_IMPACT`):**
     > *"Dynamic 15-degree Dutch-tilt low-angle vertical 3:4 manhwa panel. Leave clean upper-left sky space for speech bubble. [Character from ref] lunging forward with foreshortened hand toward camera, heavy dynamic ink weight on foreground silhouette, crisp cel shading with stark orange-white rim light, subtle directional motion blur in background. Pure wordless comic art, no text, no bubbles, no SFX."*
   - **Mẫu Prompt Cảnh Hào Quang Tối (`AURA_REVEAL_DARK`):**
     > *"Monumental worm's-eye vertical 2:3 Korean action manhwa key panel (Solo Leveling aesthetic). Deep obsidian chiaroscuro background, backlit silhouette of [Character from ref], razor-sharp glowing ice-cyan/void-violet rim light and drifting ember particles, dramatic negative space at top and bottom for dark-mode fade. Pure wordless artwork, zero lettering."*
   - **Mẫu Prompt Cảnh Đối Thoại Học Đường (`DIALOGUE_BANTER`):**
     > *"Clean Korean school-life manhwa medium close-up, eye-level over-the-shoulder angle preserving 180-degree left-to-right eyeline. Crisp delicate linework, warm sunlit classroom bokeh background with shallow depth of field, generous uncluttered upper headroom above characters for straddling speech ovals. Preserve exact character face, hair, uniform from reference sheet. Strictly wordless."*

---

## 4. Tóm Tắt Kho Thành Phần `webtoon_kit` v2 Đã Sẵn Sàng

| Nhóm | Số lượng | Thành phần chính |
|---|---|---|
| **Khung động (`frames.py`)** | **18 presets + 3 splits** | `full_bleed`, `bordered_wide`, `slant_top_r/l`, `slant_bottom_r/l`, `slant_slash`, `shard_diag_r/l`, `hero_tall`, `tall_poster`, `hero_closeup`, `cinema_slit`, `strobe_strip`, `inset_left/right`, `inset_overlap_br/bl`, `make_duo_staggered`, `make_diptych_diagonal`, `make_triple_reaction` |
| **Hiệu ứng & Nền (`backdrops.py`)** | **7 FX + 5 Auras** | `make_gradient_strip`, `make_speed_lines`, `make_vignette`, `make_aura_glow` (`ice`/`spirit`/`void`/`gold`/`danger`), `make_impact_flash`, `make_screentone_gloom` (`gloom_bars`/`halftone_top`), `make_motion_streaks` |
| **Bóng thoại (`balloons.py`)** | **10 renderers (13 sắc thái)** | `classic`, `translucent`, `dark`, `soft`, `connected_duo`, `jagged_shout`, `whisper_dashed`, `wobbly_nervous`, `cloud_thought`, `group_chorus`, `starburst_monologue`, `system_hud`, `editorial_tag` |
| **SFX Tiếng Việt (`sfx.py`)** | **6 styles** | `impact`, `neon_dark`, `ambient`, `fire_crimson`, `ice_crystal`, `vertical_stack` |
| **Khuôn mẫu cảnh (`layouts.py`)** | **7 archetypes** | `OPENING_ESTABLISH`, `DIALOGUE_BANTER`, `COMEDY_DEADPAN`, `ACTION_IMPACT`, `AURA_REVEAL_DARK`, `EMOTIONAL_QUIET`, `WHISPER_CONSPIRACY` |
| **Font Việt hóa (`fonts/`)** | **4 fonts (100% dấu Việt)** | `BarlowCondensed-Bold`, `BarlowCondensed-ExtraBold`, `BarlowCondensed-SemiBold`, `PatrickHand-Regular` |
