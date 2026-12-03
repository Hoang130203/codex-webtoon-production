# Action, Combat, Chase & Gunfight Camera Bible (Cẩm Nang Góc Máy Hành Động & Đấu Súng)

> **Dành cho:** `storyboard-director`, `flow-producer`, `webtoon-compositor`, và `visual-qa-critic`.
> **Đồng bộ với:** [`cinematography.md`](cinematography.md) · [`directing-bible-vi.md`](directing-bible-vi.md) · [`template-use-cases-v27.md`](template-use-cases-v27.md) · **`webtoon_kit v2.8`** (`make_impact_frame`, `make_camera_shake`, `make_anamorphic_flare`).
> **Mục tiêu:** Mọi cảnh giao chiến, rượt đuổi xe, phục kích đấu súng và nổ bom trong truyện cuộn dọc phải mang **trọng lượng vật lý thật (weight & momentum)**, đọc một mạch không loạn hướng, và đạt chất lượng điện ảnh anime/manhwa hạng A.

---

## 1. Nhịp Chiến Đấu 3 Nhịp (3-Beat Combat Choreography: `Setup → Contact → Recoil`)

Lỗi lớn nhất của webtoon AI hành động là **nhảy thẳng vào cú đánh/vụ nổ mà thiếu lực chuẩn bị (Setup) hoặc thiếu dư chấn vật lý (Recoil)**, khiến cú va chạm nhẹ bẫng như dán sticker. Mọi cú đánh đinh, cú drift né đạn, hay phát súng quyết định **BẮT BUỘC** triển khai đủ 3 nhịp cuộn dọc:

| Nhịp (Beat) | Nhiệm vụ kể chuyện | Góc máy chuẩn | Gutter vào khung này | Khung & Hiệu ứng `webtoon_kit v2.8` |
|---|---|---|---|---|
| **Beat 1 · SETUP** (*Lấy đà / Bóp cò / Bẻ lái*) | Khóa mục tiêu, hướng di chuyển và độ căng cơ/vũ khí trước khoảnh khắc nổ lực (`0.2 giây` trước va chạm). | `over-shoulder weapon draw`, `tight ankle/footwork pivot`, `dashboard over-wheel cam`, hoặc `forensic trigger ECU`. | `90–140px` (từ nhịp đối thoại thu hẹp dần tạo lực nén). | `slant_top_l` / `cinema_slit` / `make_gutter_inset` + `render_countdown_hud` (nếu đếm giây). |
| **Beat 2 · CONTACT** (*Điểm va chạm / Phát súng / Cú húc*) | Đóng băng khoảnh khắc năng lượng bùng phát tối đa — **1 khung đinh không bị che mặt bởi bóng thoại!** | `14mm foreshortened strike`, `silhouette impact freeze`, `muzzle-flash chiaroscuro`, hoặc `low 20cm bumper-cam`. | **`35–60px`** (rất hẹp để ngón tay vuốt cảm thấy "giật" ngay lập tức!). | `shard_diag_r/l` hoặc `full_bleed` + **`make_impact_frame`** (`crimson_flash`/`gold_clash`, tối đa 1–2 lần/chương) HOẶC **`make_camera_shake`** + **`make_anamorphic_flare`** + `render_curved_sfx` phá mép khung! |
| **Beat 3 · RECOIL** (*Dư chấn / Mảnh vỡ / Phản xạ*) | Cho thấy hậu quả vật lý lên cơ thể, xe cộ và môi trường: tia lửa tóe, kính vỡ, nhân vật trượt lùi hoặc ù tai choáng váng. | `shattered-glass foreground frame`, `shockwave blast recoil wide`, `high-speed side tracking pan`, hoặc `bullet-time casing bokeh`. | **`25–50px`** ngay sau Contact, sau đó **nhả rộng `150–240px`** sang cảnh lắng đọng kế tiếp! | `strobe_strip` / `hero_closeup` + `make_chromatic_shock(radial=True)` + `make_fire_embers_overlay` + `make_gutter_connector('embers'|'rain')`. |

