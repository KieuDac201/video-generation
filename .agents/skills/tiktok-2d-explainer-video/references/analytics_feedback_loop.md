# Closed-Loop TikTok Analytics Feedback System

Mục tiêu của hệ thống này là giúp **video thứ 100 thông minh hơn video thứ nhất** nhờ học từ dữ liệu người xem thực tế thay vì dừng lại ở file MP4.

---

## 1. Quy trình vòng lặp phản hồi (Closed Loop)

1. **Trước khi chọn chủ đề & viết kịch bản:** `tiktok_trend_researcher` và `tiktok_planner` đọc `analytics/channel_knowledge.json` (hoặc chạy `python3 scripts/analytics_feedback.py analytics/channel_knowledge.json --brief`) để biết:
   - Loại Hook nào đang có `retention_2s` cao nhất trên kênh.
   - Format và nhóm thời lượng nào đang có `completion_rate` cao nhất.
   - Các lỗi retention/share/follow cần tránh lặp lại.
2. **Khi xuất video:** `build_video.py` tự động xuất kèm `output/<episode_id>_viral_hypothesis.json` ghi rõ giả thuyết viral, loại hook đã chọn, format và thời lượng thực tế.
3. **Sau khi đăng video (`24h`, `72h`, `7d`):** Owner cung cấp số liệu TikTok Analytics (qua file CSV, JSON, hoặc ảnh chụp màn hình TikTok Studio để AI nhập vào `analytics_feedback.py`).

---

## 2. Các chỉ số theo dõi & Chẩn đoán theo Trung vị Kênh

**Nguyên tắc quan trọng:** Không áp ngưỡng retention cứng chung cho mọi kênh. `analytics_feedback.py` luôn so sánh từng video với **trung vị của chính kênh**, phân nhóm theo **nhóm thời lượng** (`15–25s`, `26–40s`, `41–60s`, `61–90s`) và **format** (fallback về trung vị tổng kênh nếu nhóm có `< 3` video).

| Hiện tượng so với trung vị kênh | Giả thuyết cần kiểm tra | Hành động điều chỉnh video sau |
|---|---|---|
| Rớt mạnh trong 2s đầu (`ret_2s < 88%` trung vị) | Hook hoặc khung hình 0–1s yếu | Đổi loại hook + đẩy tương phản thị giác mạnh ngay `0.05s–1.5s` |
| Rớt mạnh ngay sau hook (`ret_2s -> ret_5s` tụt sâu) | Nội dung 2–5s chưa đáp ứng kỳ vọng của hook | Trả lời một phần hoặc tung bất ngờ thị giác ngay ở giây 2–5 |
| Rớt ở giữa video (`completion < 85%` trung vị) | Giải thích dài, chùng nhịp hoặc khó hiểu | Rút gọn thời lượng + tăng nhịp đổi điểm tập trung mỗi `1.5–3s` |
| Xem hết cao nhưng ít chia sẻ | Thiếu lý do khiến người xem muốn gửi cho người khác | Thiết kế rõ động lực gửi bạn bè/người thân ngay từ bước chọn chủ đề |
| Nhiều lượt xem nhưng ít follow | Định vị kênh hoặc chuỗi nội dung chưa rõ | Nhấn mạnh Brand Mascot + bản sắc chuỗi nội dung xuyên suốt |
| Nhiều lượt lưu nhưng ít bình luận | Hữu ích nhưng ít điểm gợi dự đoán/tranh luận | Thêm câu hỏi dự đoán hoặc tình huống đời thực tạo đồng cảm |

---

## 3. Lệnh sử dụng nhanh

```bash
# 1. Ghi nhận số liệu 1 video sau 24h / 72h / 7d
python3 scripts/analytics_feedback.py analytics/channel_knowledge.json \
  --record '{"episode_id":"fridge_v1","checkpoint":"72h","format":"visual_experiment","duration_sec":35,"hook_type":"experiment","views":48000,"retention_2s":0.74,"retention_5s":0.56,"avg_watch_time":24.5,"completion_rate":0.42,"share_rate":0.031,"save_rate":0.045,"follow_conversion":0.012,"comment_rate":0.008}'

# 2. Hoặc import hàng loạt từ CSV TikTok Studio
python3 scripts/analytics_feedback.py analytics/channel_knowledge.json --import-csv analytics/tiktok_metrics.csv

# 3. Xuất bản tóm tắt bài học cho Trend Researcher & Planner trước khi làm video mới
python3 scripts/analytics_feedback.py analytics/channel_knowledge.json --brief
```
