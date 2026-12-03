# Character Acting, Micro-Expressions & Vertical Scroll Pacing Bible

> **Dành cho:** `storyboard-director`, `webtoon-compositor`, và `visual-qa-critic`.
> **Đồng bộ với:** [`directing-bible-vi.md`](directing-bible-vi.md) · [`template-use-cases-v27.md`](template-use-cases-v27.md) · **`webtoon_kit v2.8`** (`render_margin_aside`, `render_floating_thought`, `make_fade_bleed_frame`, `make_gutter_connector`).
> **Nguyên tắc vàng:** Truyện hạng B kể cảm xúc bằng lời thoại (*"Anh ta rất tức giận"*). Truyện hạng A để **đồng tử, cơ hàm, đầu ngón tay, khoảng cách cơ thể và những khung tranh câm giữa khoảng thở dọc** khiến người đọc nín thở trước khi đọc một chữ nào.

---

## 1. Từ Điển Diễn Xuất Vi Mô & Ngôn Ngữ Cơ Thể (Micro-Expressions & Body-Acting Dictionary)

Tránh dùng các tính từ mơ hồ kiểu *"angry face"*, *"sad expression"*, *"scared"* — model sinh ảnh sẽ vẽ biểu cảm rập khuôn thô cứng. Hãy gọi đích danh **chi tiết giải phẫu vi mô (micro-acting cues)** trong prompt!

### 1.1. Ánh Mắt & Đồng Tử (Eyes, Pupils & Catchlights)

| Sắc thái tâm lý | Diễn xuất vi mô cần khóa | Prompt Keyword chuẩn Flow |
|---|---|---|
| **Sốc nhận ra bẫy / kinh hoàng kín đáo** | Đồng tử co rút sắc nhỏ, mi trên mở lớn 1 nhịp, vẫn giữ nguyên tư thế không la hét. | `suddenly constricted pinpoint pupils, upper eyelids widening slightly in silent razor-sharp alarm, crisp specular catchlights` |
| **Sát khí / Uy áp bá chủ** | Mi mắt khép hờ 20% lạnh lẽo, ánh nhìn hất nhẹ từ dưới hàng mày kiếm sắc. | `predatory half-lidded glacial eyes glaring sharply beneath knitted sword-like brows, ice-cold zero-warmth stare` |
| **Che giấu cảm xúc / Trêu ngươi cao tay** | Hàng mi dài hạ nhẹ, khóe mắt cong mảnh tinh ranh, đồng tử ánh sao sáng tinh quái. | `lowered silky eyelashes over gleaming mischievous star-like dark eyes, subtle knowing glint hiding dry irony` |
| **Tắt lửa / Tuyệt vọng lạnh lùng** | Triệt tiêu hoàn toàn đốm sáng (catchlight) trong tròng mắt, ánh nhìn rỗng phẳng. | `extinguished specular eye catchlights, eerily flat unreadable hollow dark irises staring straight through opponent` |
| **Rung động / Mềm lòng hiếm hoi** | Mắt dịu xuống mất cạnh sắc, ánh nhìn rơi chậm xuống tay/gương mặt đối phương trong nắng ấm. | `rare softened gaze with loosened brow tension, warm golden window reflection shimmering across quiet lowered irises` |

### 1.2. Cơ Hàm, Lông Mày & Khóe Miệng (Jaw, Brow & Mouth Tension)