### Quy Tắc Ngân Sách Chống Loãng (Combat Restraint Rules)
1. **KHÔNG BAO GIỜ đặt 2 khung `make_impact_frame` liền kề nhau** — khung sau phải quay về màu đầy đủ (`make_camera_shake` hoặc `make_chromatic_shock`) thì cú flash đen-trắng-đỏ/vàng mới có sức công phá như *sakuga* anime!
2. **Đặt bóng thoại ngắn `jagged_shout` ở Beat 1 hoặc Beat 3**, để Beat 2 (`CONTACT`) gần như chỉ có hình ảnh + **1 SFX phá mép khung** (`BÙM!!`, `KÉT!!`, `ĐOÀNG!!`, `RẮC!!`).
3. **Mỗi chuỗi đánh nhau 6–8 khung chỉ nên có 1 đỉnh nổ lớn nhất** — những đòn phụ dùng `slant_slash` + `make_speed_lines` để giữ sự leo thang kịch tính.

---

## 2. Từ Điển 24 Góc Máy Hành Động, Rượt Đuổi & Đấu Súng (Combat & Chase Camera Dictionary)

Mỗi mục cung cấp trực tiếp **Khi nào dùng**, **Prompt Keyword chuẩn Google Flow (tiếng Anh)**, và **Cách phối `webtoon_kit v2.8`**.

