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

1. **Offline Full-Charset Fonts:** `scripts/setup_env.sh` downloads Google Fonts (`Baloo 2` 700/800 and `Be Vietnam Pro` 600–900) using `User-Agent: Mozilla/5.0` so Google serves full-charset `.ttf` files containing every Vietnamese glyph (`ắ`, `ặ`, `ề`, `ữ`, `ộ`, `ử`). Modern Chrome UAs split fonts into multiple `unicode-range` `.woff2` chunks that break simple single-file downloads.
2. **Prevent Stroke-Eaten Diacritics:** Always apply `paint-order: stroke fill;` alongside `-webkit-text-stroke: 17px #151413;` on `.sub-word`. Without `paint-order: stroke fill`, thick black strokes expand inward and swallow Vietnamese accent marks.
3. **Wait for Fonts Before Capture:** Every Playwright page MUST run `page.evaluate("() => document.fonts.ready")` before rendering frame 0.

---

## 3. Pacing, Script Length & TTS Alignment

- **Target Duration (`60–75s` snappy TikTok explainer):**
  - Vietnamese narration (~275–305 syllables across 6–8 scenes) with `vi-VN-NamMinhNeural` (young male) or `vi-VN-HoaiMyNeural` (young female) at `rate: "+9%"`, `pitch: "+1Hz"`, `scene_pause_sec: 0.24`, `tail_pad_sec: 0.65` reliably lands at **~68–73 seconds**.
  - English narration (~165–195 words) with `en-US-AndrewNeural` or `en-US-EmmaNeural` at `rate: "+6%"` lands in the same `60–75s` sweet spot.
- **WordBoundary Alignment:** `scripts/tts_generator.py` requests `boundary="WordBoundary"`, trims leading/trailing silence with FFmpeg `silenceremove`, and rescales timestamps to the trimmed WAV duration (with automatic syllable-weighted fallback if a voice omits word boundaries).
- **2–4 Word Subtitle Chunks:** Group words respecting punctuation pauses (`, . ; : ! ? —`) and avoid 1-word orphans so viewers read effortlessly without visual flicker.

---

## 4. Mandatory Keyframe-First Visual QA Workflow

Rendering 2,000+ high-detail SVG frames takes ~2.5–4 minutes. **NEVER render the full video blindly!** Always run a 2-pass build:

1. **Pass 1 — Audio + Keyframes Only (~15 seconds):**
   ```bash
   python3 scripts/build_video.py config/<episode>.json --keyframes-only
   ```
   - Verify total duration printed by `tts_generator.py` is inside target range (`60–75s`). Adjust `audio.rate` if needed before rendering frames.
   - Review all automated craft checks printed by `render_frames.py`:
     - **`first_frame_empty`** (`kf_00_first_frame.png` at `t = 0.05s` must have a strong visual subject for the TikTok feed thumbnail)
     - **`line_unread`** (every callout pill should hold at least `0.5s + 0.3s × words`)
     - **`dead_stretch`** (no scene may stay static across `>= 2.0s` — `SSIM > 0.9985` triggers a warning)
     - **`non_deterministic`** (`mid_t -> 0.0s -> mid_t` must be byte-identical so parallel render workers never jump at segment seams)
   - Visually inspect EVERY PNG in `build/keyframes/` (including `kf_safezone_check.png` and the **360px mobile contact sheet** `kf_phone_sheet.png`) using `view_file`.
   - Check specifically for:
     - Runtime JS errors / missing exports in `svg_assets.js`
     - Legibility at real phone width (`360px` in `kf_phone_sheet.png`) and zero overlapping pills, hands, macro lenses, or CTA cards
     - Background edges showing during wide zooms (`0.88x`) or pans
     - Crisp Vietnamese diacritics and zero overlap with red dashed TikTok safe-zone margins
2. **Pass 2 — Full Parallel Render & Automated Spec Verification:**
   ```bash
   python3 scripts/build_video.py config/<episode>.json --skip-audio --workers 4
   ```
   - Automatically encodes 1080×1920@30fps H.264 (`crf 17`, `yuv420p`), muxes both `output/<id>.mp4` (Full) and `output/<id>_no_bgm.mp4` (Voice + SFX), and runs `ffprobe` + `volumedetect` assertions.
   - Expected checks: `1080x1920`, `30/1 fps`, `h264 yuv420p`, `aac 48000 Hz stereo`, `mean_volume` around `-15` to `-18 dB`, `max_volume <= -0.2 dB` (zero clipping).

---

## 5. Common Pitfalls & Fixes

| Pitfall | Cause | Fix |
|---|---|---|
| `TypeError: A.<helper> is not a function` | Helper drawn inside `engine.js` wasn't exported in `svg_assets.js` return object. | Always export every helper used outside `svg_assets.js` and run `--keyframes-only` first to catch instantly. |
| Blank borders on camera zoom-out / tilt | Background rect sized only `0..1080` × `0..1920`. | Extend sky/railing/floor elements to `-500..1600` × `-500..2400`. |
| Ugly sticker-like bite/cutout mark | Overlaying a solid circle over a sunburst/gradient background. | Sculpt the cutout directly into the subject's SVG `<path>` outline. |
| CTA card hides the payoff subject | Positioning CTA card near middle/lower canvas (`y=1100`). | Place `#cta-card` in open upper sky (`top: 525px`) below the payoff pill (`y=335px`). |
| Full render exceeds 240s notification timeout | Rich multi-layer SVGs take ~250s for ~2,150 frames across 4 workers. | Normal for high-detail art — check the task log once; do not kill a progressing render. |