| Sắc thái | Diễn xuất vi mô | Prompt Keyword chuẩn Flow |
|---|---|---|
| **Nhẫn nhịn cơn giận / Giữ tự tôn** | Cơ hàm nghiến nhẹ hiện đường góc cạnh, môi dưới mím chặt không run. | `subtle clenched masseter jaw tension, lips pressed firmly shut in unyielding stubborn pride, zero tears` |
| **Nụ cười bá chủ cực hiếm (2mm)** | Chỉ nhếch 1 góc môi rất khẽ, ánh mắt vẫn sắc bén quyền uy. | `razor-subtle 2mm aristocratic half-smirk curving only one corner of lips while eyes stay dangerously sharp` |
| **Cạn lời / Tỉnh bơ hài khô (Deadpan)** | Mặt phẳng lì, một bên lông mày nhướn nhẹ 10%, khóe miệng buông xuôi. | `deadpan unimpressed flat expression, one dark eyebrow arched dryly upward in wry exasperated disbelief` |
| **Giật mình nín thở** | Môi khẽ hé 1 khe nhỏ, gò má ửng hồng nhẹ ở vùng dưới mắt khi mất cảnh giác. | `lips slightly parted in a caught silent breath, delicate faint rose flush brushing high cheekbones beneath startled eyes` |

### 1.3. Tư Thế Vai & Ánh Bóng 3/4 Ngược Sáng (Posture & 3/4 Backlit Eye-Shadow Menace)

- **Bóng Đổ Hốc Mắt 3/4 Uy Hiếp (*3/4 Backlit Eye-Shadow Menace*):**
  > Kỹ thuật kinh điển tạo sát khí nghẹt thở cho nhân vật quyền lực (như Tề Mặc ra lệnh thanh trừng hoặc cảnh cáo):
  > **`3/4 backlit chiaroscuro angle casting a razor-deep triangular shadow under heavy brows across upper bridge of nose, leaving ONLY two luminous piercing glacial irises catching sharp cold rim-light from darkness.`**
- **Thang Ngôn Ngữ Bờ Vai (Shoulder Acting):**
  - *Bá đạo bất động:* `broad 1m90 tailored shoulders relaxed in effortless imperial sprawl against dark leather, zero wasted tension.`
  - *Phòng thủ sẵn sàng bật dậy:* `slender spine held rigid and straight, shoulders drawn taut 2cm back ready to pivot instantly.`
  - *Thả lỏng tin tưởng (cực đắt giá):* `taut warrior shoulders imperceptibly dropping into rare unguarded stillness.`

### 1.4. Diễn Xuất Bàn Tay (Hand Acting — "Gương Mặt Thứ Hai Của Nhân Vật")

Một khung cận bàn tay đúng lúc có sức nặng gấp 3 lần khung cận mặt nói nhiều!

| Bối cảnh / Đạo cụ | Động tác tay kể chuyện | Prompt Keyword chuẩn Flow |
|---|---|---|
| **Trên vô-lăng xe** | Tay trái thả lỏng xoay vô-lăng kiểu tay đua lão luyện vs khớp ngón tay siết trắng bệch khi đánh lái né đạn. | `knuckles turning faintly pale gripping sleek black steering wheel tightly` / `effortless single-hand pro-racer grip resting coolly at 12-o'clock` |
| **Trên ga giường / cổ áo** | Ngón tay mảnh bấu chặt nếp lụa xám than kiềm đau; hoặc bàn tay lớn túm gọn cổ áo nhấc bổng. | `slender pale fingers clenching rumpled slate-charcoal silk duvet folds tightly` / `strong masculine fingers firmly gripping shirt collar fabric` |
| **Trên tách trà / dao nĩa** | Dao nĩa bạc khựng giữa không trung đúng 1 nhịp ngay khi nghe câu nói chạm vảy ngược! | `polished silver steak knife and fork freezing instantaneously mid-cut poised inches above porcelain plate` |
| **Chạm hoa tai / nút khuy áo** | Đầu ngón tay chạm khẽ viên hồng ngọc rung sóng từ, hoặc ngón tay đối thủ lén nhích gần nút khuy bạc. | `delicate fingertips flying lightly to touch tiny glinting ruby stud earring` / `weathered fingertips stealthily inching beneath glass tabletop toward polished silver sleeve cuff button` |
| **Viết mật mã / Buông nắm đấm** | Ngón trỏ bí mật viết chữ lên lưng áo vest đen; hoặc nắm đấm siết chặt bản năng sát thủ **từ từ mở phẳng ra** khi nhận ra không có ác ý! | `nimble right index finger secretly tracing invisible warning strokes across dark wool suit back` / `tense clenched masculine fist slowly, imperceptibly uncurling flat against dark silk bedding` |

