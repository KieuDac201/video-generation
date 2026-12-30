#!/usr/bin/env python3
"""
Procedural 100% copyright-free SFX (pop, whoosh, snip, sparkle, ding) + sunny marimba/ukulele BGM
synthesizer and TikTok -14 LUFS dual-master mixer (audio_full.m4a & audio_no_bgm.m4a).
"""

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter

SR = 48000


def lowpass(signal: np.ndarray, cutoff_hz: float, order: int = 3) -> np.ndarray:
    b, a = butter(order, min(0.99, cutoff_hz / (0.5 * SR)), btype="low")
    return lfilter(b, a, signal)


def bandpass(signal: np.ndarray, low_hz: float, high_hz: float, order: int = 2) -> np.ndarray:
    b, a = butter(order, [max(0.001, low_hz / (0.5 * SR)), min(0.99, high_hz / (0.5 * SR))], btype="band")
    return lfilter(b, a, signal)


def synth_pop() -> np.ndarray:
    dur = 0.16
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    freq = 420.0 + 460.0 * (1.0 - np.exp(-t * 36.0))
    phase = 2.0 * np.pi * np.cumsum(freq) / SR
    env = np.exp(-t * 28.0) * np.minimum(1.0, t / 0.006)
    sig = (0.72 * np.sin(phase) + 0.22 * np.sin(2.0 * phase) * np.exp(-t * 45.0)) * env * 0.75
    return np.stack([sig, sig], axis=1)


def synth_whoosh() -> np.ndarray:
    dur = 0.34
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    noise = np.random.default_rng(42).standard_normal(n)
    env = np.sin(np.pi * t / dur) ** 1.6
    lo = bandpass(noise, 220, 900, order=2)
    hi = bandpass(noise, 700, 2600, order=2)
    blend = np.sin(np.pi * (t / dur))
    sig = (lo * (1.0 - 0.4 * blend) + hi * (0.65 * blend)) * env * 0.55
    return np.stack([sig * np.clip(1.0 - 0.25 * (t / dur), 0.7, 1.0), sig * np.clip(0.75 + 0.25 * (t / dur), 0.7, 1.0)], axis=1)


def synth_snip() -> np.ndarray:
    dur = 0.19
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    noise = np.random.default_rng(108).standard_normal(n)
    click1 = bandpass(noise, 1800, 7500, order=2) * np.exp(-t * 58.0)
    t2 = np.maximum(0.0, t - 0.045)
    click2 = bandpass(noise, 2400, 9000, order=2) * np.exp(-t2 * 70.0) * (t >= 0.045)
    ring = np.sin(2 * np.pi * 2950 * t) * np.exp(-t * 40.0) * 0.14
    sig = (click1 * 0.55 + click2 * 0.85 + ring) * 0.8
    return np.stack([sig, sig], axis=1)


def synth_sparkle() -> np.ndarray:
    dur = 0.55
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    left, right = np.zeros(n), np.zeros(n)
    for idx, (offset, freq) in enumerate([(0.00, 1046.50), (0.065, 1318.51), (0.13, 1567.98), (0.195, 2093.00)]):
        dt = t - offset
        dt_pos = np.where(dt >= 0, dt, 0.0)
        env = np.where(dt >= 0, np.exp(-dt_pos * 10.5) * np.minimum(1.0, dt_pos / 0.008), 0.0)
        note = (0.75 * np.sin(2 * np.pi * freq * dt_pos) + 0.25 * np.sin(4 * np.pi * freq * dt_pos)) * env
        pan = 0.35 + 0.1 * idx
        left += note * (1.0 - pan * 0.4)
        right += note * (0.6 + pan * 0.4)
    return np.stack([left, right], axis=1) * 0.36


def synth_ding() -> np.ndarray:
    dur = 0.42
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    env = np.exp(-t * 9.0) * np.minimum(1.0, t / 0.005)
    sig = (0.78 * np.sin(2 * np.pi * 880.0 * t) + 0.22 * np.sin(2 * np.pi * 1760.0 * t) * np.exp(-t * 14.0)) * env * 0.5
    return np.stack([sig, sig], axis=1)


def synth_wave() -> np.ndarray:
    dur = 1.9
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    rng = np.random.default_rng(77)
    noise = rng.standard_normal(n)
    swell = np.sin(np.pi * t / dur) ** 1.4
    surf = bandpass(noise, 180, 1400, order=2) * swell * 0.42
    foam = bandpass(noise, 1800, 5200, order=2) * (np.sin(np.pi * t / dur) ** 2.6) * 0.16
    sig = surf + foam
    return np.stack([sig * 0.95, sig * 1.05], axis=1)


