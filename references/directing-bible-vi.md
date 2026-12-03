# Cẩm Nang Đạo Diễn, Góc Máy & Mỹ Thuật Webtoon / Manhwa (`webtoon_kit` v2.8)

Tài liệu tiêu chuẩn hóa **ngôn ngữ điện ảnh dọc (vertical-scroll cinematography)**, **bố cục khung**, **nét vẽ**, **ánh sáng/bảng màu**, **bóng thoại** và **công thức prompt vẽ tranh** cho các dự án chuyển thể tiểu thuyết sang truyện tranh cuộn dọc chuẩn Manhwa Hàn Quốc hiện đại (*Solo Leveling: Ragnarok* & manhwa hành động / tâm lý / tình cảm thương mại).
> **BẮT BUỘC ĐỌC KÈM:**
> - [Sổ Tay Trường Hợp Sử Dụng Template `webtoon_kit v2.7 / v2.8`](template-use-cases-v27.md) (ảnh mẫu: [`demo_v27_templates.png`](demo_v27_templates.png) & [`demo_v28_cinema.png`](demo_v28_cinema.png))
> - **Bộ 3 Cẩm Nang Chuyên Sâu Studio (v2.8):** [Góc Máy Hành Động & Đấu Súng (`action-camera-bible.md`)](action-camera-bible.md) · [Bối Cảnh, Ánh Sáng & Khóa `loc-*.png` (`scenery-lighting-bible.md`)](scenery-lighting-bible.md) · [Diễn Xuất Vi Mô & Nhịp Cuộn Dọc (`acting-pacing-bible.md`)](acting-pacing-bible.md)
> - **Kiểm duyệt Storyboard Tự Động:** `python scripts/preflight_storyboard.py` trước khi chạy Flow!

> **Nguyên tắc gốc:** Phá bỏ hoàn toàn lỗi "4 khung chữ nhật ngang 2:1 đều nhau" kiểu truyện cắt ghép. Mỗi cảnh phải có **một mục tiêu cảm xúc duy nhất**, và **góc máy + hình dáng khung + khoảng nghỉ cuộn dọc + nét vẽ + màu sắc** phải phục vụ chung mục tiêu đó.

---

## 1. Từ Điển 10 Góc Máy (Camera Angles) Cho Truyện Cuộn Dọc

