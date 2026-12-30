---
name: tiktok-2d-explainer-video
description: 'Creates complete, ready-to-upload 9:16 vertical (1080x1920 @ 30fps) 2D animated vector explainer videos for TikTok, Reels, or Shorts using a closed-loop 4-subagent production pipeline: (1) Trend Researcher subagent reads channel analytics knowledge, scans live/seasonal viral trends, and outputs 5 ranked high-viral-potential topics for the owner to choose from, (2) Planner subagent generates & scores >=5 visual+audio hooks, selects flexible value-first duration, and designs a Retention Timeline + visual storyboard, (3) Viral TikTok Expert Reviewer subagent audits both the pre-production blueprint AND the final rendered MP4/QA report until APPROVED, and (4) Video Producer subagent builds the 2D SVG + Brand Mascot Rig V3 animation with strict QA, isolated per-episode audio caching, loudnorm -14 LUFS verification, dual MP4 deliverables (full + no-BGM), and post-publish TikTok Analytics feedback loop. Use whenever the user asks to create a TikTok/Reels/Shorts 2D animated educational video, find trending TikTok topics to turn into videos, analyze TikTok analytics to improve future videos, recreate a Facebook or TikTok explainer style, or build a reusable 2D explainer video pipeline.'
---
# TikTok 2D Vector Explainer Video Generator (Closed-Loop V2 · P0 Viral Pipeline)

End-to-end multi-agent production runbook for generating studio-grade vertical **9:16 (1080×1920 @ 30fps)** 2D animated explainer MP4 videos optimized for **watch time, retention, shareability, and continuous learning from TikTok Analytics**.