| # | Tên góc máy (Camera Angle) | Khi nào dùng (Narrative Beat) | Prompt Keyword (Flow-Ready) | Phối Khung & FX `webtoon_kit v2.8` |
|---|---|---|---|---|
| **01** | **14mm Foreshortened Strike** | Cú đấm, cú tát, cú chộp cổ áo hoặc nòng súng lao thẳng sát mặt người đọc. | `ultra-wide 14mm dramatic foreshortened strike angle, foreground fist/hand/weapon lunging close toward lens, intense perspective distortion` | `shard_diag_r` + `make_speed_lines` + `make_camera_shake(angle_deg=-15, strength=10)` |
| **02** | **Low 20cm Bumper-Cam** | Xe bọc thép drift cháy lốp, lao xuyên mưa đêm tóe tia lửa sát mặt đường ướt. | `ultra-low 20cm asphalt-level bumper-cam angle skimming wet rain-slicked road, front tire locked in spark-showering drift` | `full_bleed` + `make_anamorphic_flare` (tại đèn pha) + `render_curved_sfx("KÉT!!", arc_deg=26)` |
| **03** | **Dashboard Over-Wheel Cam** | Tài xế đánh lái sinh tử né đạn/chướng ngại, lộ cả tay nắm vô-lăng & ánh mắt sắc lạnh. | `tight dashboard over-wheel interior cam looking back past single left-hand-drive steering wheel at focused driver, blurred neon road outside windshield` | `slant_top_r` + `make_motion_streaks` *(Bắt buộc kèm khóa LHD!)* |
| **04** | **Rearview-Mirror Predator POV** | Khoảnh khắc lạnh gáy phát hiện ánh mắt ông trùm hoặc xe sát thủ bám đuôi trong gương chiếu hậu. | `CAMERA ANGLE OVERRIDE — razor-tight rearview-mirror POV close-up filling center frame with gleaming rectangular mirror glass reflecting cold predator eyes` | `cinema_slit` hoặc `make_gutter_inset(..., tilt_deg=-2.5, zoom=2.0)` |
| **05** | **Bullet-Time Foreground Casing Bokeh** | Giữa loạt đạn nổ liên thanh: vỏ đạn đồng nóng rực văng cực gần ống kính trong khi xạ thủ lùi dáng phía sau. | `bullet-time slow-motion angle, glowing hot brass bullet casings spinning sharply in shallow foreground bokeh, shooter recoiling in crisp midground` | `slant_slash` + `make_fire_embers_overlay(density=0.8)` + `make_anamorphic_flare` |
| **06** | **Shattered-Glass Foreground Frame** | Đạn găm kính chống đạn ô tô hoặc cửa kính nhà kính vỡ tung ngay trước mặt nhân vật. | `dramatic shot framed through spiderweb-cracked bullet-impacted glass in razor foreground, startled character visible sharply behind fractured pane` | `full_bleed` + `make_glass_shatter` + `make_camera_shake(strength=8)` + `shatter_sharp` SFX |
| **07** | **Worm's-Eye Dominance** | Bá chủ hắc đạo bước khỏi xe/đứng trên bậc thang áp đảo hoàn toàn kẻ quỳ bên dưới. | `monumental worm's-eye low-angle shot looking steeply upward from floor level, towering dark-suited silhouette looming against dramatic sky/ceiling` | `tall_poster` / `hero_tall` + `make_vignette` + `render_mist_ominous` |
| **08** | **Tactical Bird's-Eye Ambush** | Phơi bày toàn bộ địa hình phục kích: vòng vây xe đen, ngã tư khóa chặt, hoặc thế cờ phòng họp. | `high 85-degree tactical bird's-eye overhead shot revealing full ambush geometry, dark vehicles boxing target sedan across wet street intersection` | `bordered_wide` + `render_editorial_tag` / `render_countdown_hud` |
| **09** | **Dutch Whip 15–20°** | Tiếng súng bất ngờ vang lên, sàn xe chao đảo, hoặc phát hiện bom hẹn giờ ngay sát bên. | `aggressive 18-degree Dutch-tilt whip-pan angle, tilted architectural horizon radiating sudden adrenaline panic and instability` | `slant_top_l` / `slant_slash` + `make_camera_shake(angle_deg=-18, strength=11)` |
| **10** | **Silhouette Impact Freeze** | Đòn chí mạng, vụ nổ sát mặt, hoặc phát súng hạ gục — cô đọng thành bóng đen cắt nền rực sáng. | `stark backlit high-contrast impact silhouette freeze, dramatic blinding flash erupting behind sharp dark figure contour` | `full_bleed` + **`make_impact_frame(style='crimson_flash'|'gold_clash')`** + `impact` SFX |
| **11** | **Mirror / Window Reflection Reveal** | Phát hiện sát thủ, dấu vết trên cổ, hay nụ cười lạnh phản chiếu trên mặt kính tòa nhà / gương phòng tắm. | `cinematic reflection reveal shot framing clear crisp reflection on rain-streaked window glass / vanity mirror, foreground edge softly blurred` | `hero_closeup` + `make_vignette` + `render_floating_thought` |
| **12** | **Over-Shoulder Weapon Draw** | Cận qua vai tay lướt vào vạt vest rút súng/dao trước khi bùng nổ đấu súng 0.5 giây. | `tense low over-the-shoulder close-up tracking gloved hand sweeping beneath tailored dark suit lapel to grip matte-black handgun holster` | `cinema_slit` / `strobe_strip` + `ambient` SFX (`soạt...`) |
| **13** | **High-Speed Side Tracking Pan** | Hai xe lao song song đấu tốc độ trên đại lộ đêm mưa, nền nhà cửa nhòe vệt ngang cực mạnh. | `high-speed lateral tracking pan camera gliding parallel to speeding black armored sedan, horizontal neon streetlamp motion blur streaking background` | `full_bleed` + **`make_camera_shake(angle_deg=0.0, strength=14)`** + `make_anamorphic_flare` |
| **14** | **Tight Ankle / Footwork Pivot** | Nhịp Setup tinh tế: gót giày xoay trụ đạp lút chân ga, hoặc bước chân khựng lại xoay người tung cước. | `tight ground-level extreme close-up on pivoting leather shoe / sneaker pressing accelerator pedal or skidding sharply across gravel/parquet floor` | `strobe_strip` (xếp sát gutter 35px trước khung Contact!) |
| **15** | **Close Grip-on-Throat / Wrist Tension** | Cận bàn tay siết cổ tay, bẻ khóa tay ra sau lưng, hoặc túm cổ áo giật mạnh đầy áp bức. | `tight tactile tension close-up isolating strong gloved/aristocratic hand gripping slender wrist or shirt collar, visible knuckle tension and taut fabric folds` | `make_gutter_inset` hoặc `cinema_slit` + `make_sonar_ripple` (nếu là cú giật mạch tim) |
| **16** | **Muzzle-Flash Backlit Chiaroscuro** | Nổ súng trong bóng tối: quầng lửa nòng súng chiếu sắc nửa gương mặt lạnh băng của xạ thủ. | `noir chiaroscuro medium close-up lit exclusively by blinding orange-white handgun muzzle flash sculpting half of shooter's icy face against deep night` | `shard_diag_l` + **`make_anamorphic_flare(color=(255, 165, 65))`** + `make_fire_embers_overlay` |
| **17** | **Doorway Threshold Breach** | Đá tung cửa khách sạn / lao vọt từ hành lang tối ra sảnh đầy khói lửa hoặc ánh nắng gắt. | `kinetic doorway threshold breach shot from inside looking out as dark figures burst cleanly through kicked-open heavy doors with flying dust and backlight` | `slant_top_r` + `make_speed_lines` + `make_anamorphic_flare` |
| **18** | **Low-Crawl Espionage Tracking** | Siêu trộm cúi sát sàn nhà đá/hành lang dò bẫy cảm biến, tia laser hoặc máy phát sóng ẩn. | `ultra-low floor-skimming espionage tracking shot gliding inches above pale travertine floor beside crouching infiltrator peering through glass wall` | `bordered_wide` + `make_sonar_ripple` + `render_countdown_hud` (cyan) |
| **19** | **Vertical Drop / Stairwell Plunge** | Lao xuống cầu thang thoát hiểm khi đồng hồ bom còn 10 giây, hoặc rơi tự do giữa khoảng không. | `dizzying steep downward vertical plunge angle looking straight down spiraling stairwell / glass atrium, figures rushing downward in vertigo perspective` | `tall_poster` + `make_motion_streaks(angle_deg=85)` + `vertical_stack` SFX |
| **20** | **Forensic Trigger / Button ECU** | Cận cực đại ngón tay chỉ cách nút kích nổ (khuy tay áo bạc / công tắc bom) đúng 1 centimet! | `Hitchcockian macro extreme close-up isolating weathered fingertips hovering millimeters from gleaming metallic silver cuff-button activator, razor shallow DOF` | `make_gutter_inset(..., tilt_deg=2.5)` hoặc `cinema_slit` + `heartbeat_crimson` SFX |
| **21** | **Hood-Mount Windshield Reaction** | Đặt máy ngay trên nắp capo nhìn ngược qua kính chắn gió thấy cả tài xế & phụ lái phản ứng cùng lúc. | `hood-mounted exterior angle looking inward through rain-streaked front windshield framing both forward-facing front-seat occupants reacting urgently` | `bordered_wide` + `make_rain_overlay` + `render_jagged_shout` |
| **22** | **Shockwave Blast Recoil Wide** | Vụ nổ bom khách sạn bùng phát hất tung mảnh vỡ và sóng xung kích đẩy ngã nhân vật về phía ống kính. | `epic wide-angle explosion shockwave recoil frame, blinding fireball erupting behind fleeing figures thrown forward amidst flying debris and swirling embers` | `full_bleed` + **`make_chromatic_shock(shift_px=7)`** + `make_camera_shake(angle_deg=90, strength=12)` + `make_fire_embers_overlay` + `render_curved_sfx("BÙM!!", arc_deg=22)` |
| **23** | **Blind-Corner Stealth Peek** | Góc nấp sát cột trụ/thân xe bọc thép thấy rõ nhân vật trong bóng tối còn kẻ địch đang tiến tới ở hậu cảnh. | `tense split-depth blind-corner angle, protagonist pressed flat against dark foreground pillar/car fender while armed pursuers sweep background in sharp light` | `inset_left` hoặc `make_split_contrast` + `whisper_dashed` |
| **24** | **Aftermath Smoke-Veil Low Crane** | Dư âm sau trận chiến: máy lia chậm qua màn khói mỏng, tàn lửa rơi lất phất, nhân vật đứng hiên ngang giữa đống đổ nát. | `solemn slow low-crane aftermath wide shot drifting through curling charcoal smoke veils and falling orange embers over silent scarred street` | `make_fade_bleed_frame` + `make_gutter_connector('embers'|'smoke')` + gutter rộng `240–320px` (khung câm!) |

