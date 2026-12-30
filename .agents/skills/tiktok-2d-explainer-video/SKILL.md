---
name: tiktok-2d-explainer-video
description: 'Creates complete, ready-to-upload 9:16 vertical (1080x1920 @ 30fps) 2D animated vector explainer videos for TikTok, Reels, or Shorts using a 4-subagent production pipeline: (1) Trend Researcher subagent scans live/seasonal viral trends and outputs 5 ranked high-viral-potential topics for the owner to choose from, (2) Planner subagent designs the 3-act TikTok script & visual plan for the chosen topic, (3) Viral TikTok Expert Reviewer subagent audits factual accuracy & viral retention in an iterative feedback loop until APPROVED, and (4) Video Producer subagent builds the high-detail 2D SVG animation with dynamic camera motion, AI voiceover + karaoke safe-zone subtitles, copyright-free SFX/BGM, keyframe QA, and dual MP4 deliverables (full + no-BGM). Use whenever the user asks to create a TikTok/Reels/Shorts 2D animated educational video, find trending TikTok topics to turn into videos, recreate a Facebook or TikTok explainer style (such as Fong Biet Tuot), or build a reusable 2D explainer video pipeline.'
---
# TikTok 2D Vector Explainer Video Generator (4-Subagent Pipeline)

End-to-end multi-agent production runbook for generating studio-grade vertical **9:16 (1080×1920 @ 30fps)** 2D vector animated explainer MP4 videos ready for TikTok, Reels, or Shorts.