### 1.5. Thang Khoảng Cách Quyền Lực (Proxemics Distance Ladder: `2.0m → 0.10m`)

Sự thay đổi khoảng cách giữa 2 nhân vật chính qua từng cảnh phải được đạo diễn có chủ đích:

| Cấp độ khoảng cách | Ý nghĩa quan hệ | Góc máy & Bố cục `webtoon_kit` |
|---|---|---|
| **Cấp 1 · `2.0m+` (Lãnh địa lạnh)** | Xa cách tuyệt đối, địa vị phân tầng (2 đầu bàn ăn dài, đối diện bàn kính). | Wide master / `make_split_contrast` tách 2 thế giới lạnh-ấm. |
| **Cấp 2 · `1.0m` (Ngưỡng cảnh giác)** | Giao tiếp công việc, đối đầu lịch sự, sẵn sàng rút lui hoặc ra đòn (hành lang, cửa phòng). | `make_duo_staggered` hoặc OTS khóa trục 180°. |
| **Cấp 3 · `0.45m` (Xâm nhập ranh giới)** | Thử thách lòng can đảm, ghé sát tai thì thầm, giữ cổ tay, ngồi chung ghế sau xe. | `hero_closeup` / `make_gutter_inset` cận chi tiết tay/vai. |
| **Cấp 4 · `0.10–0.20m` (Nghẹt thở / Chiếm hữu)** | Đấu mắt sinh tử, áp đảo tuyệt đối hoặc rung động không lối thoát — hơi thở chạm nhau. | `make_eye_clash_duo` + `render_mist_ominous` hoặc `render_floating_thought` (tuyệt đối KHÔNG nhét bóng oval to che giữa 2 gương mặt!). |

---

## 2. Nhịp Cuộn Dọc & Nghệ Thuật Khung Câm (Vertical Scroll Rhythm & Silent Cinematic Beats)

Trên màn hình điện thoại, **chiều cao khoảng trống (gutter height) chính là thời gian (nhịp thở tính bằng giây)**. Xếp đều mọi gutter `140px` giống như nhạc sĩ đánh mọi nốt cùng một trường độ — không có cao trào, không có lắng đọng!

### 2.1. Thang Chiều Cao Gutter Chuẩn Trên Canvas `width=1000px`

| Loại nhịp truyện | Chiều cao Gutter (`px`) | Cảm giác khi vuốt tay | Archetype & Kỹ thuật nối |
|---|---|---|---|
| **1. Hành động dồn dập / Giao chiến / Súng nổ** | **`35–70px`** | Nhanh, dồn dập, tim đập mạnh, các khung "đâm" sát vào nhau. | `ACTION_IMPACT`, `COUNTDOWN_THRILLER` (`strobe_strip`, `shard_diag_r`, `make_impact_frame`, `make_camera_shake`). |
| **2. Cắt nhịp hài / Phản xạ giật mình / Đấu trí kín** | **`85–130px`** | Gọn, sắc, bật cú "punchline" hoặc đảo ánh mắt bất ngờ. | `COMEDY_DEADPAN`, `WHISPER_CONSPIRACY`, `PSYCHOLOGICAL_CONFRONTATION` (`make_gutter_inset`, `render_margin_aside`). |
| **3. Đối thoại tự nhiên / Diễn biến kịch bản chuẩn** | **`140–200px`** | Êm ái, vừa mắt đọc, đủ chỗ cho bóng thoại vắt nhẹ qua mép khung. | `DIALOGUE_BANTER`, `OPENING_ESTABLISH` (`make_duo_staggered`, `classic`, `connected_duo`). |
| **4. Cầu nối khí quyển / Chuyển cảnh mượt** | **`210–260px`** | Mượt như cú lia máy điện ảnh xuyên mưa, khói, nắng sớm hoặc tàn lửa. | `make_gutter_connector('rain' | 'smoke' | 'light_beam' | 'embers')` + `render_floating_thought`. |
| **5. Khoảng lặng rợn gáy / Cú twist / Ngược tâm / Kết chương** | **`260–380px`** | Bắt người đọc **dừng ngón tay trong im lặng 1–2 giây** — khoảng đen/trắng hút trọn cảm xúc trước cú rơi tiếp theo! | `EMOTIONAL_QUIET`, `MEMORY_FLASHBACK`, `AURA_REVEAL_DARK` (`make_fade_bleed_frame`, `make_gradient_strip`). |

