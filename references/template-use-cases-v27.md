# Sổ Tay Trường Hợp Sử Dụng Template `webtoon_kit v2.7 / v2.8` (Use-Case Playbook)

> **Tài liệu bắt buộc đọc trước khi viết `compose_epNN.py`** dành cho mọi `webtoon-compositor` và `visual-qa-critic`.
> Triết lý cốt lõi: **Mỗi template tồn tại để phục vụ MỘT mục tiêu tâm lý/điện ảnh cụ thể — không dùng cho "đủ bộ", không lạm dụng gây rối mắt, luôn giữ khí chất Webtoon thương mại hạng A (Naver / KakaoPage).**
> Tham chiếu trực quan toàn bộ 14 template v2.7 tại: [`demo_v27_templates.png`](demo_v27_templates.png) · và **4 nâng cấp điện ảnh v2.8 tại: [`demo_v28_cinema.png`](demo_v28_cinema.png)**!
> **Đọc kèm bộ 3 Cẩm Nang Đạo Diễn Chuyên Sâu:** [`action-camera-bible.md`](action-camera-bible.md) · [`scenery-lighting-bible.md`](scenery-lighting-bible.md) · [`acting-pacing-bible.md`](acting-pacing-bible.md).

---

## 0. Nguyên Tắc Vàng Khi Phối Template v2.7

1. **Quy tắc 1 Đinh / 1 Trang (Single Focal Effect Rule):** Trên một trang cuộn dọc (`seg-NN.png`), chỉ chọn **tối đa 1–2 hiệu ứng đinh** (ví dụ `make_eye_clash_duo` + `render_mist_ominous`, hoặc `render_countdown_hud` + `make_fire_embers_overlay`). Tuyệt đối không chồng 4–5 hiệu ứng lên cùng 1 khung tranh.
2. **Tương thích trực tiếp với `WebtoonPage` (v2.7):** Toàn bộ hàm mới v2.7 trả về `PIL.Image.Image` (RGBA) và hỗ trợ `out_path=...` tùy chọn. Bạn có thể truyền thẳng đối tượng `Image` vào `page.add_overlay_image(im, [x, y, im.width, im.height], z=...)` hoặc `page.add_backdrop(y, h, image_path=im, z=...)` mà không cần ghi file tạm (hoặc truyền `out_path` nếu muốn lưu asset ra đĩa).
3. **Ngân sách Tiết chế Cho Truyện Noir / Hắc Đạo – Ngôn Tình (như *Đạo Tình*):**
   - `render_emotion_stamp`: **tối đa 1–2 lần/chương** (chỉ dùng cho khoảnh khắc hài khô/ăn uống/đỏ mặt thật sự cần giãn nhịp).
   - `make_chromatic_shock`: **tối đa 1–2 khung/chương** (dành cho vụ nổ, cú sốc kinh hoàng, tiếng súng sát tai).
   - `make_eye_clash_duo`: **1 lần/cảnh cao trào đối đầu** (để giữ độ "đắt giá" mỗi lần ánh mắt đọ sắc).

---

## 1. Ma Trận Quyết Định Toàn Diện (Master Decision Matrix — FULL v2.6 + v2.7)

### Nhóm A — Khung Hình & Chia Khung (`frames.py`: 18 Presets + 3 Splits v2.6 + 4 Compositors v2.7)

| Template / Hàm | Phiên bản | Trường hợp sử dụng chuẩn | Không nên dùng khi |
|---|---|---|---|
| `make_frame(..., 'full_bleed')` | v2.6 | Toàn cảnh mở không gian (ELS), cảnh lớn cần sức nặng thị giác, cao trào cần thở rộng. | Lặp quá 2 khung liên tiếp trên cùng 1 trang (gây đơn điệu kiểu slide PowerPoint). |
| `make_frame(..., 'bordered_wide')` | v2.6 | Cảnh đối thoại chuẩn, thiết lập bố cục bàn/phòng, hạ nhịp sau hành động. | Cảnh bùng nổ hào quang tối (`AURA_REVEAL_DARK`) cần phá biên. |
| `make_frame(..., 'slant_top_r/l', 'slant_bottom_r/l')` | v2.6 | Tạo đà chuyển động 8–12° (Dutch tilt nhẹ), dẫn mắt chéo từ khung trên xuống khung dưới. | Cảnh hồi ức tĩnh lặng hoặc trang cần sự trang nghiêm cân đối. |
| `make_frame(..., 'slant_slash')` | v2.6 | Cú chém, đâm xe, lao tới, chuyển nhịp gắt giữa 2 không gian hành động. | Cảnh trò chuyện nhẹ nhàng trên bàn ăn. |
| `make_frame(..., 'shard_diag_r/l')` | v2.6 | Mảnh vát sắc 18° cho đòn đánh bất ngờ, tia nhìn sắc lạnh, tiếng súng nổ chớp nhoáng. | Chứa đoạn thoại dài (góc vát nhọn làm hẹp diện tích đặt bóng thoại). |
| `make_frame(..., 'hero_tall', 'tall_poster')` | v2.6 | Biến tranh thành khung dọc cao cho khoảnh khắc xuất hiện bá đạo, uy áp, hoặc cuộn dọc lộ bất ngờ (scroll-reveal). | Tranh gốc có 2 nhân vật đứng sát hai rìa trái/phải (zoom ngang sẽ cắt mất mặt 1 người). |
| `make_frame(..., 'hero_closeup')` | v2.6 | Chân dung cận mặt có viền thanh lịch để khóa biểu cảm sau câu thoại chốt. | Cảnh cần hành động toàn thân. |
| `make_frame(..., 'cinema_slit')` | v2.6 | Khe ngang điện ảnh siêu mảnh (ECU): đồng tử co rút, ngón tay siết ly rượu, gót giày bước tới. | Tranh toàn cảnh có nhiều chi tiết cần nhìn cả trên lẫn dưới. |
| `make_frame(..., 'strobe_strip')` | v2.6 | Chuỗi 2–3 dải mỏng xếp sát (gutter 30–50px) cho hành động siêu tốc: rút súng → lên đạn → bóp cò. | Cảnh đối thoại chậm rãi. |
| `make_frame(..., 'inset_left/right')` | v2.6 | Khung nhỏ đặt lệch tạo khoảng thở lớn cho lời tự sự hoặc chuyển cảnh chậm. | Cảnh hành động cao trào cần độ hoành tráng. |
| `make_frame(..., 'inset_overlap_br/bl')` | v2.6 | Khung chi tiết có viền trắng knockout đè trực tiếp lên góc khung chính (nhẫn, chìa khóa, manh mối). | Đè lên mặt hoặc bàn tay quan trọng của khung nền phía dưới. |
| `make_duo_staggered(...)` | v2.6 | Đối thoại ping-pong 2 người so le trái–phải, tạo nhịp đấu khẩu nhanh hơn xếp dọc. | Hai nhân vật đang ở chung 1 khung 2-shot quá gần nhau. |
| `make_diptych_diagonal(...)` | v2.6 | Cắt đôi chéo đối đầu hai chiến tuyến/hai phe cùng chiều cao khung. | Khi chỉ muốn tập trung vào **hai đôi mắt** cực cận (hãy dùng `make_eye_clash_duo` v2.7!). |
| `make_triple_reaction(...)` | v2.6 | 3 dải dọc hẹp cạnh nhau cho cú sốc tập thể / 3 phản ứng hài cùng lúc. | Cảnh tâm lý sâu chỉ có 1–2 nhân vật. |
| **`make_fade_bleed_frame(...)`** | **v2.7** | **Hồi ức, tĩnh lặng đau thương, chuyển cảnh đêm → sáng, dư âm cảm xúc tan mượt vào nền trang.** | **Cảnh hành động tốc độ cao, đấu súng, va chạm cần viền sắc bén.** |
| **`make_eye_clash_duo(...)`** | **v2.7** | **Đấu mắt 1-vs-1 nghẹt thở: kẻ săn mồi vs con mồi, đọ khí thế trước khi nổ xung đột.** | **Cảnh nói chuyện bình thường hoặc dùng quá 1 lần trong cùng 1 cảnh (mất độ "đắt").** |
| **`make_gutter_inset(...)`** | **v2.7** | **Khung chi tiết nổi có đổ bóng mềm bắc ngang qua gutter giữa 2 khung chính: gương chiếu hậu, tay đặt lên cò súng/khóa cửa, hoa tai hồng ngọc rung, ánh liếc kín đáo.** | **Dùng làm khung chính thay vì khung phụ bổ trợ; hoặc nghiêng quá > 5° gây rối mắt.** |
| **`make_split_contrast(...)`** | **v2.7** | **Chia đôi bất đối xứng tương phản 2 thế giới/2 tâm trạng trong cùng thời điểm: hai bên kính chống đạn, tổng tài băng giá vs cô gái vui vẻ ăn ngon trên cùng bàn ăn.** | **Khi cả hai vế cùng một tông màu và cảm xúc giống hệt nhau (không có độ tương phản).** |