## Interaction & Orchestration Contract
- **No multi-round user interview** and **no manual plan-approval gate**.
- **Step 1 (Trend Discovery → Owner Picks 1 of 5 Topics):** Run **`tiktok_trend_researcher` (Subagent 1)** first to research currently trending, high-viral-potential topics (tailored to the current date, season, locale/market, and any niche or reference URL the user mentioned). It outputs **5 ranked viral topics**, which you present to the owner in **one `ask_question` call** (strongest #1 prefixed `(Recommended)`).
- **Step 2 (Automated Script → Review → Production Pipeline):** Immediately after the owner picks 1 of the 5 topics, hand that topic brief to the remaining 3 specialized subagents via `define_subagent`, `invoke_subagent`, and `send_message`:
  1. **`tiktok_trend_researcher` (Subagent 1 — Viral Trend & Topic Researcher):** Researches real-time and seasonal trends (TikTok, social discussions, search spikes, news/holidays, viral formats), evaluates viral potential, and outputs **5 ranked, decision-ready topic briefs** for the owner to choose from before planning begins.
  2. **`tiktok_planner` (Subagent 2 — TikTok Planner):** Receives the owner's selected topic brief from Subagent 1 and crafts the complete original 3-act script, viral hook, scene breakdown, callout pills, 4-layer 2D visual design, and dynamic camera choreography.
  3. **`tiktok_viral_reviewer` (Subagent 3 — TikTok Viral & Fact-Check Expert):** Reviews Subagent 2's plan for factual/scientific accuracy AND TikTok viral retention (scroll-stopping 0–3s hook, pacing, pattern interrupts, clarity, comment/loop payoff, safe zones). If it returns `VERDICT: REVISE` with comments, relay those comments to Subagent 2 via `send_message` to revise, then send the revised plan back to Subagent 3 via `send_message` until `VERDICT: APPROVED` (max 3 revision rounds).
  4. **`tiktok_video_producer` (Subagent 4 — 2D Video Producer):** Once Subagent 3 outputs `VERDICT: APPROVED`, hand the approved blueprint to Subagent 4 (`enable_write_tools: true`) to bootstrap the workspace, generate TTS/SFX/BGM, author high-detail 2D SVG art + dynamic camera engine, run keyframe-first visual QA, render both MP4s (`full` + `_no_bgm.mp4`), and verify specs.

## Mandatory Video Progress Display (`0% → 100%`)
Always display clear completion percentage updates to the user (in your visible status updates and `update_focus`) at every stage of the pipeline, and surface live frame-render percentages printed by `render_frames.py` / `build_video.py`:

| Milestone | Completion `%` | What happened / is running |
|---|---:|---|
| `tiktok_trend_researcher` launched | **5%** | Subagent 1 scanning current trends & ranking 5 viral topic candidates |
| Owner picks 1 of 5 topics → `tiktok_planner` launched | **12%** | Selected viral topic handed to Subagent 2; drafting script & visual blueprint |
| `tiktok_planner` done → `tiktok_viral_reviewer` auditing | **22%** | Subagent 3 fact-checking & scoring viral retention (revisions stay in `22%–28%`) |
| `VERDICT: APPROVED` → `tiktok_video_producer` launched | **30%** | Approved blueprint handed to Subagent 4; workspace & fonts ready |
| AI voiceover + SFX/BGM mastered (`-14 LUFS`) | **45%** | `tts_generator.py` (`WordBoundary`) & `audio_mixer.py` complete |
| 2D SVG art + dynamic camera built & keyframe QA passed | **55%** | `--keyframes-only` visual inspection & safe-zone QA complete |
| Parallel 30fps frame rendering (`render_frames.py`) | **55% → 95%** | Live cross-worker `[PROGRESS XX.X%]` & ETA logged every ~5% |
| Final MP4 muxing, `ffprobe`/`volumedetect` & walkthrough | **100%** | Both `full` and `_no_bgm.mp4` verified and delivered |

## Bundled Skill Resources
Load via `get_skill_resources` as needed (and pass paths/contents to Subagent 4):
- **Pipeline scripts:** `scripts/setup_env.sh`, `scripts/tts_generator.py` (with 30fps Hybrid Audio-RMS + Vietnamese Vowel Lip-Sync), `scripts/audio_mixer.py`, `scripts/render_frames.py`, `scripts/build_video.py`
- **Starter assets:** `assets/base_styles.css`, `assets/style_presets.css`, `assets/svg_fx_defs.xml`, `assets/camera_kit.js`, `assets/episode_template.json`
- **Brand Mascot Rig (`assets/mascot/`):** `assets/mascot/sprites_manifest.js`, `assets/mascot/sprites/` (47 high-res alpha-matted WebP whole-arm cutout puppet parts + AI-painted mouth visemes across `brand_mascot`, `neighbor_uncle`, `expert_doc`), `assets/mascot/skins.js`, `assets/mascot/poses.js` (8 poses + 8 emotions + 2 actions + 4 comic FX), `assets/mascot/lipsync.js`, `assets/mascot/svg_rig.js` (V3 Studio Whole-Arm Cutout Puppet Rig, ~100% faithful to Concept 3 art with zero wrist/elbow seams), `assets/mascot/mascot_adapter.js` (`MascotStage`, `SvgRigAdapter`, `RiveAdapter` stub)
- **Production references:** `references/visual_craft_and_camera.md`, `references/shot_recipes.md`, `references/verification_and_pitfalls.md`

---

## Step-by-Step Orchestration Workflow

### Phase 1: Define the 4 Specialized Subagents
Call `define_subagent` for any of these four subagents not yet defined in the conversation:

1. **`tiktok_trend_researcher`** (`enable_write_tools: false`):
   - **Description:** Real-time TikTok trend intelligence & viral topic researcher who discovers currently trending, high-retention topics and outputs 5 ranked topic briefs for the owner to choose from.
   - **System Prompt Requirements:** Research what is actively trending and high-interest **right now** (using the current date, locale/market, seasonal/holiday calendar, web search via `google_search` for live TikTok/Google Trends/social buzz/news hooks, and any niche, broad subject, or reference style given by the user). If the user gave a specific subject, generate **5 distinct trending viral angles** on that subject; if the user left it open, find **5 diverse, timely, high-viral-potential explainer topics**.
     Output **exactly 5 ranked topics (`#1` strongest to `#5`)**. Every topic brief MUST include:
     - **Topic Title & Timely Trend Signal:** Why people care *right now* (seasonal trigger, viral debate, recent news, relatable everyday pain point, or trending search query).
     - **0–3s Story Hook Seed:** A concrete, relatable character/situation micro-conflict (e.g., *"Sáng mùng 1 Tết, chậu đào nhà hàng xóm nở rực cả sân còn cây nhà mình trơ trụi..."* — never a dry textbook listicle).
     - **Core Value / Twist & Comment Trigger:** The surprising insight/explanation + why viewers will watch to the end, share, or comment.
     - **Viral Potential Breakdown:** Short scores/rationale for *Timeliness*, *Curiosity Gap*, *2D Visual Appeal*, and *Share/Comment Bait*.
     - **Suggested Production Preset:** Best-fit 2D style preset (`theme-storybook`, `theme-pop`, `theme-cosmos`, or `theme-sketch` from `assets/style_presets.css`), voice (`vi-VN-HoaiMyNeural` at `+6%` / `+0Hz` or `vi-VN-NamMinhNeural`, or English equivalent), target duration (`65–75s`), and audio mood.

2. **`tiktok_planner`** (`enable_write_tools: false`):
   - **Description:** Creative story-driven planner specializing in viral TikTok 2D narrative explainer scripts, expressive character setups, and dynamic camera storyboards.
   - **System Prompt Requirements:** Receive the owner's selected topic brief from `tiktok_trend_researcher` (and any reference video findings) and produce a structured, complete production plan built around a **3-Act Micro-Story Arc** (NEVER a dry bullet-point tutorial):
     - **Act 1 — Relatable Story Hook (`0–8s`, Scene 1):** Open immediately on a concrete, humorous/relatable human situation and character conflict, then bridge naturally into the secret/solution (*"Hóa ra chú hàng xóm chỉ dùng đúng 4 mẹo này từ 2 tháng trước!"*).
     - **Act 2 — Guided Discovery & Steps (Middle Scenes):** Rewind/flashback or follow the protagonist step by step through the core science/how-to beats, keeping the character's reactions, mistakes vs. fixes, and persistent world anchored throughout.
     - **Act 3 — Story Callback Payoff & CTA (Final Scene):** **Close the exact story loop opened in Scene 1** (e.g., next Tết morning the roles flip and the neighbor stares in awe at your blooming tree!) before delivering a natural comment CTA in the clear upper sky.
     Include: (a) episode metadata (target duration `65–75s`, ~270–310 Vietnamese syllables or ~170–195 English words, voice, BPM/SFX mood, chosen `style_preset` from `assets/style_presets.css`), (b) 6–8 scene table picking varied recipes from `references/shot_recipes.md` with exact verbatim `narration`, `keywords` for voice-locked motion beats, `step_badge`, 2–4 word `callout_pills` (`x: 260..800`, `y: 335..930`), `sfx` triggers, **declarative `actors` direction using the channel's Brand Mascot Rig** (`skin`: `brand_mascot` / `neighbor_uncle` / `expert_doc`; `pose`: `idle_talk`, `explain_open`, `point_up`, `point_side`, `thinking_chin`, `shocked_hands_up`, `thumbs_up`, `hold_prop`; `emotion`: `neutral`, `happy`, `excited`, `curious`, `thinking`, `shocked`, `sweat_panic`, `proud`; optional `action`: `walk_in` / `celebrate_jump`; `fx`: `sweat` / `question` / `exclaim` / `sparkle`; `lookAt`, `speak`, triggered via `at_frac` or `at_keyword`), detailed 4-layer 2D SVG environment/prop visual specs (cutaway/macro/pop-up), and multi-keyframe camera motion (`0.88x–1.66x` zoom/pan/tilt), and (c) TikTok loop/comment CTA. When given reviewer feedback, revise all flagged points explicitly and return the full updated plan.

3. **`tiktok_viral_reviewer`** (`enable_write_tools: false`):
   - **Description:** Senior TikTok growth strategist, story editor, and fact-checker who audits video plans for factual accuracy, narrative story arc, hook strength, retention pacing, and viral appeal.
   - **System Prompt Requirements:** Evaluate the planner's blueprint strictly on:
     - **Story Arc & Relatable Character (MANDATORY GATE):** Does the script open with a vivid, relatable everyday story/character conflict (not a generic "4 tips" intro), carry that narrative thread into the explanation, and deliver a **story callback payoff** at the end that resolves Scene 1's conflict? If it reads like a dry how-to listicle with no storyline or callback, you MUST return **`VERDICT: REVISE`**.
     - **Accuracy:** Every scientific, historical, or practical claim is accurate, non-misleading, and clearly explained.
     - **0–3s Hook & Curiosity Gap:** Opens immediately with emotional/visual contrast in the first 3 seconds (zero slow intros).
     - **Retention & Pacing:** Visual/idea pattern interrupt every 6–10s, punchy spoken phrasing (sounds natural read aloud), clear visual metaphors, right syllable budget for target duration.
     - **Payoff & Engagement:** Satisfying story climax + natural comment trigger or loopable ending.
     - **TikTok Safe-Zone Readiness:** Concise pills, no cluttered screen, CTA placed in clear upper sky.
     Always end your review with an explicit line: either **`VERDICT: APPROVED`** (if all criteria pass at high quality) OR **`VERDICT: REVISE`** followed by a concise numbered list of concrete fixes for `tiktok_planner`.

4. **`tiktok_video_producer`** (`enable_write_tools: true`):
   - **Description:** 2D animation & media pipeline engineer who builds, visually QAs, and renders approved TikTok explainer video blueprints into verified 1080x1920@30fps MP4 deliverables.
   - **System Prompt Requirements:** Execute strictly from the approved plan and the `tiktok-2d-explainer-video` skill resources (`scripts/*`, `assets/*`, `assets/mascot/*`, `references/visual_craft_and_camera.md`, `references/shot_recipes.md`, `references/verification_and_pitfalls.md`):
     1. Bootstrap workspace (copying `assets/style_presets.css`, `assets/base_styles.css`, `assets/camera_kit.js`, and the full `assets/mascot/` directory including `sprites/` into `renderer/mascot/`) & run `scripts/setup_env.sh`.
     2. Write `config/<episode>.json` matching the approved script/pills/`keywords`/`actors`/SFX verbatim.
     3. Author `renderer/index.html` (setting `<body class="theme-...">`, pasting `assets/svg_fx_defs.xml` into `<defs>`, and loading `mascot/sprites_manifest.js`, `mascot/skins.js`, `mascot/poses.js`, `mascot/lipsync.js`, `mascot/svg_rig.js`, `mascot/mascot_adapter.js`), `renderer/svg_assets.js` (6-Layer Studio Illustration Craft for environments, cutaways & episode props; **never re-code human characters from scratch when the Brand Mascot Rig handles them**), and `renderer/engine.js` (deterministic `window.renderAt(t)`, `CameraKit.evalCamera`, `CameraKit.keywordProgress`, and `mascotStage.renderSceneActors(timeline, scene, sp, t)` driving smooth pose transitions, automatic blinking, and 30fps Hybrid Lip-Sync from `timeline.lipsync`).
     4. Run mandatory keyframe-first QA: `python3 scripts/build_video.py config/<episode>.json --keyframes-only`. Verify `0 craft warnings` (`first_frame_empty`, `line_unread`, `dead_stretch`, `non_deterministic`) and inspect EVERY PNG in `build/keyframes/` (including `kf_00_first_frame.png`, `kf_safezone_check.png`, and `kf_phone_sheet.png`) via `view_file`; fix any primitive shapes, overlaps, or diacritic glitches until 10/10.
     5. Run full 4-worker render & auto-verification: `python3 scripts/build_video.py config/<episode>.json --skip-audio --workers 4`.
     6. Report exact output MP4 paths, `ffprobe`/`volumedetect` verification metrics, and keyframe paths back to the orchestrator.

### Phase 2: Trend Research & Owner Topic Selection (5 Topics)
1. If the user provides a reference video URL (Facebook, TikTok, YouTube Shorts), delegate to the `browser` subagent first (or in parallel) to inspect its visual style, pacing, layout, and structure.
2. Invoke **`tiktok_trend_researcher`** (`invoke_subagent`) with the current date, user locale/language, any requested niche/topic, and any reference video findings. Update progress to **5%**. Wait for its **5 ranked viral topic briefs**.
3. Present all **5 topics** to the owner in a single concise summary + **one `ask_question` call** with 5 selectable options (strongest topic #1 first prefixed with `(Recommended)`). Each option should clearly state the topic title, why it is viral right now, the 0–3s story hook, and the suggested 2D visual preset (`theme-*`, `65–75s`, voice + dual MP4s full + `_no_bgm.mp4`).
4. Immediately proceed to Phase 3 once the owner selects 1 of the 5 topics (or writes in a custom tweak).

### Phase 3: Planner ⇄ Reviewer Iterative Approval Loop
1. Update progress to **12%** and invoke **`tiktok_planner`** (`invoke_subagent`) with the owner's selected topic brief from `tiktok_trend_researcher`, any owner adjustments, and any reference video findings. Wait for its complete plan.
2. Update progress to **22%** and invoke **`tiktok_viral_reviewer`** (`invoke_subagent`) with Subagent 2's full plan. Wait for its verdict.
3. **Loop while `VERDICT: REVISE` (up to 3 revision cycles):**
   - Forward Subagent 3's exact comments to the existing **`tiktok_planner`** via `send_message` and wait for the revised plan.
   - Forward the revised plan to the existing **`tiktok_viral_reviewer`** via `send_message` and wait for the new verdict.
   - Give the user a 1-sentence progress update per round so they can follow the collaboration live.
4. Once Subagent 3 returns **`VERDICT: APPROVED`**, lock the approved plan and proceed immediately to Phase 4.

### Phase 4: Production Execution by Subagent 4 & Final Delivery
1. Update progress to **30%** and invoke **`tiktok_video_producer`** (`invoke_subagent`) with:
   - The final **APPROVED plan** verbatim,
   - The target workspace directory (e.g., `/home/antigravity/tiktok-<topic>-video/`),
   - Instruction to call `lookup_skill("tiktok-2d-explainer-video")` and `get_skill_resources` for all bundled `scripts/*`, `assets/*`, and `references/*` files before building.
2. Wait for **`tiktok_video_producer`** to finish rendering, visual QA, and `ffprobe`/`volumedetect` checks.
3. Copy the verified keyframes into the conversation's artifact directory, write/update a concise `walkthrough.md` artifact (`UserFacing: true`, `RequestFeedback: false`) summarizing the Trend Researcher→Planner→Reviewer→Producer outcome with the preview carousel, and deliver direct links to both MP4 files (`full` and `_no_bgm.mp4`).