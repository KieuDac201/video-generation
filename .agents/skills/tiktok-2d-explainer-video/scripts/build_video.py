#!/usr/bin/env python3
"""
One-command TikTok 2D Explainer Video Builder with live % completion milestones + Post-Render Verification.
Usage:
    python3 scripts/build_video.py config/episode.json [--workers 4] [--skip-audio] [--keyframes-only]
"""

import json
import subprocess
import sys
from pathlib import Path


def run_step(cmd: list[str], cwd: Path) -> None:
    print(f"\n>>> Running: {' '.join(cmd)}", flush=True)
    subprocess.run(cmd, cwd=str(cwd), check=True)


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


def verify_deliverable(mp4_path: Path, expected_w: int, expected_h: int, expected_fps: int) -> None:
    info = json.loads(
        subprocess.check_output(
            [
                "ffprobe", "-v", "error",
                "-show_entries", "format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate,pix_fmt,sample_rate,channels",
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

    vol = subprocess.run(
        ["ffmpeg", "-i", str(mp4_path), "-af", "volumedetect", "-f", "null", "-"],
        capture_output=True,
        text=True,
    ).stderr
    vol_lines = [ln.strip() for ln in vol.splitlines() if "mean_volume" in ln or "max_volume" in ln]
    dur = float(info["format"]["duration"])
    size_mb = int(info["format"]["size"]) / (1024 * 1024)
    print(f"[VERIFY OK] {mp4_path.name}: {expected_w}x{expected_h}@{expected_fps}fps, {dur:.2f}s, {size_mb:.2f} MB | {' | '.join(vol_lines)}", flush=True)


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python3 scripts/build_video.py <config.json> [--workers N] [--skip-audio] [--keyframes-only]")
        sys.exit(1)

    config_path = Path(sys.argv[1]).resolve()
    workers = "4"
    if "--workers" in sys.argv:
        workers = sys.argv[sys.argv.index("--workers") + 1]
    skip_audio = "--skip-audio" in sys.argv
    kf_only = "--keyframes-only" in sys.argv

    project_root = Path(__file__).resolve().parent.parent
    build_dir = project_root / "build"
    output_dir = project_root / "output"
    build_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)

    cfg = json.loads(config_path.read_text(encoding="utf-8"))
    ep_id = cfg["episode_id"]

    if not skip_audio:
        print("[PROGRESS  35.0%] Synthesizing AI voiceover & WordBoundary subtitle alignment...", flush=True)
        run_step(["python3", "scripts/tts_generator.py", str(config_path), str(build_dir)], project_root)
        print("[PROGRESS  45.0%] Synthesizing copyright-free SFX & ducked BGM (-14 LUFS)...", flush=True)
        run_step(["python3", "scripts/audio_mixer.py", str(config_path), str(build_dir)], project_root)

    timeline_path = build_dir / "timeline.json"
    render_cmd = ["python3", "scripts/render_frames.py", str(timeline_path), "--workers", workers]
    if kf_only:
        render_cmd.append("--keyframes-only")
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

    print("[PROGRESS  98.0%] Running automated ffprobe & loudness verification...", flush=True)
    vcfg = cfg["video"]
    verify_deliverable(out_full, int(vcfg["width"]), int(vcfg["height"]), int(vcfg["fps"]))
    verify_deliverable(out_no_bgm, int(vcfg["width"]), int(vcfg["height"]), int(vcfg["fps"]))
    print("[PROGRESS 100.0%] VIDEO BUILD COMPLETE!", flush=True)


if __name__ == "__main__":
    main()