---

### Nhóm B — Bóng Thoại, Tự Sự & HUD (`balloons.py`: 14 Renderers v2.6 + 3 Mới v2.7)

| Template / Hàm | Phiên bản | Trường hợp sử dụng chuẩn | Không nên dùng khi |
|---|---|---|---|
| `render_manhwa_balloon(..., 'classic')` | v2.6 | 70% thoại thường ngày, rõ ràng, gọn gàng, đuôi tam giác thẳng sắc. | Thoại gào thét, thì thầm, hay uy hiếp đen tối. |
| `render_manhwa_balloon(..., 'translucent')` | v2.6 | Thoại đặt trên vùng tranh nền đẹp/chi tiết cần nhìn xuyên nhẹ phía sau. | Trên nền trắng/xám sáng khiến viền mờ nhạt. |
| `render_manhwa_balloon(..., 'dark')` | v2.6 | Câu chốt lạnh lùng, deadpan sắc lẹm, phản đòn ngắn gọn 1 câu. | Đoạn độc thoại dài nhiều dòng (nặng mắt). |
| `render_manhwa_balloon(..., 'soft')` | v2.6 | Thoại nhẹ nhàng, dịu dàng, an ủi, lời nói ngập ngừng. | Tranh cãi gay gắt. |
| `render_connected_duo(...)` | v2.6 | Tách câu thoại dài thành 2 bóng nối số 8 để mắt lướt nhanh thay vì nhét 1 khối chữ khổng lồ. | Câu ngắn dưới 8 chữ. |
| `render_jagged_shout(...)` | v2.6 | Gào thét, ra lệnh khẩn giữa bom đạn, kinh hoàng tột độ. | Nói to bình thường (tránh "lạm phát" bóng gai). |
| `render_whisper_dashed(...)` | v2.6 | Thì thầm bí mật, bàn mưu, nói nhỏ tránh bị nghe lén. | Lời nói run rẩy đầy nước mắt (dùng `render_soft_whisper`). |
| `render_wobbly_nervous(...)` | v2.6 | Lắp bắp, hoảng hốt, chột dạ, tự biện minh kiểu hài hoặc run sợ. | Nhân vật đang giữ bình tĩnh sắc lạnh. |
| `render_cloud_thought(...)` | v2.6 | Suy nghĩ hài hước/đời thường rõ ràng có bong bóng chỉ về đầu nhân vật. | Độc thoại tâm lý sâu lắng kiểu điện ảnh (dùng `render_floating_thought` v2.7!). |
| `render_group_chorus(...)` | v2.6 | 2–3 nhân vật đồng thanh hét/trả lời cùng lúc (nhiều đuôi nhọn). | Chỉ có 1 người nói. |
| `render_starburst_monologue(...)` | v2.6 | Bùng nổ nhận thức nội tâm chấn động, cú ngộ ra kinh hoàng kiểu *Ragnarok*. | Tự sự dẫn truyện nhẹ nhàng. |
| `render_system_hud(...)` | v2.6 | Thông báo hệ thống RPG/xuyên không/chỉ số khoa học viễn tưởng màu xanh cyan. | Truyện thực tế/hắc đạo không có yếu tố Hệ Thống (bom hẹn giờ dùng `render_countdown_hud` v2.7!). |
| `render_editorial_tag(...)` | v2.6 | Dán mốc địa điểm/thời gian tối giản đầu cảnh (`KHÁCH SẠN SHERATON · 21:15`). | Thay cho lời tự sự dài nhiều câu. |
| `render_phone_voice(...)` | v2.6 | Giọng nói qua điện thoại, bộ đàm, tai nghe mật vụ, loa phát thanh (đuôi tia sét). | Giao tiếp trực diện mặt đối mặt. |
| `render_narration_card(...)` | v2.6 | Thẻ tự sự văn học tinh tế (`frosted_light` / `frosted_dark` / `letter_paper` cho thư tay/hồ sơ). | Dùng liên tục mọi gutter khiến trang nặng hộp chữ nhật (xen kẽ `render_floating_thought`!). |
| `render_ominous_dark(...)` | v2.6 | Uy hiếp đen tối kiểu bóng gai mực sắc, khi cần định vị chính xác tọa độ `mouth` / `face` / `obstacles`. | Khi muốn khí thế hắc ám mềm mượt kiểu khói bóng tối sang trọng hơn (dùng `render_mist_ominous` v2.7!). |
| `render_soft_whisper(...)` | v2.6 | Tiếng nấc, lời van xin yếu ớt, giọng vọng lại từ ký ức mờ sương. | Lời thoại cần độ đanh thép rõ nét. |
| **`render_floating_thought(...)`** | **v2.7** | **Độc thoại nội tâm không khung / suy nghĩ tỉnh bơ (deadpan) có quầng sáng/bóng mờ tự nhiên, thả nổi trên nền tối, bầu trời hoặc gutter mà KHÔNG che mặt nhân vật.** | **Lời thoại nói thành tiếng cần chỉ rõ miệng người nói; hoặc thả trên nền quá rối rắm nhiều chi tiết nhỏ mà không tăng `glow_radius`.** |
| **`render_mist_ominous(...)`** | **v2.7** | **Bóng thoại khói đen viền đỏ sẫm + đuôi vuốt nhọn uốn cong của "bá chủ / kẻ săn mồi": tối hậu thư, lời đe dọa chết chóc, mệnh lệnh tàn sát.** | **Thoại sinh hoạt thường ngày của nhân vật phản diện/nam chính (chỉ bật khi thực sự tỏa sát khí/uy áp!).** |
| **`render_countdown_hud(...)`** | **v2.7** | **Bảng đồng hồ đếm ngược chiến thuật phong cách phim gián điệp/hành động (`"07:00"`, `"00:03"`, `"CÒN 3 PHÚT"`): bom hẹn giờ, thời hạn đột nhập siêu trộm, đếm giây sinh tử.** | **Mốc thời gian sinh hoạt bình thường trong ngày (dùng `render_editorial_tag`!).** |