### 2.2. Quy Tắc Bắt Buộc: 2–3 Khung Câm Hoàn Toàn Mỗi Chương (Wordless Silent Breathing Panels)

Mỗi chương 20 khung **PHẢI thiết kế chủ đích 2–3 khung hoàn toàn KHÔNG có bóng thoại** (nhiều nhất chỉ 0 hoặc 1 SFX siêu nhỏ kiểu `ambient` / `whisper_soft` nếu thật sự cần). Đừng bao giờ sợ "khung trống chữ bị lãng phí" — **chính những khung câm tạo nên đẳng cấp điện ảnh!**

**4 Mẫu Khung Câm Đắt Giá Nhất:**
1. **Khung Câm Môi Trường (*Sensory Pause*):** Biển hoa anh túc lay gió giữa nắng gắt, giọt mưa lăn trên kính bọc thép, rèm trắng phất phơ trước ánh bình minh — đặt ngay trước hoặc sau cảnh xung đột căng thẳng để xả áp lực.
2. **Khung Câm Bàn Tay / Đạo Cụ (*Micro-Gesture Beat*):** Nắm đấm siết chặt của Tề Mặc từ từ mở phẳng ra trong nắng mai (Ch.27 p20); đầu ngón tay Ly Tâm dừng lại trước vết sẹo cũ trên xương quai xanh (Ch.28 p02); viên hồng ngọc khẽ rung phát sóng (`make_sonar_ripple`).
3. **Khung Câm Phản Xạ Ánh Mắt (*Frozen Eye Reaction*):** Một khe `cinema_slit` hoặc `make_eye_clash_duo` im phăng phắc kéo dài 1 nhịp gutter `240px` ngay sau câu tối hậu thư trước khi nhân vật đáp trả.
4. **Khung Câm Dư Âm (*Aftermath Silence*):** Khung rộng `make_fade_bleed_frame` sau vụ nổ, sau cú tát, hoặc sau khi một người quay lưng bước đi.

### 2.3. Phối Nhịp Chữ Bằng `render_margin_aside` (Mới v2.8)
- Khi nhân vật có 1 câu bình luận **tỉnh bơ, châm biếm ngầm hoặc hài khô** (như Ly Tâm thầm nghĩ *"Hắn thật sự xem mình là gối ôm sao trời..."* hay *"Hoa đẹp đấy… mà mùi hơi sai sai"*):
  - **KHÔNG** vẽ bóng thoại tròn dày cộm đè lên bối cảnh đẹp!
  - Hãy dùng **`render_margin_aside(..., dark_mode=True|False, pointer_side='left'|'right')`** (font viết tay `PatrickHand` + mũi tên nhỏ uốn tay + halo sạch) thả gọn gàng ở rìa khung/gutter!
  - **Ngân sách:** Tối đa **2–4 margin asides / chương** (chỉ dùng cho giọng nội tâm dí dỏm/châm biếm; độc thoại nội tâm sâu lắng nghiêm túc vẫn dùng `render_floating_thought`!).
