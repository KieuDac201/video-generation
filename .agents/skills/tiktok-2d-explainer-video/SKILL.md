---
name: tiktok-2d-explainer-video
description: 'Creative Studio pipeline for producing studio-grade 9:16 vertical (1080x1920 @ 30fps) 2D animated vector explainer videos for TikTok, Reels, and Shorts from any user-provided topic. Uses a 4-subagent Creative Excellence workflow: (1) content_researcher deeply researches the user topic (never changes topic or suggests alternative topics), (2) creative_director explores 3-5 creative angles, engineers 5-10 hooks, designs adaptive storytelling, Emotional + Retention Timelines, a mandatory Visual Aha Moment, engagement/ending strategy, and ready-to-post caption + hashtags, (3) viral_content_reviewer independently audits Gate A (blueprint + 5-perspective qualitative audience simulation + 11-category weighted rubric), Gate A.5 (2-hook preview), and Gate B (final MP4 + QA), and (4) video_producer builds 2D SVG + optional Brand Mascot Rig V3 animation with --strict-qa, -14 LUFS audio, dual MP4s (full + no-BGM), caption.txt, and execution-only Analytics Feedback Loop. Use whenever the user asks to create a TikTok/Reels/Shorts 2D animated explainer video on a topic, analyze TikTok analytics to improve video craft, or build a 2D explainer pipeline.'
---
# TikTok 2D Vector Explainer Video Studio (Creative Excellence V3)

End-to-end 4-subagent Creative Studio for turning **any user-provided topic** into a studio-grade vertical **9:16 (1080×1920 @ 30fps)** 2D animated explainer video optimized for **creative depth, visual clarity, retention, shareability, and continuous execution learning**.

> **Division of Roles:** The **User** is the Content Strategist (decides *what* topic & constraints to cover). This **AI Creative Studio** is responsible for finding the most accurate, gripping, visually clear way to tell that exact topic.

---

## Core Operating Principles (Non-Negotiable)
1. **ZERO Topic Discovery:**
   - **NEVER** search for viral topics, rank 5 topics, ask the user to pick from 5 topics, wait for topic approval, or override the user's topic using TikTok Analytics.
   - **If the user already provided a topic:** Start **Phase 2 (`content_researcher`) immediately**.
   - **If the user did NOT provide a topic** (e.g., *"Tạo cho tôi một video TikTok"*): Ask **one short direct question** — *"Bạn muốn làm video về chủ đề gì?"* — and stop. Do NOT research or suggest 5 topics.
2. **Strict Topic Fidelity & User Constraint Lock:**
   - AI may innovate freely on creative angle, hook, story framing, and visuals, **but MUST preserve the user's core knowledge goal and every explicit constraint**:
     - Exact duration (e.g., *"20 giây"*) → lock duration & cut secondary scope cleanly.
     - No mascot (e.g., *"không sử dụng mascot"*) → set `mascot_enabled: false`, omit `actors`, carry personality via kinetic diagrams/props/camera.
     - Mandatory opening shot (e.g., *"mở đầu bằng cảnh piston đang chuyển động"*) → lock as hard constraint across ALL hook candidates.
     - Style/tone (e.g., *"phong cách hài hước"*) → honor without distorting factual accuracy.
3. **Closed-Loop Execution-Only Channel Memory:**
   - If `analytics/channel_knowledge.json` exists, run `python3 scripts/analytics_feedback.py analytics/channel_knowledge.json --brief` and pass lessons to `creative_director` & `video_producer` **solely to optimize execution** (hooks, pacing, reveal timing, mascot usage, endings)—NEVER to change the user's topic.

---

## 4-Agent Creative Excellence Architecture

