# Creative Quality Scoring System & Review Gates (`viral_content_reviewer`)

**Core Rule:** Never blindly approve or hand out `10/10` without concrete evidence. Every score MUST be justified by observable evidence, explicit weaknesses, and actionable fixes. **Internal creative score is a craft benchmark—NEVER interpret or present it as a viral probability percentage.**

---

## 1. Weighted 11-Category Creative Quality Rubric (Total = 100%)

| # | Category Key | Weight | 10/10 Standard |
|---|---|---:|---|
| 1 | `hook` | **15%** | Instant curiosity + first frame unmistakably compelling even muted |
| 2 | `content_value` | **15%** | Accurate, high-value, memorable knowledge faithful to user's topic |
| 3 | `retention` | **15%** | Every segment creates a genuine reason to keep watching |
| 4 | `storytelling` | **10%** | Natural narrative flow, progression, and climax (passes Sentence Removal Test) |
| 5 | `visual_explanation` | **10%** | Visuals (incl. Visual Aha Moment) clarify what words alone cannot |
| 6 | `emotional_engagement` | **8%** | Distinct, well-earned emotional shifts across the Emotional Timeline |
| 7 | `shareability` | **7%** | Concrete, authentic share/save/comment motivation (zero bait) |
| 8 | `animation` | **5%** | Purposeful, natural motion serving comprehension & emotion |
| 9 | `voice_and_sound` | **5%** | Expressive pacing, clean mix (`-14 LUFS`), purposeful SFX & silence |
| 10 | `originality` | **5%** | Distinct creative angle and memorable visual/narrative identity |
| 11 | `payoff_and_rewatch` | **5%** | Satisfying resolution + clean ending/loop with natural rewatch value |
| | **Total** | **100%** | |

---

## 2. Scoring Scale (`0–10`) & Verification Honesty
- **`0–3`:** Fails requirements fundamentally.
- **`4–5`:** Mediocre; major structural or factual flaws.
- **`6–7`:** Decent, but clear weaknesses remain.
- **`8`:** Good; publishable after minor polish.
- **`9`:** Excellent, backed by concrete observable evidence.
- **`10`:** No meaningful improvement identified within verified scope.
- **`UNVERIFIED`:** Mandatory status for any category that cannot yet be observed (e.g., `animation` and `voice_and_sound` during Gate A blueprint review, or audio playback if the reviewer environment cannot play audio). **NEVER assign a numeric score to an unverified category.**

Each category object follows `assets/creative_review_template.json`:
```json
{
  "category": "hook",
  "score": 9,
  "weight": 15,
  "evidence": ["0.05s shows red thermometer spiking while fridge door opens"],
  "weaknesses": ["On-screen pill slightly close to top edge"],
  "recommended_improvements": ["Shift pill down 25px"],
  "verified": true
}
```

---

## 3. Approval Conditions & Revision Limits
A review passes (`VERDICT: APPROVED` at Gate A / `FINAL_VERDICT: APPROVED` at Gate B) **ONLY IF ALL** conditions hold across verified categories:
1. **Weighted average of verified categories ≥ `9.0 / 10`** (aiming for `10/10`).
2. **NO verified category `< 8.0 / 10`**.
3. **`hook`, `content_value`, and `retention` MUST each be ≥ `9.0 / 10`**.
4. **ZERO critical factual errors**, **ZERO misleading clickbait**, **ZERO technical blockers** (`--strict-qa`), and **ZERO violated user constraints** (topic fidelity, duration, no-mascot, mandatory opening shot).
5. **Caption & Hashtags (`publish_copy`)** verified: non-spoiler hook line, 6–10 relevant non-spammy hashtags, clean CTA.

### Revision Cap & Honest Reporting
- **Gate A:** Max **3** revision rounds with `creative_director`.
- **Gate B:** Max **2** revision rounds with `video_producer`.
- **If max rounds are reached without meeting thresholds:** Report remaining weaknesses honestly (`VERDICT: NEEDS_USER_DECISION` / `FINAL_VERDICT: NEEDS_USER_DECISION`)—**NEVER inflate scores** to force an approval.

---

## 4. Three-Stage Review Protocol
1. **Gate A — Creative Blueprint Review (Pre-Production):**
   - Independently score the ≥5 hooks BEFORE reading `creative_director`'s own scores.
   - Run the 5-perspective qualitative **Audience Simulation** (`references/audience_simulation.md`).
   - Verify topic fidelity, factual accuracy, creative angle, storytelling, emotional & retention timelines, open loops, Visual Aha Moment, shareability, payoff, originality, and `publish_copy`.
   - Score only blueprint-verifiable categories (`animation` and `voice_and_sound` marked `verified: false` / `UNVERIFIED` at Gate A).
2. **Gate A.5 — Hook Preview Review (When Technically Feasible):**
   - When `video_producer` renders 3–5s preview clips (or 0–5s hook keyframe sequences + audio) for the top 2 hook finalists, inspect First Frame (`0.05s`), `0–3s`, `0–5s` (muted & with audio) and select the real winner before full render.
3. **Gate B — Final Video Review (Post-Render):**
   - Reviewer MUST receive the actual rendered MP4 (`output/<id>.mp4` + `_no_bgm.mp4`), `output/<id>_qa_report.json`, `output/<id>_caption.txt`, and keyframes (`kf_00_first_frame.png`, `kf_hook_02_1s.png`, `kf_hook_03_2s.png`, `kf_phone_sheet.png`, `kf_safezone_check.png`).
   - Inspect 0–5s muted, full video with audio, pacing, drop-off risks, Visual Aha Moment, ending, technical QA (`loudnorm`, A/V drift, fonts, safe zones), and score all 11 categories.
   - **Honest Media-Limitation Rule:** If the reviewer's tool environment cannot directly play/hear MP4 video/audio streams, explicitly state that limitation in `media_inspection_notes`, inspect the rendered frame strips + `kf_phone_sheet.png` + `ffprobe`/`loudnorm` metrics as fallback, and **NEVER claim to have watched/heard the full MP4 if only still frames were inspected**.
