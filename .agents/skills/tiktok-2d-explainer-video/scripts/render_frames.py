#!/usr/bin/env python3
"""
Topic-agnostic parallel Playwright Chromium frame renderer -> FFmpeg H.264 1080x1920@30fps.
Reports unified cross-worker completion percentage (0%..100%) and ETA in real time.
Supports --keyframes-only for fast visual QA before committing to a full multi-thousand frame render.
"""

import json
import math
import multiprocessing as mp
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

_SHARED_DONE = None
_SHARED_LOCK = None
_SHARED_TOTAL = 1
_SHARED_START = 0.0
_SHARED_BASE_PCT = 55.0
_SHARED_SPAN_PCT = 40.0


def _init_worker(done_val, lock, total_frames: int, start_time: float, base_pct: float, span_pct: float) -> None:
    global _SHARED_DONE, _SHARED_LOCK, _SHARED_TOTAL, _SHARED_START, _SHARED_BASE_PCT, _SHARED_SPAN_PCT
    _SHARED_DONE = done_val
    _SHARED_LOCK = lock
    _SHARED_TOTAL = max(1, total_frames)
    _SHARED_START = start_time
    _SHARED_BASE_PCT = base_pct
    _SHARED_SPAN_PCT = span_pct


def find_chrome_executable() -> str | None:
    for cand in ["/usr/bin/google-chrome-stable", "/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser"]:
        if Path(cand).exists():
            return cand
    return shutil.which("google-chrome-stable") or shutil.which("google-chrome") or shutil.which("chromium")


