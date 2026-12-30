---
name: tiktok-2d-explainer-video
description: 'Creates complete, ready-to-upload 9:16 vertical (1080x1920 @ 30fps) 2D animated vector explainer videos for TikTok, Reels, or Shorts from any topic or reference video link. Presents 3 concise creative proposals in a single step, then orchestrates a 3-subagent production pipeline: (1) Planner subagent designs the TikTok script & visual plan, (2) Viral TikTok Expert Reviewer subagent audits factual accuracy & viral retention in an iterative feedback loop until APPROVED, and (3) Video Producer subagent builds the high-detail 2D SVG animation with dynamic camera motion, AI voiceover + karaoke safe-zone subtitles, copyright-free SFX/BGM, keyframe QA, and dual MP4 deliverables (full + no-BGM). Use whenever the user asks to create a TikTok/Reels/Shorts 2D animated educational video, recreate a Facebook or TikTok explainer style (such as Fong Biet Tuot), or build a reusable 2D explainer video pipeline.'
---
# TikTok 2D Vector Explainer Video Generator (3-Subagent Pipeline)

End-to-end multi-agent production runbook for generating studio-grade vertical **9:16 (1080×1920 @ 30fps)** 2D vector animated explainer MP4 videos ready for TikTok, Reels, or Shorts.

## Interaction & Orchestration Contract
- **No multi-round user interview** and **no manual plan-approval gate**.
- **Step 1 (User Selection):** Present **3 concise, complete creative proposals** in one `ask_question` call (strongest first as `(Recommended)`).
- **Step 2 (3-Subagent Automated Pipeline):** Immediately after the user picks one proposal, orchestrate 3 specialized subagents via `define_subagent`, `invoke_subagent`, and `send_message`:
  1. **`tiktok_planner` (Subagent 1 — TikTok Planner):** Crafts the complete original script, viral hook, scene breakdown, callout pills, 4-layer 2D visual design, and dynamic camera choreography.
  2. **`tiktok_viral_reviewer` (Subagent 2 — TikTok Viral & Fact-Check Expert):** Reviews Subagent 1's plan for factual/scientific accuracy AND TikTok viral retention (scroll-stopping 0–3s hook, pacing, pattern interrupts, clarity, comment/loop payoff, safe zones). If it returns `VERDICT: REVISE` with comments, relay those comments to Subagent 1 via `send_message` to revise, then send the revised plan back to Subagent 2 via `send_message` until `VERDICT: APPROVED` (max 3 revision rounds).
  3. **`tiktok_video_producer` (Subagent 3 — 2D Video Producer):** Once Subagent 2 outputs `VERDICT: APPROVED`, hand the approved blueprint to Subagent 3 (`enable_write_tools: true`) to bootstrap the workspace, generate TTS/SFX/BGM, author high-detail 2D SVG art + dynamic camera engine, run keyframe-first visual QA, render both MP4s (`full` + `_no_bgm.mp4`), and verify specs.

## Mandatory Video Progress Display (`0% → 100%`)
Always display clear completion percentage updates to the user (in your visible status updates and `update_focus`) at every stage of the pipeline, and surface live frame-render percentages printed by `render_frames.py` / `build_video.py`:

| Milestone | Completion `%` | What happened / is running |
|---|---:|---|
| Proposal selected → `tiktok_planner` launched | **10%** | User picked 1 of 3 proposals; Subagent 1 drafting script & visual blueprint |
| `tiktok_planner` done → `tiktok_viral_reviewer` auditing | **20%** | Subagent 2 fact-checking & scoring viral retention (revisions stay in `20%–28%`) |
| `VERDICT: APPROVED` → `tiktok_video_producer` launched | **30%** | Approved blueprint handed to Subagent 3; workspace & fonts ready |
| AI voiceover + SFX/BGM mastered (`-14 LUFS`) | **45%** | `tts_generator.py` (`WordBoundary`) & `audio_mixer.py` complete |
| 2D SVG art + dynamic camera built & keyframe QA passed | **55%** | `--keyframes-only` visual inspection & safe-zone QA complete |
| Parallel 30fps frame rendering (`render_frames.py`) | **55% → 95%** | Live cross-worker `[PROGRESS XX.X%]` & ETA logged every ~5% |
| Final MP4 muxing, `ffprobe`/`volumedetect` & walkthrough | **100%** | Both `full` and `_no_bgm.mp4` verified and delivered |

## Bundled Skill Resources
Load via `get_skill_resources` as needed (and pass paths/contents to Subagent 3):
- **Pipeline scripts:** `scripts/setup_env.sh`, `scripts/tts_generator.py`, `scripts/audio_mixer.py`, `scripts/render_frames.py`, `scripts/build_video.py`
- **Starter assets:** `assets/base_styles.css`, `assets/style_presets.css`, `assets/svg_fx_defs.xml`, `assets/camera_kit.js`, `assets/episode_template.json`
- **Production references:** `references/visual_craft_and_camera.md`, `references/shot_recipes.md`, `references/verification_and_pitfalls.md`