```mermaid
flowchart TD
    A["User cung cấp chủ đề (+ yêu cầu riêng)"] --> B["1. content_researcher"]
    B --> C["Kiến thức cốt lõi, insight, nghịch lý & cơ hội trực quan"]
    C --> D["2. creative_director"]
    D --> E["3-5 góc khai thác + 5-10 Hook"]
    E --> F["Storytelling, Emotional/Retention Timeline, Visual Aha Moment & Caption"]
    F --> G{"3. viral_content_reviewer (Gate A)"}
    G -- "REVISE (tối đa 3 vòng)" --> D
    G -- "APPROVED" --> H["4. video_producer"]
    H --> I["Gate A.5: Render thử 2 Hook tốt nhất (3-5s)"]
    I --> J{"Reviewer chọn Hook thắng"}
    J -- "Chưa đạt" --> E
    J -- "Đạt" --> K["Sản xuất video 2D hoàn chỉnh + --strict-qa"]
    K --> L{"3. viral_content_reviewer (Gate B — MP4 thực tế)"}
    L -- "REVISE (tối đa 2 vòng)" --> H
    L -- "APPROVED" --> M["Bàn giao MP4 (Full + No-BGM) + Caption/Hashtag + QA"]
    M --> N["Analytics Feedback (chỉ tối ưu cách làm)"]
    N --> D
```

---

## Progressive Disclosure — Mandatory Reference Reading Map
To keep context lean and ensure zero orphaned docs, each subagent MUST read **only** its assigned guides & templates via `view_file` (or `get_skill_resources`) at its stage:

| Stage / Subagent | Mandatory References to Read | Mandatory Templates / Scripts |
|---|---|---|
| **Stage 1: `content_researcher`** | `references/content_research.md` | `assets/content_research_template.json` |
| **Stage 2: `creative_director`** | `references/creative_direction.md`, `references/hook_engineering.md`, `references/storytelling.md`, `references/retention_engineering.md`, `references/emotional_design.md`, `references/visual_aha_moments.md`, `references/engagement_and_rewatch.md`, `references/voice_and_sound_direction.md`, `references/shot_recipes.md` | `assets/hook_matrix_template.json`, `assets/creative_blueprint_template.json`, `assets/episode_template.json` |
| **Stage 3: `viral_content_reviewer` (Gate A, A.5, B)** | `references/creative_quality_rubric.md`, `references/audience_simulation.md`, `references/hook_engineering.md`, `references/verification_and_pitfalls.md` | `assets/creative_review_template.json`, `scripts/validate_creative.py` |
| **Stage 4: `video_producer`** | `references/visual_craft_and_camera.md`, `references/shot_recipes.md`, `references/verification_and_pitfalls.md`, `references/visual_aha_moments.md`, `references/voice_and_sound_direction.md` | `scripts/setup_env.sh`, `scripts/build_video.py`, `scripts/validate_creative.py`, `assets/episode_template.json`, `assets/mascot/` |
| **Post-Publish Analytics** | `references/analytics_feedback_loop.md` | `scripts/analytics_feedback.py`, `assets/channel_knowledge_template.json` |

---

## Mandatory Progress Display (`0% → 100%`)
Always report clear completion percentage updates (visible message + `update_focus`):

| Milestone | `%` | Active Stage |
|---|---:|---|
| User provides topic → `content_researcher` launched | **8%** | Deeply researching user topic, core knowledge, misconceptions & visual hooks |
| `content_researcher` done → `creative_director` launched | **18%** | Exploring 3–5 angles, 5–10 hooks, Emotional/Retention Timelines, Aha Moment & caption |
| `creative_director` done → `viral_content_reviewer` (Gate A) | **28%** | Independent hook scoring, 5-perspective audience simulation & 11-category rubric audit |
| Gate A `APPROVED` → `video_producer` launched (Gate A.5 + QA) | **38%** | Env setup, TTS/Lip-Sync, 2-hook preview (Gate A.5 when feasible) & `--strict-qa` |
| AI voiceover + SFX/BGM mastered (`-14 LUFS`, SHA-256 cached) | **50%** | Post-TTS timeline reconciliation & audio mastering verified |
| 2D SVG art + Visual Aha Moment built & 3-Test QA passed | **60%** | First Frame, Mute & Phone tests + DOM safe zones & Vietnamese fonts verified |
| Parallel 30fps frame rendering (`render_frames.py`) | **60% → 92%** | Live cross-worker `[PROGRESS XX.X%]` & ETA |
| MP4 muxing + `loudnorm` / `caption.txt` → Reviewer Gate B | **95%** | `viral_content_reviewer` auditing final MP4, QA report & caption pack |
| Gate B `FINAL_VERDICT: APPROVED` & walkthrough delivered | **100%** | Dual MP4s, `caption.txt` (caption + hashtags), `qa_report.json` & `viral_hypothesis.json` delivered |