def render_chunk_worker(args: tuple[int, int, int, str, str, str, int, int, int]) -> str:
    worker_id, start_frame, end_frame, renderer_url, timeline_path, seg_path, width, height, fps = args
    timeline = json.loads(Path(timeline_path).read_text(encoding="utf-8"))

    proc = subprocess.Popen(
        [
            "ffmpeg", "-y", "-f", "image2pipe", "-vcodec", "mjpeg", "-framerate", str(fps), "-i", "-",
            "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", "-r", str(fps),
            seg_path,
        ],
        stdin=subprocess.PIPE,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    launch_kwargs = {
        "headless": True,
        "args": ["--no-sandbox", "--disable-setuid-sandbox", "--disable-dev-shm-usage", "--font-render-hinting=none"],
    }
    exe = find_chrome_executable()
    if exe:
        launch_kwargs["executable_path"] = exe

    with sync_playwright() as p:
        browser = p.chromium.launch(**launch_kwargs)
        page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=1)
        page.goto(renderer_url, wait_until="load")
        page.evaluate("() => document.fonts.ready")
        page.evaluate("(tl) => window.loadTimeline(tl)", timeline)

        report_step = max(25, _SHARED_TOTAL // 20)
        for frame in range(start_frame, end_frame):
            page.evaluate("(t) => window.renderAt(t)", frame / float(fps))
            assert proc.stdin is not None
            proc.stdin.write(page.screenshot(type="jpeg", quality=98))

            if _SHARED_LOCK is not None and _SHARED_DONE is not None:
                with _SHARED_LOCK:
                    _SHARED_DONE.value += 1
                    done_now = _SHARED_DONE.value
                    if done_now % report_step == 0 or done_now == _SHARED_TOTAL:
                        render_pct = (done_now / _SHARED_TOTAL) * 100.0
                        overall_pct = _SHARED_BASE_PCT + (done_now / _SHARED_TOTAL) * _SHARED_SPAN_PCT
                        elapsed = max(0.1, time.time() - _SHARED_START)
                        rate = done_now / elapsed
                        eta = max(0.0, (_SHARED_TOTAL - done_now) / max(0.01, rate))
                        print(
                            f"[PROGRESS {overall_pct:5.1f}%] Render {render_pct:5.1f}% ({done_now}/{_SHARED_TOTAL} frames, {rate:.1f} fps, ETA ~{eta:.0f}s)",
                            flush=True,
                        )
        browser.close()

    assert proc.stdin is not None
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError(f"FFmpeg worker {worker_id} failed")
    return seg_path


def _build_phone_contact_sheet(image_paths: list[Path], out_path: Path, tile_w: int = 360, cols: int = 4) -> None:
    if not image_paths:
        return
    rows = math.ceil(len(image_paths) / cols)
    list_file = out_path.parent / "_phone_sheet_inputs.txt"
    # Build via ffmpeg concat demuxer + scale + tile filter (zero extra Python deps)
    list_file.write_text(
        "\n".join(f"file '{p.resolve()}'\nduration 1" for p in image_paths) + "\n",
        encoding="utf-8",
    )
    cmd = [
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(list_file),
        "-vf", f"scale={tile_w}:-1,tile={cols}x{rows}:padding=8:margin=8:color=0x1D1B1A",
        "-frames:v", "1", str(out_path),
    ]
    res = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    list_file.unlink(missing_ok=True)
    if res.returncode == 0 and out_path.exists():
        print(f"[QA] Generated 360px phone-width contact sheet -> {out_path}", flush=True)


def render_keyframes(renderer_url: str, timeline_path: Path, out_dir: Path) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    timeline = json.loads(timeline_path.read_text(encoding="utf-8"))
    width, height = int(timeline["video"]["width"]), int(timeline["video"]["height"])
    saved: list[Path] = []
    beat_frames: list[Path] = []
    warnings: list[str] = []

    scenes = timeline["scenes"]
    # Static craft check: line_unread on callout pills (min hold = 0.5s + 0.3s * words)
    for sc in scenes:
        speech_span = max(0.2, sc["speech_end"] - sc["start"])
        for pill in sc.get("callout_pills", []):
            hold_sec = (float(pill["end_frac"]) - float(pill["start_frac"])) * speech_span
            word_cnt = max(1, len(str(pill.get("text", "")).split()))
            min_hold = 0.5 + 0.3 * word_cnt
            if hold_sec < min_hold:
                warnings.append(
                    f"[QA WARN line_unread] Scene '{sc['id']}' pill '{pill.get('text')}' holds {hold_sec:.2f}s (< {min_hold:.2f}s for {word_cnt} words)"
                )

    launch_kwargs = {
        "headless": True,
        "args": ["--no-sandbox", "--disable-setuid-sandbox", "--disable-dev-shm-usage"],
    }
    exe = find_chrome_executable()
    if exe:
        launch_kwargs["executable_path"] = exe

    with sync_playwright() as p:
        browser = p.chromium.launch(**launch_kwargs)
        page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=1)
        page.goto(renderer_url, wait_until="load")
        page.evaluate("() => document.fonts.ready")
        page.evaluate("(tl) => window.loadTimeline(tl)", timeline)

        # First-frame thumbnail check (t = 0.05s must not be empty)
        page.evaluate("(t) => window.renderAt(t)", 0.05)
        first_path = out_dir / "kf_00_first_frame.png"
        first_bytes = page.screenshot(path=str(first_path), type="png")
        saved.append(first_path)
        if len(first_bytes) < 16000:
            warnings.append(
                f"[QA WARN first_frame_empty] Frame at t=0.05s looks unusually sparse ({len(first_bytes)} bytes) — check TikTok thumbnail impact"
            )

        def _ssim_score(path_a: Path, path_b: Path) -> float:
            import re as _re
            res = subprocess.run(
                ["ffmpeg", "-i", str(path_a), "-i", str(path_b), "-lavfi", "ssim", "-f", "null", "-"],
                capture_output=True,
                text=True,
            )
            m = _re.search(r"All:([0-9.]+)", res.stderr)
            return float(m.group(1)) if m else 0.0

        for sc in scenes:
            fracs = sc.get("qa_sample_fracs") or [0.40, 0.78]
            span = max(0.2, sc["speech_end"] - sc["start"])
            sc_paths: list[Path] = []
            for k, fr in enumerate(fracs):
                page.evaluate("(t) => window.renderAt(t)", sc["start"] + span * float(fr))
                suffix = f"_{k+1}" if len(fracs) > 1 else ""
                fpath = out_dir / f"kf_{sc['index']:02d}_{sc['id']}{suffix}.png"
                page.screenshot(path=str(fpath), type="png")
                saved.append(fpath)
                sc_paths.append(fpath)
                if k == 0:
                    beat_frames.append(fpath)

            # dead_stretch check: verify picture visibly moves across >=2.0s inside each scene
            if span >= 2.2:
                pa = sc_paths[0]
                if len(sc_paths) >= 2:
                    pb = sc_paths[-1]
                else:
                    pb = out_dir / f"_tmp_ds_{sc['index']:02d}.png"
                    page.evaluate("(t) => window.renderAt(t)", min(sc["speech_end"] - 0.1, sc["start"] + 2.5))
                    page.screenshot(path=str(pb), type="png")
                ssim = _ssim_score(pa, pb)
                if pb.name.startswith("_tmp_ds_"):
                    pb.unlink(missing_ok=True)
                if ssim > 0.9985:
                    warnings.append(
                        f"[QA WARN dead_stretch] Scene '{sc['id']}' looks nearly static (SSIM={ssim:.4f} > 0.9985) — add camera motion or progressive animation"
                    )

        # Determinism check: render mid_t -> 0.0 -> mid_t and confirm byte-identical frames
        mid_sc = scenes[min(len(scenes) - 1, len(scenes) // 2)]
        mid_t = mid_sc["start"] + max(0.2, mid_sc["speech_end"] - mid_sc["start"]) * 0.5
        page.evaluate("(t) => window.renderAt(t)", mid_t)
        snap_a = page.screenshot(type="png")
        page.evaluate("(t) => window.renderAt(t)", 0.0)
        page.evaluate("(t) => window.renderAt(t)", mid_t)
        snap_b = page.screenshot(type="png")
        if snap_a != snap_b:
            warnings.append(
                f"[QA WARN non_deterministic] renderAt({mid_t:.2f}) differed after seeking back to 0.0 — remove stateful/random/CSS animation side effects"
            )
        else:
            print(f"[QA] Determinism check PASSED (t={mid_t:.2f}s -> 0.0s -> {mid_t:.2f}s byte-identical)", flush=True)

        # Safe-zone overlay verification on mid scene
        page.evaluate("() => window.setSafeZoneVisible && window.setSafeZoneVisible(true)")
        page.evaluate("(t) => window.renderAt(t)", mid_t)
        sz_path = out_dir / "kf_safezone_check.png"
        page.screenshot(path=str(sz_path), type="png")
        saved.append(sz_path)
        browser.close()

    phone_sheet = out_dir / "kf_phone_sheet.png"
    _build_phone_contact_sheet(beat_frames, phone_sheet, tile_w=360, cols=4)
    if phone_sheet.exists():
        saved.append(phone_sheet)

    for w in warnings:
        print(w, flush=True)
    print(f"[QA] Captured {len(saved)} verification keyframes in {out_dir} ({len(warnings)} craft warnings)", flush=True)
    return saved


def render_video(
    timeline_path: Path,
    renderer_dir: Path,
    build_dir: Path,
    workers: int = 4,
    keyframes_only: bool = False,
    base_pct: float = 55.0,
    span_pct: float = 40.0,
) -> Path | None:
    t0 = time.time()
    timeline = json.loads(timeline_path.read_text(encoding="utf-8"))
    width, height, fps = int(timeline["video"]["width"]), int(timeline["video"]["height"]), int(timeline["video"]["fps"])
    total_frames = int(timeline["total_frames"])

    renderer_url = (renderer_dir / "index.html").resolve().as_uri()
    render_keyframes(renderer_url, timeline_path, build_dir / "keyframes")
    if keyframes_only:
        return None

    seg_dir = build_dir / "segments"
    seg_dir.mkdir(parents=True, exist_ok=True)
    workers = max(1, min(workers, os.cpu_count() or 4))
    chunk_size = math.ceil(total_frames / workers)

    jobs = []
    for w in range(workers):
        sf, ef = w * chunk_size, min(total_frames, (w + 1) * chunk_size)
        if sf < ef:
            jobs.append((w, sf, ef, renderer_url, str(timeline_path), str(seg_dir / f"seg_{w:02d}.mp4"), width, height, fps))

    print(f"[PROGRESS {base_pct:5.1f}%] Starting {total_frames} frames ({width}x{height}@{fps}fps) across {len(jobs)} Chromium workers...", flush=True)
    done_val = mp.Value("i", 0)
    lock = mp.Lock()
    with mp.Pool(
        processes=len(jobs),
        initializer=_init_worker,
        initargs=(done_val, lock, total_frames, t0, base_pct, span_pct),
    ) as pool:
        seg_paths = pool.map(render_chunk_worker, jobs)

    concat_list = seg_dir / "segments.txt"
    concat_list.write_text("\n".join(f"file '{Path(sp).resolve()}'" for sp in seg_paths) + "\n", encoding="utf-8")
    video_only = build_dir / "video_only.mp4"
    subprocess.run(
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_list), "-c", "copy", str(video_only)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    print(f"[PROGRESS {base_pct + span_pct:5.1f}%] Finished {total_frames} frames in {time.time() - t0:.1f}s -> {video_only}", flush=True)
    return video_only


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 scripts/render_frames.py <timeline.json> [--workers N] [--keyframes-only]")
        sys.exit(1)
    tl_p = Path(sys.argv[1])
    w_cnt = 4
    if "--workers" in sys.argv:
        w_cnt = int(sys.argv[sys.argv.index("--workers") + 1])
    elif len(sys.argv) >= 3 and sys.argv[2].isdigit():
        w_cnt = int(sys.argv[2])
    kf_only = "--keyframes-only" in sys.argv
    root = tl_p.parent.parent
    render_video(tl_p, root / "renderer", tl_p.parent, workers=w_cnt, keyframes_only=kf_only)
