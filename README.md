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
    T["📡 AI Trend Researcher<br/>(Quét xu hướng & chọn chủ đề dễ viral)"] --> B["🎯 Chọn chủ đề & 3 hướng sáng tạo"]
    B --> C["✍️ AI Planner<br/>(Kịch bản, Storyboard, Camera)"]
    C --> D{"🔍 AI Viral & Fact Reviewer<br/>(Kiểm duyệt độ chính xác & Hook)"}
    D -- "REVISE (Góp ý chỉnh sửa)" --> C
    D -- "APPROVED" --> E["🎙️ TTS + Audio Mixer<br/>(Giọng đọc, SFX, BGM -14 LUFS)"]
    E --> F["🎨 2D Renderer & Visual QA<br/>(Kiểm tra Keyframe & Safe Zone)"]
    F --> G["📦 Render MP4<br/>(Full + No-BGM)"]
```

### 5 giai đoạn cốt lõi

1. **Nghiên cứu xu hướng & Săn chủ đề Viral (`Trend Researcher`):** Quét và phân tích các chủ đề đang nóng theo thời điểm hiện tại (sự kiện theo mùa/lễ, chủ đề được tìm kiếm cao, thảo luận nổi bật trên TikTok/mạng xã hội, góc nhìn mới từ các video đang lên xu hướng), đánh giá mức độ quan tâm, tính tranh luận/chia sẻ và đề xuất danh sách chủ đề kèm góc khai thác giàu tiềm năng viral nhất để chuyển giao cho `Planner`.
2. **Định hướng sáng tạo (Creative Proposals):** Từ chủ đề viral được `Trend Researcher` đề xuất (hoặc kết hợp video tham khảo), xây dựng các hướng tiếp cận câu chuyện, nhân vật và phong cách thị giác phù hợp nhất trước khi đi vào kịch bản chi tiết.
3. **Lập kế hoạch & Storyboard (`Planner`):** Tiếp nhận brief chủ đề từ `Trend Researcher`, xây dựng kịch bản nguyên bản theo cấu trúc 3 hồi, chia cảnh (6–8 cảnh cho thời lượng mục tiêu ~65–75 giây), xác định từ khóa đồng bộ chuyển động, callout ngắn gọn, chuyển động camera động (zoom/pan/tilt) và các điểm kích hoạt SFX.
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
| **Hook mở đầu** | Tương phản thị giác + xung đột câu chuyện trong `0–3 giây` đầu |
| **Nhịp chuyển cảnh** | Biến đổi hình ảnh / camera / callout mỗi `6–10 giây` |
| **Phụ đề** | Karaoke highlight theo từ, nằm gọn trong Safe Zone, giữ nguyên cụm từ tự nhiên |
| **Âm thanh** | Chuẩn loudness `-14 LUFS`, giọng đọc rõ ràng nổi trên nền BGM |
| **Kiểm định (QA)** | Duyệt keyframe trước khi render full + xác minh kỹ thuật (`ffprobe`, `volumedetect`) |

---

## 📁 Cấu trúc dự án (Dự kiến)

> Dự án hiện đang ở giai đoạn khởi tạo. Dưới đây là cấu trúc thư mục định hướng cho các thành phần trong pipeline:

```text
video-generation/
├── agents/          # Định nghĩa prompt & workflow cho 4 AI Agent (Trend Researcher, Planner, Reviewer, Producer)
├── config/          # Cấu hình chủ đề, kịch bản, phân cảnh, lời thoại & SFX cho từng tập (JSON)
├── assets/          # Style presets, hiệu ứng SVG/đồ họa, camera kit & template dùng chung
├── renderer/        # Engine dựng hình 2D, hoạt ảnh và điều khiển camera theo thời gian thực
├── scripts/         # Pipeline tự động hóa: cài đặt môi trường, TTS, trộn âm thanh, render & đóng gói MP4
├── output/          # Thành phẩm video đầu ra (bản full và bản no-bgm)
└── README.md        # Tài liệu tổng quan dự án
```

---

## 🗺️ Lộ trình phát triển (Roadmap)

- [x] Khởi tạo kho lưu trữ và định nghĩa kiến trúc 4-Agent/tiêu chuẩn sản xuất video viral.
- [ ] Xây dựng `Trend Researcher Agent` có khả năng quét xu hướng thực tế và chấm điểm tiềm năng viral cho chủ đề.
- [ ] Xây dựng bộ script cốt lõi (`setup_env`, `tts_generator`, `audio_mixer`, `render_frames`, `build_video`).
- [ ] Bổ sung thư viện tài nguyên đồ họa 2D (`style_presets`, `camera_kit`, `svg_fx_defs`) và bộ mẫu kịch bản.
- [ ] Tích hợp kiểm định tự động (*Keyframe QA*, kiểm tra Safe Zone, kiểm tra loudness `-14 LUFS`).
- [ ] Hỗ trợ đa phong cách hình ảnh (Storybook, Pop, Cosmos, Sketch) và đa ngôn ngữ (Tiếng Việt / Tiếng Anh).
- [ ] Bổ sung ví dụ mẫu hoàn chỉnh từ bước săn trend đến file MP4 thành phẩm.

---

## 🤝 Đóng góp

Mọi ý tưởng cải tiến kịch bản viral, phong cách hình ảnh, tối ưu tốc độ render hoặc hiệu ứng âm thanh đều được hoan nghênh. Hãy tạo **Issue** hoặc gửi **Pull Request** để cùng phát triển dự án.
