/**
 * Full-Body Puppet Rig Pose, Emotion, Action & Comic FX Catalog (V1 Production Set).
 *
 * Coordinate convention (character facing front/slightly 3/4 toward viewer):
 * - Left arm (L) = viewer's LEFT side (character's right arm)
 * - Right arm (R) = viewer's RIGHT side (character's left arm)
 * - Angle 0 deg on arms = hanging straight down; positive deg rotates clockwise (SVG coords).
 *   * For Left arm (viewer's left): positive angle swings arm OUTWARD/UPWARD to the left.
 *   * For Right arm (viewer's right): negative angle swings arm OUTWARD/UPWARD to the right.
 * - Angle 0 deg on legs = standing straight down.
 */
(function (global) {
  const POSES = {
    idle_talk: {
      label: "Đứng trò chuyện",
      bodyTilt: 0,
      torsoY: 0,
      squashX: 1.0,
      squashY: 1.0,
      headRot: -2,
      headX: 0,
      headY: 0,
      armLUpper: 14,
      armLLower: -18,
      handL: "open",
      armRUpper: -22,
      armRLower: -24,
      handR: "open",
      legLUpper: 4,
      legLLower: 0,
      footL: 0,
      legRUpper: -4,
      legRLower: 0,
      footR: 0,
    },

    explain_open: {
      label: "Giải thích mở tay",
      bodyTilt: 1.5,
      torsoY: -2,
      squashX: 1.02,
      squashY: 0.99,
      headRot: 2,
      headX: 0,
      headY: 0,
      armLUpper: 46,
      armLLower: 22,
      handL: "open",
      armRUpper: -56,
      armRLower: -32,
      handR: "open",
      legLUpper: 6,
      legLLower: 0,
      footL: -2,
      legRUpper: -6,
      legRLower: 0,
      footR: 2,
    },

    point_up: {
      label: "Chỉ tay lên (Mẹo hay!)",
      bodyTilt: -2,
      torsoY: -4,
      squashX: 0.98,
      squashY: 1.03,
      headRot: -4,
      headX: 2,
      headY: -2,
      armLUpper: 42,
      armLLower: -76,
      handL: "hip",
      armRUpper: -116,
      armRLower: -42,
      handR: "point",
      legLUpper: 5,
      legLLower: 0,
      footL: 0,
      legRUpper: -6,
      legRLower: 0,
      footR: 0,
    },

    point_side: {
      label: "Chỉ sang bảng/sơ đồ",
      bodyTilt: 4,
      torsoY: -1,
      squashX: 1.0,
      squashY: 1.0,
      headRot: 6,
      headX: 5,
      headY: 0,
      armLUpper: 20,
      armLLower: -26,
      handL: "open",
      armRUpper: -84,
      armRLower: -8,
      handR: "point",
      legLUpper: 8,
      legLLower: 0,
      footL: 0,
      legRUpper: -8,
      legRLower: 0,
      footR: 0,
    },

    thinking_chin: {
      label: "Chống cằm suy nghĩ",
      bodyTilt: -3,
      torsoY: 2,
      squashX: 1.0,
      squashY: 0.99,
      headRot: -8,
      headX: -4,
      headY: 2,
      armLUpper: 22,
      armLLower: -78,
      handL: "fist",
      armRUpper: 14,
      armRLower: 152,
      handR: "chin",
      legLUpper: 3,
      legLLower: 0,
      footL: 0,
      legRUpper: -5,
      legRLower: 4,
      footR: 0,
    },

    shocked_hands_up: {
      label: "Giật mình giơ hai tay",
      bodyTilt: 0,
      torsoY: -8,
      squashX: 0.95,
      squashY: 1.06,
      headRot: 3,
      headX: 0,
      headY: -4,
      armLUpper: 108,
      armLLower: 48,
      handL: "open",
      armRUpper: -108,
      armRLower: -48,
      handR: "open",
      legLUpper: 10,
      legLLower: -8,
      footL: 4,
      legRUpper: -10,
      legRLower: 8,
      footR: -4,
    },

    thumbs_up: {
      label: "Giơ ngón cái (Chuẩn!)",
      bodyTilt: -1.5,
      torsoY: -3,
      squashX: 1.0,
      squashY: 1.02,
      headRot: -3,
      headX: 0,
      headY: -1,
      armLUpper: 54,
      armLLower: 78,
      handL: "thumbs_up",
      armRUpper: -16,
      armRLower: 10,
      handR: "open",
      legLUpper: 5,
      legLLower: 0,
      footL: 0,
      legRUpper: -5,
      legRLower: 0,
      footR: 0,
    },

    hold_prop: {
      label: "Cầm đạo cụ minh họa",
      bodyTilt: 2,
      torsoY: -1,
      squashX: 1.0,
      squashY: 1.0,
      headRot: 3,
      headX: 2,
      headY: 0,
      armLUpper: 16,
      armLLower: -18,
      handL: "open",
      armRUpper: -46,
      armRLower: -38,
      handR: "hold",
      legLUpper: 4,
      legLLower: 0,
      footL: 0,
      legRUpper: -5,
      legRLower: 0,
      footR: 0,
    },
  };

  const EMOTIONS = {
    neutral: {
      label: "Bình thường",
      eyeMode: "open", // open | happy_arc | wide | smug | panic
      pupilScale: 1.0,
      browL: { y: 0, rot: 0, curve: 1 },
      browR: { y: 0, rot: 0, curve: 1 },
      restMouth: "smile_soft",
      talkMood: "normal",
      blushOpacity: 0.42,
      defaultFx: "none",
    },
    happy: {
      label: "Vui vẻ",
      eyeMode: "happy_arc",
      pupilScale: 1.0,
      browL: { y: -4, rot: -6, curve: 1.3 },
      browR: { y: -4, rot: 6, curve: 1.3 },
      restMouth: "smile_open",
      talkMood: "happy",
      blushOpacity: 0.65,
      defaultFx: "none",
    },
    excited: {
      label: "Hào hứng",
      eyeMode: "open",
      pupilScale: 1.12,
      eyeSparkle: true,
      browL: { y: -7, rot: -10, curve: 1.4 },
      browR: { y: -7, rot: 10, curve: 1.4 },
      restMouth: "grin_open",
      talkMood: "happy",
      blushOpacity: 0.62,
      defaultFx: "sparkle",
    },
    curious: {
      label: "Tò mò",
      eyeMode: "open",
      pupilScale: 1.02,
      browL: { y: -7, rot: -10, curve: 1.3 },
      browR: { y: 1, rot: -6, curve: 0.6 },
      restMouth: "curious_o",
      talkMood: "normal",
      blushOpacity: 0.35,
      defaultFx: "question",
    },
    thinking: {
      label: "Suy nghĩ",
      eyeMode: "open",
      pupilScale: 0.96,
      defaultLook: { x: 0.45, y: -0.45 },
      browL: { y: -4, rot: -12, curve: 0.9 },
      browR: { y: 2, rot: 8, curve: 0.4 },
      restMouth: "hmm",
      talkMood: "normal",
      blushOpacity: 0.32,
      defaultFx: "none",
    },
    shocked: {
      label: "Sốc / Ngỡ ngàng",
      eyeMode: "wide",
      pupilScale: 0.56,
      browL: { y: -11, rot: -16, curve: 1.5 },
      browR: { y: -11, rot: 16, curve: 1.5 },
      restMouth: "shock_o",
      talkMood: "stressed",
      blushOpacity: 0.22,
      defaultFx: "exclaim",
    },
    sweat_panic: {
      label: "Toát mồ hôi / Lo lắng",
      eyeMode: "panic",
      pupilScale: 0.7,
      browL: { y: -3, rot: -20, curve: -0.5 },
      browR: { y: -3, rot: 20, curve: -0.5 },
      restMouth: "wavy_panic",
      talkMood: "stressed",
      blushOpacity: 0.28,
      defaultFx: "sweat",
    },
    proud: {
      label: "Tự hào / Đắc ý",
      eyeMode: "smug",
      pupilScale: 0.95,
      browL: { y: -2, rot: 10, curve: 0.8 },
      browR: { y: -5, rot: -12, curve: 1.2 },
      restMouth: "smirk",
      talkMood: "happy",
      blushOpacity: 0.55,
      defaultFx: "sparkle",
    },
  };

  const ACTIONS = {
    none: { label: "Đứng yên (Idle)" },
    walk_in: { label: "Đi bộ bước vào" },
    celebrate_jump: { label: "Nhảy ăn mừng" },
  };

  const FX = {
    none: { label: "Không" },
    sweat: { label: "Giọt mồ hôi" },
    question: { label: "Dấu hỏi (?)" },
    exclaim: { label: "Dấu chấm than (!)" },
    sparkle: { label: "Lấp lánh (✨)" },
  };

  function lerp(a, b, u) {
    return a + (b - a) * u;
  }

  function blendPose(pA, pB, u) {
    const out = {};
    for (const k of Object.keys(pA)) {
      if (typeof pA[k] === "number" && typeof pB[k] === "number") {
        out[k] = lerp(pA[k], pB[k], u);
      } else {
        out[k] = u < 0.5 ? pA[k] : pB[k];
      }
    }
    return out;
  }

  /**
   * Layer procedural cyclic action (walk_in / celebrate_jump) + organic breathing onto a base pose.
   */
  function applyActionAndIdle(pose, actionName, t, seed = 0) {
    const p = Object.assign({ legLiftL: 0, legLiftR: 0 }, pose);
    const phase = t + seed * 1.73;

    // Subtle universal alive breathing
    const breath = Math.sin(phase * 2.4);
    p.torsoY += breath * 2.2;
    p.squashY *= 1 + breath * 0.012;
    p.squashX *= 1 - breath * 0.008;
    p.headRot += Math.sin(phase * 1.35) * 1.6;
    p.armLUpper += Math.sin(phase * 2.1 + 0.5) * 2.2;
    p.armRUpper -= Math.sin(phase * 2.1 + 1.1) * 2.2;

    // Secondary hair tuft spring lag value
    p.cowlickRot = Math.sin(phase * 3.2 - 0.6) * 4.5 + p.headRot * 0.35;

    if (actionName === "walk_in") {
      // Natural front-3/4 jaunty cartoon walk: vertical alternating knee lifts (never scissor-crosses!)
      const w = t * 7.8;
      const stepL = Math.max(0, Math.sin(w));
      const stepR = Math.max(0, -Math.sin(w));
      const bounce = Math.abs(Math.sin(w));
      p.torsoY += -bounce * 12;
      p.bodyTilt += Math.sin(w) * 4.2;
      p.headRot += Math.sin(w - 0.4) * 3.5;

      p.legLiftL = stepL * 24;
      p.legLiftR = stepR * 24;
      p.legLUpper = 4 + stepL * 11;
      p.legLLower = -stepL * 12;
      p.footL = stepL * 10;
      p.legRUpper = -4 - stepR * 11;
      p.legRLower = stepR * 12;
      p.footR = -stepR * 10;

      // Counter-swinging cheerful arms
      p.armLUpper = 18 + stepR * 22 - stepL * 8;
      p.armLLower = -16 - stepR * 16;
      p.armRUpper = -18 - stepL * 22 + stepR * 8;
      p.armRLower = 16 + stepL * 16;
      p.cowlickRot += bounce * 9;
    } else if (actionName === "celebrate_jump") {
      const cycle = (t * 1.65) % 1.0; // ~0.6s per joyful hop
      if (cycle < 0.18) {
        // Anticipation crouch
        const k = Math.sin((cycle / 0.18) * Math.PI);
        p.torsoY += k * 14;
        p.squashX *= 1 + k * 0.09;
        p.squashY *= 1 - k * 0.1;
        p.legLUpper = 14 * k;
        p.legRUpper = -14 * k;
      } else if (cycle < 0.78) {
        // Airborne V-shape victory jump (arms stay cleanly clear of glasses & face!)
        const u = (cycle - 0.18) / 0.6;
        const arc = Math.sin(u * Math.PI);
        p.torsoY -= arc * 56;
        p.squashX *= 1 - arc * 0.06;
        p.squashY *= 1 + arc * 0.08;
        p.armLUpper = lerp(p.armLUpper, 128, arc);
        p.armLLower = lerp(p.armLLower, 14, arc);
        p.armRUpper = lerp(p.armRUpper, -128, arc);
        p.armRLower = lerp(p.armRLower, -14, arc);
        p.handL = "open";
        p.handR = "open";
        p.legLUpper = 16 * arc;
        p.legLLower = 20 * arc;
        p.legRUpper = -16 * arc;
        p.legRLower = -20 * arc;
        p.cowlickRot += arc * 15;
      } else {
        // Landing settle squash
        const k = Math.sin(((cycle - 0.78) / 0.22) * Math.PI);
        p.torsoY += k * 10;
        p.squashX *= 1 + k * 0.07;
        p.squashY *= 1 - k * 0.07;
      }
    }

    return p;
  }

  global.MascotPoses = {
    POSES,
    EMOTIONS,
    ACTIONS,
    FX,
    getPose(name) {
      return POSES[name] || POSES.idle_talk;
    },
    getEmotion(name) {
      return EMOTIONS[name] || EMOTIONS.neutral;
    },
    blendPose,
    applyActionAndIdle,
    listPoses: () => Object.keys(POSES),
    listEmotions: () => Object.keys(EMOTIONS),
    listActions: () => Object.keys(ACTIONS),
    listFx: () => Object.keys(FX),
  };
})(typeof window !== "undefined" ? window : globalThis);
