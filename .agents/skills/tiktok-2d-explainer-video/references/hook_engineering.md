# Advanced Hook Engineering (`creative_director` & `viral_content_reviewer`)

Generate **5 to 10 genuinely distinct hooks** for every video before selecting the top 2 for deep visual/audio evaluation (and Gate A.5 preview render when feasible).

---

## 1. Ten Hook Archetypes
1. **Curiosity Hook** — Opens an immediate knowledge gap the viewer wants closed.
2. **Contradiction Hook** — Pairs two facts that seem impossible together.
3. **Visual Hook** — Leads with an unmistakable visual anomaly or cutaway action (works 100% muted).
4. **Prediction Hook** — Forces a fast binary guess (`A hay B?`) within 2 seconds.
5. **Relatable Situation Hook** — Mirrors an exact moment the viewer experienced this week.
6. **Myth Busting Hook** — Calls out a common belief and flips it immediately.
7. **Unexpected Result Hook** — Shows a surprising outcome first, then asks *why?*.
8. **What If Hook** — Poses a vivid thought experiment grounded in real principles.
9. **Emotional Hook** — Triggers instant empathy, nostalgia, frustration, or awe.
10. **Demonstration Hook** — Starts mid-action inside a physical/visual experiment.

---

## 2. Required Hook Object Schema (`assets/hook_matrix_template.json`)
Every candidate hook MUST define all 10 fields:
```json
{
  "hook_type": "",
  "spoken_hook": "",
  "first_frame": "",
  "first_motion": "",
  "on_screen_text": "",
  "sound_design": "",
  "viewer_expected_thought": "",
  "curiosity_gap": "",
  "promised_payoff": "",
  "transition_to_main_content": ""
}
```

---

## 3. Non-Negotiable Hook Rules
- Start immediately with meaningful action, visual contrast, or a sharp question.
- **ZERO** long greetings (*"Xin chào các bạn hôm nay chúng ta sẽ tìm hiểu..."*).
- **ZERO** logo intros or generic openers (*"Bạn có biết không..."*).
- **ZERO** misleading clickbait — `promised_payoff` must be honestly delivered.
- **Mute-Proof:** `first_frame` + `first_motion` + `on_screen_text` must communicate the situation with audio muted.
- **Single Clear Focal Point:** Frame 0 (`t = 0.05s`) must have one unmistakable visual anchor.
- **User Mandatory Opening:** If the user mandated an opening shot, ALL candidates must honor it.
- Do NOT spoil the full payoff in sentence 1 unless the hook immediately opens a deeper *"Tại sao?"* loop.

---

## 4. Independent Reviewer Scoring & Gate A.5 (2-Hook Preview)
1. `creative_director` generates ≥5 hooks (up to 10) and shortlists the top 2.
2. `viral_content_reviewer` scores all candidates **independently** (without deferring to the director's scores) on Curiosity Gap, First-Frame Visual Pull, Mute Clarity, Relatability, Surprise, and Honest Payoff.
3. **Top 2 Finalists:** Evaluate both finalists at visual + audio level (`0–0.5s`, `0.5–1.5s`, `1.5–3s`, `3–5s`).
4. **Gate A.5 (When Rendering Is Feasible):** `video_producer` renders 3–5s preview clips (or 0–5s keyframe sequences + audio) for the top 2 hooks so `viral_content_reviewer` can inspect First Frame, 0–3s, 0–5s (both muted and with sound) and pick the real winner before full production.