| Góc máy (Shot / Angle) | Hiệu quả tâm lý & kể chuyện | Ứng dụng điển hình theo thể loại | Khung `webtoon_kit` tương ứng |
|---|---|---|---|
| **1. ELS — Toàn cảnh cực rộng** (*Extreme Long Shot*) | Đặt địa lý, quy mô, sự nhỏ bé hoặc cô độc của nhân vật giữa không gian. | Mở chương, bước vào đại sảnh biệt thự, sân trường, quảng trường mưa đêm. | `full_bleed` hoặc `tall_poster` |
| **2. Low-Angle / Worm's-Eye** (*Góc hất từ dưới lên*) | Thần hóa sức mạnh, áp lực uy hiếp, khí thế quyền lực hoặc khoảnh khắc xuất trận. | Nhân vật quyền lực bước xuống cầu thang, đối chất áp đảo, bùng phát hào quang. | `hero_tall`, `tall_poster`, `slant_top_r` |
| **3. High-Angle / Bird's-Eye** (*Góc chúi từ trên xuống*) | Cô lập, yếu thế, bị bao vây, ngã gục hoặc góc nhìn toàn cảnh điều tra. | Nhân vật quỳ gục dưới mưa, bị cô lập giữa đám đông tiệc tùng, quan sát chiến trường. | `bordered_wide`, `full_bleed` |
| **4. Dutch Tilt** (*Nghiêng trục 10°–20°*) | Bất ổn tâm lý, nguy hiểm sắp nổ, hoang tưởng, sốc tin dữ hoặc đà lao vọt. | Phút trước khi tung đòn / tát mặt, phát hiện bị phản bội, chạy trốn trong hoảng loạn. | `slant_top_l`, `slant_slash`, `shard_diag_r/l` |
| **5. OTS — Qua vai** (*Over-the-Shoulder*) | Đưa người đọc đứng sau vai nhân vật, tạo chiều sâu đối thoại và góc nhìn lén lút. | Nghe lén sau cánh cửa khép hờ, đối đầu hai người trên bàn tiệc, đối thoại căng thẳng. | `full_bleed`, `hero_tall` |
| **6. ECU — Cận cảnh cực đại** (*Extreme Close-Up*) | Dồn 100% sự chú ý vào 1 tín hiệu nhỏ: ánh mắt, tay run, nhẫn cưới rơi, lá thư xé. | Nhẫn đính hôn rơi xuống sàn, bàn tay siết chặt tờ đơn ly hôn, đồng tử co rút vì sốc. | `cinema_slit`, `strobe_strip`, `inset_overlap_br/bl` |
| **7. Scroll-Reveal Drop** (*Khung cao kéo dọc*) | Tận dụng thao tác vuốt điện thoại: từ đầu xuống chân hoặc từ trời xuống đất, mở lộ bất ngờ ở cuối khung. | Xuất hiện của nhân vật chủ chốt sau nhiều năm xa cách, mở màn trận chiến quy mô lớn. | `tall_poster` (với tranh sinh mới tỉ lệ `2:3` hoặc `9:16`) |
| **8. Face-Off Split** (*Cắt đôi đối đầu*) | Đặt 2 luồng cảm xúc/2 nhân vật đối lập va chạm trực tiếp trong cùng một nhịp mắt. | Hai tình địch chạm mặt, nam-nữ chính đối chất gay gắt, hai chiến tuyến gườm nhau. | `make_duo_staggered`, `make_diptych_diagonal` |
| **9. Strobe Cut / Triple Beat** (*Cắt nhịp liên hoàn*) | Tăng tốc nhịp hành động (3 khung siêu mảnh liên tiếp) hoặc tạo cú "sốc đồng thanh". | 3 gương mặt sững sờ khi bí mật vỡ lở, chuỗi bước chạy — trượt chân — ngã. | `strobe_strip` (xếp sát 25–40px), `make_triple_reaction` |
| **10. Trục 180° & Sightline Lock** (*Khóa hướng nhìn*) | Nếu A ở trái nhìn sang phải, B ở phải nhìn sang trái thì **giữ nguyên suốt cảnh** để không loạn vị trí. | Mọi cảnh đối thoại hai người, cảnh đảo góc trong phòng/bàn tiệc/lớp học. | Áp dụng xuyên suốt mọi preset |

---

## 2. Ma Trận Đạo Diễn Theo 9 Thể Loại Cảnh (Scene-Type Directing Matrix)

Mỗi phân đoạn trong kịch bản phải gán **1 Archetype** trong `webtoon_kit.SCENE_ARCHETYPES` để đồng bộ từ bố cục khung đến nét vẽ và màu sắc:

### A. Cảnh Hành Động & Va Chạm (`ACTION_IMPACT`)
*Ví dụ: Xô xát, tát thẳng mặt phản diện, rượt đuổi, va chạm vật lý, giao chiến.*
- **Bố cục khung:** Đổi từ rộng sang góc nghiêng nhọn rồi bùng nổ — `slant_top_l` → `shard_diag_r` → `strobe_strip` → `hero_closeup` / `full_bleed`.
- **Khoảng nghỉ (Gutter):** Rất hẹp (**30–110px**) để tăng tốc độ vuốt và tạo cảm giác dồn dập.
- **Góc máy:** Dutch tilt 15° → foreshortening (phóng đại bàn tay/vật thể lao sát ống kính) → ECU điểm va chạm.
- **Nét vẽ (Linework):** Nét đậm-nhạt tương phản mạnh (**thick foreground contour** cho tay/vũ khí/vật thể lao tới, nét mảnh vỡ/speed-stroke ở nền).
- **Ánh sáng & Màu sắc:** Rim-light gắt (viền sáng trắng/cam/đỏ), bóng đổ cứng (hard cel shadow), nền tối hoặc làm mờ chuyển động (*motion blur*) để bật chủ thể.
- **Bóng thoại & SFX:** `jagged_shout`, `impact_flash`, `speed_lines`, `motion_streaks`, SFX phá mép khung `fire_crimson` / `impact` / `vertical_stack`.