---

## Creative Quality Scoring Rubric Summary (11 Categories = 100%)
Full scoring protocol lives in `references/creative_quality_rubric.md` and is programmatically enforced by `scripts/validate_creative.py`:
- **Weights:** `hook` (15%), `content_value` (15%), `retention` (15%), `storytelling` (10%), `visual_explanation` (10%), `emotional_engagement` (8%), `shareability` (7%), `animation` (5%), `voice_and_sound` (5%), `originality` (5%), `payoff_and_rewatch` (5%).
- **Approval Thresholds:** Target `10/10`. Approve ONLY when weighted verified score **≥ 9.0/10**, **no verified category < 8.0**, **`hook`, `content_value`, and `retention` each ≥ 9.0**, and **zero** critical factual/clickbait/technical/constraint blockers.
- **Strict Honesty:** Unobservable criteria MUST be marked `UNVERIFIED` (`verified: false`, `score: null`). If max revision rounds (Gate A: 3, Gate B: 2) expire below threshold, report remaining weaknesses honestly—NEVER inflate scores. Internal score is NOT a viral probability.

## Flexible Value-First Duration (Unless User Specifies Exact Length)
If the user specifies a duration (e.g. `20s`), **obey it strictly**. Otherwise pick the shortest duration that delivers complete value:
- Surprising fact: **15–25s** (~65–110 Vietnamese syllables)
- Myth busting: **20–35s** (~85–155 syllables)
- Everyday phenomenon: **20–40s** (~85–175 syllables)
- How things work / Cutaway: **30–50s** (~130–220 syllables)
- Deep science: **45–75s** (~195–320 syllables)
- Multi-beat story: **60–90s** (~255–380 syllables)

---

## Step-by-Step Orchestration Workflow

