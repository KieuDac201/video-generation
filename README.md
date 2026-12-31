# 🎬 AI Viral TikTok Video Generation

> Hệ thống sản xuất video dọc **9:16** cho **TikTok, Reels và YouTube Shorts** bằng AI — tối ưu đồng thời **chất lượng hình ảnh/âm thanh chuẩn studio** và **khả năng giữ chân người xem (retention) để dễ viral**.

---

## ✨ Điểm nổi bật

- **Kể chuyện thích ứng theo chủ đề (Adaptive Storytelling):** Hỗ trợ linh hoạt từ *Micro Story*, *Myth Busting*, *What If*, *Inside The Machine* đến *Visual Experiment*, kết hợp **Emotional Timeline**, **Retention Timeline** và **Visual Aha Moment** bắt buộc.
- **Quy trình 4-Agent Creative Excellence V3 khép kín:** User giữ vai trò **Content Strategist** chọn chủ đề; 4 subagent chuyên biệt gồm *Nghiên cứu chuyên sâu chủ đề (`content_researcher`)* → *Giám đốc sáng tạo (`creative_director`)* ⇄ *Kiểm duyệt độc lập 3 cổng Gate A / A.5 / B (`viral_content_reviewer`)* → *Sản xuất & Kiểm định kỹ thuật (`video_producer`)* đảm bảo chất lượng sáng tạo và kỹ thuật trước khi xuất bản.
- **Đạt chuẩn kỹ thuật nền tảng video ngắn:**
  - Định dạng dọc **9:16 (`1080×1920 @ 30fps`)**, tối ưu hiển thị trên màn hình điện thoại.
  - Bố cục tuân thủ **TikTok Safe Zone** (tránh vùng chữ mô tả, nút tương tác bên phải và thanh tìm kiếm phía trên).
  - **Phụ đề karaoke đồng bộ theo từng từ** (word-level timing), dễ đọc ngay cả khi tắt tiếng.
  - **Âm thanh chuẩn hóa `-14 LUFS`** với giọng đọc AI tự nhiên, hiệu ứng âm thanh (SFX) đúng nhịp và nhạc nền (BGM) không bản quyền.
- **Bộ đầu ra đầy đủ sẵn sàng đăng:**
  - `*_full.mp4`: Bản hoàn chỉnh đầy đủ giọng đọc, SFX và nhạc nền — đăng ngay lập tức.
  - `*_no_bgm.mp4`: Bản chỉ có giọng đọc + SFX (không nhạc nền) — sẵn sàng ghép nhạc trend trực tiếp trên TikTok.
  - `*_caption.txt`, `*_qa_report.json`, `*_viral_hypothesis.json`: Caption + 6–10 hashtag + bình luận ghim, báo cáo QA kỹ thuật và giả thuyết cần kiểm chứng.

---

## 🏗️ Kiến trúc quy trình sản xuất (Creative Excellence V3)

```mermaid
flowchart LR
    K["🧠 Channel Knowledge<br/>(Tối ưu cách thể hiện)"] --> R["🔬 1. content_researcher<br/>(Đào sâu chủ đề của User)"]
    R --> C["🎨 2. creative_director<br/>(3-5 góc nhìn · 5-10 Hook · Aha Moment)"]
    C --> DA{"🔍 Gate A: viral_content_reviewer<br/>(Chấm điểm độc lập + 5 góc khán giả)"}
    DA -- "REVISE" --> C
    DA -- "APPROVED" --> P["🎬 4. video_producer<br/>(Gate A.5 2-Hook Preview + Render + Strict QA)"]
    P --> DB{"✅ Gate B: viral_content_reviewer<br/>(Duyệt MP4 thực tế, LUFS & Caption)"}
    DB -- "REVISE" --> P
    DB -- "APPROVED" --> G["📦 Xuất Dual MP4 + Caption + QA"]
    G --> H["📊 TikTok Analytics (24h/72h/7d)"]
    H --> K
```

### 5 giai đoạn cốt lõi