### B. Cảnh Đối Thoại Nhanh / Đấu Khẩu (`DIALOGUE_BANTER`)
*Ví dụ: Tranh luận nảy lửa, màn "vả mặt" sắc bén bằng lời nói, trêu chọc đời thường.*
- **Bố cục khung:** Tránh xếp 4 khung ngang giống hệt nhau! Dùng `full_bleed` (2-shot) → **`make_duo_staggered`** (2 cột dọc so le trái/phải) → `full_bleed` (reaction) → `bordered_wide` (hạ nhịp).
- **Khoảng nghỉ (Gutter):** Trung bình (**150–230px**), cho bóng thoại **đè qua mép khung** (border-straddling) để dẫn mắt tự nhiên theo đường ziczac trái → phải.
- **Góc máy:** Establish 2-shot → OTS / Medium Close-Up luân phiên (giữ chặt trục 180°) → Close-up đòn kết.
- **Nét vẽ:** Nét đều, sạch, mượt (tập trung độ biểu cảm lông mày, khóe miệng, ánh mắt và ngôn ngữ tay).
- **Ánh sáng & Màu sắc:** Sáng tự nhiên hoặc ánh đèn nội thất rõ khối; hạ chi tiết phông nền phía sau nhân vật đang nói (soft depth-of-field) để gương mặt sạch và dễ đọc.
- **Bóng thoại & SFX:** `classic` oval nhỏ gọn (3–5 từ/dòng), `connected_duo` tách câu dài thành 2 bóng nối số 8, **`dark` (nền đen chữ trắng)** cho câu chốt lạnh lùng, cắt đứt tình cảm hoặc phản đòn sắc bén.

### C. Cảnh Hài Hước / Tỉnh Bơ / Hoang Tưởng (`COMEDY_DEADPAN`)
*Ví dụ: Tình huống hiểu lầm dở khóc dở cười, hệ thống phạt tiền, nhân vật hoảng loạn tự suy diễn.*
- **Bố cục khung:** Tạo độ tương phản "nghiêm túc → vỡ trận" bằng **`bordered_wide` + `inset_overlap_br`** (khung phóng to vật thể gây hài nổi hẳn lên trên với viền trắng knockout), **`make_triple_reaction`** (3 khuôn mặt sững sờ), hoặc **`cinema_slit`** cắt ngang đôi mắt vô hồn.
- **Khoảng nghỉ (Gutter):** Gọn và giật nhịp (**95–180px**); để 1 khung dài xây kỳ vọng rồi cắt đột ngột sang khung nhỏ/khung lồng để đánh "punchline".
- **Góc máy:** Bắt đầu bằng góc nghiêm trọng giả tạo (low-angle, cận mặt đầy kịch tính) → cắt sang góc thẳng đơ (flat deadpan front view) hoặc cận vật thể vô lý.
- **Nét vẽ:** Có thể phóng đại nhẹ nét biểu cảm (giọt mồ hôi, nét run ở tay, mắt trợn/mắt cá chết) và tối giản phông nền thành mảng màu phẳng hoặc họa tiết comic.
- **Ánh sáng & Màu sắc:** Giảm bão hòa nền sang xám lạnh khi đánh cú sốc tâm lý, phủ **`screentone_gloom`** (`gloom_bars` sọc u ám hoặc `halftone_top` chấm bi) lên đầu nhân vật.
- **Bóng thoại & SFX:** `wobbly_nervous` (viền run rẩy cho giọng lắp bắp), `cloud_thought` (đám mây suy nghĩ), `system_hud` (bảng thông báo hệ thống), SFX `impact` / `ambient` nhỏ tinh tế.

