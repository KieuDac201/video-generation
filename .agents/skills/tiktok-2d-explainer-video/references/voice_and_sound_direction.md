# Voice Acting & Purposeful Sound Design (`creative_director` & `video_producer`)

## 1. Segment-Level Voice Direction
Plan voice delivery for each scene instead of using one flat monotone read:
- `voice_personality`: e.g., warm curious storyteller (`vi-VN-HoaiMyNeural`) or punchy witty explainer (`vi-VN-NamMinhNeural`).
- `speaking_speed`: base rate (`+4%` to `+10%`) tailored to complexity and target duration.
- `emotional_tone`: curious, intrigued, calm explanatory, surprised, deadpan, celebratory.
- `emphasis_words`: exact words to highlight visually (`keywords`) and vocally.
- `strategic_pauses` & `breath_points`: use punctuation (`,`, `...`, `—`, `:`, `!`) or scene breaks (`scene_pause_sec`) to create natural breathing room and dramatic tension before a reveal.
- `energy_level` & `reveal_emphasis`: lift energy at hook and Aha Moment, calm slightly during core explanation so comprehension stays effortless.

### TTS Engine Honesty Rule (`edge-tts` / `scripts/tts_generator.py`)
Do **NOT** assume unsupported SSML/prosody tags exist in `edge-tts`. Rely only on verified supported controls:
- `voice`, `rate`, `pitch` in `config/<episode>.json`
- Natural Vietnamese punctuation (`,`, `.`, `...`, `!`, `?`) for pauses and inflection
- Splitting a scene into two shorter scenes with custom `scene_pause_sec` when a sharp silent beat (`0.25–0.40s`) is required before a twist.

---

## 2. Purposeful Sound Design (`scripts/audio_mixer.py`)
- **Action-Synced SFX:** Every SFX must match a specific visual event (door open, piston stroke, scale drop, reveal spark).
- **Anti-Spam Rule:** NEVER spam `whoosh`, `pop`, or `sparkle` on every text box or transition. Fewer, well-timed SFX hit much harder.
- **Strategic Silence:** Drop BGM or leave a clean `0.2–0.35s` silent beat right before the Aha Moment or twist.
- **Vocal Intelligibility First:** BGM ducks automatically beneath narration (`bgm_volume_db` around `-18` to `-21 dB`, mastered to `-14 LUFS`, True Peak `<= -1.0 dBTP`).
- **Rights Compliance:** Use only procedurally synthesized or properly licensed/copyright-free audio (and always ship `*_no_bgm.mp4` for native TikTok trending audio).
