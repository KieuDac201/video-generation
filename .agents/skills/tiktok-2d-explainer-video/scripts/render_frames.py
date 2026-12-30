#!/usr/bin/env python3
"""
Topic-agnostic parallel Playwright Chromium frame renderer -> FFmpeg H.264 1080x1920@30fps.
Features:
  - Unified cross-worker completion percentage (0%..100%) and ETA in real time
  - --keyframes-only for fast visual QA before committing to a full render
  - --strict-qa classifying Blockers (missing_font, non_deterministic, subtitle_overflow,
    runtime_page_error) vs Warnings (first_frame_empty, line_unread, dead_stretch)
  - 0–3s Hook progression keyframes (kf_hook_01_0s.png, kf_hook_02_1s.png, kf_hook_03_2s.png)
  - Structured qa_report.json written into the episode build directory
"""

import json
import math
import multiprocessing as mp
import os
import re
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
    for cand in [
        "/usr/bin/google-chrome-stable",
        "/usr/bin/google-chrome",
        "/usr/bin/chromium",
        "/usr/bin/chromium-browser",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
    ]:
        if Path(cand).exists():
            return cand
    return shutil.which("google-chrome-stable") or shutil.which("google-chrome") or shutil.which("chromium")


def _verify_fonts_loaded(page, expected_fonts: list[str]) -> list[str]:
    """Verify that expected font families actually loaded with Vietnamese glyphs (not just document.fonts.ready)."""
    sample_vi = "Tiếng Việt ắặềữộử 0123"
    return page.evaluate(
        """async ({families, sample}) => {
            await document.fonts.ready;
            const missing = [];
            for (const fam of families) {
                try {
                    await document.fonts.load(`700 36px "${fam}"`, sample);
                } catch (_) {}
                const ok = document.fonts.check(`700 36px "${fam}"`, sample)
                    || document.fonts.check(`800 36px "${fam}"`, sample)
                    || document.fonts.check(`600 36px "${fam}"`, sample);
                if (!ok) missing.push(fam);
            }
            return missing;
        }""",
        {"families": expected_fonts, "sample": sample_vi},
    )


def _check_dom_safezone(page, width: int, height: int, scene_id: str, t: float) -> list[str]:
    """Use getBoundingClientRect() to verify subtitles and callout elements never overflow screen or TikTok danger zones."""
    return page.evaluate(
        """({w, h, scId, tSec}) => {
            const issues = [];
            const selectors = ["#subtitle-layer", "#cta-card", ".callout-pill", ".sub-chunk"];
            for (const sel of selectors) {
                for (const node of document.querySelectorAll(sel)) {
                    const st = window.getComputedStyle(node);
                    if (st.display === "none" || st.visibility === "hidden" || parseFloat(st.opacity) < 0.05) continue;
                    const txt = (node.textContent || "").trim();
                    if (!txt) continue;
                    const r = node.getBoundingClientRect();
                    if (r.width < 2 || r.height < 2) continue;
                    if (r.left < -4 || r.right > w + 4 || r.top < -4 || r.bottom > h + 4) {
                        issues.push(`[QA BLOCKER subtitle_overflow] ${sel} in '${scId}' at t=${tSec.toFixed(2)}s overflows viewport (${Math.round(r.left)},${Math.round(r.top)}..${Math.round(r.right)},${Math.round(r.bottom)})`);
                    }
                    if (sel === "#subtitle-layer" || sel === ".sub-chunk") {
                        if (r.bottom > h * 0.805) {
                            issues.push(`[QA BLOCKER safezone_violation] ${sel} in '${scId}' at t=${tSec.toFixed(2)}s enters bottom TikTok caption zone (bottom=${Math.round(r.bottom)} > ${Math.round(h * 0.805)})`);
                        }
                        if (r.right > w * 0.89 && r.bottom > h * 0.43) {
                            issues.push(`[QA BLOCKER safezone_violation] ${sel} in '${scId}' at t=${tSec.toFixed(2)}s enters right TikTok icon zone (right=${Math.round(r.right)})`);
                        }
                    }
                }
            }
            return issues;
        }""",
        {"w": width, "h": height, "scId": scene_id, "tSec": t},
    )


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


