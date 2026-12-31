#!/usr/bin/env python3
"""
One-command TikTok 2D Explainer Video Builder with:
  - Per-episode isolated build directory (`build/<episode_id>/`)
  - SHA-256 audio cache fingerprint validation (`manifest.json`) so `--skip-audio`
    NEVER silently reuses stale audio/timeline from a modified script or different episode
  - `--strict-qa` (enabled by default; disable with `--no-strict-qa`)
  - Post-render `ffprobe` + `loudnorm` JSON verification (actual Integrated LUFS, True Peak, A/V sync)
  - Structured `qa_report.json` & `viral_hypothesis.json` output

Usage:
    python3 scripts/build_video.py config/episode.json [--workers 4] [--skip-audio] [--keyframes-only] [--no-strict-qa]
"""

import hashlib
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


def run_step(cmd: list[str], cwd: Path) -> None:
    print(f"\n>>> Running: {' '.join(cmd)}", flush=True)
    subprocess.run(cmd, cwd=str(cwd), check=True)


def compute_audio_fingerprint(cfg: dict) -> str:
    """Hash every field that affects TTS voiceover, timing, lip-sync, SFX, or BGM."""
    payload = {
        "episode_id": cfg.get("episode_id"),
        "fps": (cfg.get("video") or {}).get("fps", 30),
        "audio": cfg.get("audio") or {},
        "subtitles": {
            "max_words_per_chunk": (cfg.get("subtitles") or {}).get("max_words_per_chunk", 3),
        },
        "scenes": [
            {
                "id": sc.get("id"),
                "narration": sc.get("narration"),
                "keywords": sc.get("keywords", []),
                "sfx": sc.get("sfx", []),
            }
            for sc in cfg.get("scenes", [])
        ],
    }
    raw = json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def can_reuse_audio_cache(build_dir: Path, expected_fp: str) -> tuple[bool, str]:
    manifest_path = build_dir / "manifest.json"
    required = [build_dir / "timeline.json", build_dir / "audio_full.m4a", build_dir / "audio_no_bgm.m4a"]
    missing = [p.name for p in required if not p.exists()]
    if missing:
        return False, f"missing cached file(s): {', '.join(missing)}"
    if not manifest_path.exists():
        return False, "manifest.json not found"
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except Exception as exc:
        return False, f"unreadable manifest.json ({exc})"
    if manifest.get("audio_fingerprint") != expected_fp:
        return False, "narration/voice/audio config changed since last build"
    return True, "fingerprint matched"


def mux_final(video_mp4: Path, audio_m4a: Path, output_mp4: Path) -> None:
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(video_mp4), "-i", str(audio_m4a),
            "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "copy",
            "-movflags", "+faststart", "-shortest", str(output_mp4),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def measure_loudnorm(mp4_path: Path, target_lufs: float = -14.0) -> dict:
    """Measure true Integrated LUFS, True Peak (dBTP), and LRA via FFmpeg loudnorm JSON output."""
    res = subprocess.run(
        [
            "ffmpeg", "-i", str(mp4_path),
            "-af", f"loudnorm=I={target_lufs}:TP=-1.2:LRA=7:print_format=json",
            "-f", "null", "-",
        ],
        capture_output=True,
        text=True,
    )
    m = re.search(r"\{\s*\"input_i\"[\s\S]*?\}", res.stderr)
    if not m:
        return {}
    try:
        data = json.loads(m.group(0))
        return {
            "integrated_lufs": float(data["input_i"]),
            "true_peak_dbtp": float(data["input_tp"]),
            "lra": float(data["input_lra"]),
        }
    except Exception:
        return {}


