# Retention Engineering & Dynamic Pacing (`creative_director` & `video_producer`)

## 1. Upgraded Retention Timeline Schema
Every time block in `retention_timeline` MUST answer 6 core questions:
1. What does the viewer currently know?
2. What does the viewer want to know right now (`viewer_question`)?
3. What concrete new information was just delivered (`new_information`)?
4. Why should the viewer keep watching (`reason_to_continue`)?
5. What might make them swipe away (`dropoff_risk`)?
6. How do visuals, script, or audio prevent that swipe (`mitigation`, `visual_action`, `audio_action`)?

```json
{
  "retention_timeline": [
    {
      "start_sec": 0,
      "end_sec": 3,
      "purpose": "Dừng lướt & mở câu hỏi chính",
      "viewer_question": "Mở tủ lạnh cả ngày có làm mát phòng không?",
      "new_information": "Tình huống trời nóng mở tủ lạnh nhưng nhiệt kế tăng ngược",
      "reason_to_continue": "Muốn biết tại sao khí lạnh tỏa ra mà phòng lại nóng hơn",
      "dropoff_risk": "Người xem tưởng đây là mẹo vặt nhàm chán",
      "mitigation": "Cho nhiệt kế vọt đỏ ngay ở giây 1.5 kèm âm cảnh báo ngắn",
      "visual_action": "Cận cảnh cửa tủ mở, luồng xanh tràn ra rồi nhiệt kế đỏ tăng vọt",
      "audio_action": "Tiếng mở cửa + whoosh lạnh + tiếng ping sắc khi nhiệt kế nhảy"
    }
  ]
}
```

---

## 2. Dynamic Pacing (Purposeful, Never Mechanical)
Do **NOT** mechanically zoom, cut, or add SFX every fixed `N` seconds. Match pacing to cognitive load and emotion:
- **Fast opening (`0–3s`):** High contrast, zero dead air, immediate visual verb.
- **Slow explanation:** Hold frame calmly during the core mechanism so the viewer's brain actually absorbs the diagram.
- **Strategic pause / Silent beat (`0.2–0.4s`):** Drop BGM or pause briefly right before a counterintuitive twist or Aha Moment.
- **Rapid reveal:** Crisp beat-by-beat visual sequence once the viewer understands the setup.
- **Visual hold:** Let a clean cutaway or comparison breathe without gratuitous camera shake.
- **Emotional acceleration:** Tighten phrasing and energy heading into the climax/payoff.

---

## 3. Post-TTS Timing Reconciliation (`video_producer`)
After `scripts/tts_generator.py` generates actual `timeline.json`:
1. Compare actual scene start/end timestamps against the planned `retention_timeline` and `aha_moment.reveal_time_sec`.
2. If user specified an exact duration (e.g., `20s`) and TTS drifts by `> 1.5s`, adjust narration trim or TTS `rate` before full frame rendering.
3. Re-align `at_frac` / `at_keyword` visual cues and SFX so every reveal lands cleanly on its spoken trigger.
