# 🎬 AI Viral TikTok Video Generation

> Hệ thống sản xuất video dọc **9:16** cho **TikTok, Reels và YouTube Shorts** bằng AI — tối ưu đồng thời **chất lượng hình ảnh/âm thanh chuẩn studio** và **khả năng giữ chân người xem (retention) để dễ viral**.

---

## ✨ Điểm nổi bật

- **Kể chuyện chuẩn cấu trúc viral (3-Act Micro-Story):** Thay vì liệt kê khô khan, kịch bản mở đầu bằng tình huống/xung đột đời thực trong **0–3 giây đầu**, dẫn dắt theo nhịp *pattern interrupt* mỗi 6–10 giây và khép lại bằng cú chốt (payoff) giải quyết trọn vẹn mở bài + CTA kích thích bình luận/xem lại.
- **Quy trình đa tác tử AI (4-Agent Pipeline) khép kín từ săn trend đến render:** Tách biệt rõ vai trò *Nghiên cứu xu hướng (Trend Researcher)* → *Lên kịch bản (Planner)* ⇄ *Kiểm duyệt Fact-check & Viral (Reviewer)* → *Sản xuất & Kiểm định hình ảnh (Producer)*, đảm bảo video vừa bắt đúng nhịp xu hướng thời điểm hiện tại, vừa chính xác và cuốn hút trước khi render.
- **Đạt chuẩn kỹ thuật nền tảng video ngắn:**
  - Định dạng dọc **9:16 (`1080×1920 @ 30fps`)**, tối ưu hiển thị trên màn hình điện thoại.
  - Bố cục tuân thủ **TikTok Safe Zone** (tránh vùng chữ mô tả, nút tương tác bên phải và thanh tìm kiếm phía trên).
  - **Phụ đề karaoke đồng bộ theo từng từ** (word-level timing), dễ đọc ngay cả khi tắt tiếng.
  - **Âm thanh chuẩn hóa `-14 LUFS`** với giọng đọc AI tự nhiên, hiệu ứng âm thanh (SFX) đúng nhịp và nhạc nền (BGM) không bản quyền.
- **Xuất song song 2 phiên bản đầu ra:**
  - `*_full.mp4`: Bản hoàn chỉnh đầy đủ giọng đọc, SFX và nhạc nền — đăng ngay lập tức.
  - `*_no_bgm.mp4`: Bản chỉ có giọng đọc + SFX (không nhạc nền) — sẵn sàng ghép nhạc trend trực tiếp trên TikTok.

---

## 🏗️ Kiến trúc quy trình sản xuất (Pipeline)

```mermaid
flowchart LR
    T["📡 AI Trend Researcher<br/>(Quét xu hướng & đề xuất 5 chủ đề viral)"] --> B["🎯 Owner chọn 1 trong 5 chủ đề"]
    B --> C["✍️ AI Planner<br/>(Kịch bản, Storyboard, Camera)"]
    C --> D{"🔍 AI Viral & Fact Reviewer<br/>(Kiểm duyệt độ chính xác & Hook)"}
    D -- "REVISE (Góp ý chỉnh sửa)" --> C
    D -- "APPROVED" --> E["🎙️ TTS + Audio Mixer<br/>(Giọng đọc, SFX, BGM -14 LUFS)"]
    E --> F["🎨 2D Renderer & Visual QA<br/>(Kiểm tra Keyframe & Safe Zone)"]
    F --> G["📦 Render MP4<br/>(Full + No-BGM)"]
```

### 5 giai đoạn cốt lõi

1. **Nghiên cứu xu hướng & Săn chủ đề Viral (`Trend Researcher`):** Quét và phân tích các chủ đề đang nóng theo thời điểm hiện tại (sự kiện theo mùa/lễ, chủ đề được tìm kiếm cao, thảo luận nổi bật trên TikTok/mạng xã hội, góc nhìn mới từ các video đang lên xu hướng), đánh giá mức độ quan tâm, tính tranh luận/chia sẻ và xuất ra **5 chủ đề giàu tiềm năng viral nhất** (kèm hook mở đầu và phong cách thị giác gợi ý) xếp hạng từ mạnh nhất đến thấp hơn.
2. **Owner lựa chọn chủ đề (Topic Selection):** Owner xem nhanh 5 đề xuất từ `Trend Researcher` và chọn **1 chủ đề ưng ý nhất** (có thể giữ nguyên hoặc ghi chú chỉnh nhẹ) trước khi bàn giao sang bước viết kịch bản.
3. **Lập kế hoạch & Storyboard (`Planner`):** Tiếp nhận brief chủ đề đã được owner chọn, xây dựng kịch bản nguyên bản theo cấu trúc 3 hồi, chia cảnh (6–8 cảnh cho thời lượng mục tiêu ~65–75 giây), xác định từ khóa đồng bộ chuyển động, callout ngắn gọn, chuyển động camera động (zoom/pan/tilt) và các điểm kích hoạt SFX.
4. **Kiểm duyệt Viral & Sự thật (`Reviewer`):** Đánh giá chặt chẽ theo các tiêu chí:
   - Tính chính xác của thông tin/kiến thức.
   - Độ cuốn của **0–3 giây đầu** (tạo tò mò ngay lập tức, không mở bài rườm rà).
   - Nhịp điệu giữ chân người xem (thay đổi hình ảnh/ý tưởng mỗi 6–10 giây).
   - Kết bài trọn vẹn câu chuyện và tự nhiên kêu gọi bình luận/vòng lặp (loop).