### D. Cảnh Hào Quang / Hồi Ức Đen / Bi Kịch Bùng Nổ (`AURA_REVEAL_DARK`)
*Ví dụ: Hồi ức bi thảm kiếp trước, khoảnh khắc lộ mặt phản bội, áp lực quyền thế / siêu nhiên nghẹt thở.*
- **Bố cục khung:** **Đổi màu nền toàn trang sang Đen Hư Vô (`#090C12`)** bằng dải chuyển mượt `make_gradient_strip('#FFFFFF', '#090C12')`. Khung bỏ viền hoặc `border_width=0`, dùng `tall_poster` → `slant_bottom_r` → `slant_slash` → `full_bleed`.
- **Khoảng nghỉ (Gutter):** Rộng và giàu khí quyển (**100–240px**), để lời độc thoại không khung trôi thẳng trên nền đen như điện ảnh.
- **Góc máy:** Worm's-eye hất ngược khổng lồ, bóng ngược sáng (backlit silhouette), góc chém chéo toàn khung.
- **Nét vẽ:** Đậm mảng tối (*chiaroscuro / heavy blacks*), ít nét thừa, chỉ vẽ sáng viền tóc, viền vai và nguồn sáng/năng lượng chủ đạo.
- **Ánh sáng & Màu sắc:** Bảng màu **đơn sắc tối + đúng 1 màu điểm nhấn (`AURA_PALETTES`)**:
  - `ice` (`#7DD3FC`): Hàn khí, lạnh lẽo, tuyệt tình, mưa đêm buốt giá
  - `spirit` (`#34D399`): Linh khí, chữa lành, huyền bí
  - `void` (`#8B5CF6`): Hư vô, hồi ức sâu thẳm, quyền năng bóng tối
  - `gold` (`#FBBF24`): Ánh kim, thần uy, hào quang xa hoa / hệ thống
  - `danger` (`#EF4444`): Sát khí, phẫn nộ, bi kịch đẫm máu
- **Bóng thoại & SFX:** `starburst_monologue(dark_mode=True)` (tuyệt đối KHÔNG dùng hộp chữ nhật trắng!), bóng `dark`, SFX `neon_dark` hoặc `ice_crystal`, lớp phủ `aura_glow` + `vignette`.

### E. Cảnh Thì Thầm / Âm Mưu / Theo Dõi (`WHISPER_CONSPIRACY`)
*Ví dụ: Nghe lén sau cánh cửa, trà xanh bày mưu hãm hại, bí mật gia tộc bị rò rỉ.*
- **Bố cục khung:** Chuyển nền sang **Xám Điệp Viên (`#5D6470`)** để tách biệt hẳn với không khí ngoài sáng. Dùng `bordered_wide` (toàn cảnh góc khuất) → `hero_tall` (chụm đầu) → `make_diptych_diagonal` (đối lập quan điểm/thủ phạm-nạn nhân) → `full_bleed` + **`inset_overlap_br`** (zoom bằng chứng!).
- **Khoảng nghỉ (Gutter):** Chặt và kín đáo (**110–180px**).
- **Góc máy:** OTS nhìn xuyên qua khe cửa/góc tường, ánh mắt liếc ngang sắc bén.
- **Nét vẽ:** Nét mảnh sắc, đổ bóng tối mạnh dưới hốc mắt và dưới cằm (under-brow shadow).
- **Ánh sáng & Màu sắc:** Giảm độ ấm ánh sáng xuống tông lạnh/xám rêu nhẹ, phủ `vignette` bo tối bốn góc khung.
- **Bóng thoại & SFX:** **`whisper_dashed`** (viền nét đứt đặc trưng của thì thầm), `cloud_thought`, `editorial_tag` ghi địa điểm/thời gian, `ambient` SFX (`sột soạt...`, `cạch...`).

