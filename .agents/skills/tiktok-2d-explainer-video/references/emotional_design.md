# Emotional Design & Emotional Timeline (`creative_director`)

Design the **viewer's emotional arc** alongside the Retention Timeline. Do NOT force every video into the same emotional curve—choose the emotional progression that naturally fits the topic.

---

## 1. Target Viewer Emotions
- `curiosity` — Leaning in to solve a puzzle.
- `surprise` — Expecting A, seeing B.
- `brief_confusion` — Intentional, short-lived cognitive dissonance (`1–2s` max, always resolved quickly).
- `anticipation` — Waiting for a test/result to land.
- `humor` — Warm, relatable smile or comedic contrast (never at the expense of factual truth).
- `recognition` — *"Ôi đúng mình luôn!"* everyday relatability.
- `discovery` — Seeing inside a hidden mechanism.
- `realization` — The *"À ha!"* click when pieces lock together.
- `satisfaction` — Clean, rewarding closure.

---

## 2. Mandatory Schema
```json
{
  "emotional_timeline": [
    {
      "start_sec": 0,
      "end_sec": 3,
      "target_emotion": "curiosity",
      "viewer_thought": "Chuyện gì đang xảy ra vậy?",
      "visual_trigger": "Nhiệt kế tăng đỏ ngay khi mở cửa tủ lạnh",
      "audio_trigger": "Khoảng lặng ngắn trước tiếng ping cảnh báo",
      "narrative_trigger": "Đặt câu hỏi nghịch lý ngắn gọn trong 1 câu"
    }
  ]
}
```

---

## 3. Character & Visual Alignment
- When Brand Mascot Rig V3 is used, character `emotion` (`curious`, `shocked`, `sweat_panic`, `thinking`, `excited`, `proud`, `happy`) must **reinforce** the viewer's `target_emotion`, not distract from it.
- When `mascot_enabled: false` (or when the mascot temporarily exits frame for a diagram), carry emotion through color temperature shifts, kinetic timing, scale contrast, and music/silence dynamics.