---

### Nhóm C — Emotion Stamps (`balloons.py :: render_emotion_stamp(kind, size=72)` — MỚI v2.7)

> **Cảnh báo thể loại:** Bộ icon 4x-supersampled cực nét này mang lại sắc thái manhwa duyên dáng, nhưng với truyện **dark-luxury / hành động / hắc đạo**, **KHÔNG bao giờ spam**. Giới hạn **tối đa 1–2 stamp / chương**!

| `kind` | Biểu tượng | Trường hợp sử dụng chuẩn | Anti-pattern (Cấm dùng khi) |
|---|---|---|---|
| `'sweat'` | Giọt mồ hôi xanh bóng | Im lặng ngượng ngùng, cạn lời tỉnh bơ, chột dạ nhẹ khi bị bắt bài. | Cảnh căng thẳng sống chết thật sự (phá không khí nghiêm trọng). |
| `'anger'` | Gân chữ thập đỏ nổi | Bực bội ngầm kiểu hài nhẹ, bị chọc tức mà phải nhịn. | Cơn thịnh nộ sát khí chết người của Tề Mặc (hãy dùng `mist_ominous` + `eye_clash_duo`, TUYỆT ĐỐI KHÔNG gắn icon gân hài lên trán bá chủ đang giết người!). |
| `'gloom'` | Sọc u ám tím-đen `\|\|\|` | "Hồn lìa khỏi xác", tuyệt vọng kiểu hài, đơ người khi nhận tin trời giáng. | Bi kịch tang thương nghiêm túc (dùng `make_fade_bleed_frame` + `vignette`). |
| `'shock'` | Tia sét vàng-trắng | Giật mình bất ngờ, chợt nhận ra manh mối/ý tưởng táo bạo. | Nổ bom thật hoặc bị thương nặng (dùng `impact_flash` + `chromatic_shock`). |
| `'sparkle'` | Sao 4 cánh vàng ấm | Mắt sáng rực khi thấy đồ ăn ngon, châu báu quý hiếm, món hời siêu trộm yêu thích. | Cảnh đánh nhau hoặc cảnh ngược tâm. |

---

### Nhóm D — Hiệu Ứng Không Khí, Vật Lý & Cầu Nối Cuộn Dọc (`backdrops.py` & `cutouts.py`)

| Template / Hàm | Phiên bản | Trường hợp sử dụng chuẩn | Không nên dùng khi |
|---|---|---|---|
| `make_gradient_strip(...)` | v2.6 | Chuyển mượt nền trang giữa Sáng `#FFFFFF` ↔ Đen Hư Vô `#090C12` ↔ Xám Âm Mưu `#5D6470`. | Đặt đè lên tranh (chỉ đặt ở `z=0..2` làm nền trang). |
| `make_speed_lines(...)` | v2.6 | Tia tốc độ hội tụ tâm vào cú đấm, cú lao người, phát hiện gây sốc. | Cảnh tĩnh; lưu ý nhớ `clip_corners` nếu khung cắt xiên! |
| `make_vignette(...)` | v2.6 | Bo tối bốn góc tạo chiều sâu điện ảnh cho cận cảnh tâm lý. | **KHÔNG áp lên khung đa giác cắt xiên (`slant_*`, `shard_*`)** nếu không `clip_corners` (sẽ lộ hình chữ nhật tối ngoài mép cắt!). |
| `make_aura_glow(...)` | v2.6 | Hào quang 5 nguyên tố (`ice` hàn khí, `spirit` linh khí, `void` hư vô, `gold` xa hoa, `danger` sát khí). | Chồng 2 màu aura xung khắc nhau trên cùng 1 khung. |
| `make_impact_flash(...)` | v2.6 | Sao nổ lóe sáng ngay điểm va chạm (tát mặt, đập bàn, vỡ ly, súng cướp cò). | Phóng quá to che mất gương mặt nhân vật. |
| `make_screentone_gloom(...)` | v2.6 | `gloom_bars` / `halftone_top` phủ từ mép trên khung khi nhân vật bị dọa xanh mặt / hoang tưởng hài. | Cảnh lãng mạn ấm áp. |
| `make_motion_streaks(...)` | v2.6 | Vệt gió chuyển hướng ngang/chéo cho chạy nước rút, né đạn, xe phóng vút qua. | Nhân vật đang đứng yên. |
| `make_snowfall_overlay(...)` | v2.6 | Tuyết rơi nhiều tầng chiều sâu cho đêm đông lạnh lẽo, cô đơn, chia ly. | Bối cảnh mùa hè/nhiệt đới Đông Nam Á! |
| `make_rain_overlay(...)` | v2.6 | Mưa đêm xiên góc cho bi kịch, truy đuổi trong mưa, noir đô thị. | Nội thất kín không nhìn thấy cửa kính mưa. |
| `make_bokeh_lights(...)` | v2.6 | Đèn chùm vàng ấm (`warm_gold`), đèn phố lạnh (`winter_blue`), hoàng hôn (`rose_dusk`). | Cảnh đấu súng khốc liệt cần cảm giác gai góc. |
| `make_glass_shatter(...)` | v2.6 | Mạng nhện kính vỡ biểu tượng cho vỡ mộng, phản bội, tin sét đánh ngang tai. | Vỡ đồ vật nhỏ tầm thường không mang sức nặng tâm lý. |
| `extract_white_bg_cutout(...)` + `make_spotlight_backdrop(...)` | v2.6 | **CỰC TIẾT CHẾ (1–2 nhịp/chương):** Bán thân/cận mặt phóng lớn hòa nền (`bottom_fade_ratio=0.25`) hoặc động tác phá mép khung thật sự. | **CẤM** thả dáng đứng toàn thân cứng đờ trơ trọi giữa khoảng trắng ("búp bê giấy"). |
| **`make_fire_embers_overlay(...)`** | **v2.7** | **Tàn lửa cam-vàng bay bổng + quầng nhiệt nóng + khói mỏng bốc lên: đấu súng, cháy nổ, hiện trường bom vừa phát nổ.** | **Cảnh nội thất yên bình hoặc cảnh lạnh lẽo băng giá.** |
| **`make_petals_overlay(...)`** | **v2.7** | **Cánh hoa bay có chiều sâu lấy nét (bokeh tiền cảnh + sắc nét trung cảnh): `'crimson_poppy'` (biển hoa anh túc đỏ quyến rũ/nguy hiểm), `'sakura'` (lãng mạn dịu), `'violet'` (mộng mị/bí ẩn).** | **Phủ `density > 1.5` che kín gương mặt nhân vật (khuyên dùng `density=0.8..1.2`).** |
| **`make_sonar_ripple(...)`** | **v2.7** | **Vòng sóng đồng tâm phát sáng: hoa tai hồng ngọc rung báo sóng từ, tai nghe điệp viên bắt tín hiệu, nhịp tim dội mạnh trong lồng ngực, cảm biến bẫy laser/tần số.** | **Đặt lệch khỏi nguồn phát âm/tín hiệu (luôn canh `center=(nx, ny)` đúng vị trí hoa tai/điện thoại/lồng ngực!).** |
| **`make_chromatic_shock(...)`** | **v2.7** | **Tán sắc quang sai Đỏ–Lục lam ở rìa khung (tâm khung giữ nét 100% khi `radial=True`): choáng váng ù tai sau vụ nổ, nỗi kinh hoàng bất thình lình, cú sốc va đập cực mạnh.** | **Cảnh bình thường (gây mỏi mắt nếu lạm dụng; giữ `shift_px=4..8`, tối đa 1–2 khung/chương!).** |
| **`make_gutter_connector(...)`** | **v2.7** | **Cầu nối không khí bắc dọc qua gutter giữa 2 khung tranh (`'rain'`, `'smoke'`, `'light_beam'`, `'embers'`) giúp thao tác vuốt điện thoại trôi mượt như một cú lia máy điện ảnh.** | **Gutter siêu hẹp `< 60px` (không đủ không gian thể hiện dòng chảy) hoặc giữa 2 cảnh cắt thời gian/địa điểm hoàn toàn khác nhau.** |