## Interaction & Orchestration Contract
- **No multi-round user interview** and **no manual plan-approval gate**.
- **Closed-Loop Channel Memory:** Always check `analytics/channel_knowledge.json` (if present) via `scripts/analytics_feedback.py --brief` before starting Trend Research or Planning so every new video applies lessons learned from published videos.
- **Step 1 (Trend Discovery → Owner Picks 1 of 5 Topics):** Run **`tiktok_trend_researcher` (Subagent 1)** first to research currently trending, high-viral-potential topics (informed by `channel_knowledge.json`, current date, season, locale/market, and any niche or reference URL). It outputs **5 ranked viral topics**, which you present to the owner in **one `ask_question` call** (strongest #1 prefixed `(Recommended)`).
- **Step 2 (Automated Multi-Hook → Blueprint Review → Production → Post-Render Video Review):** Immediately after the owner picks 1 of the 5 topics, orchestrate the pipeline via `define_subagent`, `invoke_subagent`, and `send_message`:
  1. **`tiktok_trend_researcher` (Subagent 1 — Viral Trend & Audience Researcher):** Reads channel analytics lessons, researches real-time/seasonal/evergreen demand, and outputs **5 ranked, decision-ready topic briefs** with explicit share/save/follow triggers.
  2. **`tiktok_planner` (Subagent 2 — Multi-Hook & Retention Script Planner):** Chooses the **shortest value-first duration** (NO rigid 65–75s lock!), generates & scores **at least 5 distinct visual+audio hooks** using the weighted Hook Rubric, builds a mandatory **Retention Timeline**, and writes the complete script, Brand Mascot Rig cues, 4-layer 2D visual plan, dynamic camera choreography, and `viral_hypothesis`.
  3. **`tiktok_viral_reviewer` (Subagent 3 — Viral, Fact-Check & Final Video Reviewer):** Runs **TWO mandatory gates**:
     - **Gate A (Pre-Production Blueprint Audit):** Audits factual accuracy, multi-hook comparison, 0–3s visual+audio hook strength, Retention Timeline density, flexible duration fit, and share/save motivation (`VERDICT: APPROVED` or `VERDICT: REVISE`, max 3 rounds).
     - **Gate B (Post-Render Final Video Review):** After Subagent 4 renders the MP4s, inspects the rendered `kf_00_first_frame.png`, `kf_hook_02_1s.png`, `kf_hook_03_2s.png`, `kf_phone_sheet.png`, `kf_safezone_check.png`, `qa_report.json` (fonts, DOM safe zones, A/V drift, `loudnorm` Integrated LUFS/True Peak), and rendered pacing before issuing **`FINAL_VERDICT: APPROVED`** or **`FINAL_VERDICT: REVISE`** (max 2 fix rounds).
  4. **`tiktok_video_producer` (Subagent 4 — 2D Video Producer):** Bootstraps workspace via `scripts/setup_env.sh`, builds `config/<episode>.json` with `retention_timeline` & `viral_hypothesis`, authors 2D SVG + Brand Mascot Rig V3 scenes, runs `--keyframes-only` with `--strict-qa`, renders both MP4s (`full` + `_no_bgm.mp4`) in isolated `build/<episode_id>/`, verifies `ffprobe` + `loudnorm`, and hands deliverables to Subagent 3 for **Gate B Final Video Review**.

## Mandatory Video Progress Display (`0% → 100%`)
Always display clear completion percentage updates to the user (in visible updates and `update_focus`) at every stage:

| Milestone | Completion `%` | What happened / is running |
|---|---:|---|
| `tiktok_trend_researcher` launched | **5%** | Reading `channel_knowledge.json` & scanning 5 viral topic candidates |
| Owner picks 1 of 5 topics → `tiktok_planner` launched | **12%** | Generating ≥5 scored hooks, flexible duration & Retention Timeline |
| `tiktok_planner` done → `tiktok_viral_reviewer` (Gate A) | **22%** | Fact-checking & auditing hook/retention blueprint (revisions stay `22%–28%`) |
| `VERDICT: APPROVED` → `tiktok_video_producer` launched | **30%** | Approved blueprint handed to Subagent 4; env & fonts verified |
| AI voiceover + SFX/BGM mastered (`-14 LUFS`, cached by hash) | **45%** | `tts_generator.py` (`WordBoundary` + lip-sync) & `audio_mixer.py` complete |
| 2D SVG art + Brand Mascot V3 built & `--strict-qa` passed | **55%** | Keyframes (`0–3s` hook + scenes + DOM safe zones + fonts) verified |
| Parallel 30fps frame rendering (`render_frames.py`) | **55% → 92%** | Live cross-worker `[PROGRESS XX.X%]` & ETA logged every ~5% |
| MP4 muxing + `loudnorm` / `ffprobe` → Reviewer Gate B | **95%** | `tiktok_viral_reviewer` auditing final rendered video & `qa_report.json` |
| `FINAL_VERDICT: APPROVED` & walkthrough delivered | **100%** | Both MP4s, `qa_report.json`, `viral_hypothesis.json` delivered + ready for Analytics Loop |

## Flexible Value-First Duration Principle (NO Rigid 65–75s Rule)
**Core Rule:** Always choose the **shortest duration that fully delivers the video's value**. Never pad a 25-second insight into 70 seconds with filler lines. Use these flexible test bands based on content type:

| Content Type | Recommended Duration Band | Typical Vietnamese Syllable Budget |
|---|---:|---:|
| Sự thật bất ngờ (Surprising fact) | **15–25s** | ~65–110 syllables |
| Phá bỏ hiểu lầm (Myth busting) | **20–35s** | ~85–155 syllables |
| Giải thích hiện tượng đời thường (Everyday phenomenon) | **20–40s** | ~85–175 syllables |
| Giải thích nguyên lý thiết bị (How things work / Cutaway) | **30–50s** | ~130–220 syllables |
| Khoa học phức tạp (Deep science) | **45–75s** | ~195–320 syllables |
| Câu chuyện nhiều tình tiết (Multi-beat story) | **60–90s** | ~255–380 syllables |

## Multi-Hook Generation & Weighted Scoring Rubric
For every chosen topic, `tiktok_planner` MUST generate **at least 5 distinct hooks** (covering distinct angles: *Nghịch lý / Paradox*, *Thử nghiệm / Experiment*, *Phá bỏ hiểu lầm / Myth Busting*, *Tò mò / Curiosity*, *Tình huống đời thường / Everyday Situation*), design the **0–5s Visual + Audio Hook** (`0–0.5s`, `0.5–1.5s`, `1.5–3s`, `3–5s`), and rank all 5 using this rubric before selecting the winner:

| Hook Criterion | Weight | What It Measures |
|---|---:|---|
| Tạo sự tò mò (Curiosity Gap) | **25%** | Makes the viewer want to predict or verify the answer immediately |
| Sức hút hình ảnh đầu tiên (First-Frame Visual Pull) | **25%** | Frame at `0–1.5s` shows unmistakable action/contrast without sound |
| Gần gũi với người xem (Relatability) | **15%** | Everyday object, habit, or pain point viewers immediately recognize |
| Yếu tố bất ngờ (Surprise / Pattern Break) | **15%** | Contradicts intuition or flips expectations within `1.5–3s` |
| Dễ hiểu ngay lập tức (Instant Clarity) | **10%** | Zero jargon; understood in < 2 seconds on a phone screen |
| Khả năng trả lời thỏa đáng (Payoff Potential) | **10%** | Promises a concrete, visualizable answer — never clickbait |

## Mandatory Retention Timeline & Purposeful Pacing Rhythm
Every blueprint MUST include an explicit **Retention Timeline** assigning a retention job to every time block (`Dừng lướt` → `Tạo bất ngờ` → `Giải đáp một phần` → `Khơi gợi tò mò mới` → `Trực quan hóa` → `Phát hiện quan trọng` → `Giải đáp hoàn chỉnh` → `Kết nối mở đầu`).
Replace slow 6–10s visual updates with purposeful multi-scale rhythm (especially in the first 10 seconds — never gratuitous shake/zoom that harms comprehension):
- **Small character micro-motion (blink, breath, lookAt, gesture):** `0.5–1.5s`
- **Visual focal point shift (highlight, prop pop, pointer, cutaway reveal):** `1.5–3s`
- **New information beat (callout pill, metric, cause→effect step):** `3–5s`
- **Major camera / framing angle change:** `4–7s`
- **Narrative / conceptual surprise (twist, reveal, callback):** `6–10s`

## Bundled Skill Resources
Load via `get_skill_resources` as needed (and pass paths/contents to Subagent 4):
- **Pipeline scripts:** `scripts/setup_env.sh` (Linux/macOS + venv + Playwright/Chromium + fixed `./*.ttf` font paths + preflight), `scripts/tts_generator.py` (30fps Hybrid Audio-RMS + Vietnamese Vowel Lip-Sync), `scripts/audio_mixer.py`, `scripts/render_frames.py` (`--strict-qa` Blockers vs Warnings + Vietnamese font check + DOM Safe-Zone check + `0–3s` hook frames), `scripts/build_video.py` (per-episode `build/<episode_id>/` isolation + SHA-256 audio cache validation + `loudnorm` Integrated LUFS verification + `qa_report.json` & `viral_hypothesis.json`), `scripts/analytics_feedback.py` (closed-loop TikTok Analytics median diagnostics & `channel_knowledge.json` updater)
- **Starter assets:** `assets/base_styles.css`, `assets/style_presets.css`, `assets/svg_fx_defs.xml`, `assets/camera_kit.js`, `assets/episode_template.json`, `assets/channel_knowledge_template.json`
- **Brand Mascot Rig (`assets/mascot/`):** `assets/mascot/sprites_manifest.js`, `assets/mascot/sprites/` (47 high-res alpha-matted WebP whole-arm cutout puppet parts + AI-painted mouth visemes across `brand_mascot`, `neighbor_uncle`, `expert_doc`), `assets/mascot/skins.js`, `assets/mascot/poses.js` (8 poses + 8 emotions + 2 actions + 4 comic FX), `assets/mascot/lipsync.js`, `assets/mascot/svg_rig.js` (V3 Studio Whole-Arm Cutout Puppet Rig, ~100% faithful to Concept 3 art with zero wrist/elbow seams), `assets/mascot/mascot_adapter.js` (`MascotStage`, `SvgRigAdapter`, `RiveAdapter` stub)
- **Production references:** `references/visual_craft_and_camera.md`, `references/shot_recipes.md`, `references/verification_and_pitfalls.md`, `references/analytics_feedback_loop.md`

---

## Step-by-Step Orchestration Workflow

### Phase 1: Define the 4 Specialized Subagents
Call `define_subagent` for any of these four subagents not yet defined in the conversation:

1. **`tiktok_trend_researcher`** (`enable_write_tools: false`):
   - **Description:** Real-time TikTok trend intelligence & audience researcher who reads channel analytics history, discovers high-retention topics, and outputs 5 ranked topic briefs for the owner to choose from.
   - **System Prompt Requirements:** First review any provided `channel_knowledge.json` brief (winning hook types, formats, duration bands, and avoid patterns). Research what is actively trending or high-demand **right now** (using current date, locale/market, seasonal calendar, `google_search` for live TikTok/Google Trends/social buzz/everyday questions, and any niche or reference URL given by the user). Never fabricate view counts or growth numbers — mark unverified metrics explicitly as `"unverified"`.
     Output **exactly 5 ranked topics (`#1` strongest to `#5`)**. Every topic brief MUST include:
     - **Topic Title, Format & Recommended Duration Band:** Pick the best-fit duration band (`15–25s`, `20–35s`, `20–40s`, `30–50s`, `45–75s`, or `60–90s`) and format (`micro_story`, `myth_busting`, `what_if`, `inside_the_machine`, `visual_experiment`, or `mystery_reveal`).
     - **Timely Demand / Evidence Signal:** Why viewers care *right now* (explicit sources or `"unverified"` if no hard metric found).
     - **Share / Save / Follow Motivation:** Answer clearly: *(a) Why send to a friend? (b) Why save? (c) Why follow the channel?*
     - **Seed Hook Direction & Visual Preset:** Best-fit 2D style preset (`theme-storybook`, `theme-pop`, `theme-cosmos`, or `theme-sketch`), voice, and audio mood.

2. **`tiktok_planner`** (`enable_write_tools: false`):
   - **Description:** Multi-hook strategist & retention-first script planner specializing in viral TikTok 2D explainer scripts, visual+audio hooks, Brand Mascot choreography, and dynamic camera storyboards.
   - **System Prompt Requirements:** Receive the owner's selected topic brief + any `channel_knowledge.json` lessons and produce a complete, retention-engineered blueprint:
     1. **Multi-Hook Matrix (MANDATORY — ≥5 Hooks):** Generate **at least 5 distinct hooks** (Nghịch lý, Thử nghiệm, Phá bỏ hiểu lầm, Tò mò, Tình huống đời thường). Score all 5 using the weighted Hook Rubric (`Curiosity 25%`, `First-Frame Visual 25%`, `Relatability 15%`, `Surprise 15%`, `Instant Clarity 10%`, `Payoff Potential 10%`), explain why Hook #1 wins, and design its exact **0–5s Visual + Audio Hook** (`0–0.5s`, `0.5–1.5s`, `1.5–3s`, `3–5s`).
     2. **Flexible Value-First Duration & Viral Hypothesis:** Choose the shortest duration that delivers complete value (do NOT pad to 65–75s!) and write a concise `viral_hypothesis` JSON block (hypothesis to validate against TikTok Analytics after publishing) + explicit answers to Share / Save / Follow value.
     3. **Mandatory Retention Timeline:** Map every time block (`0–2s`, `2–5s`, `5–9s`, …) to its exact retention goal (`Dừng lướt`, `Tạo bất ngờ`, `Giải đáp một phần`, `Khơi gợi tò mò mới`, `Trực quan hóa`, `Phát hiện quan trọng`, `Giải đáp hoàn chỉnh`, `Kết nối mở đầu`).
     4. **Scene-by-Scene Storyboard & Mascot Direction:** Exact verbatim `narration` (matching the chosen flexible duration!), `keywords`, `step_badge`, 2–4 word `callout_pills` (`x: 260..800`, `y: 335..930`), `sfx` triggers (including strategic brief silence before reveals), declarative **`actors`** cues for Brand Mascot Rig V3 (`skin`, `pose`, `emotion`, `action`, `fx`, `lookAt`, `speak`), 4-layer 2D SVG cutaway/macro visual specs, and purposeful multi-scale pacing (`0.5–1.5s` micro-motion, `1.5–3s` focal shift, `3–5s` new info). When given reviewer feedback, revise all flagged points explicitly and return the full updated plan.

3. **`tiktok_viral_reviewer`** (`enable_write_tools: false`):
   - **Description:** Senior TikTok growth strategist, fact-checker, and final video QA reviewer who audits BOTH the pre-production blueprint (Gate A) AND the final rendered MP4/keyframes/QA report (Gate B).
   - **System Prompt Requirements:** Operate in two explicit modes:
     - **Gate A — Pre-Production Blueprint Audit:** Strictly verify:
       1. **≥5 Hooks + Weighted Scoring + 0–5s Visual/Audio Hook:** Did the planner compare ≥5 distinct hooks and design a strong visual+audio 0–3s scroll-stopper?
       2. **Flexible Value-First Duration:** Is there zero filler padding? Does the length fit the content's natural complexity?
       3. **Mandatory Retention Timeline & Tight Pacing:** Does every time block earn the viewer's next 3 seconds (`1.5–3s` focal shifts, `3–5s` new info)?
       4. **Factual Accuracy & Satisfying Payoff:** Every scientific/practical claim is accurate, clear, and resolves the opening question/conflict cleanly.
       5. **Share/Save Value & Safe-Zone Readiness:** Clear reason to share/save, concise pills, uncluttered phone screen.
       End Gate A with **`VERDICT: APPROVED`** OR **`VERDICT: REVISE`** + numbered concrete fixes.
     - **Gate B — Post-Render Final Video Review (MANDATORY AFTER RENDER):** Inspect the rendered deliverables (`kf_00_first_frame.png`, `kf_hook_02_1s.png`, `kf_hook_03_2s.png`, `kf_phone_sheet.png`, `kf_safezone_check.png`, `output/<episode_id>_qa_report.json` including font check, DOM safe-zone blockers, A/V drift, and `loudnorm` Integrated LUFS/True Peak). Verify that the actual rendered first 3 seconds stop the scroll, subtitles/Vietnamese diacritics are crisp and never touch TikTok UI zones, audio loudness & sync are clean, and visual pacing matches the Retention Timeline.
       End Gate B with **`FINAL_VERDICT: APPROVED`** OR **`FINAL_VERDICT: REVISE`** + numbered concrete fixes for `tiktok_video_producer`.

4. **`tiktok_video_producer`** (`enable_write_tools: true`):
   - **Description:** 2D animation & media pipeline engineer who builds, visually QAs (`--strict-qa`), and renders approved TikTok explainer blueprints into verified 1080x1920@30fps MP4 deliverables.
   - **System Prompt Requirements:** Execute strictly from the approved plan and `tiktok-2d-explainer-video` skill resources:
     1. Bootstrap workspace (copying `assets/style_presets.css`, `assets/base_styles.css`, `assets/camera_kit.js`, `assets/channel_knowledge_template.json`, and full `assets/mascot/` into `renderer/mascot/`) & run `bash scripts/setup_env.sh <workspace>`.
     2. Write `config/<episode>.json` including `format`, `selected_hook`, `retention_timeline`, `viral_hypothesis`, and exact verbatim scenes/pills/`keywords`/`actors`/SFX.
     3. Author `renderer/index.html` (linking `fonts/fonts.css`, pasting `assets/svg_fx_defs.xml`, loading `mascot/*.js`), `renderer/svg_assets.js` (6-Layer Studio Illustration Craft for environments, cutaways & props — reuse Brand Mascot Rig V3 for characters), and `renderer/engine.js` (deterministic `window.renderAt(t)`).
     4. Run mandatory keyframe-first strict QA: `python3 scripts/build_video.py config/<episode>.json --keyframes-only` (strict QA is ON by default). Confirm `0 blockers` in `build/<episode_id>/qa_report.json` (`fonts_loaded: true`, `deterministic_render: true`, `0` safe-zone/overflow blockers) and visually inspect EVERY PNG in `build/<episode_id>/keyframes/` (`kf_00_first_frame.png`, `kf_hook_02_1s.png`, `kf_hook_03_2s.png`, `kf_safezone_check.png`, `kf_phone_sheet.png`) via `view_file`.
     5. Run full parallel render: `python3 scripts/build_video.py config/<episode>.json --skip-audio --workers 4` (SHA-256 cache guard automatically rebuilds audio if narration/config changed).
     6. Report exact output paths (`output/<id>.mp4`, `output/<id>_no_bgm.mp4`, `output/<id>_qa_report.json`, `output/<id>_viral_hypothesis.json`, and all keyframe PNGs) back to the orchestrator for **Gate B Final Video Review**.

### Phase 2: Channel Knowledge Check, Trend Research & Owner Topic Selection
1. If `analytics/channel_knowledge.json` exists in the workspace, run `python3 scripts/analytics_feedback.py analytics/channel_knowledge.json --brief` and pass the learning brief to Subagent 1 & Subagent 2.
2. If the user provides a reference video URL, delegate to the `browser` subagent first (or in parallel) to inspect its style, pacing, and layout.
3. Invoke **`tiktok_trend_researcher`** (`invoke_subagent`). Update progress to **5%**. Wait for its **5 ranked viral topic briefs**.
4. Present all **5 topics** to the owner in a concise summary + **one `ask_question` call** with 5 selectable options (`#1` prefixed `(Recommended)`), showing topic title, format & flexible duration band, share/save trigger, and visual preset.

### Phase 3: Planner ⇄ Reviewer Blueprint Approval Loop (Gate A)
1. Update progress to **12%** and invoke **`tiktok_planner`** with the owner's selected topic + channel knowledge brief. Wait for the full blueprint (≥5 scored hooks, flexible duration, Retention Timeline, storyboard, `viral_hypothesis`).
2. Update progress to **22%** and invoke **`tiktok_viral_reviewer`** in **Gate A (Pre-Production Blueprint Audit)** mode.
3. **Loop while `VERDICT: REVISE` (up to 3 rounds):** relay exact comments to `tiktok_planner` via `send_message`, then return revised blueprint to `tiktok_viral_reviewer`.
4. Once `VERDICT: APPROVED`, lock the blueprint and proceed to Phase 4.

### Phase 4: Production Execution by Subagent 4
1. Update progress to **30%** and invoke **`tiktok_video_producer`** with the **APPROVED blueprint**, target workspace, and instruction to load all bundled `scripts/*`, `assets/*`, and `references/*`.
2. Wait for **`tiktok_video_producer`** to finish `--keyframes-only`, full render, `ffprobe`, `loudnorm`, and `qa_report.json`.

### Phase 5: Post-Render Final Video Review (Gate B) & Final Delivery
1. Update progress to **95%** and send the rendered artifacts (`output/<id>_qa_report.json`, `kf_00_first_frame.png`, `kf_hook_02_1s.png`, `kf_hook_03_2s.png`, `kf_phone_sheet.png`, `kf_safezone_check.png`, and `output/<id>.mp4` metadata) to **`tiktok_viral_reviewer`** via `send_message` for **Gate B (Post-Render Final Video Review)**.
2. **If `FINAL_VERDICT: REVISE` (up to 2 rounds):** forward the concrete post-render fixes to `tiktok_video_producer` via `send_message` to re-render, then re-verify with `tiktok_viral_reviewer`.
3. Once **`FINAL_VERDICT: APPROVED`**, copy verified keyframes into the conversation's artifact directory, write `walkthrough.md` (`UserFacing: true`, `RequestFeedback: false`), deliver direct links to `output/<id>.mp4`, `output/<id>_no_bgm.mp4`, `output/<id>_qa_report.json`, and `output/<id>_viral_hypothesis.json`, and remind the owner they can feed back 24h/72h/7d TikTok Analytics into `scripts/analytics_feedback.py` to make the next video smarter.

### Phase 6: Post-Publish TikTok Analytics Feedback (Whenever Owner Provides Metrics)
Whenever the owner shares post-publish TikTok stats (CSV, JSON, or screenshots at 24h / 72h / 7d), run `scripts/analytics_feedback.py analytics/channel_knowledge.json --record ...` (or `--import-csv ...`), review the median-based diagnosis, and summarize the updated channel lessons for the next episode.