def render_keyframes(
    renderer_url: str,
    timeline_path: Path,
    out_dir: Path,
    strict_qa: bool = False,
) -> tuple[list[Path], dict]:
    out_dir.mkdir(parents=True, exist_ok=True)
    timeline = json.loads(timeline_path.read_text(encoding="utf-8"))
    width, height = int(timeline["video"]["width"]), int(timeline["video"]["height"])
    total_dur = float(timeline.get("total_duration", 0.0))
    saved: list[Path] = []
    beat_frames: list[Path] = []
    blockers: list[str] = []
    warnings: list[str] = []
    page_errors: list[str] = []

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
        "args": ["--no-sandbox", "--disable-setuid-sandbox", "--disable-dev-shm-usage", "--font-render-hinting=none"],
    }
    exe = find_chrome_executable()
    if exe:
        launch_kwargs["executable_path"] = exe

    sub_font = (timeline.get("subtitles") or {}).get("font_family") or "Baloo 2"
    expected_fonts = list(dict.fromkeys([sub_font, "Be Vietnam Pro"]))

    with sync_playwright() as p:
        browser = p.chromium.launch(**launch_kwargs)
        page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=1)
        page.on("pageerror", lambda err: page_errors.append(str(err)))
        page.goto(renderer_url, wait_until="load")

        # Blocker check 1: Actual font loading with Vietnamese diacritics
        missing_fonts = _verify_fonts_loaded(page, expected_fonts)
        if missing_fonts:
            blockers.append(
                f"[QA BLOCKER missing_font] Expected font(s) did not load for Vietnamese glyphs: {', '.join(missing_fonts)} — check renderer/fonts/fonts.css relative paths ('./*.ttf')"
            )
        else:
            print(f"[QA] Font check PASSED ({', '.join(expected_fonts)} loaded with Vietnamese diacritics)", flush=True)

        page.evaluate("(tl) => window.loadTimeline(tl)", timeline)

        # 0-3s Hook progression frames (first_frame_empty warning + visual hook review)
        hook_samples = [(0.05, "kf_00_first_frame.png"), (1.0, "kf_hook_02_1s.png"), (2.2, "kf_hook_03_2s.png")]
        for ht, hname in hook_samples:
            if ht > max(0.1, total_dur - 0.05):
                continue
            page.evaluate("(t) => window.renderAt(t)", ht)
            hpath = out_dir / hname
            hbytes = page.screenshot(path=str(hpath), type="png")
            saved.append(hpath)
            if hname == "kf_00_first_frame.png" and len(hbytes) < 16000:
                warnings.append(
                    f"[QA WARN first_frame_empty] Frame at t=0.05s looks unusually sparse ({len(hbytes)} bytes) — check TikTok thumbnail impact"
                )
            blockers.extend(_check_dom_safezone(page, width, height, "hook", ht))

        def _ssim_score(path_a: Path, path_b: Path) -> float:
            res = subprocess.run(
                ["ffmpeg", "-i", str(path_a), "-i", str(path_b), "-lavfi", "ssim", "-f", "null", "-"],
                capture_output=True,
                text=True,
            )
            m = re.search(r"All:([0-9.]+)", res.stderr)
            return float(m.group(1)) if m else 0.0

        for sc in scenes:
            fracs = sc.get("qa_sample_fracs") or [0.40, 0.78]
            span = max(0.2, sc["speech_end"] - sc["start"])
            sc_paths: list[Path] = []
            for k, fr in enumerate(fracs):
                sample_t = sc["start"] + span * float(fr)
                page.evaluate("(t) => window.renderAt(t)", sample_t)
                suffix = f"_{k+1}" if len(fracs) > 1 else ""
                fpath = out_dir / f"kf_{sc['index']:02d}_{sc['id']}{suffix}.png"
                page.screenshot(path=str(fpath), type="png")
                saved.append(fpath)
                sc_paths.append(fpath)
                if k == 0:
                    beat_frames.append(fpath)
                blockers.extend(_check_dom_safezone(page, width, height, sc["id"], sample_t))

            # dead_stretch warning: verify picture visibly moves across >=2.2s inside each scene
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
                        f"[QA WARN dead_stretch] Scene '{sc['id']}' looks nearly static (SSIM={ssim:.4f} > 0.9985) — add camera motion or progressive animation (or mark intentional)"
                    )

        # Blocker check 2: Determinism (mid_t -> 0.0 -> mid_t must be byte-identical)
        mid_sc = scenes[min(len(scenes) - 1, len(scenes) // 2)]
        mid_t = mid_sc["start"] + max(0.2, mid_sc["speech_end"] - mid_sc["start"]) * 0.5
        page.evaluate("(t) => window.renderAt(t)", mid_t)
        snap_a = page.screenshot(type="png")
        page.evaluate("(t) => window.renderAt(t)", 0.0)
        page.evaluate("(t) => window.renderAt(t)", mid_t)
        snap_b = page.screenshot(type="png")
        determinism_ok = snap_a == snap_b
        if not determinism_ok:
            blockers.append(
                f"[QA BLOCKER non_deterministic] renderAt({mid_t:.2f}) differed after seeking back to 0.0 — remove stateful/random/CSS animation side effects"
            )
        else:
            print(f"[QA] Determinism check PASSED (t={mid_t:.2f}s -> 0.0s -> {mid_t:.2f}s byte-identical)", flush=True)

        # Safe-zone visual overlay on mid scene
        page.evaluate("() => window.setSafeZoneVisible && window.setSafeZoneVisible(true)")
        page.evaluate("(t) => window.renderAt(t)", mid_t)
        sz_path = out_dir / "kf_safezone_check.png"
        page.screenshot(path=str(sz_path), type="png")
        saved.append(sz_path)
        browser.close()

    for pe in page_errors:
        blockers.append(f"[QA BLOCKER runtime_page_error] Uncaught renderer JS error: {pe}")

    phone_sheet = out_dir / "kf_phone_sheet.png"
    _build_phone_contact_sheet(beat_frames, phone_sheet, tile_w=360, cols=4)
    if phone_sheet.exists():
        saved.append(phone_sheet)

    # Deduplicate blocker messages while preserving order
    blockers = list(dict.fromkeys(blockers))
    warnings = list(dict.fromkeys(warnings))

    for b in blockers:
        print(b, flush=True)
    for w in warnings:
        print(w, flush=True)

    qa_report = {
        "strict_qa": strict_qa,
        "status": "FAILED" if blockers else "PASSED",
        "blocker_count": len(blockers),
        "warning_count": len(warnings),
        "blockers": blockers,
        "warnings": warnings,
        "checks": {
            "fonts_loaded": len(missing_fonts) == 0,
            "expected_fonts": expected_fonts,
            "missing_fonts": missing_fonts,
            "deterministic_render": determinism_ok,
            "page_errors": len(page_errors),
        },
        "keyframes_captured": [p.name for p in saved],
    }
    report_path = out_dir.parent / "qa_report.json"
    report_path.write_text(json.dumps(qa_report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(
        f"[QA] Captured {len(saved)} keyframes in {out_dir} ({len(blockers)} blockers, {len(warnings)} warnings) -> {report_path}",
        flush=True,
    )

    if strict_qa and blockers:
        raise RuntimeError(f"Strict QA failed with {len(blockers)} blocker(s). See {report_path}")

    return saved, qa_report


def _find_renderer_dir(timeline_path: Path) -> Path:
    for parent in [timeline_path.parent.parent, timeline_path.parent.parent.parent]:
        cand = parent / "renderer"
        if cand.is_dir():
            return cand
    return timeline_path.parent.parent / "renderer"


def render_video(
    timeline_path: Path,
    renderer_dir: Path,
    build_dir: Path,
    workers: int = 4,
    keyframes_only: bool = False,
    strict_qa: bool = False,
    base_pct: float = 55.0,
    span_pct: float = 40.0,
) -> Path | None:
    t0 = time.time()
    timeline = json.loads(timeline_path.read_text(encoding="utf-8"))
    width, height, fps = int(timeline["video"]["width"]), int(timeline["video"]["height"]), int(timeline["video"]["fps"])
    total_frames = int(timeline["total_frames"])

    renderer_url = (renderer_dir / "index.html").resolve().as_uri()
    render_keyframes(renderer_url, timeline_path, build_dir / "keyframes", strict_qa=strict_qa)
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
        print("Usage: python3 scripts/render_frames.py <timeline.json> [--workers N] [--keyframes-only] [--strict-qa] [--renderer-dir DIR]")
        sys.exit(1)
    tl_p = Path(sys.argv[1]).resolve()
    w_cnt = 4
    if "--workers" in sys.argv:
        w_cnt = int(sys.argv[sys.argv.index("--workers") + 1])
    elif len(sys.argv) >= 3 and sys.argv[2].isdigit():
        w_cnt = int(sys.argv[2])
    kf_only = "--keyframes-only" in sys.argv
    strict = "--strict-qa" in sys.argv
    if "--renderer-dir" in sys.argv:
        r_dir = Path(sys.argv[sys.argv.index("--renderer-dir") + 1]).resolve()
    else:
        r_dir = _find_renderer_dir(tl_p)
    render_video(tl_p, r_dir, tl_p.parent, workers=w_cnt, keyframes_only=kf_only, strict_qa=strict)