---

## 3. Quy Tắc Trục 180° & Khóa Hướng Chuyển Động (180° Axis & Screen-Direction Lock)

Trong truyện cuộn dọc, người đọc lướt rất nhanh trên điện thoại — **chỉ cần đảo nhầm chiều chạy/bắn giữa 2 khung liên tiếp là não người đọc mất phương hướng ngay lập tức!**

### 3.1. Nguyên Tắc Bất Biến Cho Cảnh Đấu Súng & Đối Kháng
- Xác định **đường trục hành động (Line of Action)** ngay đầu cảnh và giữ nguyên đến hết phân đoạn:
  - **Phe Chính / Nhân Vật A ở TRÁI khung → nhìn/bắn/lao sang PHẢI (`Left → Right`)**.
  - **Phe Địch / Nhân Vật B ở PHẢI khung → nhìn/bắn/lao sang TRÁI (`Right → Left`)**.
- **Luật đảo góc OTS (Reverse OTS):** Khi quay từ vai A nhìn sang B, vai A nằm ở **mép dưới-trái**, B ở **nửa phải**. Khi cắt ngược lại vai B nhìn sang A, vai B nằm ở **mép dưới-phải**, A ở **nửa trái** — tuyệt đối KHÔNG để cả hai cùng nhìn về bên phải!

