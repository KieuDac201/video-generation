#!/usr/bin/env python3
"""
Topic-agnostic Edge Neural TTS voiceover generator + word-accurate TikTok subtitle aligner.
Supports Vietnamese (vi-VN-NamMinhNeural / vi-VN-HoaiMyNeural) and any Edge TTS language.
Captures native WordBoundary timestamps with automatic syllable-weighted fallback.
"""

import asyncio
import json
import math
import re
import struct
import subprocess
import sys
import wave
from pathlib import Path
from typing import Any

import edge_tts

PUNCT_BREAK_CHARS = set(",.;:!?—–")


def get_audio_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return float(out)


def trim_silence_and_convert_wav(src_mp3: Path, dst_wav: Path) -> float:
    cmd = [
        "ffmpeg",
        "-y",
        "-i",
        str(src_mp3),
        "-af",
        "silenceremove=start_periods=1:start_silence=0.04:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_silence=0.06:start_threshold=-45dB,areverse",
        "-ar",
        "48000",
        "-ac",
        "2",
        str(dst_wav),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    dur = get_audio_duration(dst_wav)
    if dur < 0.3:
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(src_mp3), "-ar", "48000", "-ac", "2", str(dst_wav)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        dur = get_audio_duration(dst_wav)
    return dur


def tokenize_words(text: str) -> list[str]:
    return [tok for tok in text.strip().split() if tok]


def estimate_word_timings_from_text(text: str, total_dur: float) -> list[dict[str, Any]]:
    tokens = tokenize_words(text)
    if not tokens:
        return []
    weights: list[float] = []
    for tok in tokens:
        clean = re.sub(r"[^\wÀ-ỹ]", "", tok)
        base = max(1.0, len(clean) ** 0.65)
        pause_bonus = 1.85 if tok[-1] in ".!?" else (1.05 if tok[-1] in ",;:—–" else 0.0)
        weights.append(base + pause_bonus)

    total_w = sum(weights)
    usable_dur = max(0.2, total_dur - 0.06)
    cursor = 0.03
    words: list[dict[str, Any]] = []
    for tok, w in zip(tokens, weights):
        seg_dur = usable_dur * (w / total_w)
        spoken_ratio = 0.72 if tok[-1] in ".!?" else (0.82 if tok[-1] in ",;:—–" else 0.96)
        w_start = cursor
        w_end = cursor + seg_dur * spoken_ratio
        words.append(
            {"text": tok, "start": round(w_start, 4), "end": round(max(w_start + 0.06, w_end), 4)}
        )
        cursor += seg_dur
    return words


def map_boundaries_to_original_tokens(
    narration: str, raw_words: list[dict[str, Any]], actual_dur: float
) -> list[dict[str, Any]]:
    orig_tokens = tokenize_words(narration)
    if not raw_words or len(raw_words) < max(2, int(len(orig_tokens) * 0.6)):
        return estimate_word_timings_from_text(narration, actual_dur)

    first_start = raw_words[0]["start"]
    last_end = raw_words[-1]["end"]
    scale = max(0.1, actual_dur - 0.06) / max(0.1, last_end - first_start)

    norm_raw = []
    for rw in raw_words:
        s = 0.03 + (rw["start"] - first_start) * scale
        e = 0.03 + (rw["end"] - first_start) * scale
        norm_raw.append({"text": rw["text"], "start": s, "end": max(s + 0.05, e)})

    if len(norm_raw) == len(orig_tokens):
        return [
            {"text": tok, "start": round(rw["start"], 4), "end": round(rw["end"], 4)}
            for tok, rw in zip(orig_tokens, norm_raw)
        ]

    aligned: list[dict[str, Any]] = []
    n_orig, n_raw = len(orig_tokens), len(norm_raw)
    for i, tok in enumerate(orig_tokens):
        idx = min(n_raw - 1, int(round(i * (n_raw - 1) / max(1, n_orig - 1))))
        rw = norm_raw[idx]
        aligned.append({"text": tok, "start": round(rw["start"], 4), "end": round(rw["end"], 4)})
    for i in range(1, len(aligned)):
        if aligned[i]["start"] < aligned[i - 1]["start"]:
            aligned[i]["start"] = round(aligned[i - 1]["start"] + 0.05, 4)
        if aligned[i]["end"] <= aligned[i]["start"]:
            aligned[i]["end"] = round(aligned[i]["start"] + 0.08, 4)
    return aligned


def group_words_into_chunks(words: list[dict[str, Any]], max_words: int = 3) -> list[dict[str, Any]]:
    chunks: list[dict[str, Any]] = []
    buf: list[dict[str, Any]] = []

    def flush() -> None:
        nonlocal buf
        if not buf:
            return
        chunks.append(
            {
                "start": buf[0]["start"],
                "end": buf[-1]["end"],
                "words": list(buf),
                "text": " ".join(w["text"] for w in buf),
            }
        )
        buf = []

    for i, w in enumerate(words):
        buf.append(w)
        ends_clause = any(w["text"].endswith(c) for c in PUNCT_BREAK_CHARS)
        remaining_in_clause = 0
        for nxt in words[i + 1 : i + 3]:
            remaining_in_clause += 1
            if any(nxt["text"].endswith(c) for c in PUNCT_BREAK_CHARS):
                break
        if ends_clause:
            flush()
        elif len(buf) >= max_words:
            if remaining_in_clause == 1 and len(buf) == max_words and len(w["text"]) <= 6:
                continue
            flush()
        elif len(buf) == max_words - 1 and i + 2 < len(words):
            nxt = words[i + 1]
            nxt2 = words[i + 2]
            # Avoid leaving a tiny 2-3 char word (like "li" | "ti") split across chunk boundary
            if len(nxt["text"]) <= 3 and len(nxt2["text"]) <= 4 and not any(nxt["text"].endswith(c) for c in PUNCT_BREAK_CHARS):
                continue
    flush()

    for idx in range(len(chunks) - 1):
        gap = chunks[idx + 1]["start"] - chunks[idx]["end"]
        if 0 < gap < 0.25:
            chunks[idx]["end"] = chunks[idx + 1]["start"]
    return chunks


async def synthesize_scene(
    text: str, voice: str, rate: str, pitch: str, mp3_path: Path
) -> list[dict[str, Any]]:
    last_err: Exception | None = None
    for attempt in range(1, 6):
        try:
            comm = edge_tts.Communicate(
                text=text, voice=voice, rate=rate, pitch=pitch, boundary="WordBoundary"
            )
            raw_words: list[dict[str, Any]] = []
            with open(mp3_path, "wb") as f:
                async for chunk in comm.stream():
                    ctype = chunk.get("type")
                    if ctype == "audio":
                        f.write(chunk["data"])
                    elif ctype == "WordBoundary":
                        s = chunk["offset"] / 10_000_000.0
                        d = chunk["duration"] / 10_000_000.0
                        raw_words.append({"text": chunk["text"], "start": s, "end": s + d})
            return raw_words
        except Exception as e:
            last_err = e
            wait_s = 1.2 * attempt
            print(f"      [TTS] Attempt {attempt} failed ({e}), retrying in {wait_s:.1f}s...", flush=True)
            await asyncio.sleep(wait_s)
    raise last_err  # type: ignore[misc]


def concat_scene_wavs(
    scene_wavs: list[Path], pause_sec: float, tail_pad_sec: float, output_wav: Path
) -> None:
    silence_path = output_wav.parent / "_silence_gap.wav"
    tail_path = output_wav.parent / "_silence_tail.wav"
    for p, d in [(silence_path, pause_sec), (tail_path, tail_pad_sec)]:
        subprocess.run(
            ["ffmpeg", "-y", "-f", "lavfi", "-i", f"anullsrc=r=48000:cl=stereo:d={d:.4f}", str(p)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    list_file = output_wav.parent / "_concat_voice.txt"
    lines: list[str] = []
    for i, wav in enumerate(scene_wavs):
        lines.append(f"file '{wav.resolve()}'")
        if i < len(scene_wavs) - 1:
            lines.append(f"file '{silence_path.resolve()}'")
    lines.append(f"file '{tail_path.resolve()}'")
    list_file.write_text("\n".join(lines) + "\n", encoding="utf-8")

    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(list_file),
            "-c:a",
            "pcm_s16le",
            "-ar",
            "48000",
            "-ac",
            "2",
            str(output_wav),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def find_keyword_times(
    local_words: list[dict[str, Any]], keywords: list[str], actual_dur: float
) -> dict[str, dict[str, float]]:
    """Match scene keywords/phrases to exact WordBoundary timestamps for voice-locked animation."""
    if not local_words or not keywords:
        return {}
    clean_tokens = [re.sub(r"[^\wÀ-ỹ]", "", w["text"].lower()) for w in local_words]
    results: dict[str, dict[str, float]] = {}
    for kw in keywords:
        kw_parts = [re.sub(r"[^\wÀ-ỹ]", "", p.lower()) for p in kw.strip().split() if p.strip()]
        if not kw_parts:
            continue
        matched_idx = -1
        for i in range(len(clean_tokens) - len(kw_parts) + 1):
            if all(clean_tokens[i + j] == kw_parts[j] for j in range(len(kw_parts))):
                matched_idx = i
                break
        if matched_idx == -1:
            for i, tok in enumerate(clean_tokens):
                if tok == kw_parts[0]:
                    matched_idx = i
                    break
        if matched_idx != -1:
            t_local = float(local_words[matched_idx]["start"])
            results[kw] = {
                "time_local": round(t_local, 4),
                "frac": round(min(1.0, max(0.0, t_local / max(0.05, actual_dur))), 4),
            }
    return results


VISEME_CODES = ["closed", "mm", "aa", "oo", "ee", "smile_open"]
_VI_TONE_MAP = str.maketrans(
    "àáảãạằắẳẵặầấẩẫậèéẻẽẹềếểễệìíỉĩịòóỏõọồốổỗộờớởỡợùúủũụừứửữựỳýỷỹỵ",
    "aaaaaăăăăăâââââeeeeeêêêêêiiiiioooooôôôôôơơơơơuuuuuưưưưưyyyyy",
)


def classify_vietnamese_viseme(word_text: str, progress_u: float) -> int:
    """Map a spoken Vietnamese/English syllable at progress u (0..1) to VISEME_CODES index."""
    clean = re.sub(r"[^a-zA-ZÀ-ỹ]", "", word_text.lower()).translate(_VI_TONE_MAP)
    if not clean:
        return 0  # closed
    if progress_u < 0.22 and clean[0] in "mbp":
        return 1  # mm
    if progress_u > 0.84 and clean[-1] in "mp":
        return 1  # mm
    if any(ch in clean for ch in "aăâ"):
        return 2  # aa
    if any(ch in clean for ch in "oôơuư"):
        return 3  # oo
    if any(ch in clean for ch in "eêiy"):
        return 4  # ee
    return 2  # aa


def build_hybrid_lipsync(
    wav_path: Path, all_words: list[dict[str, Any]], fps: int = 30
) -> dict[str, Any]:
    """Compute deterministic 30fps hybrid Audio-RMS envelope + Vietnamese vowel visemes from WAV + WordBoundary."""
    rms_per_frame: list[float] = []
    with wave.open(str(wav_path), "rb") as wf:
        sr = wf.getframerate()
        nch = wf.getnchannels()
        sw = wf.getsampwidth()
        total_samples = wf.getnframes()
        samples_per_frame = max(1, int(round(sr / float(fps))))
        n_frames = max(1, int(math.ceil(total_samples / float(samples_per_frame))))

        for _ in range(n_frames):
            raw = wf.readframes(samples_per_frame)
            if not raw:
                rms_per_frame.append(0.0)
                continue
            if sw == 2:
                count = len(raw) // 2
                vals = struct.unpack(f"<{count}h", raw)
                # Downsample stride by channels (or every 4th sample) for speed while preserving accuracy
                step = max(1, nch * 2)
                sq_sum = 0.0
                n_used = 0
                for i in range(0, count, step):
                    v = vals[i] / 32768.0
                    sq_sum += v * v
                    n_used += 1
                rms_per_frame.append(math.sqrt(sq_sum / max(1, n_used)))
            else:
                rms_per_frame.append(0.0)

    # Normalize RMS robustly using 95th percentile so voice loudness stays balanced across voices
    non_zero = sorted(r for r in rms_per_frame if r > 0.004)
    p95 = non_zero[int(len(non_zero) * 0.95)] if non_zero else 0.15
    norm_div = max(0.04, p95)

    # Build frame-by-frame [rms_norm, viseme_idx] with mild 2-frame smoothing
    frames: list[list[Any]] = []
    w_idx = 0
    n_words = len(all_words)
    prev_rms = 0.0
    for f_i, raw_r in enumerate(rms_per_frame):
        t = f_i / float(fps)
        rms_norm = min(1.0, raw_r / norm_div)
        rms_smooth = round(0.65 * rms_norm + 0.35 * prev_rms, 3)
        prev_rms = rms_smooth

        while w_idx < n_words and all_words[w_idx]["end"] < t:
            w_idx += 1

        vis_code = 0
        if rms_smooth > 0.08:
            if w_idx < n_words and all_words[w_idx]["start"] <= t <= all_words[w_idx]["end"]:
                w = all_words[w_idx]
                u = (t - w["start"]) / max(0.05, w["end"] - w["start"])
                vis_code = classify_vietnamese_viseme(w["text"], u)
            else:
                # Fallback to open vowel if audio energy is clearly present between timestamps
                vis_code = 2 if rms_smooth > 0.35 else 4
        frames.append([rms_smooth, vis_code])

    return {"fps": fps, "visemes": VISEME_CODES, "frames": frames}


async def run(config_path: Path, build_dir: Path) -> None:
    cfg = json.loads(config_path.read_text(encoding="utf-8"))
    audio_cfg = cfg["audio"]
    sub_cfg = cfg["subtitles"]
    voice = audio_cfg["voice"]
    rate = audio_cfg.get("rate", "+9%")
    pitch = audio_cfg.get("pitch", "+1Hz")
    pause_sec = float(audio_cfg.get("scene_pause_sec", 0.24))
    tail_pad_sec = float(audio_cfg.get("tail_pad_sec", 0.65))
    max_words = int(sub_cfg.get("max_words_per_chunk", 3))

    tts_dir = build_dir / "tts_scenes"
    tts_dir.mkdir(parents=True, exist_ok=True)

    timeline_scenes, all_chunks, all_sfx, all_global_words, scene_wavs = [], [], [], [], []
    cursor = 0.0

    for idx, sc in enumerate(cfg["scenes"]):
        sid = sc["id"]
        mp3_path = tts_dir / f"{idx:02d}_{sid}.mp3"
        wav_path = tts_dir / f"{idx:02d}_{sid}.wav"

        print(f"[TTS] Scene {idx+1}/{len(cfg['scenes'])}: {sid} ...")
        raw_words = await synthesize_scene(sc["narration"], voice, rate, pitch, mp3_path)
        actual_dur = trim_silence_and_convert_wav(mp3_path, wav_path)
        scene_wavs.append(wav_path)

        local_words = map_boundaries_to_original_tokens(sc["narration"], raw_words, actual_dur)
        mode = "WordBoundary" if len(raw_words) >= max(2, int(len(tokenize_words(sc["narration"])) * 0.6)) else "Fallback"
        print(f"      -> {actual_dur:.2f}s, {len(local_words)} words ({mode})")

        scene_start = cursor
        scene_dur = actual_dur + (pause_sec if idx < len(cfg["scenes"]) - 1 else tail_pad_sec)
        scene_end = scene_start + scene_dur

        global_words = [
            {"text": w["text"], "start": round(scene_start + w["start"], 4), "end": round(scene_start + w["end"], 4)}
            for w in local_words
        ]
        all_global_words.extend(global_words)
        all_chunks.extend(group_words_into_chunks(global_words, max_words=max_words))

        scene_sfx = []
        for s in sc.get("sfx", []):
            ev = {"type": s["type"], "time": round(scene_start + float(s["at_frac"]) * actual_dur, 4), "scene_id": sid}
            scene_sfx.append(ev)
            all_sfx.append(ev)

        kw_list = list(sc.get("keywords", []))
        for pill in sc.get("callout_pills", []):
            if pill.get("text"):
                kw_list.append(pill["text"])
        for actor in sc.get("actors", []):
            for cue in actor.get("cues", []):
                if cue.get("at_keyword"):
                    kw_list.append(cue["at_keyword"])
        kw_times_local = find_keyword_times(local_words, kw_list, actual_dur)
        kw_times = {
            k: {"time": round(scene_start + v["time_local"], 4), "frac": v["frac"]}
            for k, v in kw_times_local.items()
        }

        timeline_scenes.append(
            {
                "index": idx,
                "id": sid,
                "label": sc.get("label", sid),
                "step_badge": sc.get("step_badge", ""),
                "narration": sc["narration"],
                "start": round(scene_start, 4),
                "speech_end": round(scene_start + actual_dur, 4),
                "end": round(scene_end, 4),
                "duration": round(scene_dur, 4),
                "words": global_words,
                "actors": sc.get("actors", []),
                "callout_pills": sc.get("callout_pills", []),
                "keyword_times": kw_times,
                "qa_sample_fracs": sc.get("qa_sample_fracs", [0.35, 0.78]),
                "sfx": scene_sfx,
            }
        )
        cursor = scene_end

    voiceover_wav = build_dir / "voiceover.wav"
    concat_scene_wavs(scene_wavs, pause_sec, tail_pad_sec, voiceover_wav)
    final_audio_dur = get_audio_duration(voiceover_wav)
    if timeline_scenes:
        timeline_scenes[-1]["end"] = round(final_audio_dur, 4)
        timeline_scenes[-1]["duration"] = round(final_audio_dur - timeline_scenes[-1]["start"], 4)

    lipsync_data = build_hybrid_lipsync(voiceover_wav, all_global_words, fps=int(cfg["video"]["fps"]))

    timeline = {
        "episode_id": cfg["episode_id"],
        "title": cfg["title"],
        "video": cfg["video"],
        "subtitles": cfg["subtitles"],
        "cta_text": cfg.get("cta_text", ""),
        "total_duration": round(final_audio_dur, 4),
        "total_frames": int(round(final_audio_dur * cfg["video"]["fps"])),
        "scenes": timeline_scenes,
        "subtitle_chunks": all_chunks,
        "sfx_events": all_sfx,
        "lipsync": lipsync_data,
    }
    (build_dir / "timeline.json").write_text(json.dumps(timeline, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[TTS] Done: {final_audio_dur:.2f}s ({timeline['total_frames']} frames, {len(lipsync_data['frames'])} lip-sync frames)")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 scripts/tts_generator.py <config.json> [build_dir]")
        sys.exit(1)
    cfg_p = Path(sys.argv[1])
    b_dir = Path(sys.argv[2]) if len(sys.argv) >= 3 else cfg_p.parent.parent / "build"
    asyncio.run(run(cfg_p, b_dir))
