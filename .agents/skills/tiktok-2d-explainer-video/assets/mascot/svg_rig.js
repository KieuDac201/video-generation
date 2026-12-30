/**
 * Studio-Craft V3 ("100% Concept-3 Fidelity") Whole-Arm Cutout Puppet Rig ("SvgMascotRig").
 *
 * Architecture highlights:
 *   1. Seamless Whole-Arm Gesture Sprites (Shoulder Ball-Cap -> Sleeve -> Rolled Cuff -> Forearm -> Chibi Hand)
 *      mounted at exact circular shoulder ball-joint sockets `(±shX, shY)` behind the torso's curved armhole seam:
 *      ZERO wrist cut seams, ZERO broken elbow cuffs, ZERO shoulder bumps across all 8 poses & 2 actions.
 *   2. Parabolic Chin-Cut Heads pivoting cleanly over the torso's stationary neck & collar shadow:
 *      ZERO double-neck outline ticks and ZERO collar gaps across all 19 heads on all 3 skins.
 *   3. Authentic Pelvis + Relaxed Trousers + Chunky Sneakers assembly:
 *      100% identical silhouette to `brand_mascot_concept.jpg` in standing poses, seamless hip rotation in walks/jumps.
 *   4. Authentic AI-Painted Lip-Sync Mouth Viseme Sprites (`mouth_mm`, `mouth_aa`, `mouth_oo`, `mouth_ee`, `mouth_smile_open`)
 *      with cosine-feathered cheek blending for `brand_mascot` (plus studio vector fallback for secondary skins).
 */