5. **Sản xuất tự động & Kiểm định (`Producer`):** Sinh giọng đọc AI kèm mốc thời gian từng từ, phối trộn âm thanh, dựng cảnh hoạt hình/đồ họa, kiểm tra trực quan các khung hình trọng yếu (*keyframe-first QA*) rồi mới render toàn bộ khung hình 30fps và kiểm định thông số đầu ra.

---

## 🎯 Tiêu chuẩn chất lượng & Viral

| Hạng mục | Tiêu chuẩn áp dụng |
|---|---|
| **Độ phân giải & FPS** | `1080×1920` (9:16), `30 fps`, H.264 MP4 |
| **Thời lượng mục tiêu** | `60–75 giây` (tối ưu completion rate & watch time) |
| **Tính thời sự & Xu hướng** | Chủ đề được `Trend Researcher` sàng lọc theo sức nóng thực tế tại thời điểm sản xuất |
| **Nhân vật & Lip-Sync** | Brand Mascot Rig V3 Whole-Arm Cutout Puppet (3 skin, 8 biểu cảm, 8 tư thế, 2 hành động, 47 WebP sprites) + AI-painted Hybrid Lip-Sync 30fps |
| **Hook mở đầu** | Tương phản thị giác + xung đột câu chuyện trong `0–3 giây` đầu |
| **Nhịp chuyển cảnh** | Biến đổi hình ảnh / camera / callout mỗi `6–10 giây` |
| **Phụ đề** | Karaoke highlight theo từ, nằm gọn trong Safe Zone, giữ nguyên cụm từ tự nhiên |
| **Âm thanh** | Chuẩn loudness `-14 LUFS`, giọng đọc rõ ràng nổi trên nền BGM |
| **Kiểm định (QA)** | Duyệt keyframe & contact sheet rig trước khi render full + xác minh kỹ thuật (`ffprobe`, `volumedetect`) |

---

## 🎭 Hệ thống Brand Mascot Rig V3 (Whole-Arm Studio Cutout Puppet + Rive-Ready Adapter)

Thay vì ghép nối tay thành từng mảnh rời gây lộ vết cắt cổ tay/khuỷu tay, dự án sử dụng kiến trúc **Studio Whole-Arm Cutout Puppet Rig V3**: toàn bộ 7 cánh tay nguyên khối theo từng cử chỉ (`thumbs_up`, `relaxed`, `explain_open`, `point_side`, `raised_high`, `hip`, `chin_think`), 9 biểu cảm đầu cắt viền cằm chuẩn nét mực, thân áo khoác denim kèm cổ liền mạch, khớp hông quần kaki, chân & giày sneaker, cùng 5 khẩu hình miệng AI-painted đều được tách lớp không viền trắng (**47 file WebP ~655 KB** cho cả 3 skin) trực tiếp từ tạo hình **Concept 3** — giữ trọn **~100%** nét vẽ tay chibi mẫu AI nhưng vẫn diễn hoạt toàn thân mượt mà:

- **Shared Skeleton + 3 Skin chuẩn studio (`mascot/skins.js` + `mascot/sprites/`):**
  - `brand_mascot`: Nhân vật thương hiệu chính Concept 3 (áo khoác sơ mi navy mở gấu cong, áo thun vàng, ghim bóng đèn, kính tròn gọng vàng, tóc xoăn chỏm đôi — 7 cánh tay cử chỉ nguyên khối không vết cắt + 9 biểu cảm đầu + 5 khẩu hình miệng AI-painted).
  - `neighbor_uncle`: Chú hàng xóm / nhân vật đối trọng cùng phong cách Warm Storybook (3 cánh tay cử chỉ nguyên khối + 5 biểu cảm đầu).
  - `expert_doc`: Chuyên gia / bác sĩ áo blouse trắng cùng phong cách Warm Storybook (3 cánh tay cử chỉ nguyên khối + 5 biểu cảm đầu).