def synth_wind() -> np.ndarray:
    dur = 1.5
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    rng = np.random.default_rng(88)
    noise = rng.standard_normal(n)
    env = np.sin(np.pi * t / dur) ** 1.5
    lo = bandpass(noise, 260, 750, order=2)
    hi = bandpass(noise, 650, 1650, order=2)
    sig = (lo * 0.65 + hi * 0.35 * np.sin(np.pi * t / dur)) * env * 0.34
    return np.stack([sig, sig * 0.9], axis=1)


def synth_thunder() -> np.ndarray:
    dur = 1.7
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    rng = np.random.default_rng(99)
    noise = rng.standard_normal(n)
    rumble = lowpass(noise, 165, order=3)
    env = np.minimum(1.0, t / 0.12) * np.exp(-np.maximum(0.0, t - 0.12) * 1.9)
    mod = 0.75 + 0.25 * np.sin(2 * np.pi * 4.5 * t)
    sig = rumble * env * mod * 0.85
    return np.stack([sig, sig], axis=1)


def synth_rain() -> np.ndarray:
    dur = 2.6
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    rng = np.random.default_rng(123)
    noise = rng.standard_normal(n)
    env = np.minimum(1.0, t / 0.25) * np.minimum(1.0, (dur - t) / 0.45)
    shower = bandpass(noise, 900, 5200, order=2) * 0.24
    # Add crisp individual droplet patter impulses
    drops = np.zeros(n)
    for idx in rng.integers(0, n - 400, size=55):
        dt = np.arange(400) / SR
        drops[idx : idx + 400] += np.sin(2 * np.pi * rng.uniform(1400, 3200) * dt) * np.exp(-dt * 45.0) * 0.16
    sig = (shower + drops) * env
    return np.stack([sig, sig * 0.96], axis=1)