---

### Nhóm E — SFX Tiếng Việt (`sfx.py`: 9 Styles v2.6 + Curved SFX v2.7)

| Template / Hàm | Phiên bản | Trường hợp sử dụng chuẩn | Không nên dùng khi |
|---|---|---|---|
| `render_comic_sfx(..., 'impact' / 'fire_crimson' / 'shatter_sharp')` | v2.6 | Âm thanh va chạm mạnh thẳng trục (`RẮC!!`, `BỊCH!!`, `CHÁT!!`) phá mép khung. | Âm thanh có quỹ đạo cong/rê kéo (dùng `render_curved_sfx` v2.7!). |
| `render_comic_sfx(..., 'neon_dark' / 'ice_crystal')` | v2.6 | Hào quang bóng tối (`XOẸT!!`), hàn khí lạnh buốt (`LẠNH...`) trên nền tối. | Nền trắng tinh sáng rực. |
| `render_comic_sfx(..., 'heartbeat_crimson')` | v2.6 | Nhịp tim dồn dập (`THÌNH THỊCH`) trong căng thẳng tâm lý/tình cảm. | Cảnh hành động hài. |
| `render_comic_sfx(..., 'ambient' / 'whisper_soft')` | v2.6 | Tiếng động môi trường tinh tế (`lách cách...`, `cạch...`, `xào xạc...`). | Tiếng nổ lớn. |
| `render_comic_sfx(..., 'vertical_stack')` | v2.6 | Xếp chữ dọc theo lề khung cao (`TUÝT!`, `RẦM!`) cho cú rơi dọc/đòn giáng từ trên xuống. | Từ quá dài > 8 ký tự (bị kéo quá cao). |
| **`render_curved_sfx(...)`** | **v2.7** | **SFX uốn cong theo quỹ đạo chuyển động thật: xe drift phanh gấp (`"KÉT!!"`, `arc_deg=26`), sóng nổ lan tỏa (`"BÙM!!"`, `arc_deg=22, taper_scale=0.22`), đồng hồ bom nhỏ giọt (`"TÍCH... TẮC..."`, `arc_deg=-18, font_key='hand', taper_scale=-0.16`).** | **Nhồi câu thoại dài vào `render_curved_sfx` hoặc dùng góc uốn quá gắt (`abs(arc_deg) > 45`) khiến dấu tiếng Việt khó đọc.** |

---

## 2. Chi Tiết Chuyên Sâu & Signature Combos Cho 14 Template Mới v2.7

### 2.1. `make_fade_bleed_frame` (`frames.py`)
```python
make_fade_bleed_frame(
    img, width, height,
    fade_top=0.18, fade_bottom=0.18, bg_color=(10, 12, 18),
    focal_x=0.5, focal_y=0.5, zoom=1.0, fade_left=0.0, fade_right=0.0, out_path=None,
) -> Image.Image
```
- **Trường hợp sử dụng chuẩn:** Hồi ức quá khứ, chuyển cảnh đêm tối sang bình minh (để `fade_bottom=0.28, bg_color=None` đè lên `make_gradient_strip('#0A0C12', '#F8FAFC')`), dư âm yên lặng sau cơn giông bạo lực, khoảnh khắc nhân vật chìm vào giấc ngủ/suy tư.
- **Signature Combo:** `make_fade_bleed_frame(..., bg_color=None)` + `make_gutter_connector(..., style='light_beam' | 'smoke')` + `render_floating_thought(...)` đặt nhẹ ở rìa hòa tan.
- **Anti-pattern:** Không dùng cho cảnh rượt đuổi, đấu súng hay va chạm cần viền khung cứng sắc tạo lực đập; không đặt `fade_top > 0.35` lên khung cận mặt nếu mắt nhân vật ở gần mép trên.

### 2.2. `make_eye_clash_duo` (`frames.py`)
```python
make_eye_clash_duo(
    img_top, img_bot, width, height,
    slant=34, divider_color=(225, 45, 65), glow=True,
    top_focal=(0.5, 0.36), bot_focal=(0.5, 0.36), top_zoom=1.0, bot_zoom=1.0,
    gap_px=6, border_color=(10, 12, 18), border_width=4, out_path=None,
) -> Image.Image
```
- **Trường hợp sử dụng chuẩn:** Đấu mắt trực diện 1-vs-1 giữa hai nhân vật đối nghịch (kẻ săn mồi vs con mồi, sát thủ vs mục tiêu, hai tình địch/hai thế lực ngầm) ngay trước bước ngoặt tâm lý hoặc đòn quyết định.
- **Signature Combo:** `make_eye_clash_duo(..., divider_color=(225, 45, 65), glow=True)` + `render_mist_ominous(..., tail_dir='bottom_left')` đè nhẹ rìa trên + `render_comic_sfx(..., style='heartbeat_crimson')` hoặc `make_chromatic_shock` ở khung kế tiếp.
- **Anti-pattern:** Không dùng nếu chưa đo đúng `(focal_x, focal_y)` của đôi mắt (tránh cắt ngang trán hoặc cằm!); tối đa **1 lần/cảnh đối đầu**.