- **Bộ diễn hoạt V3 (`mascot/poses.js`):** 8 biểu cảm (`neutral`, `happy`, `excited`, `curious`, `thinking`, `shocked`, `sweat_panic`, `proud`), 8 tư thế (`idle_talk`, `explain_open`, `point_up`, `point_side`, `thinking_chin`, `shocked_hands_up`, `thumbs_up`, `hold_prop`), 2 hành động (`walk_in`, `celebrate_jump`) và 4 hiệu ứng comic (`sweat`, `question`, `exclaim`, `sparkle`).
- **AI-Painted Hybrid Deterministic Lip-Sync (`mascot/lipsync.js` + `tts_generator.py`):** Khi đứng im giữ nguyên 100% nét miệng AI; khi nói tự động đổi sang 5 sprite khẩu hình AI-painted feather mượt 30fps khớp Audio RMS + nguyên âm tiếng Việt (`closed`, `mm`, `aa`, `oo`, `ee`, `smile_open`).
- **Kiến trúc Adapter tách rời (`mascot/mascot_adapter.js`):** Kịch bản `episode.json` điều khiển nhân vật theo dạng khai báo (`actors[].cues[]` theo `at_frac` hoặc `at_keyword`), chạy ngay bằng `SvgRigAdapter` và sẵn sàng cắm file **Rive (`.riv`)** qua `RiveAdapter` sau này mà không cần sửa kịch bản.
- **Công cụ kiểm thử:** Mở [mascot/rig_studio.html](mascot/rig_studio.html) để thử trực tiếp mọi tư thế/biểu cảm/lip-sync, hoặc chạy `python3 mascot/qa_contact_sheet.py` để xuất ảnh contact sheet QA tự động.

---

## 📁 Cấu trúc dự án

```text
video-generation/
├── .agents/skills/tiktok-2d-explainer-video/  # Workspace Skill 4-Agent hoàn chỉnh
│   ├── SKILL.md                               # Runbook điều phối Trend Researcher → Planner ⇄ Reviewer → Producer
│   ├── assets/                                # Style presets, camera_kit.js, svg_fx_defs.xml, episode_template.json, mascot/
│   ├── references/                            # Shot recipes, hướng dẫn mỹ thuật 6-layer & checklist QA
│   └── scripts/                               # Pipeline tự động: setup_env, tts_generator (+lip-sync), audio_mixer, render_frames, build_video
├── mascot/                                    # Thư viện Brand Mascot Rig V3 (module chính)
│   ├── concept_art/                           # Concept Art gốc & 9 sprite sheet chuẩn khóa phong cách
│   ├── sprites/                               # 47 bộ phận puppet WebP trong suốt (~655 KB) cho 3 skin
│   ├── build_sprites.py                       # Script tách cánh tay nguyên khối, cắt viền cằm, khẩu hình AI & sinh sprites_manifest.js
│   ├── build_preview_bundle.py                # Script đóng gói standalone inline preview & xuất qa_concept_vs_rig.png
│   ├── sprites_manifest.js                    # Manifest ánh xạ bộ phận + tâm xoay khớp cầu vai (ball-joint pivot)
│   ├── skins.js                               # 3 skin dùng chung khung xương + API đăng ký skin mới
│   ├── poses.js                               # 8 poses, 8 emotions, 2 actions & 4 comic FX (whole-arm socket convention)
│   ├── lipsync.js                             # Engine lip-sync 30fps tiếng Việt tất định
│   ├── svg_rig.js                             # Studio V3 Whole-Arm Cutout Puppet Rig (~100% Concept 3)
│   ├── mascot_adapter.js                      # Pluggable SvgRigAdapter / RiveAdapter + MascotStage
│   ├── rig_studio.html                        # Interactive Rig Studio thử trực tiếp biểu cảm/pose/lip-sync
│   ├── qa_contact_sheet.py                    # Script Playwright xuất Contact Sheet QA tự động
│   └── qa_output/                             # Ảnh so sánh Concept vs Rig & Contact Sheet QA
└── README.md                                  # Tài liệu tổng quan dự án
```

---

## 🗺️ Lộ trình phát triển (Roadmap)

- [x] Khởi tạo kho lưu trữ và định nghĩa kiến trúc 4-Agent/tiêu chuẩn sản xuất video viral.
- [x] Tích hợp `tiktok_trend_researcher` (xuất 5 chủ đề viral cho owner chọn trước khi giao `Planner`) vào workspace skill.
- [x] Hoàn thiện bộ script cốt lõi (`setup_env`, `tts_generator`, `audio_mixer`, `render_frames`, `build_video`) và thư viện đồ họa 2D.
- [x] Thiết kế Concept Art và hoàn thiện **Brand Mascot Rig V3** (Whole-Arm Studio Cutout Puppet 47 WebP sprites, ~100% Concept 3 fidelity, 3 skins, 8 emotions, 8 poses, 2 actions, AI-painted Hybrid Lip-Sync 30fps, Rive-ready Adapter, Interactive Rig Studio & Contact Sheet QA).
- [ ] Bổ sung file `.riv` (Rive Editor) để kích hoạt `RiveAdapter` khi cần biến dạng mesh nâng cao.
- [ ] Sản xuất và đính kèm tập video mẫu hoàn chỉnh từ bước săn trend đến file MP4 thành phẩm.

---

## 🤝 Đóng góp

Mọi ý tưởng cải tiến kịch bản viral, bổ sung skin/pose cho Mascot Rig, tối ưu tốc độ render hoặc hiệu ứng âm thanh đều được hoan nghênh. Hãy tạo **Issue** hoặc gửi **Pull Request** để cùng phát triển dự án.