def synth_bgm(total_duration: float, bpm: float = 108.0) -> np.ndarray:
    n_total = int(np.ceil((total_duration + 0.5) * SR))
    left, right = np.zeros(n_total), np.zeros(n_total)
    eighth = (60.0 / bpm) / 2.0
    chords = [
        {"bass": 130.81, "notes": [523.25, 659.25, 783.99, 1046.50]},
        {"bass": 98.00, "notes": [392.00, 493.88, 587.33, 783.99]},
        {"bass": 110.00, "notes": [440.00, 523.25, 659.25, 880.00]},
        {"bass": 87.31, "notes": [349.23, 440.00, 523.25, 698.46]},
    ]
    melody = [0, 2, 1, 3, 2, 1, 3, 2]
    rng = np.random.default_rng(2026)

    step = 0
    while True:
        t0 = step * eighth
        if t0 >= total_duration + 0.2:
            break
        chord = chords[(step // 8) % len(chords)]
        sub = step % 8
        idx0 = int(t0 * SR)

        freq = chord["notes"][melody[sub]]
        if ((step // 32) % 2) == 1 and sub in (3, 7):
            freq *= 1.12246
        idx1 = min(n_total, idx0 + int(0.34 * SR))
        if idx1 > idx0:
            tt = np.arange(idx1 - idx0) / SR
            env = np.exp(-tt * 9.5) * np.minimum(1.0, tt / 0.006)
            pluck = (
                0.76 * np.sin(2 * np.pi * freq * tt)
                + 0.18 * np.sin(4 * np.pi * freq * tt) * np.exp(-tt * 20.0)
                + 0.06 * np.sin(6 * np.pi * freq * tt) * np.exp(-tt * 35.0)
            ) * env
            amp = 0.17 if sub % 2 == 0 else 0.11
            pan = 0.42 if sub % 2 == 0 else 0.58
            left[idx0:idx1] += pluck * amp * (1.0 - pan * 0.3)
            right[idx0:idx1] += pluck * amp * (0.7 + pan * 0.3)

        if sub in (0, 4):
            bfreq = chord["bass"] * (1.0 if sub == 0 else 1.5)
            b1 = min(n_total, idx0 + int(0.45 * SR))
            if b1 > idx0:
                tt = np.arange(b1 - idx0) / SR
                bass = (0.85 * np.sin(2 * np.pi * bfreq * tt) + 0.15 * np.sin(4 * np.pi * bfreq * tt)) * np.exp(-tt * 5.2) * np.minimum(1.0, tt / 0.012) * 0.22
                left[idx0:b1] += bass
                right[idx0:b1] += bass

        if sub in (2, 6):
            s1 = min(n_total, idx0 + int(0.06 * SR))
            if s1 > idx0:
                tt = np.arange(s1 - idx0) / SR
                sh = bandpass(rng.standard_normal(s1 - idx0), 4500, 9500, order=2) * np.exp(-tt * 42.0) * np.minimum(1.0, tt / 0.005) * 0.045
                left[idx0:s1] += sh * 0.85
                right[idx0:s1] += sh * 1.15
        step += 1

    left, right = lowpass(left, 4200.0, order=2), lowpass(right, 4200.0, order=2)
    n_use = int(round(total_duration * SR))
    left, right = left[:n_use], right[:n_use]
    fi, fo = int(0.4 * SR), int(1.0 * SR)
    if fi < n_use:
        r = np.linspace(0.0, 1.0, fi)
        left[:fi] *= r
        right[:fi] *= r
    if fo < n_use:
        r = np.linspace(1.0, 0.0, fo)
        left[-fo:] *= r
        right[-fo:] *= r
    return np.stack([left, right], axis=1)


def read_wav_float(path: Path) -> np.ndarray:
    sr, data = wavfile.read(str(path))
    assert sr == SR, f"Expected {SR}Hz WAV, got {sr}Hz"
    arr = data.astype(np.float64) / (32768.0 if data.dtype == np.int16 else 2147483648.0 if data.dtype == np.int32 else 1.0)
    return np.stack([arr, arr], axis=1) if arr.ndim == 1 else arr


def write_wav_int16(path: Path, arr: np.ndarray) -> None:
    wavfile.write(str(path), SR, (np.clip(arr, -0.98, 0.98) * 32767.0).astype(np.int16))


def encode_m4a_loudnorm(src_wav: Path, dst_m4a: Path, target_lufs: float = -14.0) -> None:
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(src_wav),
            "-af", f"loudnorm=I={target_lufs}:TP=-1.2:LRA=7",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            str(dst_m4a),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def run(config_path: Path, build_dir: Path) -> None:
    cfg = json.loads(config_path.read_text(encoding="utf-8"))
    timeline = json.loads((build_dir / "timeline.json").read_text(encoding="utf-8"))
    audio_cfg = cfg["audio"]

    voice = read_wav_float(build_dir / "voiceover.wav")
    n_samples = len(voice)
    sfx_bank = {
        "pop": synth_pop(),
        "whoosh": synth_whoosh(),
        "snip": synth_snip(),
        "sparkle": synth_sparkle(),
        "ding": synth_ding(),
        "wave": synth_wave(),
        "wind": synth_wind(),
        "thunder": synth_thunder(),
        "rain": synth_rain(),
    }

    sfx_gain = 10.0 ** (float(audio_cfg.get("sfx_volume_db", -6.0)) / 20.0)
    sfx_track = np.zeros_like(voice)
    for ev in timeline.get("sfx_events", []):
        clip = sfx_bank.get(ev["type"])
        if clip is None:
            continue
        idx0 = max(0, int(round(float(ev["time"]) * SR)))
        idx1 = min(n_samples, idx0 + len(clip))
        if idx1 > idx0:
            sfx_track[idx0:idx1] += (clip * sfx_gain)[: idx1 - idx0]

    wav_no_bgm = build_dir / "audio_no_bgm.wav"
    write_wav_int16(wav_no_bgm, voice * 0.92 + sfx_track)

    bgm = synth_bgm(n_samples / SR, bpm=float(audio_cfg.get("bgm_bpm", 108.0)))
    bgm = np.vstack([bgm, np.zeros((max(0, n_samples - len(bgm)), 2))])[:n_samples]

    voice_env = lowpass(np.mean(np.abs(voice), axis=1), 4.0, order=2)
    voice_active = np.clip(voice_env / 0.035, 0.0, 1.0)
    bgm_gain = 10.0 ** (float(audio_cfg.get("bgm_volume_db", -19.0)) / 20.0)
    bgm_ducked = bgm * bgm_gain * (1.0 - 0.42 * voice_active)[:, None]

    wav_full = build_dir / "audio_full.wav"
    write_wav_int16(wav_full, voice * 0.92 + sfx_track + bgm_ducked)

    lufs = float(audio_cfg.get("target_lufs", -14.0))
    encode_m4a_loudnorm(wav_full, build_dir / "audio_full.m4a", lufs)
    encode_m4a_loudnorm(wav_no_bgm, build_dir / "audio_no_bgm.m4a", lufs)
    print(f"[AUDIO] Mastered audio_full.m4a & audio_no_bgm.m4a at {lufs} LUFS")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 scripts/audio_mixer.py <config.json> [build_dir]")
        sys.exit(1)
    cfg_p = Path(sys.argv[1])
    b_dir = Path(sys.argv[2]) if len(sys.argv) >= 3 else cfg_p.parent.parent / "build"
    run(cfg_p, b_dir)