### 2.3. `make_gutter_inset` (`frames.py`)
```python
make_gutter_inset(
    img, width, height,
    radius=10, border_color=(242, 246, 252), shadow_offset=(6, 10), shadow_blur=14,
    tilt_deg=0.0, border_width=3, inner_border_color=(13, 17, 23), shadow_alpha=140,
    focal_x=0.5, focal_y=0.5, zoom=1.0, out_path=None,
) -> Image.Image
```
- **Trường hợp sử dụng chuẩn:** Khung phụ "cận chi tiết đắt giá" bắc nổi qua khoảng trắng/tối giữa hai khung chính: ánh mắt lóe lạnh qua gương chiếu hậu, ngón tay đặt hờ lên cò súng/khóa mật mã, viên hồng ngọc trên hoa tai khẽ rung, màn hình tin nhắn, chìa khóa rơi.
- **Signature Combo:** Khung rộng `full_bleed` → `make_gutter_inset(..., tilt_deg=-2.5, zoom=2.0)` bắc xuống gutter (kèm `make_sonar_ripple` nếu là vật rung/báo động!) → khung phản ứng `hero_closeup`.
- **Anti-pattern:** Không phóng to quá 45% chiều ngang trang (mất chất "inset tinh tế"); giữ độ nghiêng tinh tế `tilt_deg` trong khoảng `-3.5° .. +3.5°`.

### 2.4. `make_split_contrast` (`frames.py`)
```python
make_split_contrast(
    img_left, img_right, width, height,
    split_ratio=0.5, slant=28, divider_color=(245, 247, 250), divider_width=6,
    left_focal=(0.5, 0.42), right_focal=(0.5, 0.42), left_zoom=1.0, right_zoom=1.0,
    border_color=(13, 17, 23), border_width=4, glow=False, out_path=None,
) -> Image.Image
```
- **Trường hợp sử dụng chuẩn:** Đối lập sắc thái/môi trường trong cùng một nhịp thời gian: bên trong xe kính chống đạn yên tĩnh vs bên ngoài mưa đạn náo loạn; ông trùm mặt lạnh như băng vs cô gái vô tư thưởng thức bữa tối; quá khứ ấm áp vs hiện tại lạnh lẽo.
- **Signature Combo:** `make_split_contrast(..., split_ratio=0.46, slant=28)` + `render_floating_thought` ở nửa lạnh + `render_emotion_stamp('sparkle', size=68)` ở nửa vui vẻ (khi có nhịp hài tương phản!).
- **Anti-pattern:** Không chia `split_ratio` quá cực đoan (`< 0.30` hoặc `> 0.70`) khiến 1 nửa bị bóp hẹp mất gương mặt nhân vật.

### 2.5. `render_floating_thought` (`balloons.py`)
```python
render_floating_thought(
    text, font_size=26, color=(242, 246, 252), glow_color=(8, 12, 20),
    max_w=420, align='center', font_key='monologue', uppercase=False,
    glow_radius=6.0, glow_alpha=215, italic_slant=0.0, out_path=None,
) -> Image.Image
```
- **Trường hợp sử dụng chuẩn:** Độc thoại nội tâm cao cấp, lời bình deadpan trong đầu nhân vật, dòng hồi tưởng trầm lắng thả trôi ngay trên nền đen gutter, khoảng trời tối, hoặc góc âm của khung tranh — giữ mặt nhân vật 100% thông thoáng!
- **Signature Combo:** `make_fade_bleed_frame` + `render_floating_thought(font_key='monologue', italic_slant=-0.08)` ở khoảng nghỉ dọc 160–240px.
- **Anti-pattern:** Không dùng cho thoại nói ra miệng; không dùng màu chữ sáng trên nền trắng mà quên đổi `color=(15,23,42), glow_color=(255,255,255)`.

### 2.6. `render_mist_ominous` (`balloons.py`)
```python
render_mist_ominous(
    text, font_size=24, max_w=320, tail_dir='bottom_left',
    mist_color=(10, 12, 18), accent_color=(185, 35, 52), text_color=(248, 250, 252),
    font_key='speech', uppercase=True, seed=37, out_path=None,
) -> Image.Image
```
- **Trường hợp sử dụng chuẩn:** Nâng cấp trực tiếp thay cho bóng đen cứng khi "kẻ thống trị / bá chủ hắc đạo" buông lời cảnh cáo, ra lệnh thanh trừng, ép sát đe dọa — làn khói đen hòa viền đỏ thẫm + chiếc đuôi cong vuốt nhọn như răng nanh tạo uy áp nghẹt thở.
- **Signature Combo:** `make_eye_clash_duo` + `render_mist_ominous(..., tail_dir='bottom_left')` + `make_aura_glow(..., element='danger', max_alpha=95)`.
- **Anti-pattern:** Không dùng cho mọi câu nói của nam chính/phản diện (chỉ kích hoạt ở 1–3 câu uy hiếp đinh mỗi chương để giữ sức nặng kinh hoàng).

### 2.7. `render_countdown_hud` (`balloons.py`)
```python
render_countdown_hud(
    time_text, label='', accent_color=(235, 55, 55),
    width=None, height=None, font_size=54, scanlines=True, pulse_glow=True, out_path=None,
) -> Image.Image
```
- **Trường hợp sử dụng chuẩn:** Cao trào đếm ngược sinh tử — bom hẹn giờ (`"07:00"` → `"03:00"` → `"00:03"`), đếm giây bẻ khóa/đột nhập của siêu trộm, thời gian sơ tán trước khi sập hầm.
- **Signature Combo:** `render_countdown_hud("00:03", label="CÒN 3 GIÂY!")` + `render_curved_sfx("TÍCH... TẮC...", arc_deg=-18, font_key='hand')` → khung kế tiếp `make_chromatic_shock` + `make_fire_embers_overlay` + `render_curved_sfx("BÙM!!", arc_deg=22, fill_color='#DC2626', glow_color='#F59E0B')`!
- **Anti-pattern:** Không dùng làm thẻ thời gian bình thường trong ngày (hãy dùng `render_editorial_tag`).

### 2.8. `render_emotion_stamp` (`balloons.py`)
```python
render_emotion_stamp(kind, size=72, out_path=None) -> Image.Image
# kind: 'sweat' | 'anger' | 'gloom' | 'shock' | 'sparkle'
```
- **Trường hợp sử dụng chuẩn:** Gia vị biểu cảm tinh tế đặt sát thái dương/vai nhân vật (`size=54..80`) trong các phân đoạn xả áp lực: ăn uống ngon miệng (`sparkle`), đơ người cạn lời (`sweat` / `gloom`), chột dạ hài (`shock`), bực mình dễ thương (`anger`).
- **Signature Combo:** `make_split_contrast` (bên lạnh – bên hài) + `render_emotion_stamp('sparkle', size=68)` cạnh má nhân vật + `render_floating_thought(..., font_key='hand')`.
- **Anti-pattern:** **Cấm** gắn vào cao trào bạo lực, máu me, hoặc lúc Tề Mặc tỏa sát khí thật sự; giới hạn **≤ 2 stamp/chương**.

### 2.9. `make_fire_embers_overlay` (`backdrops.py`)
```python
make_fire_embers_overlay(w, h, density=1.0, seed=71, smoke_haze=True, heat_glow=True, wind_deg=-18.0, out_path=None) -> Image.Image
```
- **Trường hợp sử dụng chuẩn:** Hiện trường nổ bom, đấu súng trong đêm, đám cháy bùng phát, bước ra từ làn khói lửa đầy khí thế.
- **Signature Combo:** `make_chromatic_shock(panel, shift_px=6)` + `make_fire_embers_overlay(w, h, density=1.15)` + `make_gutter_connector(1000, 180, style='embers')` nối xuống khung tiếp theo.
- **Anti-pattern:** Không tăng `density > 1.8` che khuất chi tiết gương mặt; nếu đặt trên khung cắt xiên nhớ `clip_corners`.

