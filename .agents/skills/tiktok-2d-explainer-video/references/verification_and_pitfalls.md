# Verification, TikTok Safe Zones & Hard-Won Pitfalls

Consult this checklist during script design, visual QA, and final export verification.

---

## 1. TikTok Safe-Zone Layout Math (`1080 × 1920`)

Never place text, pills, or vital focal elements inside TikTok's UI overlay danger zones:
- **Top bar danger zone (`y = 0..195px`):** Keep step badges at `y = 215px` and pop-up cards starting at `y >= 275px`.
- **Right action icons (`x = 935..1080px`, `y = 820..1520px`):** Keep all callout pill centers within `x = 260..800px` and keep `#subtitle-layer` centered at `width: 780px` (`150px` clear margin on both sides).
- **Bottom caption & nav (`y = 1510..1920px`, bottom ~21%):** Anchor burned-in karaoke subtitles at **`y = 70%` (`1344px`)** so even 2-line chunks end safely above `y = 1480px`.
- **Outro CTA card placement:** Put `#cta-card` in the **open upper sky (`top: 525px`)** right below the top payoff pill (`y = 335px`). Never place it at `y ≈ 1100px`, where it will obscure the main hero subject.

---

## 2. Vietnamese Fonts, Diacritics & Subtitle Rendering

1. **Offline Full-Charset Fonts & Fixed Relative Paths:** `scripts/setup_env.sh` downloads Google Fonts (`Baloo 2` 700/800 and `Be Vietnam Pro` 600–900) using `User-Agent: Mozilla/5.0` so Google serves full-charset `.ttf` files containing every Vietnamese glyph (`ắ`, `ặ`, `ề`, `ữ`, `ộ`, `ử`). Because `fonts.css` lives inside `renderer/fonts/`, its `@font-face` rules MUST use `src: url('./<file>.ttf')` (NEVER `url('fonts/...')`).
2. **Prevent Stroke-Eaten Diacritics:** Always apply `paint-order: stroke fill;` alongside `-webkit-text-stroke: 17px #151413;` on `.sub-word`. Without `paint-order: stroke fill`, thick black strokes expand inward and swallow Vietnamese accent marks.
3. **Verify Actual Font Loading (Blocker):** Waiting on `document.fonts.ready` alone is not enough. `render_frames.py` actively checks `document.fonts.check('700 36px "Baloo 2"', 'Tiếng Việt ắặềữộử')` and fails `--strict-qa` with `missing_font` if any required font fails to load.

---

## 3. Flexible Value-First Pacing, Script Length & TTS Alignment

- **Shortest Duration That Delivers Full Value (NO rigid 65–75s target):**
  - Surprising fact: **15–25s** (~65–110 Vietnamese syllables)
  - Myth busting: **20–35s** (~85–155 syllables)
  - Everyday phenomenon: **20–40s** (~85–175 syllables)
  - How devices work (cutaway): **30–50s** (~130–220 syllables)
  - Deep science: **45–75s** (~195–320 syllables)
  - Multi-beat story: **60–90s** (~255–380 syllables)
- **WordBoundary Alignment:** `scripts/tts_generator.py` requests `boundary="WordBoundary"`, trims leading/trailing silence with FFmpeg `silenceremove`, and rescales timestamps to the trimmed WAV duration (with automatic syllable-weighted fallback if a voice omits word boundaries).
- **2–4 Word Subtitle Chunks:** Group words respecting punctuation pauses (`, . ; : ! ? —`) and avoid 1-word orphans so viewers read effortlessly without visual flicker.

---

## 4. Mandatory Keyframe-First Strict QA & Gate B Final Video Review

Rendering thousands of high-detail SVG frames takes several minutes. **NEVER render the full video blindly!** Always run a 2-pass build + Gate B review:

1. **Pass 1 — Audio + Keyframes Only with `--strict-qa` (ON by default):**
   ```bash
   python3 scripts/build_video.py config/<episode>.json --keyframes-only
   ```
   - All intermediate files are isolated per episode in `build/<episode_id>/` (`timeline.json`, `audio_full.m4a`, `audio_no_bgm.m4a`, `manifest.json`, `qa_report.json`, `keyframes/`).
   - `render_frames.py` classifies checks into **Blockers** (fail build immediately under `--strict-qa`) vs **Warnings** (logged to `qa_report.json`):
     - **Blockers:** `missing_font` (Vietnamese glyphs not loaded), `non_deterministic` (`mid_t -> 0.0s -> mid_t` byte mismatch), `subtitle_overflow` / `safezone_violation` (automated `getBoundingClientRect()` DOM check across sampled frames), and `runtime_page_error`.
     - **Warnings:** `first_frame_empty` (`t = 0.05s` too sparse), `line_unread` (pill hold `< 0.5s + 0.3s × words`), `dead_stretch` (`SSIM > 0.9985` across `>= 2.2s`).
   - Visually inspect EVERY PNG in `build/<episode_id>/keyframes/` — especially `kf_00_first_frame.png`, `kf_hook_02_1s.png`, `kf_hook_03_2s.png` (0–3s visual hook), `kf_safezone_check.png`, and `kf_phone_sheet.png` — using `view_file`.
2. **Pass 2 — Full Parallel Render & Automated `loudnorm` / A/V Sync Verification:**
   ```bash
   python3 scripts/build_video.py config/<episode>.json --skip-audio --workers 4
   ```
   - **SHA-256 Audio Cache Guard:** `--skip-audio` only reuses cached audio if `build/<episode_id>/manifest.json` matches the current SHA-256 hash of narration, voice, rate, pitch, and SFX; otherwise audio is automatically rebuilt.
   - Verifies `1080x1920`, `30/1 fps`, `h264 yuv420p`, `aac 48000 Hz stereo`, A/V duration drift `<= 0.25s`, and actual **Integrated LUFS / True Peak (dBTP) / LRA** via FFmpeg `loudnorm=I=-14:TP=-1.2:LRA=7:print_format=json`, exporting `output/<id>_qa_report.json` and `output/<id>_viral_hypothesis.json`.
3. **Pass 3 — Three-Test Visual Check & Gate B Post-Render Final Video Review:**
   - Verify all 3 phone-first visual checks before Gate B:
     1. **First Frame Test (`kf_00_first_frame.png`):** Compelling enough at `t = 0.05s` to stop a scroll on a phone?
     2. **Mute Test (`kf_hook_02_1s.png`, `kf_hook_03_2s.png`, scene keyframes):** Main narrative & Visual Aha Moment understandable with zero sound?
     3. **Phone Test (`kf_phone_sheet.png`):** Crisp legibility, contrast, and hierarchy when shrunk to mobile size?
   - Hand the **actual rendered MP4s** (`output/<id>.mp4`, `output/<id>_no_bgm.mp4`), `output/<id>_qa_report.json`, `output/<id>_caption.txt`, 0–3s hook frames, `kf_phone_sheet.png`, and `kf_safezone_check.png` to `viral_content_reviewer` for **Gate B** (`FINAL_VERDICT: APPROVED`) before final delivery. If the reviewer environment cannot directly play MP4 video/audio, it MUST state that limitation explicitly and never claim to have watched/heard the full MP4.

---

## 5. Common Pitfalls & Fixes

| Pitfall | Cause | Fix |
|---|---|---|
| `TypeError: A.<helper> is not a function` | Helper drawn inside `engine.js` wasn't exported in `svg_assets.js` return object. | Always export every helper used outside `svg_assets.js` and run `--keyframes-only` first to catch instantly. |
| Blank borders on camera zoom-out / tilt | Background rect sized only `0..1080` × `0..1920`. | Extend sky/railing/floor elements to `-500..1600` × `-500..2400`. |
| Ugly sticker-like bite/cutout mark | Overlaying a solid circle over a sunburst/gradient background. | Sculpt the cutout directly into the subject's SVG `<path>` outline. |
| CTA card hides the payoff subject | Positioning CTA card near middle/lower canvas (`y=1100`). | Place `#cta-card` in open upper sky (`top: 525px`) below the payoff pill (`y=335px`). |
| Full render exceeds 240s notification timeout | Rich multi-layer SVGs take ~250s for ~2,150 frames across 4 workers. | Normal for high-detail art — check the task log once; do not kill a progressing render. |