### F. Cảnh Cảm Xúc Sâu Lắng / Ngược Tâm / Lặng Người (`EMOTIONAL_QUIET`)
*Ví dụ: Khoảnh khắc buông tay, hối hận muộn màng, nước mắt lặng lẽ, lời thề hoặc hồi ức dịu dàng.*
- **Bố cục khung:** Chậm và thoáng — `inset_left` (nhỏ, cô đọng) → `cinema_slit` (ánh mắt / bàn tay / giọt lệ) → `full_bleed` → `hero_tall` (chân dung tĩnh).
- **Khoảng nghỉ (Gutter):** Rất rộng (**220–380px**). Trong webtoon, **khoảng trắng chính là nhịp thở và sự im lặng**. Đừng nhồi chữ vào khoảng nghỉ!
- **Góc máy:** Cận cảnh kỷ vật (nhẫn cưới, bông tai, tờ giấy ly hôn) → góc máy ngang tầm mắt dịu dàng → góc hơi lùi rộng để nhân vật "thở".
- **Nét vẽ:** Nét cực mảnh, mềm, nhấn độ trong của tròng mắt, hàng mi ướt và sợi tóc bay.
- **Ánh sáng & Màu sắc:** Ánh nắng chiều vàng nhạt (*golden-hour rim light*) hoặc sương sáng bokeh nhẹ (`aura_glow('ice', max_alpha=90)`), tương phản dịu.
- **Bóng thoại & SFX:** `soft` oval, `connected_duo` ngắn ngắt nhịp xúc động, hoặc **chữ viết tay không khung** (`font_key='hand'`, giữ chữ thường tự nhiên) cho câu kết chương.

### G. Cảnh Mở Chương / Thiết Lập Không Gian (`OPENING_ESTABLISH`)
*Ví dụ: Trang 1 mở màn — biệt thự hào môn, đêm mưa thành phố, bệnh viện, sảnh tiệc.*
- **Bố cục khung:** `full_bleed` (toàn cảnh) → `cinema_slit` (chi tiết âm thanh/thị giác: đồng hồ, ly rượu, mưa đập cửa kính) → `slant_top_r` (dẫn nhịp vào chủ thể) → `hero_tall` (nhân vật mở thoại đầu tiên).
- **Bóng thoại & SFX:** Tiêu đề chữ in đậm thoáng không khung (`BarlowCondensed-ExtraBold`), `editorial_tag` nhỏ nếu cần mốc thời gian/địa điểm, SFX `ambient` phá mép khung.

### H. Cảnh Nhân Vật Không Cảnh / Phá Mép Khung (`CHARACTER_SPOTLIGHT_CUTOUT` — DÙNG CÓ CHỌN LỌC!)
*Lưu ý quan trọng: Chỉ dùng **tối đa 1–2 nhịp đắt giá/chương** (cao trào cảm xúc, cận mặt biểu cảm mạnh, hoặc cú ra đòn phá mép khung). **Không áp dụng cho cảnh sinh hoạt/đối thoại bình thường.***
- **QUY TẮC CẤM (Tránh lỗi "búp bê giấy lạc lõng"):**
  - **CẤM** lấy dáng đứng thẳng đơ toàn thân (kiểu ảnh character reference sheet) thu nhỏ rồi thả trơ trọi giữa khoảng trắng trống rỗng — nhìn cực kỳ lạc lõng và giống thẻ nhân vật game hơn là truyện tranh!
- **2 cách dùng ĐÚNG chuẩn manhwa:**
  1. **Cận mặt / Bán thân phóng lớn hòa nền (*Large Asymmetric Portrait Dissolve*):** Phóng lớn gương mặt/bán thân giàu biểu cảm chiếm **65–85% chiều ngang trang**, đặt lệch tâm, hòa mượt mép dưới (`bottom_fade_ratio=0.22–0.28`) vào khoảng trắng/đen + 1 câu độc thoại đắt giá.
  2. **Phá mép động (*Kinetic Edge Break*):** Chỉ dùng khi nhân vật đang có **chuyển động thật** (quay phắt đầu, giơ tay, vung vật thể, bùng aura) để đầu/tay/đạo cụ trồi nhẹ vượt mép trên của **chính khung tranh đó**, không dán đè kiểu sticker lên khung không liên quan.
- **Công thức Prompt cho công cụ sinh ảnh:**
  > *"Tight dramatic bust-up / close-up Korean manhwa character portrait on pure solid `#FFFFFF` white background, asymmetric angle, expressive eyes and wind-swept hair/dynamic gesture (NEVER a stiff front-facing standing pose), soft atmospheric rim light, strictly wordless."*

