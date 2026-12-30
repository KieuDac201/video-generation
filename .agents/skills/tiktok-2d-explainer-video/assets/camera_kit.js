/**
 * Reusable Deterministic Virtual Camera, Role-Based Easing, Spring Physics,
 * Directional Motion Blur, Pill & Karaoke Subtitle Kit
 * for 1080x1920@30fps TikTok 2D Explainer Videos.
 *
 * Include this BEFORE your topic-specific engine.js, then call:
 *   const cam = CameraKit.evalCamera(keyframes, sp, t);
 *   CameraKit.applyCamera(cameraWorldEl, cam);
 *   CameraKit.renderPills(pillsEl, scene, sp);
 *   CameraKit.renderStepBadge(badgeEl, scene, p);
 *   CameraKit.renderSubtitles(subtitleBoxEl, timeline, t);
 */

window.CameraKit = (function () {
  function clamp(v, a = 0, b = 1) {
    return Math.max(a, Math.min(b, v));
  }

  function lerp(a, b, t) {
    return a + (b - a) * clamp(t, 0, 1);
  }

  // --- Role-Based Easings (Arrive slow, leave clean) ---
  function easeOutCubic(t) {
    t = clamp(t);
    return 1 - Math.pow(1 - t, 3);
  }

  function easeInOutCubic(t) {
    t = clamp(t);
    return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  }

  function power2InOut(t) {
    t = clamp(t);
    return t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
  }

  function power3In(t) {
    t = clamp(t);
    return t * t * t;
  }

  function power4Out(t) {
    t = clamp(t);
    return 1 - Math.pow(1 - t, 4);
  }

  function expoOut(t) {
    t = clamp(t);
    return t >= 1 ? 1 : 1 - Math.pow(2, -10 * t);
  }

  function easeOutBack(t) {
    t = clamp(t);
    const c1 = 1.70158;
    const c3 = c1 + 1;
    return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2);
  }

  /**
   * Closed-form deterministic spring(t) for frame-independent parallel rendering.
   * damping: 1.0 = no bounce, 0.7-0.85 = crisp premium UI, 0.4-0.6 = playful cartoon.
   * Only apply to position/scale; never bounce opacity or color.
   */
  function spring(tSec, damping = 0.72, omega = 18.0) {
    if (tSec <= 0) return 0;
    const z = Math.max(0.15, damping);
    if (z >= 1.0) {
      return 1 - Math.exp(-omega * tSec) * (1 + omega * tSec);
    }
    const wd = omega * Math.sqrt(1 - z * z);
    const decay = Math.exp(-z * omega * tSec);
    return 1 - decay * (Math.cos(wd * tSec) + (z / Math.sqrt(1 - z * z)) * Math.sin(wd * tSec));
  }

  /**
   * Beat grid helper: computes exact frame-aligned beat time from beat index (zero cumulative drift).
   */
  function beatTime(beatIndex, bpm = 108.0, fps = 30) {
    const frame = Math.round(beatIndex * (fps * 60.0) / bpm);
    return frame / fps;
  }

  function lerpColor(hexA, hexB, t) {
    t = clamp(t);
    const a = parseInt(hexA.slice(1), 16);
    const b = parseInt(hexB.slice(1), 16);
    const r = Math.round(lerp((a >> 16) & 255, (b >> 16) & 255, t));
    const g = Math.round(lerp((a >> 8) & 255, (b >> 8) & 255, t));
    const bl = Math.round(lerp(a & 255, b & 255, t));
    return `rgb(${r},${g},${bl})`;
  }

  /**
   * Evaluate multi-keyframe cinematic camera trajectory with subtle organic handheld drift.
   * Each keyframe: { at: 0..1, s: zoomScale (0.88..1.72), x: focusX, y: focusY, r?: rollDeg }
   */
  function evalCamera(keyframes, progress, t, breathe = 0.9) {
    const p = clamp(progress);
    let k0 = keyframes[0];
    let k1 = keyframes[keyframes.length - 1];
    for (let i = 0; i < keyframes.length - 1; i++) {
      if (p >= keyframes[i].at && p <= keyframes[i + 1].at) {
        k0 = keyframes[i];
        k1 = keyframes[i + 1];
        break;
      }
    }
    const u = power2InOut(clamp((p - k0.at) / Math.max(0.0001, k1.at - k0.at)));
    return {
      s: lerp(k0.s, k1.s, u),
      x: lerp(k0.x, k1.x, u) + Math.sin(t * 0.95) * 6.5 * breathe,
      y: lerp(k0.y, k1.y, u) + Math.cos(t * 0.78) * 5.0 * breathe,
      r: lerp(k0.r || 0, k1.r || 0, u) + Math.sin(t * 0.65) * 0.35 * breathe,
    };
  }

  /**
   * Evaluate camera + instantaneous velocity (px/sec) for directional SVG motion blur on fast moves.
   */
  function evalCameraWithVelocity(keyframes, progress, t, sceneDur = 6.0, breathe = 0.9) {
    const dt = 1 / 60;
    const dp = dt / Math.max(0.1, sceneDur);
    const cur = evalCamera(keyframes, progress, t, breathe);
    const prev = evalCamera(keyframes, clamp(progress - dp), Math.max(0, t - dt), breathe);
    return {
      ...cur,
      vx: (cur.x - prev.x) / dt,
      vy: (cur.y - prev.y) / dt,
      vs: (cur.s - prev.s) / dt,
    };
  }

  /**
   * Drive an SVG <feGaussianBlur id="cam-blur"> element proportionally to camera pan speed.
   * Only blurs when speed exceeds threshold so landed shots stay razor-sharp.
   */
  function applyMotionBlur(feGaussianBlurEl, vx, vy, maxPx = 14, thresholdPxPerSec = 260) {
    if (!feGaussianBlurEl) return;
    const ax = Math.max(0, Math.abs(vx) - thresholdPxPerSec);
    const ay = Math.max(0, Math.abs(vy) - thresholdPxPerSec);
    const bx = clamp(ax / 110, 0, maxPx);
    const by = clamp(ay / 110, 0, maxPx);
    feGaussianBlurEl.setAttribute('stdDeviation', `${bx.toFixed(2)} ${by.toFixed(2)}`);
  }

  function applyCamera(svgGroupEl, cam, viewW = 1080, viewH = 1920) {
    const cx = viewW / 2;
    const cy = viewH / 2;
    svgGroupEl.setAttribute(
      'transform',
      `translate(${cx}, ${cy}) rotate(${(cam.r || 0).toFixed(3)}) scale(${cam.s.toFixed(4)}) translate(${(-cam.x).toFixed(2)}, ${(-cam.y).toFixed(2)})`
    );
  }

  function findActiveScene(timeline, t) {
    if (!timeline || !timeline.scenes || !timeline.scenes.length) return null;
    for (const sc of timeline.scenes) {
      if (t >= sc.start && t < sc.end) return sc;
    }
    return timeline.scenes[timeline.scenes.length - 1];
  }

  function renderStepBadge(badgeEl, scene, sceneProgress) {
    const label = scene.step_badge || '';
    if (!label) {
      badgeEl.style.opacity = '0';
      return;
    }
    const opIn = expoOut(clamp(sceneProgress / 0.08));
    const opOut = 1 - power3In(clamp((sceneProgress - 0.94) / 0.06));
    badgeEl.textContent = label;
    badgeEl.style.opacity = clamp(opIn * opOut).toFixed(3);
  }

  /**
   * Arrive slow (expoOut/spring), hold dead-still once landed, leave cleanly (power3In, ~45% shorter).
   */
  function renderPills(pillsEl, scene, speechProgress) {
    const pills = scene.callout_pills || [];
    let html = '';
    for (const pill of pills) {
      if (speechProgress < pill.start_frac || speechProgress > pill.end_frac) continue;
      const lin = clamp((speechProgress - pill.start_frac) / 0.075);
      const lout = clamp((pill.end_frac - speechProgress) / 0.04);
      const scaleIn = lin < 1 ? lerp(0.84, 1.0, expoOut(lin)) : 1.0;
      const scaleOut = lout < 1 ? lerp(0.90, 1.0, 1 - power3In(1 - lout)) : 1.0;
      const s = scaleIn * scaleOut;
      const op = clamp(expoOut(lin) * 1.4) * clamp(1 - power3In(1 - lout));
      const variant = pill.variant ? ` accent-${pill.variant}` : '';
      html += `<div class="callout-pill${variant}" style="left:${pill.x}px; top:${pill.y}px; opacity:${op.toFixed(3)}; transform:translate(-50%,-50%) scale(${s.toFixed(3)});">${pill.text}</div>`;
    }
    pillsEl.innerHTML = html;
  }

  function renderSubtitles(subtitleBoxEl, timeline, t) {
    if (!timeline || !timeline.subtitle_chunks) {
      subtitleBoxEl.innerHTML = '';
      return;
    }
    let chunk = null;
    for (const ch of timeline.subtitle_chunks) {
      if (t >= ch.start - 0.02 && t <= ch.end + 0.08) {
        chunk = ch;
        break;
      }
    }
    if (!chunk) {
      subtitleBoxEl.innerHTML = '';
      return;
    }

    const enter = clamp((t - chunk.start) / 0.12);
    subtitleBoxEl.style.transform = `scale(${lerp(0.90, 1.0, expoOut(enter)).toFixed(3)})`;

    let activeIdx = -1;
    for (let i = 0; i < chunk.words.length; i++) {
      const w = chunk.words[i];
      const nextStart = i + 1 < chunk.words.length ? chunk.words[i + 1].start : chunk.end + 0.12;
      if (t >= w.start - 0.01 && t < nextStart) {
        activeIdx = i;
        break;
      }
    }

    let html = '';
    for (let i = 0; i < chunk.words.length; i++) {
      let cls = 'sub-word';
      if (i === activeIdx) cls += ' active';
      else if (activeIdx !== -1 && i < activeIdx) cls += ' spoken';
      html += `<span class="${cls}">${chunk.words[i].text}</span>`;
    }
    subtitleBoxEl.innerHTML = html;
  }

  function getKeywordFrac(scene, keyword, fallbackFrac = 0.25) {
    if (scene && scene.keyword_times && scene.keyword_times[keyword]) {
      return scene.keyword_times[keyword].frac;
    }
    return fallbackFrac;
  }

  function keywordProgress(scene, t, keyword, fallbackFrac = 0.25, rampSec = 0.35) {
    let startT = scene.start + (scene.speech_end - scene.start) * fallbackFrac;
    if (scene && scene.keyword_times && scene.keyword_times[keyword]) {
      startT = scene.keyword_times[keyword].time;
    }
    return clamp((t - startT) / Math.max(0.05, rampSec));
  }

  return {
    clamp,
    lerp,
    easeOutCubic,
    easeInOutCubic,
    power2InOut,
    power3In,
    power4Out,
    expoOut,
    easeOutBack,
    spring,
    beatTime,
    lerpColor,
    evalCamera,
    evalCameraWithVelocity,
    applyMotionBlur,
    applyCamera,
    findActiveScene,
    getKeywordFrac,
    keywordProgress,
    renderStepBadge,
    renderPills,
    renderSubtitles,
  };
})();