### Phase 1: Topic Check & Define the 4 Specialized Subagents
1. **Check for user topic first:** If no topic was given, ask *"Bạn muốn làm video về chủ đề gì?"* and stop.
2. Call `define_subagent` for any of these four subagents not yet defined:
   - **`content_researcher`** (`enable_write_tools: false`):
     - Reads `references/content_research.md` & `assets/content_research_template.json`.
     - Researches the **user's exact topic** (extracts `core_question`, `core_answer`, `must_cover_points`, `common_misconceptions`, `surprising_facts`, `counterintuitive_insights`, `relatable_situations`, `curiosity_opportunities`, `visual_explanation_opportunities`, `factual_sources`, and locks `user_constraints`). Never fabricates stats/sources and never changes the topic.
   - **`creative_director`** (`enable_write_tools: false`):
     - Reads `references/creative_direction.md`, `hook_engineering.md`, `storytelling.md`, `retention_engineering.md`, `emotional_design.md`, `visual_aha_moments.md`, `engagement_and_rewatch.md`, `voice_and_sound_direction.md`, and `shot_recipes.md`.
     - Explores **3–5 creative angles** (self-selects best while preserving 100% topic fidelity & user constraints), generates **5–10 distinct hooks** (all 10 fields per hook, shortlists top 2), applies adaptive storytelling + Vietnamese spoken dialogue + Sentence Removal Test + Open Loops, designs **Emotional Timeline**, upgraded **Retention Timeline**, **Mandatory Visual Aha Moment**, **Engagement Strategy**, **≥2 Ending Options**, **Voice & Sound Direction**, full scene-by-scene storyboard (respecting `mascot_enabled: false` if requested), and **`publish_copy`** (caption + 6–10 hashtags + pinned comment).
   - **`viral_content_reviewer`** (`enable_write_tools: false`):
     - Reads `references/creative_quality_rubric.md`, `audience_simulation.md`, `hook_engineering.md`, and `verification_and_pitfalls.md`.
     - Audits **Gate A** (independent hook scoring BEFORE reading director's scores, 5-perspective qualitative audience simulation without fabricated metrics, 11-category rubric with `UNVERIFIED` for unrendered media, factual/constraint/caption verification), **Gate A.5** (2-hook 3–5s preview selection when feasible), and **Gate B** (actual MP4 + `qa_report.json` + `caption.txt` + keyframes audit, explicitly stating any media playback limitation).
   - **`video_producer`** (`enable_write_tools: true`):
     - Reads `references/visual_craft_and_camera.md`, `shot_recipes.md`, `verification_and_pitfalls.md`, `visual_aha_moments.md`, and `voice_and_sound_direction.md`.
     - Bootstraps workspace (`scripts/setup_env.sh`), writes `config/<episode>.json` (preserving all creative metadata & `publish_copy`), runs `scripts/validate_creative.py` on configs/reviews, optionally renders Gate A.5 top-2 hook previews (3–5s or 0–5s hook keyframes + audio) when feasible, reconciles post-TTS timeline against `retention_timeline` & `aha_moment`, passes `--keyframes-only` with `--strict-qa` (0 blockers + First Frame / Mute / Phone tests), renders both MP4s (`full` + `_no_bgm.mp4`), `output/<id>_caption.txt`, `output/<id>_qa_report.json`, and `output/<id>_viral_hypothesis.json`, and hands the actual MP4s + QA artifacts to `viral_content_reviewer` for Gate B.

### Phase 2: Content Research (User Topic Locked)
1. If `analytics/channel_knowledge.json` exists, run `python3 scripts/analytics_feedback.py analytics/channel_knowledge.json --brief` (execution-only lessons).
2. Update progress to **8%** and invoke **`content_researcher`** with the user's exact topic and extracted constraints. Wait for `content_research` JSON.

### Phase 3: Creative Direction ⇄ Independent Review (Gate A)
1. Update progress to **18%** and invoke **`creative_director`** with `content_research` JSON + execution-only channel lessons.
2. Update progress to **28%** and invoke **`viral_content_reviewer`** (Gate A) — pass the 5–10 hook candidates cleanly for independent scoring alongside the full blueprint.
3. Validate review JSON via `scripts/validate_creative.py` when written to disk. **Loop while `VERDICT: REVISE` (max 3 rounds).** If round 3 still fails threshold, report remaining weaknesses honestly to the user instead of inflating scores.

### Phase 4: Production, Gate A.5 Hook Preview & Full Render
1. Update progress to **38%** and invoke **`video_producer`** with the Gate A APPROVED blueprint.
2. **Gate A.5 (Hook Preview, when technically feasible):** If 2 finalist hooks remain closely matched, `video_producer` renders 3–5s previews (or 0–5s hook keyframes + audio) for both and `viral_content_reviewer` picks the winner before full rendering.
3. `video_producer` runs post-TTS timeline check, `--keyframes-only` (`--strict-qa`, 0 blockers, First Frame / Mute / Phone tests), and full parallel render (`--workers 4`) exporting `output/<id>.mp4`, `output/<id>_no_bgm.mp4`, `output/<id>_caption.txt`, `output/<id>_qa_report.json`, and `output/<id>_viral_hypothesis.json`.

### Phase 5: Gate B Final Video Review & Final Delivery
1. Update progress to **95%** and send **the actual rendered MP4 paths** (`output/<id>.mp4`, `output/<id>_no_bgm.mp4`), `output/<id>_qa_report.json`, `output/<id>_caption.txt`, and verified keyframes to **`viral_content_reviewer`** for **Gate B**.
2. **Loop while `FINAL_VERDICT: REVISE` (max 2 rounds).** If round 2 still fails threshold, report honestly.
3. Once **`FINAL_VERDICT: APPROVED`**, copy verified keyframes into the conversation's artifact directory, write `walkthrough.md` (`UserFacing: true`, `RequestFeedback: false`) including the ready-to-copy **Caption + Hashtags + Pinned Comment** block, deliver direct links to `output/<id>.mp4`, `output/<id>_no_bgm.mp4`, `output/<id>_caption.txt`, `output/<id>_qa_report.json`, and `output/<id>_viral_hypothesis.json`, show the ready-to-copy caption + hashtags in chat, and remind the user they can share 24h/72h/7d TikTok Analytics for execution-only optimization.

### Phase 6: Post-Publish Analytics Feedback (Execution-Only)
Whenever the user shares real 24h/72h/7d TikTok metrics (CSV, JSON, or screenshots), run `scripts/analytics_feedback.py analytics/channel_knowledge.json --record ...` (or `--import-csv ...`) and update execution lessons only—never fabricate analytics or override future topics.