### I. Cảnh Đối Đầu Tình Cảm / Ngược Tâm / Áp Bức Tâm Lý (`MELODRAMA_TENSION`)
*Ví dụ: Giam cầm tình ái, ép buộc trong biệt thự đêm tuyết, cuộc gọi đe dọa nửa đêm, cảnh phản bội/ly hôn, ánh mắt uy hiếp đầy chiếm hữu.*
- **Bố cục khung:** `tall_poster` (lồng giam sang trọng lạnh lẽo) → `cinema_slit` (ánh mắt / bàn tay siết chặt) → `make_eye_clash_duo` hoặc `make_diptych_diagonal` (đối đầu tâm lý hai cực) → `hero_closeup` (giọt lệ hoặc ánh nhìn tuyệt tình).
- **Khoảng nghỉ (Gutter):** Trung bình đến sâu (**120–260px**), đổi nền `#0F131A` cho các nhịp đêm/áp bức, có thể nối bằng `make_gutter_connector('smoke' | 'rain')`.
- **Ánh sáng & FX:** Tương phản gắt giữa ánh đèn chùm vàng hổ phách (`bokeh_lights`) và tuyết/mưa đêm lạnh (`snowfall`, `rain`), cánh hoa (`petals_overlay`), kèm `glass_shatter` cho khoảnh khắc vỡ mộng và `vignette`.
- **Bóng thoại & SFX:** `render_mist_ominous` (khói bóng tối + đuôi vuốt nhọn bá chủ), `ominous_dark`, `soft_whisper`, `narration_card`, `phone_voice`, `render_floating_thought`, SFX `heartbeat_crimson`, `shatter_sharp`, `whisper_soft`, `render_curved_sfx`.

### J. Cảnh Đấu Trí Tâm Lý / Áp Đảo Kẻ Săn Mồi (`PSYCHOLOGICAL_CONFRONTATION` — Mới v2.7)
*Ví dụ: Đấu mắt sinh tử, thẩm vấn phòng kín, đối đầu không tiếng súng trên bàn ăn hay phòng ngủ, lời cảnh cáo rợn gáy.*
- **Bố cục & FX:** `full_bleed` → **`make_gutter_inset`** (gương chiếu hậu, bàn tay đặt lên cò/cổ, hoa tai rung) → **`make_eye_clash_duo`** (2 dải mắt cắt chéo phát sáng đỏ/băng) → `hero_closeup`. Dùng **`render_mist_ominous`** + **`render_floating_thought`** (độc thoại không khung giữ gương mặt thông thoáng) + `make_sonar_ripple` / `make_chromatic_shock` khi căng thẳng chạm đỉnh.

### K. Cảnh Đếm Ngược Bom Nổ / Hành Động Gián Điệp (`COUNTDOWN_THRILLER` — Mới v2.7)
*Ví dụ: Bom hẹn giờ khách sạn Sheraton, siêu trộm căn từng giây đột nhập, phục kích đấu súng & lao xe né đạn.*
- **Bố cục & FX:** **`render_countdown_hud`** (`"07:00"`, `"00:03"`, `"CÒN 3 PHÚT"`) + `make_gutter_inset` (cận đồng hồ/cò súng/gương chiếu hậu) + `shard_diag_r` + **`make_fire_embers_overlay`** + **`make_chromatic_shock`** (choáng ù tai sóng nổ) + **`make_gutter_connector('embers' | 'rain')`** + **`render_curved_sfx`** (`KÉT!!`, `BÙM!!`, `TÍCH... TẮC...`).

### L. Cảnh Hồi Ức / Chuyển Đêm-Sáng / Dư Âm Lắng Đọng (`MEMORY_FLASHBACK` — Mới v2.7)
*Ví dụ: Hồi ức dịu buồn, khoảng lặng sau bạo lực, chuyển cảnh đêm tối sang bình minh.*
- **Bố cục & FX:** **`make_fade_bleed_frame`** (tan mượt mép trên/dưới vào nền trang, không viền cứng) + **`make_gutter_connector('light_beam' | 'smoke')`** + **`make_petals_overlay`** (`crimson_poppy` / `sakura` / `violet`) + **`render_floating_thought`** + `soft_whisper`.

---

## 3. Quy Tắc Vàng Khi Vẽ Tranh Mới (Tránh Lỗi "4 Thanh Ngang Bằng Nhau")