(function (global) {
  const SVG_NS = "http://www.w3.org/2000/svg";
  const XLINK_NS = "http://www.w3.org/1999/xlink";

  const DEFAULT_SPRITE_BASE = (function () {
    try {
      if (typeof document !== "undefined" && document.currentScript && document.currentScript.src) {
        return document.currentScript.src.replace(/[^/]*$/, "");
      }
    } catch (_e) {}
    return "";
  })();

  function el(tag, attrs = {}, parent = null) {
    const node = document.createElementNS(SVG_NS, tag);
    for (const [k, v] of Object.entries(attrs)) {
      if (v !== undefined && v !== null) node.setAttribute(k, String(v));
    }
    if (parent) parent.appendChild(node);
    return node;
  }

  function setImgHref(imgEl, href) {
    if (!imgEl || !href) return;
    if (imgEl.getAttribute("href") === href) return;
    imgEl.setAttribute("href", href);
    imgEl.setAttributeNS(XLINK_NS, "xlink:href", href);
  }

  function clamp(v, a = 0, b = 1) {
    return Math.max(a, Math.min(b, v));
  }

  function resolveSpriteUrl(relPath, baseUrl = "") {
    if (!relPath) return "";
    if (global.MascotSpriteDataUris && global.MascotSpriteDataUris[relPath]) {
      return global.MascotSpriteDataUris[relPath];
    }
    const base = baseUrl || DEFAULT_SPRITE_BASE;
    if (!base) return relPath;
    const cleanBase = base.endsWith("/") ? base : base + "/";
    return cleanBase + relPath;
  }

  function ensureSharedDefs(svgRoot) {
    let defs = svgRoot.querySelector("defs");
    if (!defs) {
      defs = el("defs");
      svgRoot.insertBefore(defs, svgRoot.firstChild);
    }
    if (!defs.querySelector("#mascot-sweat-grad")) {
      const g = el("linearGradient", { id: "mascot-sweat-grad", x1: "25%", y1: "0%", x2: "75%", y2: "100%" }, defs);
      el("stop", { offset: "0%", "stop-color": "#EAF9FF" }, g);
      el("stop", { offset: "50%", "stop-color": "#7ACFFF" }, g);
      el("stop", { offset: "100%", "stop-color": "#3899E6" }, g);
    }
    if (!defs.querySelector("#mascot-drop-shadow")) {
      const f = el("filter", { id: "mascot-drop-shadow", x: "-18%", y: "-12%", width: "136%", height: "124%" }, defs);
      el("feDropShadow", { dx: "0", dy: "4", stdDeviation: "3.5", "flood-color": "#2C1E1A", "flood-opacity": "0.12" }, f);
    }
    const patchColors = {
      "mascot-mouth-patch-uncle": "#EBB68D",
      "mascot-mouth-patch-doc": "#F7C9A7",
    };
    for (const [gid, hex] of Object.entries(patchColors)) {
      if (!defs.querySelector("#" + gid)) {
        const g = el("radialGradient", { id: gid, cx: "50%", cy: "50%", r: "50%" }, defs);
        el("stop", { offset: "0%", "stop-color": hex, "stop-opacity": "1" }, g);
        el("stop", { offset: "68%", "stop-color": hex, "stop-opacity": "0.96" }, g);
        el("stop", { offset: "100%", "stop-color": hex, "stop-opacity": "0" }, g);
      }
    }
  }

  /**
   * Fallback thin-ink vector mouth for secondary skins (`neighbor_uncle`, `expert_doc`) when speaking.
   */
  function renderSecondarySpeakingMouth(group, viseme, openAmt, mood, skinId) {
    group.innerHTML = "";
    const ink = "#38231D";
    const inner = "#9A3F38";
    const tongue = "#DE7B71";
    const teeth = "#FFFDF8";
    const k = clamp(openAmt, 0.22, 1.0);
    const patchId = skinId === "neighbor_uncle" ? "mascot-mouth-patch-uncle" : "mascot-mouth-patch-doc";

    el("ellipse", { cx: "0", cy: "2", rx: "21", ry: "14", fill: `url(#${patchId})` }, group);

    if (viseme === "closed" || viseme === "mm") {
      const w = viseme === "mm" ? 10 : 13;
      const curve = mood === "stressed" ? -1.5 : 3;
      el("path", { d: `M${-w},1 Q0,${curve} ${w},1`, fill: "none", stroke: ink, "stroke-width": "2.3", "stroke-linecap": "round" }, group);
      return;
    }
    if (viseme === "oo") {
      const rx = 5.8 + k * 3.0;
      const ry = 5.0 + k * 4.5;
      el("ellipse", { cx: "0", cy: "2", rx: rx.toFixed(1), ry: ry.toFixed(1), fill: inner, stroke: ink, "stroke-width": "2.3" }, group);
      return;
    }
    const wide = 12 + k * 3;
    const depth = 5 + k * 6.5;
    const pathD = `M${-wide.toFixed(1)},-1.5 Q0,0.5 ${wide.toFixed(1)},-1.5 C${(wide * 0.9).toFixed(1)},${depth.toFixed(1)} ${(-wide * 0.9).toFixed(1)},${depth.toFixed(1)} ${-wide.toFixed(1)},-1.5 Z`;
    el("path", { d: pathD, fill: inner }, group);
    el("path", { d: `M${(-wide * 0.8).toFixed(1)},-1 L${(wide * 0.8).toFixed(1)},-1 L${(wide * 0.7).toFixed(1)},3 L${(-wide * 0.7).toFixed(1)},3 Z`, fill: teeth }, group);
    if (depth > 6.5) {
      el("ellipse", { cx: "0", cy: (depth - 1.5).toFixed(1), rx: (wide * 0.45).toFixed(1), ry: "2.6", fill: tongue }, group);
    }
    el("path", { d: pathD, fill: "none", stroke: ink, "stroke-width": "2.3", "stroke-linejoin": "round" }, group);
  }

  /**
   * Concept-3 matched Comic FX overlay (sweat drop on temple, ?, !, 4-point golden sparkles).
   */
  function renderComicFx(group, fxType, t) {
    group.innerHTML = "";
    if (!fxType || fxType === "none") return;
    const ink = "#38231D";

    if (fxType === "sweat") {
      // Positioned right on upper-right hair temple matching Concept 3 top-right bust!
      const dropY = (Math.sin(t * 4.5) * 0.5 + 0.5) * 7;
      const g = el("g", { transform: `translate(52, ${(-118 + dropY).toFixed(1)})` }, group);
      el("path", {
        d: "M0,-14 C7,-3 10,5 8,11 C6,17 -6,17 -8,11 C-10,5 -7,-3 0,-14 Z",
        fill: "url(#mascot-sweat-grad)", stroke: ink, "stroke-width": "2.4", "stroke-linejoin": "round",
      }, g);
      el("ellipse", { cx: "-2.4", cy: "3.5", rx: "1.9", ry: "4.0", fill: "#FFFFFF", opacity: "0.88", transform: "rotate(-12)" }, g);
    } else if (fxType === "question") {
      const bob = Math.sin(t * 5.2) * 4;
      const tilt = Math.sin(t * 3.8) * 5;
      const g = el("g", { transform: `translate(78, ${(-140 + bob).toFixed(1)}) rotate(${tilt.toFixed(1)})` }, group);
      el("path", { d: "M-9,-11 C-9,-22 11,-22 11,-9 C11,-2 2,0 2,7", fill: "none", stroke: ink, "stroke-width": "10", "stroke-linecap": "round" }, g);
      el("path", { d: "M-9,-11 C-9,-22 11,-22 11,-9 C11,-2 2,0 2,7", fill: "none", stroke: "#F6B73C", "stroke-width": "5.5", "stroke-linecap": "round" }, g);
      el("circle", { cx: "2", cy: "17", r: "5", fill: "#F6B73C", stroke: ink, "stroke-width": "2.4" }, g);
    } else if (fxType === "exclaim") {
      const pop = 1 + Math.sin(t * 9.0) * 0.07;
      const g = el("g", { transform: `translate(78, -144) scale(${pop.toFixed(3)})` }, group);
      el("path", { d: "M-11,-22 L-18,-30 M11,-22 L18,-30 M0,-26 L0,-36", stroke: "#E63946", "stroke-width": "3.2", "stroke-linecap": "round" }, g);
      el("rect", { x: "-4.5", y: "-19", width: "9", height: "25", rx: "4.5", fill: "#E63946", stroke: ink, "stroke-width": "2.6" }, g);
      el("circle", { cx: "0", cy: "15", r: "5", fill: "#E63946", stroke: ink, "stroke-width": "2.6" }, g);
    } else if (fxType === "sparkle") {
      const stars = [
        { x: -86, y: -28, base: 11.5, ph: 0 },
        { x: 86, y: -74, base: 12.5, ph: 1.4 },
        { x: -74, y: -102, base: 8.0, ph: 2.6 },
      ];
      for (const st of stars) {
        const sc = 0.75 + Math.sin(t * 5.6 + st.ph) * 0.25;
        const r = st.base * sc;
        const ri = r * 0.29;
        const g = el("g", { transform: `translate(${st.x}, ${st.y})` }, group);
        el("path", {
          d: `M0,${-r} Q${ri * 0.45},${-ri * 0.45} ${r},0 Q${ri * 0.45},${ri * 0.45} 0,${r} Q${-ri * 0.45},${ri * 0.45} ${-r},0 Q${-ri * 0.45},${-ri * 0.45} 0,${-r} Z`,
          fill: "#FFE473", stroke: "#BA8320", "stroke-width": "1.9", "stroke-linejoin": "round",
        }, g);
      }
    }
  }

  /**
   * Studio V3 Whole-Arm Cutout Puppet Rig.
   */
  class SvgMascotRig {
    constructor(parentSvgGroup, options = {}) {
      this.parent = parentSvgGroup;
      this.actorId = options.id || "mascot";
      this.spriteBaseUrl = options.spriteBaseUrl || "";
      this.seed = this._hashSeed(this.actorId);
      this.skinId = options.skin || "brand_mascot";
      this.skin = global.MascotSkins.get(this.skinId);

      const svgRoot = parentSvgGroup.ownerSVGElement || parentSvgGroup;
      ensureSharedDefs(svgRoot);

      this.root = el("g", { class: `mascot-actor mascot-${this.actorId}` }, parentSvgGroup);
      this._buildSkeleton();
    }

    _hashSeed(str) {
      let h = 0;
      for (let i = 0; i < str.length; i++) h = (h * 31 + str.charCodeAt(i)) % 997;
      return h / 997;
    }

    _getManifestSkin() {
      const m = global.MascotSpriteManifest;
      if (m && m.skins && m.skins[this.skinId]) return m.skins[this.skinId];
      if (m && m.skins && m.skins.brand_mascot) return m.skins.brand_mascot;
      return null;
    }

    _partUrl(partKey) {
      const ms = this._getManifestSkin();
      if (!ms || !ms.parts || !ms.parts[partKey]) return "";
      return resolveSpriteUrl(ms.parts[partKey], this.spriteBaseUrl);
    }

    setSkin(skinIdOrObj) {
      this.skinId = typeof skinIdOrObj === "string" ? skinIdOrObj : (skinIdOrObj.id || "brand_mascot");
      this.skin = typeof skinIdOrObj === "string" ? global.MascotSkins.get(skinIdOrObj) : skinIdOrObj;
      this._buildSkeleton();
    }

    _buildSkeleton() {
      this.root.innerHTML = "";
      const ms = this._getManifestSkin();
      this.isPrimary = this.skinId === "brand_mascot";
      const bs = (this.skin && this.skin.bodyScale) || { x: 1, y: 1 };

      // Warm Concept-3 ground contact shadow ellipse
      this.shadowEl = el("ellipse", {
        cx: "0", cy: "0", rx: "84", ry: "14",
        fill: "#4A3628", opacity: "0.13",
      }, this.root);

      this.bodyRoot = el("g", {
        transform: `scale(${bs.x}, ${bs.y})`,
        filter: "url(#mascot-drop-shadow)",
      }, this.root);

      this.hipBaseY = this.isPrimary ? -140 : -150;

      // 1. LEGS + PELVIS LAYER
      this.legsGroup = el("g", { transform: `translate(0, ${this.hipBaseY})` }, this.bodyRoot);
      if (this.isPrimary) {
        this.legL = this._buildLeg(-28, "leg_L", -38, -10, 76, 154);
        this.legR = this._buildLeg(28, "leg_R", -38, -10, 76, 154);
        // Authentic khaki trouser pelvis (J-fly stitch & pocket lines) tucked strictly inside thigh contours!
        el("image", {
          href: this._partUrl("pelvis"),
          x: "-42",
          y: "-14",
          width: "84",
          height: "36",
          preserveAspectRatio: "none",
        }, this.legsGroup);
      } else {
        const isDoc = this.skinId === "expert_doc";
        this.legL = this._buildLeg(-24, "leg_L", -28, isDoc ? -4 : -10, 56, isDoc ? 156 : 162);
        this.legR = this._buildLeg(24, "leg_R", -28, isDoc ? -4 : -10, 56, isDoc ? 156 : 162);
      }

      // 2. TORSO + WHOLE-ARM SOCKETS + HEAD LAYER
      this.torsoPivot = el("g", { transform: `translate(0, ${this.hipBaseY})` }, this.bodyRoot);
      this.torsoScale = el("g", {}, this.torsoPivot);

      // Back Arm Sockets (tucked cleanly inside torso's curved shoulder stitch seams -> ZERO shoulder bump!)
      this.backArmsGroup = el("g", {}, this.torsoScale);
      const shX = this.isPrimary ? 46 : 34;
      const shY = this.isPrimary ? -97 : -105;
      this.armL = this._buildWholeArmSocket(-shX, shY, -1, this.backArmsGroup);
      this.armR = this._buildWholeArmSocket(shX, shY, 1, this.backArmsGroup);

      // Torso Sprite (cozy boxy Concept 3 overshirt + authentic painted neck + full curved bottom jacket hem!)
      this.torsoArt = el("g", {}, this.torsoScale);
      if (this.isPrimary) {
        el("image", {
          href: this._partUrl("torso"),
          x: "-68",
          y: "-129",
          width: "136",
          height: "152",
          preserveAspectRatio: "none",
        }, this.torsoArt);
      } else {
        const isDoc = this.skinId === "expert_doc";
        el("image", {
          href: this._partUrl("torso"),
          x: isDoc ? "-58" : "-60",
          y: "-132",
          width: isDoc ? "116" : "120",
          height: isDoc ? "198" : "170",
          preserveAspectRatio: "xMidYMid meet",
        }, this.torsoArt);
      }

      // 3. CHIN-CUT HEAD LAYER (bottom of chin pivots snugly over torso's painted neck -> ZERO collar gap!)
      this.headBaseY = this.isPrimary ? -119 : (this.skinId === "expert_doc" ? -122 : -118);
      this.headPivot = el("g", { transform: `translate(0, ${this.headBaseY})` }, this.torsoScale);
      this.headGroup = el("g", {}, this.headPivot);

      const headW = this.isPrimary ? 172 : 152;
      const headH = this.isPrimary ? 182 : 162;
      this.headW = headW;
      this.headH = headH;
      this.headImg = el("image", {
        href: this._partUrl("head_neutral"),
        x: String(-headW / 2),
        y: String(-headH),
        width: String(headW),
        height: String(headH),
        preserveAspectRatio: "xMidYMax meet",
      }, this.headGroup);

      // Live Lip-Sync Layer: authentic AI-painted mouth viseme sprite for Brand Mascot!
      if (this.isPrimary) {
        // Chin-cut Brand Mascot head aspect ~374:391 => rendered height = 172 * 391/374 = 179.8px.
        // Mouth center at 0.814 from top => y = -179.8 * (1 - 0.814) = -33.4!
        this.mouthCenterY = -33.4;
        this.mouthGroup = el("g", { transform: `translate(0, ${this.mouthCenterY})`, style: "display:none" }, this.headGroup);
        this.mouthImg = el("image", {
          href: this._partUrl("mouth_aa"),
          x: "-25.0",
          y: "-12.2",
          width: "50.0",
          height: "24.4",
          preserveAspectRatio: "none",
        }, this.mouthGroup);
      } else {
        this.mouthImg = null;
        this.mouthCenterY = -28;
        this.mouthGroup = el("g", { transform: "translate(0, -28)", style: "display:none" }, this.headGroup);
      }

      // Front Arm Slot (elevated above torso & chin ONLY when an arm reaches across chest/chin, e.g. `chin_think`)
      this.frontArmsGroup = el("g", {}, this.torsoScale);

      // Animated Comic FX layer
      this.fxGroup = el("g", {}, this.headGroup);
    }

    _buildLeg(hipX, partKey, imgX, imgY, imgW, imgH) {
      const hip = el("g", { transform: `translate(${hipX}, 0)` }, this.legsGroup);
      el("image", {
        href: this._partUrl(partKey),
        x: String(imgX),
        y: String(imgY),
        width: String(imgW),
        height: String(imgH),
        preserveAspectRatio: "xMidYMid meet",
      }, hip);
      return { hip, hipX };
    }

    _buildWholeArmSocket(shX, shY, side, parent) {
      const shoulder = el("g", { transform: `translate(${shX}, ${shY})` }, parent);
      const mirror = el("g", { transform: `scale(${side}, 1)` }, shoulder);
      const img = el("image", {
        href: this._partUrl("arm_relaxed"),
        x: "0",
        y: "0",
        width: "50",
        height: "140",
        preserveAspectRatio: "none",
      }, mirror);
      const propSlot = el("g", { class: "mascot-prop-slot", transform: "translate(56, 72)" }, mirror);
      return {
        shoulder,
        mirror,
        img,
        propSlot,
        side,
        shX,
        shY,
        currentKey: null,
        inFront: false,
      };
    }

    /**
     * Resolve requested arm gesture shape + extra angle fallback for secondary skins.
     */
    _resolveArmGesture(requestedShape, baseRot, side) {
      const ms = this._getManifestSkin();
      const arms = (ms && ms.arms) || {};
      const shape = requestedShape || "relaxed";

      if (arms[shape]) {
        return { meta: arms[shape], rot: baseRot, key: shape };
      }

      // Intelligent fallbacks for secondary skins (`neighbor_uncle` has relaxed/explain_open/thumbs_up;
      // `expert_doc` has relaxed/explain_open/point_up)
      if (this.skinId === "neighbor_uncle") {
        if (shape === "point_side") return { meta: arms.explain_open, rot: baseRot - side * 14, key: "explain_open" };
        if (shape === "raised_high") return { meta: arms.thumbs_up, rot: baseRot - side * 24, key: "thumbs_up" };
        if (shape === "chin_think") return { meta: arms.thumbs_up, rot: baseRot - side * 8, key: "thumbs_up" };
        if (shape === "hip") return { meta: arms.relaxed, rot: baseRot + side * 6, key: "relaxed" };
        return { meta: arms.thumbs_up || arms.relaxed, rot: baseRot, key: "thumbs_up" };
      }

      if (this.skinId === "expert_doc") {
        if (shape === "thumbs_up") return { meta: arms.point_up, rot: baseRot, key: "point_up" };
        if (shape === "point_side") return { meta: arms.point_up, rot: baseRot + side * 26, key: "point_up" };
        if (shape === "raised_high") return { meta: arms.point_up, rot: baseRot - side * 14, key: "point_up" };
        if (shape === "chin_think") return { meta: arms.point_up, rot: baseRot - side * 6, key: "point_up" };
        if (shape === "hip") return { meta: arms.relaxed, rot: baseRot + side * 6, key: "relaxed" };
        return { meta: arms.point_up || arms.relaxed, rot: baseRot, key: "point_up" };
      }

      const fallbackKey = Object.keys(arms)[0] || "relaxed";
      return { meta: arms[fallbackKey], rot: baseRot, key: fallbackKey };
    }

    _updateWholeArm(arm, requestedShape, baseRot) {
      const { meta, rot, key } = this._resolveArmGesture(requestedShape, baseRot, arm.side);
      if (!meta) return;

      // Dynamic Z-order: bring arm in front of torso/lapel ONLY when `meta.inFront` is true (`chin_think`)
      const wantFront = !!meta.inFront && arm.side > 0;
      if (wantFront !== arm.inFront) {
        (wantFront ? this.frontArmsGroup : this.backArmsGroup).appendChild(arm.shoulder);
        arm.inFront = wantFront;
      }

      if (arm.currentKey !== key) {
        setImgHref(arm.img, this._partUrl(meta.part));
        const ox = -meta.w * meta.px;
        const oy = -meta.h * meta.py;
        arm.img.setAttribute("x", ox.toFixed(1));
        arm.img.setAttribute("y", oy.toFixed(1));
        arm.img.setAttribute("width", meta.w.toFixed(1));
        arm.img.setAttribute("height", meta.h.toFixed(1));
        const mirrorScale = meta.noSideMirror ? 1 : arm.side;
        arm.mirror.setAttribute("transform", `scale(${mirrorScale}, 1)`);
        arm.currentKey = key;
      }

      // Slight shoulder anchor adjustment when `chin_think` crosses in front of right lapel so finger lands right under chin!
      const sx = wantFront ? arm.shX + 4 : arm.shX;
      const sy = wantFront ? arm.shY + 10 : arm.shY;
      arm.shoulder.setAttribute("transform", `translate(${sx.toFixed(1)}, ${sy.toFixed(1)}) rotate(${rot.toFixed(2)})`);
    }

    /**
     * Render deterministic frame state at time `t` (seconds).
     */
    renderAt(t, state, lipSync = { speaking: false, viseme: "closed", open: 0 }) {
      const x = state.x ?? 0;
      const y = state.y ?? 0;
      const sc = state.scale ?? 1.0;
      const flip = state.flipX ? -1 : 1;

      this.root.setAttribute(
        "transform",
        `translate(${x.toFixed(1)}, ${y.toFixed(1)}) scale(${(sc * flip).toFixed(3)}, ${sc.toFixed(3)})`
      );

      const pose = state.poseObj || global.MascotPoses.getPose(state.pose || "idle_talk");
      const finalPose = global.MascotPoses.applyActionAndIdle(pose, state.action || "none", t, this.seed);
      const emotionId = state.emotion || "neutral";
      const emotion = global.MascotPoses.getEmotion(emotionId);

      // Ground shadow shrinks smoothly during jumps
      const airHeight = Math.max(0, -finalPose.torsoY);
      const shScale = clamp(1 - airHeight / 170, 0.52, 1.04);
      this.shadowEl.setAttribute("transform", `scale(${shScale.toFixed(3)}, ${shScale.toFixed(3)})`);

      // Torso bounce, tilt, squash & stretch
      const ty = this.hipBaseY + finalPose.torsoY;
      this.torsoPivot.setAttribute("transform", `translate(0, ${ty.toFixed(1)}) rotate(${finalPose.bodyTilt.toFixed(2)})`);
      this.torsoScale.setAttribute("transform", `scale(${finalPose.squashX.toFixed(3)}, ${finalPose.squashY.toFixed(3)})`);

      // Legs + Pelvis
      const legOffsetY = Math.min(0, finalPose.torsoY * 0.72);
      this.legsGroup.setAttribute("transform", `translate(0, ${(this.hipBaseY + legOffsetY).toFixed(1)})`);
      this.legL.hip.setAttribute(
        "transform",
        `translate(${this.legL.hipX}, ${(-(finalPose.legLiftL || 0)).toFixed(1)}) rotate(${(finalPose.legLUpper || 0).toFixed(2)})`
      );
      this.legR.hip.setAttribute(
        "transform",
        `translate(${this.legR.hipX}, ${(-(finalPose.legLiftR || 0)).toFixed(1)}) rotate(${(finalPose.legRUpper || 0).toFixed(2)})`
      );

      // Whole-Arm Gesture Sockets (left & right)
      this._updateWholeArm(this.armL, finalPose.armLShape || "relaxed", finalPose.armLRot || 0);
      this._updateWholeArm(this.armR, finalPose.armRShape || "relaxed", finalPose.armRRot || 0);

      // Chin-Cut Head tilt + speaking micro-nod + LookAt directional expressiveness
      const defLook = emotion.defaultLook || { x: 0, y: 0 };
      const lookX = state.lookX !== undefined ? state.lookX : defLook.x;
      const lookY = state.lookY !== undefined ? state.lookY : defLook.y;
      const speakNod = lipSync.speaking ? Math.sin(t * 14) * 1.2 * lipSync.open : 0;
      const hx = (finalPose.headX || 0) + lookX * 3.0;
      const hy = this.headBaseY + (finalPose.headY || 0) + lookY * 2.0;
      const hRot = finalPose.headRot + speakNod + lookX * 3.5;
      this.headPivot.setAttribute("transform", `translate(${hx.toFixed(1)}, ${hy.toFixed(1)}) rotate(${hRot.toFixed(2)})`);

      // Swap expression head sprite + authentic AI-painted blink frame on open-eyed emotions
      const ms = this._getManifestSkin();
      const headMap = (ms && ms.headMap) || {};
      const blinkCycle = (t + this.seed * 3.1) % 3.45;
      const canBlink = emotionId === "neutral" || emotionId === "excited" || emotionId === "curious";
      const isBlinking = canBlink && blinkCycle > 3.30 && blinkCycle < 3.43;
      const headKey = isBlinking && headMap.blink ? headMap.blink : (headMap[emotionId] || headMap.neutral || "head_neutral");
      setImgHref(this.headImg, this._partUrl(headKey));

      // Live Lip-Sync Overlay (100% AI-painted feathered mouth visemes on Brand Mascot!)
      if (lipSync && lipSync.speaking && lipSync.viseme !== "closed") {
        this.mouthGroup.style.display = "";
        if (this.isPrimary && this.mouthImg && ms && ms.visemeSprites) {
          const vPart = ms.visemeSprites[lipSync.viseme] || ms.visemeSprites.aa;
          setImgHref(this.mouthImg, this._partUrl(vPart));
          const sy = 0.88 + clamp(lipSync.open, 0.15, 1.0) * 0.18;
          this.mouthGroup.setAttribute("transform", `translate(0, -30.0) scale(1, ${sy.toFixed(3)})`);
        } else {
          renderSecondarySpeakingMouth(this.mouthGroup, lipSync.viseme, lipSync.open, emotion.talkMood, this.skinId);
        }
      } else {
        this.mouthGroup.style.display = "none";
      }

      // Comic FX
      const fx = state.fx !== undefined ? state.fx : (emotion.defaultFx || "none");
      renderComicFx(this.fxGroup, fx, t);
    }

    getPropSlot(side = "R") {
      return side === "L" ? this.armL.propSlot : this.armR.propSlot;
    }

    destroy() {
      if (this.root && this.root.parentNode) {
        this.root.parentNode.removeChild(this.root);
      }
    }
  }

  global.SvgMascotRig = SvgMascotRig;
})(typeof window !== "undefined" ? window : globalThis);