1. **Nghiên cứu chuyên sâu chủ đề (`content_researcher`):** Bám sát 100% chủ đề và ràng buộc của User (không tự đổi chủ đề), bóc tách câu hỏi/câu trả lời cốt lõi, hiểu lầm phổ biến, nghịch lý gây tò mò và cơ hội trực quan hóa 2D.
2. **Đạo diễn sáng tạo (`creative_director`):** Khám phá **3–5 góc khai thác**, thiết kế **5–10 hook** (kèm hình ảnh & âm thanh 0–5s), chọn **thời lượng ngắn nhất đủ truyền tải trọn giá trị**, lập **Emotional Timeline**, **Retention Timeline**, **Visual Aha Moment** bắt buộc, chiến lược giữ chân/chia sẻ/rewatch và `caption` + hashtag sẵn sàng đăng.
3. **Kiểm duyệt độc lập 3 cổng (`viral_content_reviewer`):**
   - **Gate A:** Chấm điểm hook độc lập trước khi xem điểm của Director, mô phỏng phản ứng **5 nhóm khán giả**, chấm **11 tiêu chí có trọng số** (`validate_creative.py` kiểm tra ngưỡng duyệt `>= 9.0/10`, trung thực gắn `UNVERIFIED` cho phần chưa render).
   - **Gate A.5:** Khi có 2 hook chung kết ngang ngửa, chọn hook thắng từ bản render thử 3–5s.
   - **Gate B:** Kiểm tra MP4 thực tế, keyframe 0–3s, `qa_report.json` và `caption.txt` trước khi bàn giao.
4. **Sản xuất tự động & Strict QA (`video_producer`):** Cô lập `build/<episode_id>/`, xác thực SHA-256 audio cache, kiểm tra font tiếng Việt thật + Safe Zone DOM + 3 bài test (First Frame / Mute / Phone) qua `--strict-qa`, render 30fps song song và đo thực tế `loudnorm` Integrated LUFS / True Peak.
5. **Vòng phản hồi TikTok Analytics (Execution-Only):** Sau khi đăng (`24h`/`72h`/`7d`), chạy `analytics_feedback.py` để so sánh với **trung vị riêng của kênh** và cập nhật bài học thực thi (`channel_knowledge.json`) cho tập sau.

---

## 🎯 Tiêu chuẩn chất lượng & Viral

| Hạng mục | Tiêu chuẩn áp dụng |
|---|---|
| **Độ phân giải & FPS** | `1080×1920` (9:16), `30 fps`, H.264 MP4 |
| **Thời lượng linh hoạt** | Ngắn nhất đủ truyền tải trọn giá trị (`15–25s` sự thật bất ngờ, `20–40s` hiện tượng đời thường, `30–50s` nguyên lý thiết bị, `45–75s` khoa học sâu, `60–90s` chuyện nhiều tình tiết) |
| **Multi-Hook & 0–3s** | Tạo `5–10 hook` (10 trường chi tiết), chọn top 2 (hỗ trợ Gate A.5 render thử 3–5s) + thiết kế hình ảnh & âm thanh 0–5s |
| **Nhân vật & Lip-Sync** | Brand Mascot Rig V3 Whole-Arm Cutout Puppet (3 skin, 8 biểu cảm, 8 tư thế, 2 hành động, 47 WebP sprites) + AI-painted Hybrid Lip-Sync 30fps |
| **Emotional + Retention + Aha** | Bắt buộc có **Emotional Timeline**, **Retention Timeline** (`1.5–3s` đổi điểm tập trung) và **Visual Aha Moment** |
| **Phụ đề & Font** | Karaoke highlight theo từ, font tiếng Việt offline (`./*.ttf`), kiểm tra DOM Safe Zone tự động (`--strict-qa`) |
| **Âm thanh** | Chuẩn loudness `-14 LUFS`, kiểm chứng thực tế bằng FFmpeg `loudnorm` JSON + đồng bộ A/V `<= 0.25s` |
| **Kiểm định 3 cổng (QA)** | Gate A (Blueprint + 5 nhóm khán giả + Rubric 11 mục) → Gate A.5 (2-Hook Preview) → `--strict-qa` → Gate B (MP4 thực tế) |
| **Học từ TikTok Analytics** | Vòng phản hồi `analytics_feedback.py` (`24h/72h/7d`) so với trung vị kênh → cập nhật `channel_knowledge.json` |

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