Lý do truyện AI thông thường bị "đều đều" ở tầng tranh gốc là vì mỗi ảnh dọc bị ép chia thành **4 khung ngang 2:1 giống hệt nhau**. Khi sản xuất chương mới hoặc vẽ lại cảnh đinh:

1. **KHÔNG ép 4 khung ngang đều trong 1 ảnh.** Hãy sinh tranh theo **tỉ lệ khung thực của đạo diễn**:
   - **Cảnh đinh / Hero / Hào quang / Cao trào cảm xúc / Scroll-Reveal:** Sinh **1 ảnh đơn dọc (`2:3` hoặc `3:4`)** cho duy nhất 1 khung `tall_poster` hoặc `hero_tall` (dùng `full_panel_rect()` để lấy toàn bộ khung ảnh)!
   - **Cảnh đối thoại / nhịp nhanh:** Sinh **2 khung tỉ lệ khác nhau** (ví dụ: 1 khung vuông/dọc `4:5` + 1 khe cận cảnh `21:9`), hoặc 2 ảnh tách biệt để `webtoon_kit` ghép `make_duo_staggered` / `make_diptych_diagonal`.
2. **Công thức Prompt Đạo Diễn (Directing Prompt Formula):**
   ```text
   [SHOT & CAMERA ANGLE] + [COMPOSITION & NEGATIVE SPACE FOR BUBBLES] +
   [CHARACTER IDENTITY FROM REF + EXACT POSE/EXPRESSION/EYELINE] +
   [LIGHTING, LINEWORK & COLOR PALETTE FOR SCENE ARCHETYPE] +
   [STRICT WORDLESS RULE]
   ```
   - **Mẫu Prompt Cảnh Hành Động / Va Chạm (`ACTION_IMPACT`):**
     > *"Dynamic 15-degree Dutch-tilt low-angle vertical 3:4 manhwa panel. Leave clean upper-left space for speech bubble. [Character from ref] lunging forward with foreshortened hand toward camera, heavy dynamic ink weight on foreground silhouette, crisp cel shading with stark orange-white rim light, subtle directional motion blur in background. Pure wordless comic art, no text, no bubbles, no SFX."*
   - **Mẫu Prompt Cảnh Hào Quang / Bi Kịch Tối (`AURA_REVEAL_DARK`):**
     > *"Monumental worm's-eye vertical 2:3 Korean manhwa key panel (modern prestige webtoon aesthetic). Deep obsidian chiaroscuro background, backlit silhouette of [Character from ref], razor-sharp glowing ice-cyan/crimson rim light and drifting rain/ember particles, dramatic negative space at top and bottom for dark-mode fade. Pure wordless artwork, zero lettering."*
   - **Mẫu Prompt Cảnh Đối Thoại / Tâm Lý (`DIALOGUE_BANTER` / `EMOTIONAL_QUIET`):**
     > *"Clean Korean romance-drama manhwa medium close-up, eye-level over-the-shoulder angle preserving 180-degree left-to-right eyeline. Crisp delicate linework, warm sunlit / chandelier bokeh background with shallow depth of field, generous uncluttered upper headroom above characters for straddling speech ovals. Preserve exact character face, hair, outfit from reference sheet. Strictly wordless."*

---

## 4. Tóm Tắt Kho Thành Phần `webtoon_kit` v2.8 Đã Sẵn Sàng

> Xem hướng dẫn chọn template, combo ăn tiền, điều cấm kỵ & ví dụ thực tế *Đạo Tình* Ch.21–30 tại: **[`template-use-cases-v27.md`](template-use-cases-v27.md)** và ảnh mẫu **[`demo_v27_templates.png`](demo_v27_templates.png)** + **[`demo_v28_cinema.png`](demo_v28_cinema.png)**.