### 2.10. `make_petals_overlay` (`backdrops.py`)
```python
make_petals_overlay(w, h, palette='crimson_poppy', density=1.0, seed=79, wind_deg=28.0, out_path=None) -> Image.Image
# palette: 'crimson_poppy' | 'sakura' | 'violet'
```
- **Trường hợp sử dụng chuẩn:** Biển hoa anh túc rực rỡ pha nguy hiểm (`crimson_poppy`), khoảnh khắc rung động tình cảm nhẹ (`sakura`), không gian ảo mộng/bí ẩn (`violet`). Cánh hoa bokeh tiền cảnh tự động tránh vùng tâm mặt để giữ sạch biểu cảm!
- **Signature Combo:** `make_fade_bleed_frame` + `make_petals_overlay(..., palette='crimson_poppy', density=1.1)` + `make_sonar_ripple` khi có nguy hiểm ẩn sau vẻ đẹp rực rỡ!
- **Anti-pattern:** Không dùng trong phòng kín hoàn toàn không có hoa/gió ngoài trừ cảnh ẩn dụ mộng ảo.

### 2.11. `make_sonar_ripple` (`backdrops.py`)
```python
make_sonar_ripple(w, h, center=(0.5, 0.5), color=(220, 60, 90), rings=4, max_radius_ratio=0.46, alpha=220, dashed_outer=True, out_path=None) -> Image.Image
```
- **Trường hợp sử dụng chuẩn:** Báo động sóng từ/tần số lạ qua hoa tai hồng ngọc, tín hiệu tai nghe/thiết bị nghe lén, sóng nhịp tim giật mạnh, hoặc radar/cảm biến an ninh kích hoạt.
- **Signature Combo:** `make_gutter_inset` (zoom cận đôi hoa tai/tai nghe) + `make_sonar_ripple(..., center=(0.52, 0.50), color=(235, 55, 95), rings=4)` + `render_curved_sfx("VÙ... VÙ...", arc_deg=-12, font_key='hand')`.
- **Anti-pattern:** Không đặt `center` bừa bãi lệch khỏi vật phát sóng; không dùng quá `rings=5` gây rối mắt.

### 2.12. `make_chromatic_shock` (`backdrops.py`)
```python
make_chromatic_shock(img, shift_px=5, radial=True, edge_strength=1.0, vignette_dark=0.18, out_path=None) -> Image.Image
```
- **Trường hợp sử dụng chuẩn:** Khoảnh khắc ù tai choáng váng do sóng nổ (`radial=True, shift_px=6..9` giữ tâm mặt sắc nét, chỉ tán sắc rìa khung!), cú giật điện/sốc tinh thần/trúng đòn (`radial=False, shift_px=4..6`).
- **Signature Combo:** `make_chromatic_shock(raw_panel, shift_px=7, radial=True)` + `render_curved_sfx("BÙM!!", ...)` + `make_fire_embers_overlay(...)`.
- **Anti-pattern:** **Không áp lên toàn bộ trang đã có chữ** (chỉ áp lên ảnh panel gốc TRƯỚC khi xếp bóng thoại để chữ Việt luôn sắc nét 100%!). Giới hạn 1–2 khung/chương.

### 2.13. `make_gutter_connector` (`backdrops.py`)
```python
make_gutter_connector(w, h, style='rain', color=None, fade_edges=True, seed=83, out_path=None) -> Image.Image
# style: 'rain' | 'smoke' | 'light_beam' | 'embers'
```
- **Trường hợp sử dụng chuẩn:** Biến khoảng trống cuộn dọc (`gutter = 110..260px`) thành dòng chảy điện ảnh liên tục thay vì khoảng đen/trắng chết:
  - `'rain'`: Cơn mưa đêm nối liền từ khung ngoài xe xuống khung trong hẻm tối.
  - `'smoke'`: Làn khói thuốc/khói súng/sương đêm lượn sóng kết nối 2 khung tâm lý.
  - `'light_beam'`: Tia nắng/ánh trăng/ánh đèn chùm xuyên xéo qua khoảng nghỉ bình minh hoặc hồi ức.
  - `'embers'`: Tàn lửa nối liền từ khung bom nổ xuống khung nhân vật lao khỏi biển lửa.
- **Signature Combo:** `make_fade_bleed_frame(top)` → `make_gutter_connector(1000, 180, style=...)` + `render_floating_thought(...)` → `make_fade_bleed_frame(bottom)`.
- **Anti-pattern:** Không nối 2 khung thuộc 2 ngày/2 địa điểm khác hẳn nhau (khi cắt cảnh hẳn sang địa điểm mới hãy để gutter sạch + `render_editorial_tag`).

### 2.14. `render_curved_sfx` (`sfx.py`)
```python
render_curved_sfx(
    text, font_size=72, arc_deg=24.0, slant_deg=-10.0,
    outline_color=(255, 255, 255), fill_color=(18, 22, 32), shadow=True,
    shadow_color=(10, 14, 22, 165), glow_color=None, stroke_width=7,
    font_key='title', uppercase=None, letter_spacing=1.06, taper_scale=0.0,
    italic_shear=-0.10, out_path=None,
) -> Image.Image
```
- **Trường hợp sử dụng chuẩn:** Hiệu ứng âm thanh ôm sát quỹ đạo vật lý:
  - Phanh xe drift cháy đường: `render_curved_sfx("KÉT!!", arc_deg=26, slant_deg=-12)`
  - Vụ nổ dội sóng: `render_curved_sfx("BÙM!!", arc_deg=22, fill_color='#DC2626', glow_color='#F59E0B', taper_scale=0.22)`
  - Đồng hồ đếm ngược / nhịp tim vang xa: `render_curved_sfx("TÍCH... TẮC...", arc_deg=-18, font_key='hand', taper_scale=-0.16)`
- **Signature Combo:** Đặt phá ngang mép khung (`z=28`) ngay hướng thoát của bánh xe, đường đạn, hoặc luồng nổ!
- **Anti-pattern:** Không uốn quá mạnh `abs(arc_deg) > 40°` với cụm từ dài; không che đè lên bóng thoại.

---

## 3. Bản Đồ Ứng Dụng Thực Chiến Cho *Đạo Tình* (Season 5–6 · Chương 21–30)

Dưới đây là công thức phối template **chuẩn xác theo từng chương thực tế của *Đạo Tình*** để `webtoon-compositor` áp dụng ngay vào Ch.21–30:

| Chương *Đạo Tình* | Cảnh Đinh (Key Narrative Beat) | Archetype v2.7 | Bộ Template v2.7 Khuyên Dùng | Lưu Ý Đạo Diễn |
|---|---|---|---|---|
| **Ch.21: Hạ nhân (Đầy tớ)** | (1) Tề Mặc siết cổ Ly Tâm cảnh cáo *"Tôi không thích người giảo hoạt"* | `PSYCHOLOGICAL_CONFRONTATION` | `make_eye_clash_duo` (mắt băng giá Tề Mặc vs mắt đề phòng Ly Tâm) + `render_mist_ominous` (đuôi vuốt nhọn chỉ vào Tề Mặc) | Không dùng emotion stamp; giữ nền `#0A0C12` nghẹt thở. |
| **Ch.21: Hạ nhân (Đầy tớ)** | (2) Trên bàn ăn biệt thự: Tề Mặc lạnh lùng ăn trong im lặng vs Ly Tâm sung sướng thưởng thức sơn hào hải vị | `DIALOGUE_BANTER` / `COMEDY_DEADPAN` | **`make_split_contrast(split_ratio=0.46, slant=26)`** (trái: Tề Mặc tông lạnh, phải: Ly Tâm tông ấm) + **`render_emotion_stamp('sparkle', size=64)`** (1 lần duy nhất!) + `render_floating_thought` (suy nghĩ tỉnh bơ của Ly Tâm) | Tương phản cực đắt giúp xả nhẹ áp lực sau cảnh siết cổ mà vẫn giữ chuẩn sang trọng! |
| **Ch.22: Lần đầu tới Đông Nam Á** | Ly Tâm lái Cadillac giữa phố mưa/đêm Đông Nam Á, liếc **gương chiếu hậu** thấy Tề Mặc ngồi ghế sau ánh mắt lóe tia chết chóc + phục kích nổ súng | `COUNTDOWN_THRILLER` | Khung cabin Cadillac `full_bleed` → **`make_gutter_inset(..., tilt_deg=-2.5, zoom=2.1)`** (zoom gương chiếu hậu mắt Tề Mặc!) + **`make_gutter_connector(style='rain')`** + **`render_curved_sfx("KÉT!!", arc_deg=26, slant_deg=-12)`** khi đánh lái né đạn | Đặt `make_gutter_inset` bắc đúng góc dưới-phải khung Cadillac xuống gutter dẫn thẳng sang khung phục kích. |
| **Ch.23: Thuốc nổ & Ch.24: Gay cấn** | Hội nghị khách sạn Sheraton cài bom hẹn giờ (`07:00` → `00:03`), chạy thoát giữa làn đạn và vụ nổ lớn rung chuyển | `COUNTDOWN_THRILLER` | **`render_countdown_hud("07:00", label="SHERATON · BOM HẸN GIỜ")`** → **`render_countdown_hud("00:03", label="CÒN 3 GIÂY!")`** + **`render_curved_sfx("TÍCH... TẮC...", arc_deg=-18, font_key='hand')`** → khung nổ: **`make_chromatic_shock(shift_px=7, radial=True)`** + **`make_fire_embers_overlay(density=1.2)`** + **`render_curved_sfx("BÙM!!", arc_deg=22, fill_color='#DC2626', glow_color='#F59E0B', taper_scale=0.22)`** + **`make_gutter_connector(style='embers')`** | Tách rõ 2 nhịp: nhịp đếm ngược im ắng căng dây đàn → nhịp nổ bùng phát toàn màn hình! |
| **Ch.25: Ấm giường & Ch.26: Khung giường** | Tề Mặc lạnh lùng ra lệnh *"Tiêu diệt mọi thế lực cho tôi"* & cuộc giằng co áp bức trong phòng ngủ biệt thự | `PSYCHOLOGICAL_CONFRONTATION` / `MELODRAMA_TENSION` | **`render_mist_ominous`** (lệnh thanh trừng) + **`make_eye_clash_duo(divider_color=(220, 38, 60), glow=True)`** (đối mặt nghẹt thở trên giường) + **`make_gutter_connector(style='smoke')`** + `render_floating_thought` (nội tâm Ly Tâm nghẹt thở) | Tuyệt đối không dùng stamp hài; giữ tương phản đen-đỏ-bạc cực sang. |
| **Ch.27: Đắp chăn bông & Ch.28: Gối ôm** | Đêm yên tĩnh mềm dịu dần sau giông bão + khoảnh khắc Ly Tâm gỡ khăn tắm đỏ mặt bối rối | `MEMORY_FLASHBACK` / `EMOTIONAL_QUIET` | **`make_fade_bleed_frame(fade_top=0.22, fade_bottom=0.24, bg_color=(10, 12, 18))`** + **`make_gutter_connector(style='light_beam')`** (chuyển đêm → sáng) + `render_floating_thought` + **tối đa 1 `render_emotion_stamp('sweat', size=60)`** ở khoảnh khắc đỏ mặt | Nhịp thở giãn rộng (`gutter 200–300px`), để ánh sáng và sự im lặng kể chuyện. |
| **Ch.29: Nghề phát tài & Ch.30: Con cào cào trên đầu sợi dây** | Siêu trộm Ly Tâm tính giờ chính xác từng giây đột nhập **nhà kính Lý Trang giữa biển hoa anh túc đỏ**, đôi **hoa tai hồng ngọc** đột ngột rung báo sóng từ nguy hiểm! | `COUNTDOWN_THRILLER` / `WHISPER_CONSPIRACY` | **`make_petals_overlay(..., palette='crimson_poppy', density=1.15)`** (biển hoa anh túc đỏ rực trên nhà kính) + **`render_countdown_hud("00:12", label="CHU KỲ TUẦN TRA", accent_color=(56, 189, 248))`** (tính giây của siêu trộm!) + **`make_gutter_inset`** (cận hoa tai hồng ngọc) + **`make_sonar_ripple(center=(0.52, 0.50), color=(235, 55, 95), rings=4)`** + `render_floating_thought` | Màu cyan cho đồng hồ tính giây siêu trộm tương phản cực đẹp với sóng hồng ngọc đỏ cảnh báo bẫy sóng từ! |

---

## 4. Tóm Tắt 12 Scene Archetypes (`layouts.py` v2.7)

Ngoài 9 archetype chuẩn v2.6 (`OPENING_ESTABLISH`, `DIALOGUE_BANTER`, `COMEDY_DEADPAN`, `ACTION_IMPACT`, `AURA_REVEAL_DARK`, `EMOTIONAL_QUIET`, `WHISPER_CONSPIRACY`, `CHARACTER_SPOTLIGHT_CUTOUT`, `MELODRAMA_TENSION`), `webtoon_kit v2.7` bổ sung **3 Archetype chuyên sâu**:

1. **`PSYCHOLOGICAL_CONFRONTATION`** — Đấu trí im lặng, đối mặt kẻ săn mồi, thẩm vấn, căng thẳng phòng kín (`make_eye_clash_duo`, `make_gutter_inset`, `render_mist_ominous`, `render_floating_thought`, `make_gutter_connector('smoke')`).
2. **`COUNTDOWN_THRILLER`** — Bom hẹn giờ, đột nhập tính giây, đấu súng phục kích (`render_countdown_hud`, `make_fire_embers_overlay`, `make_chromatic_shock`, `make_sonar_ripple`, `render_curved_sfx`, `make_gutter_connector('embers'|'rain')`).
3. **`MEMORY_FLASHBACK`** — Hồi ức, tĩnh lặng đau thương, tan cảnh đêm → sáng (`make_fade_bleed_frame`, `make_petals_overlay`, `make_gutter_connector('light_beam'|'smoke')`, `render_floating_thought`, `render_soft_whisper`).

---

## 5. Checklist 10 Điểm Trước Khi Xuất Trang (Compositor & Visual QA Critic)

