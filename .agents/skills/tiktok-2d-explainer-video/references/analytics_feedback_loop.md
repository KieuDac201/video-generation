# Closed-Loop TikTok Analytics Feedback System (Execution-Only Optimization)

Mục tiêu của hệ thống này là giúp **cách kể chuyện, hook, nhịp dựng và hình ảnh của video thứ 100 thông minh hơn video thứ nhất** nhờ học từ dữ liệu người xem thực tế.

> **Nguyên tắc khóa chủ đề:** Analytics **CHỈ** được dùng để cải thiện **cách sản xuất** cho chủ đề mà người dùng đã cung cấp. **KHÔNG** dùng Analytics để tự ý đổi chủ đề hoặc đề xuất chủ đề mới (trừ khi người dùng chủ động yêu cầu). **KHÔNG** tự tạo dữ liệu Analytics giả.

---

## 1. Quy trình vòng lặp phản hồi (Closed Loop)

1. **Trước khi thiết kế kịch bản:** `creative_director` đọc `analytics/channel_knowledge.json` (hoặc chạy `python3 scripts/analytics_feedback.py analytics/channel_knowledge.json --brief`) để học:
   - Loại Hook và kiểu khung hình mở đầu nào có `retention_2s` cao nhất.
   - Thời điểm reveal, tốc độ giọng đọc, nhóm thời lượng và cấu trúc storytelling nào giữ `completion_rate` tốt nhất.
   - Cách sử dụng mascot, phong cách animation, nhịp dựng, kiểu kết thúc và động lực chia sẻ nào hiệu quả.
   - Những khoảnh khắc khán giả thường rời đi (`avoid_patterns`) cần tránh lặp lại.
2. **Khi xuất video:** `build_video.py` tự động xuất kèm `output/<episode_id>_viral_hypothesis.json` và `output/<episode_id>_caption.txt`.
3. **Sau khi đăng video (`24h`, `72h`, `7d`):** Người dùng cung cấp số liệu TikTok Analytics thực tế (CSV, JSON hoặc ảnh chụp TikTok Studio) để AI ghi nhận qua `analytics_feedback.py`.

---

## 2. Các chỉ số theo dõi & Chẩn đoán theo Trung vị Kênh

`analytics_feedback.py` luôn so sánh từng video với **trung vị của chính kênh**, phân nhóm theo **nhóm thời lượng** (`15–25s`, `26–40s`, `41–60s`, `61–90s`) và **format** (fallback về trung vị tổng kênh nếu nhóm có `< 3` video).

| Hiện tượng so với trung vị kênh | Giả thuyết cần kiểm tra | Hành động tối ưu cách sản xuất video sau |
|---|---|---|
| Rớt mạnh trong 2s đầu (`ret_2s < 88%` trung vị) | Hook hoặc khung hình 0–1s yếu | Đổi loại hook + đẩy tương phản thị giác mạnh ngay `0.05s–1.5s` |
| Rớt mạnh ngay sau hook (`ret_2s -> ret_5s` tụt sâu) | Nội dung 2–5s chưa đáp ứng kỳ vọng của hook | Trả lời một phần hoặc tung bất ngờ thị giác ngay ở giây 2–5 |
| Rớt ở giữa video (`completion < 85%` trung vị) | Giải thích dài, chùng nhịp hoặc khó hiểu | Siết Sentence Removal Test + đẩy Visual Aha Moment sớm và rõ hơn |
| Xem hết cao nhưng ít chia sẻ | Thiếu khoảnh khắc tạo động lực gửi cho bạn bè | Thiết kế `share_trigger_moment` rõ hơn trong `engagement_strategy` |
| Nhiều lượt xem nhưng ít follow | Bản sắc hình ảnh/cách giải thích chưa nổi bật | Tăng dấu ấn thẩm mỹ, chất lượng Visual Aha Moment và nhịp kết gọn |
| Nhiều lượt lưu nhưng ít bình luận | Hữu ích nhưng thiếu câu hỏi tự nhiên | Bổ sung `natural_comment_opportunity` và `pinned_comment` tự nhiên |

---

## 3. Lệnh sử dụng nhanh

```bash
# 1. Ghi nhận số liệu thực tế sau 24h / 72h / 7d
python3 scripts/analytics_feedback.py analytics/channel_knowledge.json \
  --record '{"episode_id":"fridge_v3","checkpoint":"72h","format":"visual_experiment","duration_sec":35,"hook_type":"Prediction Hook","views":48000,"retention_2s":0.74,"retention_5s":0.56,"avg_watch_time":24.5,"completion_rate":0.42,"share_rate":0.031,"save_rate":0.045,"follow_conversion":0.012,"comment_rate":0.008}'

# 2. Import hàng loạt từ CSV TikTok Studio
python3 scripts/analytics_feedback.py analytics/channel_knowledge.json --import-csv analytics/tiktok_metrics.csv

# 3. Xuất bản tóm tắt bài học thực thi cho Creative Director trước khi viết kịch bản
python3 scripts/analytics_feedback.py analytics/channel_knowledge.json --brief
```
