/**
 * Studio V3 Whole-Arm Puppet Rig Pose, Emotion, Action & Comic FX Catalog.
 *
 * Whole-Arm Socket Rotation Convention:
 *   - Each arm slot (`armL`, `armR`) selects an organic whole-arm gesture sprite
 *     (`relaxed`, `thumbs_up`, `explain_open`, `point_side`, `raised_high`, `hip`, `chin_think`)
 *     anchored at its rounded shoulder ball-joint socket `(shX, shY)`.
 *   - `armLRot` / `armRRot` = rotation in degrees around the shoulder socket (`0` = native drawn pose!).
 *     * On `armR` (viewer's right): negative deg swings arm UP/OUTWARD; positive deg swings DOWN/INWARD.
 *     * On `armL` (viewer's left):  positive deg swings arm UP/OUTWARD; negative deg swings DOWN/INWARD.
 */
(function (global) {
  const POSES = {
    idle_talk: {
      label: "Đứng trò chuyện",
      bodyTilt: 0,
      torsoY: 0,
      squashX: 1.0,
      squashY: 1.0,
      headRot: -1.5,
      headX: 0,
      headY: 0,
      armLShape: "relaxed",
      armLRot: 1,
      armRShape: "explain_open",
      armRRot: 8,
      legLUpper: 0,
      legRUpper: 0,
    },

    explain_open: {
      label: "Giải thích mở tay",
      bodyTilt: 1.2,
      torsoY: -2,
      squashX: 1.01,
      squashY: 0.99,
      headRot: 1.5,
      headX: 0,
      headY: 0,
      armLShape: "explain_open",
      armLRot: 6,
      armRShape: "explain_open",
      armRRot: -6,
      legLUpper: 1,
      legRUpper: -1,
    },

    point_up: {
      label: "Chỉ tay lên (Mẹo hay!)",
      bodyTilt: -1.8,
      torsoY: -3,
      squashX: 0.99,
      squashY: 1.02,
      headRot: -3,
      headX: 2,
      headY: -1,
      armLShape: "hip",
      armLRot: 0,
      armRShape: "point_side",
      armRRot: -50,
      legLUpper: 1,
      legRUpper: -1.5,
    },

    point_side: {
      label: "Chỉ sang bảng/sơ đồ",
      bodyTilt: 2.5,
      torsoY: -1,
      squashX: 1.0,
      squashY: 1.0,
      headRot: 4,
      headX: 3,
      headY: 0,
      armLShape: "relaxed",
      armLRot: 2,
      armRShape: "point_side",
      armRRot: -2,
      legLUpper: 1.5,
      legRUpper: -1.5,
    },

    thinking_chin: {
      label: "Chống cằm suy nghĩ",
      bodyTilt: -2,
      torsoY: 1,
      squashX: 1.0,
      squashY: 0.99,
      headRot: -5,
      headX: -2,
      headY: 2,
      armLShape: "hip",
      armLRot: 0,
      armRShape: "chin_think",
      armRRot: 0,
      legLUpper: 0.5,
      legRUpper: -1,
    },

    shocked_hands_up: {
      label: "Giật mình giơ hai tay",
      bodyTilt: 0,
      torsoY: -6,
      squashX: 0.96,
      squashY: 1.05,
      headRot: 2,
      headX: 0,
      headY: -3,
      armLShape: "raised_high",
      armLRot: 4,
      armRShape: "raised_high",
      armRRot: -4,
      legLUpper: 4,
      legRUpper: -4,
    },

    thumbs_up: {
      label: "Giơ ngón cái (Chuẩn Concept 3!)",
      bodyTilt: 0,
      torsoY: 0,
      squashX: 1.0,
      squashY: 1.0,
      headRot: 0,
      headX: 0,
      headY: 0,
      armLShape: "thumbs_up",
      armLRot: -4,
      armRShape: "relaxed",
      armRRot: 0,
      legLUpper: 2.2,
      legRUpper: -2.2,
    },

    hold_prop: {
      label: "Cầm đạo cụ minh họa",
      bodyTilt: 1.5,
      torsoY: -1,
      squashX: 1.0,
      squashY: 1.0,
      headRot: 2,
      headX: 1,
      headY: 0,
      armLShape: "relaxed",
      armLRot: 1,
      armRShape: "explain_open",
      armRRot: -18,
      legLUpper: 0.5,
      legRUpper: -0.5,
    },
  };

  const EMOTIONS = {
    neutral: {
      label: "Bình thường",
      eyeMode: "open",
      talkMood: "normal",
      defaultFx: "none",
    },
    happy: {
      label: "Vui vẻ",
      eyeMode: "happy_arc",
      talkMood: "happy",
      defaultFx: "none",
    },
    excited: {
      label: "Hào hứng",
      eyeMode: "open",
      talkMood: "happy",
      defaultFx: "sparkle",
    },
    curious: {
      label: "Tò mò",
      eyeMode: "open",
      talkMood: "normal",
      defaultFx: "question",
    },
    thinking: {
      label: "Suy nghĩ",
      eyeMode: "open",
      defaultLook: { x: 0.35, y: -0.35 },
      talkMood: "normal",
      defaultFx: "none",
    },
    shocked: {
      label: "Sốc / Ngỡ ngàng",
      eyeMode: "wide",
      talkMood: "stressed",
      defaultFx: "exclaim",
    },
    sweat_panic: {
      label: "Toát mồ hôi / Lo lắng",
      eyeMode: "panic",
      talkMood: "stressed",
      defaultFx: "sweat",
    },
    proud: {
      label: "Tự hào / Đắc ý",
      eyeMode: "smug",
      talkMood: "happy",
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
    for (const k of Object.keys(pB)) {
      if (typeof pA[k] === "number" && typeof pB[k] === "number") {
        // If arm shape swaps mid-transition, add a crisp micro follow-through pop instead of interpolating incompatible angles
        if ((k === "armLRot" && pA.armLShape !== pB.armLShape) || (k === "armRRot" && pA.armRShape !== pB.armRShape)) {
          const pop = Math.sin(u * Math.PI) * (k === "armLRot" ? 6 : -6);
          out[k] = (u < 0.42 ? pA[k] : pB[k]) + pop * (1 - u * 0.5);
        } else {
          out[k] = lerp(pA[k], pB[k], u);
        }
      } else {
        out[k] = u < 0.42 ? pA[k] : pB[k];
      }
    }
    return out;
  }

  /**
   * Layer procedural cyclic action (walk_in / celebrate_jump) + subtle alive breathing onto a base pose.
   */
  function applyActionAndIdle(pose, actionName, t, seed = 0) {
    const p = Object.assign({ legLiftL: 0, legLiftR: 0 }, pose);
    const phase = t + seed * 1.73;

    // Gentle organic breathing (subtle enough that `thumbs_up` preserves 100% Concept 3 silhouette!)
    const breath = Math.sin(phase * 2.3);
    p.torsoY += breath * 1.6;
    p.squashY *= 1 + breath * 0.008;
    p.squashX *= 1 - breath * 0.006;
    p.headRot += Math.sin(phase * 1.3) * 1.1;
    p.armLRot += Math.sin(phase * 2.0 + 0.5) * 1.6;
    if (p.armRShape !== "chin_think") {
      p.armRRot -= Math.sin(phase * 2.0 + 1.1) * 1.6;
    }

    if (actionName === "walk_in") {
      const w = t * 7.8;
      const stepL = Math.max(0, Math.sin(w));
      const stepR = Math.max(0, -Math.sin(w));
      const bounce = Math.abs(Math.sin(w));
      p.torsoY += -bounce * 10;
      p.bodyTilt += Math.sin(w) * 3.4;
      p.headRot += Math.sin(w - 0.4) * 2.8;

      p.legLiftL = stepL * 20;
      p.legLiftR = stepR * 20;
      p.legLUpper = 2 + stepL * 8;
      p.legRUpper = -2 - stepR * 8;

      p.armLShape = "relaxed";
      p.armRShape = "relaxed";
      p.armLRot = 3 + stepR * 18 - stepL * 6;
      p.armRRot = -3 - stepL * 18 + stepR * 6;
    } else if (actionName === "celebrate_jump") {
      const cycle = (t * 1.65) % 1.0;
      if (cycle < 0.18) {
        const k = Math.sin((cycle / 0.18) * Math.PI);
        p.torsoY += k * 12;
        p.squashX *= 1 + k * 0.07;
        p.squashY *= 1 - k * 0.08;
        p.legLUpper = 6 * k;
        p.legRUpper = -6 * k;
      } else if (cycle < 0.78) {
        const u = (cycle - 0.18) / 0.6;
        const arc = Math.sin(u * Math.PI);
        p.torsoY -= arc * 52;
        p.squashX *= 1 - arc * 0.04;
        p.squashY *= 1 + arc * 0.06;
        p.armLShape = "raised_high";
        p.armRShape = "raised_high";
        p.armLRot = 10 * arc;
        p.armRRot = -10 * arc;
        p.legLUpper = 14 * arc;
        p.legRUpper = -14 * arc;
      } else {
        const k = Math.sin(((cycle - 0.78) / 0.22) * Math.PI);
        p.torsoY += k * 8;
        p.squashX *= 1 + k * 0.05;
        p.squashY *= 1 - k * 0.05;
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