### 3.2. Nguyên Tắc Hướng Xe Chạy & Rượt Đuổi (Chase Vector Lock)
- **Xe ta đang tiến tới / chạy trốn:** Di chuyển nhất quán **`Left → Right`** (theo chiều mắt đọc tự nhiên tạo cảm giác lao về phía trước).
- **Xe địch truy đuổi từ sau:** Cũng chạy **`Left → Right`** nằm ở nửa trái khung (bám sát đuôi xe ta).
- **Xe địch phục kích chắn đầu:** Lao ngược **`Right → Left`** từ mép phải vào để tạo cú va chạm thị giác trực diện (`→` đâm `←`)!
- **Muốn đổi chiều chuyển động hợp lệ:** Bắt buộc chèn **1 khung chuyển trục trung lập (Axis-Bridge Panel)** — ví dụ: cú drift xoay 180° chính diện (`low 20cm bumper-cam` mũi xe quay thẳng về phía ống kính), hoặc góc `tactical bird's-eye` thấy rõ khúc cua ngoặt!

### 3.3. Câu Khóa Trục Sẵn Dùng Cho Prompt Google Flow
Dán trực tiếp vào cuối mô tả hành động trong `build_epNN_wfs.py`:
- **Rượt đuổi:** `SCREEN-DIRECTION LOCK: Protagonist black Cadillac speeds decisively from LEFT to RIGHT across the frame; pursuing dark sedans chase from the far left behind it.`
- **Đấu súng 2 phe:** `180-DEGREE AXIS LOCK: [Character A] positioned on the LEFT side aiming and firing toward the RIGHT; [Enemy B] positioned on the RIGHT returning fire toward the LEFT — preserve exact eyeline and weapon vector.`
- **Phản xạ va chạm:** `DIRECTIONAL MOMENTUM LOCK: Impact force travels sharply RIGHT-TO-LEFT, driving [Character/Debris] cleanly toward the left edge of frame.`