---

## Step-by-Step Orchestration Workflow

### Phase 1: Quick Reference Check (If URL Given) & 3 Concise Proposals
1. If the user provides a reference video URL (Facebook, TikTok, YouTube Shorts), delegate to the `browser` subagent first to inspect its visual style, pacing, layout, and structure.
2. Call `ask_question` ONCE with **3 concise, self-contained proposals** tailored to the topic. Each option bundles:
   - **Story premise & character hook** (a relatable everyday character/situation & micro-conflict that naturally leads into the explanation — e.g. *"Sáng mùng 1 Tết, chậu đào nhà hàng xóm nở rực cả sân còn cây nhà mình trơ trụi..."* — never a dry textbook listicle) + key beats (100% original script)
   - **2D visual world & style preset** (`theme-storybook`, `theme-pop`, `theme-cosmos`, or `theme-sketch` from `assets/style_presets.css` + expressive cartoon character reactions + shot recipes from `references/shot_recipes.md` + dynamic camera)
   - **Duration, voiceover & audio** (default `65–75s`, Vietnamese `vi-VN-HoaiMyNeural` at `+6%` / `+0Hz` for natural native phrasing or `vi-VN-NamMinhNeural`, karaoke safe-zone subtitles with compound-word preservation, procedural SFX including `pop`, `whoosh`, `snip`, `sparkle`, `ding`, `wave`, `wind`, `thunder`, `rain`, dual MP4s full + `_no_bgm.mp4`)
3. Immediately proceed to Phase 2 upon selection.

### Phase 2: Define the 3 Specialized Subagents
Call `define_subagent` for any of these three subagents not yet defined in the conversation:

1. **`tiktok_planner`** (`enable_write_tools: false`):
   - **Description:** Creative story-driven planner specializing in viral TikTok 2D narrative explainer scripts, expressive character setups, and dynamic camera storyboards.
   - **System Prompt Requirements:** Produce a structured, complete production plan built around a **3-Act Micro-Story Arc** (NEVER a dry bullet-point tutorial):
     - **Act 1 — Relatable Story Hook (`0–8s`, Scene 1):** Open immediately on a concrete, humorous/relatable human situation and character conflict (e.g., protagonist staring at their bare peach tree on Mùng 1 morning while the neighbor's tree blooms across the fence), then bridge naturally into the secret/solution (*"Hóa ra chú hàng xóm chỉ dùng đúng 4 mẹo này từ 2 tháng trước!"*).
     - **Act 2 — Guided Discovery & Steps (Middle Scenes):** Rewind/flashback or follow the protagonist step by step through the core science/how-to beats, keeping the character's reactions, mistakes vs. fixes, and persistent world anchored throughout.
     - **Act 3 — Story Callback Payoff & CTA (Final Scene):** **Close the exact story loop opened in Scene 1** (e.g., next Tết morning the roles flip and the neighbor stares in awe at your blooming tree!) before delivering a natural comment CTA in the clear upper sky.
     Include: (a) episode metadata (target duration `65–75s`, ~270–310 Vietnamese syllables or ~170–195 English words, voice, BPM/SFX mood, chosen `style_preset` from `assets/style_presets.css`), (b) 6–8 scene table picking varied recipes from `references/shot_recipes.md` with exact verbatim `narration`, `keywords` for voice-locked motion beats, `step_badge`, 2–4 word `callout_pills` (`x: 260..800`, `y: 335..930`), `sfx` triggers, detailed 4-layer 2D SVG visual specs (including expressive 2D character poses/emotions + cutaway/macro/pop-up), and multi-keyframe camera motion (`0.88x–1.66x` zoom/pan/tilt), and (c) TikTok loop/comment CTA. When given reviewer feedback, revise all flagged points explicitly and return the full updated plan.

2. **`tiktok_viral_reviewer`** (`enable_write_tools: false`):
   - **Description:** Senior TikTok growth strategist, story editor, and fact-checker who audits video plans for factual accuracy, narrative story arc, hook strength, retention pacing, and viral appeal.
   - **System Prompt Requirements:** Evaluate the planner's blueprint strictly on:
     - **Story Arc & Relatable Character (MANDATORY GATE):** Does the script open with a vivid, relatable everyday story/character conflict (not a generic "4 tips" intro), carry that narrative thread into the explanation, and deliver a **story callback payoff** at the end that resolves Scene 1's conflict? If it reads like a dry how-to listicle with no storyline or callback, you MUST return **`VERDICT: REVISE`**.
     - **Accuracy:** Every scientific, historical, or practical claim is accurate, non-misleading, and clearly explained.
     - **0–3s Hook & Curiosity Gap:** Opens immediately with emotional/visual contrast in the first 3 seconds (zero slow intros).
     - **Retention & Pacing:** Visual/idea pattern interrupt every 6–10s, punchy spoken phrasing (sounds natural read aloud), clear visual metaphors, right syllable budget for target duration.
     - **Payoff & Engagement:** Satisfying story climax + natural comment trigger or loopable ending.
     - **TikTok Safe-Zone Readiness:** Concise pills, no cluttered screen, CTA placed in clear upper sky.
     Always end your review with an explicit line: either **`VERDICT: APPROVED`** (if all criteria pass at high quality) OR **`VERDICT: REVISE`** followed by a concise numbered list of concrete fixes for `tiktok_planner`.

3. **`tiktok_video_producer`** (`enable_write_tools: true`):
   - **Description:** 2D animation & media pipeline engineer who builds, visually QAs, and renders approved TikTok explainer video blueprints into verified 1080x1920@30fps MP4 deliverables.
   - **System Prompt Requirements:** Execute strictly from the approved plan and the `tiktok-2d-explainer-video` skill resources (`scripts/*`, `assets/*`, `references/visual_craft_and_camera.md`, `references/shot_recipes.md`, `references/verification_and_pitfalls.md`):
     1. Bootstrap workspace (copying `assets/style_presets.css` alongside `base_styles.css` & `camera_kit.js`) & run `scripts/setup_env.sh`.
     2. Write `config/<episode>.json` matching the approved script/pills/`keywords`/SFX verbatim.
     3. Author `renderer/index.html` (setting `<body class="theme-...">` and pasting `assets/svg_fx_defs.xml` into `<defs>`), `renderer/svg_assets.js` (**6-Layer Studio Illustration Craft**: variable-weight `#1D1B1A` outer contours + `2px` tinted inner lines, 3-tone cel shading + rim lighting, layered hair/wardrobe/radial blush, environmental storytelling micro-props, `#shadow-hero`/`#glow-soft`/`#bg-dof-blur`/`#storybook-grain` filters, `-500..1600` × `-500..2400` overdraw), and `renderer/engine.js` (deterministic `window.renderAt(t)`, `CameraKit.evalCamera`, `CameraKit.keywordProgress` for voice-locked beats).
     4. Run mandatory keyframe-first QA: `python3 scripts/build_video.py config/<episode>.json --keyframes-only`. Verify `0 craft warnings` (`first_frame_empty`, `line_unread`, `dead_stretch`, `non_deterministic`) and inspect EVERY PNG in `build/keyframes/` (including `kf_00_first_frame.png`, `kf_safezone_check.png`, and `kf_phone_sheet.png`) via `view_file`; fix any primitive shapes, overlaps, or diacritic glitches until 10/10.
     5. Run full 4-worker render & auto-verification: `python3 scripts/build_video.py config/<episode>.json --skip-audio --workers 4`.
     6. Report exact output MP4 paths, `ffprobe`/`volumedetect` verification metrics, and keyframe paths back to the orchestrator.

### Phase 3: Planner ⇄ Reviewer Iterative Approval Loop
1. Invoke **`tiktok_planner`** (`invoke_subagent`) with the user's chosen proposal, topic, and any reference video findings. Wait for its complete plan.
2. Invoke **`tiktok_viral_reviewer`** (`invoke_subagent`) with Subagent 1's full plan. Wait for its verdict.
3. **Loop while `VERDICT: REVISE` (up to 3 revision cycles):**
   - Forward Subagent 2's exact comments to the existing **`tiktok_planner`** via `send_message` and wait for the revised plan.
   - Forward the revised plan to the existing **`tiktok_viral_reviewer`** via `send_message` and wait for the new verdict.
   - Give the user a 1-sentence progress update per round so they can follow the collaboration live.
4. Once Subagent 2 returns **`VERDICT: APPROVED`**, lock the approved plan and proceed immediately to Phase 4.

### Phase 4: Production Execution by Subagent 3 & Final Delivery
1. Invoke **`tiktok_video_producer`** (`invoke_subagent`) with:
   - The final **APPROVED plan** verbatim,
   - The target workspace directory (e.g., `/home/antigravity/tiktok-<topic>-video/`),
   - Instruction to call `lookup_skill("tiktok-2d-explainer-video")` and `get_skill_resources` for all bundled `scripts/*`, `assets/*`, and `references/*` files before building.
2. Wait for **`tiktok_video_producer`** to finish rendering, visual QA, and `ffprobe`/`volumedetect` checks.
3. Copy the verified keyframes into the conversation's artifact directory, write/update a concise `walkthrough.md` artifact (`UserFacing: true`, `RequestFeedback: false`) summarizing the Planner→Reviewer→Producer outcome with the preview carousel, and deliver direct links to both MP4 files (`full` and `_no_bgm.mp4`).