- [ ] Mỗi trang 10-page manifest dùng **ít nhất 2–3 kiểu khung khác nhau** — không lặp 4 khung chữ nhật đều.
- [ ] Mọi `make_eye_clash_duo`, `make_gutter_inset`, `make_split_contrast` đều đã kiểm tra `focal_x/focal_y` trực tiếp từ tranh gốc (không cắt mất mắt/miệng).
- [ ] `make_chromatic_shock` chỉ áp lên tranh gốc **trước khi** đặt chữ và bóng thoại.
- [ ] `render_floating_thought` luôn có độ tương phản halo rõ ràng (chữ sáng + quầng tối trên nền tối; chữ tối + quầng trắng trên nền sáng).
- [ ] `render_mist_ominous` chỉ bật ở những câu uy hiếp/ra lệnh đinh, đuôi vuốt nhọn hướng đúng về người nói và không đè lên mắt nhân vật.
- [ ] `render_emotion_stamp` giữ đúng ngân sách **≤ 2 stamp/chương** cho truyện noir/hắc đạo.
- [ ] `render_countdown_hud` chỉ dùng cho đồng hồ đếm ngược / hẹn giờ chiến thuật thật sự.
- [ ] `make_gutter_connector` chỉ bắc qua các gutter liên tục trong cùng 1 cảnh (không bắc qua đường cắt chuyển sang địa điểm/ngày mới).
- [ ] `render_curved_sfx` giữ toàn bộ dấu tiếng Việt (`É, Ù, Í, Ắ, Ệ...`) sắc nét, không chạm bóng thoại, không bị cắt mép trang `0..1000`.
- [ ] Toàn bộ trang được `visual-qa-critic` kiểm duyệt qua `read_file` ở kích thước đọc thực tế trước khi xuất PDF & MangaToon JPG.

---

## 6. Nâng Cấp Điện Ảnh & Margin Typography (`webtoon_kit v2.8` — Ảnh Mẫu [`demo_v28_cinema.png`](demo_v28_cinema.png))

`webtoon_kit v2.8` giữ **tương thích ngược 100%** với toàn bộ API v2.6 & v2.7, bổ sung 4 công cụ điện ảnh & chữ lề chuyên biệt (3 FX trong `backdrops.py` + 1 renderer trong `balloons.py`):

| Template / Hàm (`v2.8`) | Module | Trường hợp sử dụng chuẩn (Khi nào dùng) | Ngân sách & Anti-Pattern (Cấm dùng khi) |
|---|---|---|---|
| **`make_impact_frame(img, accent_color=(220, 30, 45), threshold=128, style='crimson_flash', contrast=2.2)`** | `backdrops.py` | **Khung Impact Frame kiểu *sakuga* anime** (mực đen tuyền + giấy trắng sắc + đúng 1 tia màu bùng nổ `'crimson_flash'` / `'gold_clash'` / `'ice_cyan'` / `'pure_bw'` giữ nguyên đường nét gương mặt/xe cộ): đúng nhịp **Beat 2 · CONTACT** của phát súng, cú va xe tóe lửa, vụ nổ bom, hoặc đòn hạ gục đinh! | **Tối đa 1–2 khung/chương.** KHÔNG đặt 2 impact frame liền kề nhau; KHÔNG dùng cho cảnh đối thoại thường ngày; áp lên tranh gốc **trước** khi đặt chữ/SFX. |
| **`make_camera_shake(img, angle_deg=0.0, strength=10, edge_safe=True)`** | `backdrops.py` | **Rung lắc ống kính định hướng có bóng mờ động** (giữ nét lõi chủ thể + phản chiếu biên `edge_safe=True` nên viền ảnh KHÔNG bao giờ bị đen): `angle_deg=0°` (va chạm ngang / xe đua vút qua), `90°` (sóng chấn động nổ bom / sập sàn), `-18°..-25°` (xe drift / giật lùi né đạn). | Giữ `strength=8..15` (vượt `>22` làm nhoè nét mặt); chỉ áp cho khung hành động/va chạm, KHÔNG áp lên khung cận mặt tâm lý tĩnh. |
| **`make_anamorphic_flare(w, h, center=(0.5, 0.5), color=(90, 195, 255), intensity=0.85, streak_len=0.92, thickness=1.0)`** | `backdrops.py` | **Tia lóe ống kính Anamorphic điện ảnh trong suốt (RGBA):** đèn pha Cadillac rạch màn mưa đêm (`color=(70, 195, 255)`), tia lửa nòng súng (`(255, 165, 65)`), ánh nắng xiên bừng sáng trên kính nhà kính Lý Trang (`(255, 196, 86)`). | **Luôn đặt `center=(nx, ny)` trúng nguồn sáng thực tế** (đèn pha, cửa kính, họng súng) — KHÔNG thả flare trôi vô cớ giữa bức tường tối không có nguồn sáng! Tối đa 2–3 khung/chương. |
| **`render_margin_aside(text, font_size=26, color=(45, 48, 58), halo_color=(255, 255, 255), tilt_deg=-4.0, max_w=260, dark_mode=False, pointer_side='left')`** | `balloons.py` | **Chữ lề viết tay châm biếm / hài khô chuẩn manhwa Hàn (`PatrickHand`)** kèm mũi tên nhỏ uốn tay chỉ về nhân vật và halo cực sạch (tự động đảo bảng màu sáng/tối khi `dark_mode=True`, không viền xám trên nền trắng): bình luận tỉnh bơ, cạn lời, nghi hoặc kín đáo đặt gọn bên lề khung/gutter. | **Giới hạn 2–4 aside/chương.** Dùng cho giọng châm biếm/hài khô/lẩm bẩm nhẹ — lời nói to dùng bóng thoại, độc thoại bi kịch sâu dùng `render_floating_thought`. |

### Signature Combos v2.8 (Phối Với v2.7 & 3 Directing Bibles)
- **Combo 1 — Đỉnh Điểm Đua Xe / Đấu Súng (3-Beat Combat):**
  `Beat 1 (Setup)` `slant_top_l` + `render_countdown_hud` → `Beat 2 (Contact, gutter 45px)` `make_impact_frame(p17, style='crimson_flash')` + `render_curved_sfx("KÉT!!", arc_deg=26)` → `Beat 3 (Recoil, gutter 35px)` `make_camera_shake(p18, angle_deg=0, strength=14)` + `make_anamorphic_flare(center=headlight)` + `make_fire_embers_overlay`.
- **Combo 2 — Hài Khô Noir / Đời Thường Hào Môn:**
  Khung cận Tề Mặc lạnh lùng (`ep20/p10`) + `render_margin_aside("Mặt lạnh như băng vậy mà bắt người ta ấm giường...", dark_mode=True, pointer_side='right', tilt_deg=-4.0)` thả gọn ở khoảng âm góc trên-trái (sạch 100% không che mặt!).
- **Combo 3 — Bẫy Hoa Nhà Kính Dưới Nắng Gắt (Ch.29–30):**
  `loc-ly-trang-glasshouse` + `make_anamorphic_flare(center=(0.40, 0.34), color=(255, 196, 86))` + `make_petals_overlay('crimson_poppy', density=1.0)` + `render_margin_aside("Hoa đẹp thật đấy… mà sao mùi hơi sai sai?", dark_mode=False, pointer_side='left')`.