| Nhóm | Số lượng | Thành phần chính |
|---|---|---|
| **Khung động (`frames.py`)** | **18 presets + 3 splits + 4 v2.7 compositors** | v2.6: `full_bleed`, `bordered_wide`, `slant_top_r/l`, `slant_bottom_r/l`, `slant_slash`, `shard_diag_r/l`, `hero_tall`, `tall_poster`, `hero_closeup`, `cinema_slit`, `strobe_strip`, `inset_left/right`, `inset_overlap_br/bl`, `make_duo_staggered`, `make_diptych_diagonal`, `make_triple_reaction`, `full_panel_rect` · **v2.7:** `make_fade_bleed_frame`, `make_eye_clash_duo`, `make_gutter_inset`, `make_split_contrast` |
| **Tách nền xuyên khung (`cutouts.py`)** | **2 bộ công cụ** | `extract_white_bg_cutout` (BFS flood-fill giữ chi tiết trắng bên trong, `bottom_fade_ratio`, `sticker_halo_px`, `drop_shadow`) + `make_spotlight_backdrop` (`vertical_band`, `radial_halo`, `diag_ribbon`) |
| **Hiệu ứng & Nền (`backdrops.py`)** | **19 FX + 5 Auras + 3 Petal Palettes + 4 Impact Styles** | v2.6: `make_gradient_strip`, `make_speed_lines`, `make_vignette`, `make_aura_glow` (`ice`/`spirit`/`void`/`gold`/`danger`), `make_impact_flash`, `make_screentone_gloom`, `make_motion_streaks`, `make_snowfall_overlay`, `make_rain_overlay`, `make_bokeh_lights`, `make_glass_shatter` · **v2.7:** `make_fire_embers_overlay`, `make_petals_overlay` (`crimson_poppy`/`sakura`/`violet`), `make_sonar_ripple`, `make_chromatic_shock`, `make_gutter_connector` (`rain`/`smoke`/`light_beam`/`embers`) · **v2.8:** `make_impact_frame` (`crimson_flash`/`gold_clash`/`ice_cyan`/`pure_bw`), `make_camera_shake` (`edge_safe=True`), `make_anamorphic_flare` |
| **Bóng thoại, HUD & Stamps (`balloons.py`)** | **19 renderers (24+ sắc thái)** | v2.6: `classic`, `translucent`, `dark`, `soft`, `connected_duo`, `jagged_shout`, `whisper_dashed`, `wobbly_nervous`, `cloud_thought`, `group_chorus`, `starburst_monologue`, `system_hud`, `editorial_tag`, `phone_voice`, `narration_card` (`frosted_light`/`frosted_dark`/`letter_paper`), `ominous_dark`, `soft_whisper` · **v2.7:** `render_floating_thought`, `render_mist_ominous`, `render_emotion_stamp` (`sweat`/`anger`/`gloom`/`shock`/`sparkle`), `render_countdown_hud` · **v2.8:** `render_margin_aside` (chữ viết tay lề khung `PatrickHand` kèm mũi tên uốn tay & halo sạch sáng/tối) |
| **SFX Tiếng Việt (`sfx.py`)** | **9 styles + Curved Trajectory SFX** | v2.6: `impact`, `neon_dark`, `ambient`, `fire_crimson`, `ice_crystal`, `vertical_stack`, `heartbeat_crimson`, `shatter_sharp`, `whisper_soft` · **v2.7:** `render_curved_sfx` (uốn cong theo quỹ đạo, nghiêng động, thu phóng taper) |
| **Khuôn mẫu cảnh (`layouts.py`)** | **12 archetypes** | v2.6 (9): `OPENING_ESTABLISH`, `DIALOGUE_BANTER`, `COMEDY_DEADPAN`, `ACTION_IMPACT`, `AURA_REVEAL_DARK`, `EMOTIONAL_QUIET`, `WHISPER_CONSPIRACY`, `CHARACTER_SPOTLIGHT_CUTOUT`, `MELODRAMA_TENSION` · **v2.7 (+3):** `PSYCHOLOGICAL_CONFRONTATION`, `COUNTDOWN_THRILLER`, `MEMORY_FLASHBACK` |
| **Font Việt hóa (`fonts/`)** | **4 fonts (100% dấu Việt)** | `BarlowCondensed-Bold`, `BarlowCondensed-ExtraBold`, `BarlowCondensed-SemiBold`, `PatrickHand-Regular` |