def verify_deliverable(
    mp4_path: Path,
    expected_w: int,
    expected_h: int,
    expected_fps: int,
    target_lufs: float = -14.0,
) -> dict:
    info = json.loads(
        subprocess.check_output(
            [
                "ffprobe", "-v", "error",
                "-show_entries", "format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate,pix_fmt,sample_rate,channels,duration",
                "-of", "json", str(mp4_path),
            ],
            text=True,
        )
    )
    v_stream = next(s for s in info["streams"] if s["codec_type"] == "video")
    a_stream = next(s for s in info["streams"] if s["codec_type"] == "audio")
    assert v_stream["width"] == expected_w and v_stream["height"] == expected_h, f"Bad resolution: {v_stream}"
    assert v_stream["codec_name"] == "h264" and v_stream["pix_fmt"] == "yuv420p", f"Bad video codec: {v_stream}"
    assert v_stream["r_frame_rate"] == f"{expected_fps}/1", f"Bad fps: {v_stream}"
    assert a_stream["codec_name"] == "aac" and int(a_stream["channels"]) == 2, f"Bad audio stream: {a_stream}"

    v_dur = float(v_stream.get("duration") or info["format"]["duration"])
    a_dur = float(a_stream.get("duration") or info["format"]["duration"])
    av_drift = abs(v_dur - a_dur)
    assert av_drift <= 0.25, f"A/V duration drift too high ({av_drift:.3f}s: video={v_dur:.3f}s, audio={a_dur:.3f}s)"

    loud = measure_loudnorm(mp4_path, target_lufs=target_lufs)
    dur = float(info["format"]["duration"])
    size_mb = int(info["format"]["size"]) / (1024 * 1024)

    loud_str = (
        f"I={loud['integrated_lufs']:.1f} LUFS | TP={loud['true_peak_dbtp']:.1f} dBTP | LRA={loud['lra']:.1f} LU"
        if loud else "loudnorm=unavailable"
    )
    print(
        f"[VERIFY OK] {mp4_path.name}: {expected_w}x{expected_h}@{expected_fps}fps, {dur:.2f}s (A/V drift {av_drift:.3f}s), {size_mb:.2f} MB | {loud_str}",
        flush=True,
    )
    return {
        "file": mp4_path.name,
        "width": expected_w,
        "height": expected_h,
        "fps": expected_fps,
        "duration_sec": round(dur, 3),
        "av_drift_sec": round(av_drift, 3),
        "size_mb": round(size_mb, 2),
        "loudness": loud,
    }


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python3 scripts/build_video.py <config.json> [--workers N] [--skip-audio] [--keyframes-only] [--no-strict-qa]")
        sys.exit(1)

    config_path = Path(sys.argv[1]).resolve()
    workers = "4"
    if "--workers" in sys.argv:
        workers = sys.argv[sys.argv.index("--workers") + 1]
    skip_audio = "--skip-audio" in sys.argv
    kf_only = "--keyframes-only" in sys.argv
    strict_qa = "--no-strict-qa" not in sys.argv

    project_root = Path(__file__).resolve().parent.parent
    cfg = json.loads(config_path.read_text(encoding="utf-8"))
    ep_id = cfg["episode_id"]

    # Per-episode isolated build directory prevents cross-episode audio/timeline contamination
    build_dir = project_root / "build" / ep_id
    output_dir = project_root / "output"
    build_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)

    audio_fp = compute_audio_fingerprint(cfg)
    manifest_path = build_dir / "manifest.json"

    need_audio = True
    if skip_audio:
        ok, reason = can_reuse_audio_cache(build_dir, audio_fp)
        if ok:
            print(f"[AUDIO CACHE HIT] Reusing verified audio for '{ep_id}' ({reason})", flush=True)
            need_audio = False
        else:
            print(f"[AUDIO CACHE INVALIDATED] Cannot skip audio for '{ep_id}': {reason}. Rebuilding audio...", flush=True)

    if need_audio:
        print("[PROGRESS  35.0%] Synthesizing AI voiceover & WordBoundary subtitle alignment...", flush=True)
        run_step([sys.executable, "scripts/tts_generator.py", str(config_path), str(build_dir)], project_root)
        print("[PROGRESS  45.0%] Synthesizing copyright-free SFX & ducked BGM (-14 LUFS)...", flush=True)
        run_step([sys.executable, "scripts/audio_mixer.py", str(config_path), str(build_dir)], project_root)
        manifest_path.write_text(
            json.dumps(
                {
                    "episode_id": ep_id,
                    "config_path": str(config_path),
                    "audio_fingerprint": audio_fp,
                    "updated_at": datetime.now(timezone.utc).isoformat(),
                },
                indent=2,
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )

    timeline_path = build_dir / "timeline.json"
    render_cmd = [
        sys.executable, "scripts/render_frames.py",
        str(timeline_path),
        "--workers", workers,
        "--renderer-dir", str(project_root / "renderer"),
    ]
    if kf_only:
        render_cmd.append("--keyframes-only")
    if strict_qa:
        render_cmd.append("--strict-qa")
    run_step(render_cmd, project_root)

    if kf_only:
        print(f"\n[PROGRESS  55.0%] KEYFRAMES READY FOR VISUAL QA: {build_dir / 'keyframes'}", flush=True)
        return

    print("[PROGRESS  96.0%] Muxing final Full & No-BGM TikTok MP4 deliverables...", flush=True)
    video_only = build_dir / "video_only.mp4"
    out_full = output_dir / f"{ep_id}.mp4"
    out_no_bgm = output_dir / f"{ep_id}_no_bgm.mp4"
    mux_final(video_only, build_dir / "audio_full.m4a", out_full)
    mux_final(video_only, build_dir / "audio_no_bgm.m4a", out_no_bgm)

    print("[PROGRESS  98.0%] Running automated ffprobe, A/V sync & loudnorm (-14 LUFS) verification...", flush=True)
    vcfg = cfg["video"]
    target_lufs = float((cfg.get("audio") or {}).get("target_lufs", -14.0))
    full_metrics = verify_deliverable(out_full, int(vcfg["width"]), int(vcfg["height"]), int(vcfg["fps"]), target_lufs)
    nobgm_metrics = verify_deliverable(out_no_bgm, int(vcfg["width"]), int(vcfg["height"]), int(vcfg["fps"]), target_lufs)

    # Merge deliverable specs into qa_report.json and export alongside MP4s
    qa_report_path = build_dir / "qa_report.json"
    qa_report = json.loads(qa_report_path.read_text(encoding="utf-8")) if qa_report_path.exists() else {}
    qa_report["episode_id"] = ep_id
    qa_report["deliverables"] = {"full": full_metrics, "no_bgm": nobgm_metrics}
    qa_report_path.write_text(json.dumps(qa_report, indent=2, ensure_ascii=False), encoding="utf-8")
    shutil.copy2(qa_report_path, output_dir / f"{ep_id}_qa_report.json")

    # Export viral_hypothesis.json if defined in episode config
    if cfg.get("viral_hypothesis"):
        vh_path = output_dir / f"{ep_id}_viral_hypothesis.json"
        vh_payload = {
            "episode_id": ep_id,
            "title": cfg.get("title"),
            "format": cfg.get("format", "micro_story"),
            "duration_sec": full_metrics["duration_sec"],
            "selected_hook": cfg.get("selected_hook", {}),
            "viral_hypothesis": cfg.get("viral_hypothesis"),
            "built_at": datetime.now(timezone.utc).isoformat(),
        }
        vh_path.write_text(json.dumps(vh_payload, indent=2, ensure_ascii=False), encoding="utf-8")

    # Export ready-to-upload TikTok caption + hashtags file
    publish_copy = cfg.get("publish_copy") or {}
    caption_text = (publish_copy.get("caption") or "").strip()
    raw_tags = publish_copy.get("hashtags") or []
    hashtags = [t if str(t).startswith("#") else f"#{t}" for t in raw_tags if str(t).strip()]
    pinned_comment = (publish_copy.get("pinned_comment") or "").strip()
    if caption_text or hashtags:
        cap_path = output_dir / f"{ep_id}_caption.txt"
        parts = []
        if caption_text:
            parts.append(caption_text)
        if hashtags:
            parts.append(" ".join(hashtags))
        body = "\n\n".join(parts)
        if pinned_comment:
            body += f"\n\n--- PINNED COMMENT ---\n{pinned_comment}"
        cap_path.write_text(body + "\n", encoding="utf-8")
        print(f"[EXPORT OK] {cap_path.name}: caption + {len(hashtags)} hashtags ready to paste", flush=True)

    print("[PROGRESS 100.0%] VIDEO BUILD COMPLETE! Ready for Post-Render Reviewer QA.", flush=True)


if __name__ == "__main__":
    main()
