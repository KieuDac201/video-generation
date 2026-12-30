/**
 * Studio-Craft 6-Layer Full-Body 2D SVG Puppet Rig ("SvgMascotRig").
 *
 * Normalized local coordinate system:
 *   - Origin (0, 0) = center of ground contact shadow under the character's shoes.
 *   - Total character height ~430px (y = -430..0), width ~240px (x = -120..120).
 *   - Hierarchical 14-joint skeleton:
 *       root -> shadow, legs(L/R hip->knee->ankle), torso -> arms(L/R shoulder->elbow->wrist),
 *       head -> backHair, ears, face, blush, nose, mouth, mustache, eyes(L/R + pupils + lids),
 *       brows(L/R), glasses, frontHair, cowlick(secondary motion), comicFx.
 *   - 100% deterministic: visual state is computed purely from `(t, state, lipSync)`.
 */
(function (global) {
  const SVG_NS = "http://www.w3.org/2000/svg";

  function el(tag, attrs = {}, parent = null) {
    const node = document.createElementNS(SVG_NS, tag);
    for (const [k, v] of Object.entries(attrs)) {
      if (v !== undefined && v !== null) node.setAttribute(k, String(v));
    }
    if (parent) parent.appendChild(node);
    return node;
  }

  function clamp(v, a = 0, b = 1) {
    return Math.max(a, Math.min(b, v));
  }

  function ensureSharedDefs(svgRoot) {
    let defs = svgRoot.querySelector("defs");
    if (!defs) {
      defs = el("defs");
      svgRoot.insertBefore(defs, svgRoot.firstChild);
    }
    if (!defs.querySelector("#mascot-blush-grad")) {
      const g = el("radialGradient", { id: "mascot-blush-grad", cx: "50%", cy: "50%", r: "50%" }, defs);
      el("stop", { offset: "0%", "stop-color": "#F27B76", "stop-opacity": "0.85" }, g);
      el("stop", { offset: "65%", "stop-color": "#F27B76", "stop-opacity": "0.35" }, g);
      el("stop", { offset: "100%", "stop-color": "#F27B76", "stop-opacity": "0" }, g);
    }
    if (!defs.querySelector("#mascot-sweat-grad")) {
      const g = el("linearGradient", { id: "mascot-sweat-grad", x1: "25%", y1: "0%", x2: "75%", y2: "100%" }, defs);
      el("stop", { offset: "0%", "stop-color": "#E6F8FF" }, g);
      el("stop", { offset: "50%", "stop-color": "#78CEFF" }, g);
      el("stop", { offset: "100%", "stop-color": "#379BE6" }, g);
    }
    if (!defs.querySelector("#mascot-bulb-glow")) {
      const g = el("radialGradient", { id: "mascot-bulb-glow", cx: "50%", cy: "45%", r: "55%" }, defs);
      el("stop", { offset: "0%", "stop-color": "#FFFDE0", "stop-opacity": "0.95" }, g);
      el("stop", { offset: "55%", "stop-color": "#FFE066", "stop-opacity": "0.55" }, g);
      el("stop", { offset: "100%", "stop-color": "#FFB703", "stop-opacity": "0" }, g);
    }
    if (!defs.querySelector("#mascot-drop-shadow")) {
      const f = el("filter", { id: "mascot-drop-shadow", x: "-20%", y: "-20%", width: "140%", height: "140%" }, defs);
      el("feDropShadow", { dx: "0", dy: "6", stdDeviation: "5", "flood-color": "#1D1B1A", "flood-opacity": "0.16" }, f);
    }
  }

  /**
   * Build sculpted hand SVG inside a wrist group (local origin = wrist center, +Y points OUTWARD along forearm).
   * side = -1 for viewer's left hand, +1 for viewer's right hand.
   */
  function renderHandContent(group, poseType, side, skin) {
    group.innerHTML = "";
    const ink = skin.ink;
    const fill = skin.skin;
    const sh = skin.skinShadow;
    // Flip horizontally for right side so thumbs always point anatomically inward
    const wrap = el("g", { transform: `scale(${side}, 1)` }, group);

    if (poseType === "point") {
      // Closed palm at wrist + extended index finger pointing cleanly OUTWARD along +Y
      el("path", {
        d: "M-11,2 C-14,-6 -11,-12 0,-12 C11,-12 14,-6 13,4 C13,12 10,16 6,16 L6,34 C6,39 -1,39 -2,34 L-2,17 C-7,17 -11,12 -11,2 Z",
        fill,
        stroke: ink,
        "stroke-width": "3.8",
        "stroke-linejoin": "round",
      }, wrap);
      // Curled finger creases
      el("path", { d: "M-8,6 C-4,8 2,8 6,6 M-7,11 C-3,13 2,13 5,11", fill: "none", stroke: sh, "stroke-width": "2.2", "stroke-linecap": "round" }, wrap);
      // Tucked thumb
      el("path", {
        d: "M-9,5 C-15,5 -15,-3 -7,-4 C-2,-4 0,0 -1,4",
        fill,
        stroke: ink,
        "stroke-width": "3.2",
        "stroke-linecap": "round",
      }, wrap);
    } else if (poseType === "thumbs_up") {
      // Bold cheerful thumbs-up (palm at wrist, thumb projecting cleanly straight UP at +132 deg forearm angle)
      el("path", {
        d: "M-12,-2 C-15,7 -13,18 -3,20 C4,21 9,19 12,15 L22,25 C27,29 32,23 27,17 L15,5 C15,-2 11,-7 2,-8 C-6,-9 -10,-6 -12,-2 Z",
        fill,
        stroke: ink,
        "stroke-width": "3.8",
        "stroke-linejoin": "round",
      }, wrap);
      // Curled finger stacks
      el("path", { d: "M-9,4 L3,4 M-9,10 L4,10 M-7,15 L3,15", fill: "none", stroke: sh, "stroke-width": "2.4", "stroke-linecap": "round" }, wrap);
    } else if (poseType === "fist" || poseType === "hip") {
      el("rect", {
        x: "-13", y: "-4", width: "26", height: "23", rx: "11",
        fill, stroke: ink, "stroke-width": "3.8",
      }, wrap);
      el("path", { d: "M-6,7 C-2,9 4,9 8,7 M-5,13 C-1,14 4,14 7,13", fill: "none", stroke: sh, "stroke-width": "2.2", "stroke-linecap": "round" }, wrap);
    } else if (poseType === "chin") {
      // Thinking chin-tap hand extending outward (+Y) so finger touches jawline naturally
      el("path", {
        d: "M-10,0 C-13,-8 -9,-12 0,-12 C10,-12 13,-6 12,4 C12,11 9,16 5,16 L5,31 C5,36 -2,36 -2,31 L-2,16 C-6,16 -10,10 -10,0 Z",
        fill, stroke: ink, "stroke-width": "3.6", "stroke-linejoin": "round",
      }, wrap);
      el("path", { d: "M-9,6 C-16,10 -17,18 -10,19 C-5,19 -3,14 -4,9", fill, stroke: ink, "stroke-width": "3.2", "stroke-linecap": "round" }, wrap);
    } else if (poseType === "hold") {
      // Grip hand with dedicated prop mount slot
      el("g", { class: "mascot-prop-slot", transform: "translate(0, 14)" }, wrap);
      el("rect", {
        x: "-13", y: "-3", width: "26", height: "24", rx: "10",
        fill, stroke: ink, "stroke-width": "3.8",
      }, wrap);
      el("path", { d: "M-5,6 L9,6 M-5,13 L9,13", fill: "none", stroke: sh, "stroke-width": "2.3", "stroke-linecap": "round" }, wrap);
    } else {
      // Default "open": friendly sculpted chibi hand with thumb + fingers extending along +Y
      el("path", {
        d: "M-10,-2 C-14,5 -16,12 -14,18 C-12,23 -7,22 -6,17 L-5,24 C-4,28 1,28 2,23 L3,25 C4,28 9,27 9,22 L11,20 C14,18 14,11 11,5 L14,1 C17,-3 13,-8 8,-5 L4,-2 C-1,-5 -7,-5 -10,-2 Z",
        fill, stroke: ink, "stroke-width": "3.6", "stroke-linejoin": "round",
      }, wrap);
      el("path", { d: "M-6,9 C-2,11 3,11 6,9", fill: "none", stroke: sh, "stroke-width": "2.1", "stroke-linecap": "round" }, wrap);
    }
  }

  /**
   * Build Mouth SVG according to either active Lip-Sync viseme OR resting emotion mouth.
   */
  function renderMouthContent(group, mode, openAmt, mood, skin) {
    group.innerHTML = "";
    const ink = skin.ink;
    const inner = "#7A2A24";
    const tongue = "#EC7272";
    const teeth = "#FFFDF8";
    const k = clamp(openAmt, 0.2, 1.0);

    if (mode === "closed" || mode === "mm") {
      const w = mode === "mm" ? 13 : 16;
      const yCurve = mood === "stressed" ? -2 : 4;
      el("path", {
        d: `M${-w},0 Q0,${yCurve} ${w},0`,
        fill: "none", stroke: ink, "stroke-width": "3.6", "stroke-linecap": "round",
      }, group);
      return;
    }

    if (mode === "smile_soft") {
      el("path", {
        d: "M-17,-2 Q0,11 17,-2",
        fill: "none", stroke: ink, "stroke-width": "3.8", "stroke-linecap": "round",
      }, group);
      return;
    }

    if (mode === "smirk") {
      // Confident witty grin (matches Concept 3 bottom-right!)
      el("path", {
        d: "M-18,1 Q2,10 21,-5",
        fill: "none", stroke: ink, "stroke-width": "3.8", "stroke-linecap": "round",
      }, group);
      el("path", {
        d: "M17,-7 Q22,-5 21,-1",
        fill: "none", stroke: skin.skinShadow, "stroke-width": "2.2", "stroke-linecap": "round",
      }, group);
      return;
    }

    if (mode === "hmm") {
      el("path", {
        d: "M-10,2 Q0,-3 10,2",
        fill: "none", stroke: ink, "stroke-width": "3.6", "stroke-linecap": "round",
      }, group);
      return;
    }

    if (mode === "wavy_panic") {
      el("path", {
        d: "M-18,4 Q-10,-4 -3,3 Q4,10 11,2 Q16,-3 20,4",
        fill: "none", stroke: ink, "stroke-width": "3.6", "stroke-linecap": "round",
      }, group);
      return;
    }

    if (mode === "curious_o" || mode === "oo") {
      const rx = mode === "curious_o" ? 9 : 8 + k * 4.5;
      const ry = mode === "curious_o" ? 10 : 7 + k * 7;
      el("ellipse", {
        cx: "0", cy: "3", rx: rx.toFixed(1), ry: ry.toFixed(1),
        fill: inner, stroke: ink, "stroke-width": "3.6",
      }, group);
      el("ellipse", {
        cx: "0", cy: (3 + ry * 0.34).toFixed(1), rx: (rx * 0.54).toFixed(1), ry: (ry * 0.32).toFixed(1),
        fill: tongue,
      }, group);
      return;
    }

    if (mode === "shock_o") {
      el("path", {
        d: "M-15,11 C-16,-5 -8,-11 0,-11 C8,-11 16,-5 15,11 C11,15 -11,15 -15,11 Z",
        fill: inner, stroke: ink, "stroke-width": "3.8", "stroke-linejoin": "round",
      }, group);
      el("path", { d: "M-8,10 Q0,3 8,10 Q0,13 -8,10 Z", fill: tongue }, group);
      return;
    }

    if (mode === "ee") {
      const h = 7 + k * 6;
      el("path", {
        d: `M-20,-3 Q0,-5 20,-3 C20,${h} 11,${h + 4} 0,${h + 4} C-11,${h + 4} -20,${h} -20,-3 Z`,
        fill: inner, stroke: ink, "stroke-width": "3.6", "stroke-linejoin": "round",
      }, group);
      el("path", {
        d: "M-17,-2 Q0,-3 17,-2 L15,3 Q0,4 -15,3 Z",
        fill: teeth,
      }, group);
      return;
    }

    // "aa" | "smile_open" | "grin_open" — crisp warm storybook open smile with tongue strictly inside cavity
    const wide = mode === "grin_open" ? 23 : 19 + k * 3;
    const depth = mode === "grin_open" ? 17 : 9 + k * 9;
    const topY = mood === "stressed" ? -1 : -4;
    const mouthPath = `M${-wide.toFixed(1)},${topY} Q0,${topY + 3} ${wide.toFixed(1)},${topY} C${(wide * 0.92).toFixed(1)},${depth.toFixed(1)} ${(wide * 0.45).toFixed(1)},${(depth + 4).toFixed(1)} 0,${(depth + 4).toFixed(1)} C${(-wide * 0.45).toFixed(1)},${(depth + 4).toFixed(1)} ${(-wide * 0.92).toFixed(1)},${depth.toFixed(1)} ${-wide.toFixed(1)},${topY} Z`;
    el("path", { d: mouthPath, fill: inner }, group);
    // Cute rounded tongue strictly tucked inside lower mouth arc
    if (depth > 9) {
      el("path", {
        d: `M${(-wide * 0.56).toFixed(1)},${(depth + 1).toFixed(1)} Q0,${(depth - 7).toFixed(1)} ${(wide * 0.56).toFixed(1)},${(depth + 1).toFixed(1)} Q0,${(depth + 5).toFixed(1)} ${(-wide * 0.56).toFixed(1)},${(depth + 1).toFixed(1)} Z`,
        fill: tongue,
      }, group);
    }
    // Upper teeth strip
    el("path", {
      d: `M${(-wide * 0.84).toFixed(1)},${topY + 1} Q0,${topY + 4} ${(wide * 0.84).toFixed(1)},${topY + 1} L${(wide * 0.74).toFixed(1)},${topY + 6} Q0,${topY + 8} ${(-wide * 0.74).toFixed(1)},${topY + 6} Z`,
      fill: teeth,
    }, group);
    // Crisp dark ink mouth border drawn ON TOP so teeth/tongue never bleed past outline
    el("path", { d: mouthPath, fill: "none", stroke: ink, "stroke-width": "3.8", "stroke-linejoin": "round" }, group);
  }

  /**
   * Build Eye SVG (single eye centered at 0,0) with blinking, lookAt pupils, and emotional modes.
   */
  function renderSingleEye(group, emotion, lookX, lookY, blinkAmt, skin) {
    group.innerHTML = "";
    const ink = skin.ink;
    const iris = skin.eyeIris;

    if (emotion.eyeMode === "happy_arc" || blinkAmt > 0.78) {
      el("path", {
        d: "M-16,3 Q0,-12 16,3",
        fill: "none", stroke: ink, "stroke-width": "4.2", "stroke-linecap": "round",
      }, group);
      return;
    }

    const scaleY = 1 - blinkAmt * 0.88;
    const wrap = el("g", { transform: `scale(1, ${scaleY.toFixed(3)})` }, group);
    const rx = emotion.eyeMode === "wide" ? 20 : 18;
    const ry = emotion.eyeMode === "wide" ? 21 : 19;

    // Sclera
    el("ellipse", {
      cx: "0", cy: "0", rx, ry,
      fill: "#FFFDF9", stroke: ink, "stroke-width": "3.6",
    }, wrap);

    // Subtle upper sclera shadow
    el("path", {
      d: `M${-rx + 2},-4 Q0,-16 ${rx - 2},-4 Q0,-10 ${-rx + 2},-4 Z`,
      fill: "#DDE4EE", opacity: "0.75",
    }, wrap);

    // Pupil + Iris
    const px = clamp(lookX, -1, 1) * 6.5;
    const py = clamp(lookY, -1, 1) * 5.5;
    const pScale = emotion.pupilScale || 1.0;
    const irisR = 11.2 * pScale;

    el("circle", { cx: px.toFixed(1), cy: py.toFixed(1), r: irisR.toFixed(1), fill: iris }, wrap);
    if (pScale > 0.75) {
      el("circle", { cx: px.toFixed(1), cy: (py + 1.2).toFixed(1), r: (irisR * 0.56).toFixed(1), fill: "#1A1210" }, wrap);
    }

    // Glossy specular catchlights
    el("circle", {
      cx: (px - irisR * 0.34).toFixed(1),
      cy: (py - irisR * 0.34).toFixed(1),
      r: Math.max(2.2, irisR * 0.34).toFixed(1),
      fill: "#FFFFFF",
    }, wrap);
    if (emotion.eyeSparkle || pScale > 0.85) {
      el("circle", {
        cx: (px + irisR * 0.32).toFixed(1),
        cy: (py + irisR * 0.3).toFixed(1),
        r: Math.max(1.4, irisR * 0.17).toFixed(1),
        fill: "#FFFFFF",
      }, wrap);
    }

    // Smug / half-lidded confident upper eyelid (matches Concept 3 proud expression!)
    if (emotion.eyeMode === "smug") {
      el("path", {
        d: `M${-rx - 1},-20 L${rx + 1},-20 L${rx + 1},-4 Q0,-1 ${-rx - 1},-4 Z`,
        fill: skin.skin,
      }, wrap);
      el("path", {
        d: `M${-rx - 1},-4 Q0,-1 ${rx + 1},-4`,
        fill: "none", stroke: ink, "stroke-width": "4.2", "stroke-linecap": "round",
      }, wrap);
    } else {
      // Bold expressive upper lash arc
      el("path", {
        d: `M${-rx - 1},-5 Q0,${-ry - 4} ${rx + 1},-5`,
        fill: "none", stroke: ink, "stroke-width": "4.4", "stroke-linecap": "round",
      }, wrap);
    }

    // Panic under-eye stress arc
    if (emotion.eyeMode === "panic") {
      el("path", {
        d: "M-12,24 Q0,28 12,24",
        fill: "none", stroke: skin.skinShadow, "stroke-width": "2.4", "stroke-linecap": "round",
      }, wrap);
    }
  }

  /**
   * Build Comic FX overlay (sweat, question, exclaim, sparkle) with deterministic motion.
   */
  function renderComicFx(group, fxType, t) {
    group.innerHTML = "";
    if (!fxType || fxType === "none") return;

    if (fxType === "sweat") {
      const dropY = (Math.sin(t * 4.5) * 0.5 + 0.5) * 10;
      const g = el("g", { transform: `translate(74, ${(-122 + dropY).toFixed(1)})` }, group);
      el("path", {
        d: "M0,-18 C9,-4 13,6 11,14 C9,21 -9,21 -11,14 C-13,6 -9,-4 0,-18 Z",
        fill: "url(#mascot-sweat-grad)", stroke: "#1D1B1A", "stroke-width": "3.2", "stroke-linejoin": "round",
      }, g);
      el("ellipse", { cx: "-3.5", cy: "5", rx: "2.6", ry: "5.2", fill: "#FFFFFF", opacity: "0.85", transform: "rotate(-12)" }, g);
      // Secondary tiny droplet
      el("circle", { cx: "16", cy: "22", r: "4", fill: "#78CEFF", stroke: "#1D1B1A", "stroke-width": "2.4" }, g);
    } else if (fxType === "question") {
      const bob = Math.sin(t * 5.2) * 5;
      const tilt = Math.sin(t * 3.8) * 6;
      const g = el("g", { transform: `translate(94, ${(-166 + bob).toFixed(1)}) rotate(${tilt.toFixed(1)})` }, group);
      el("path", {
        d: "M-12,-14 C-12,-28 14,-28 14,-12 C14,-2 2,0 2,10",
        fill: "none", stroke: "#1D1B1A", "stroke-width": "13", "stroke-linecap": "round",
      }, g);
      el("path", {
        d: "M-12,-14 C-12,-28 14,-28 14,-12 C14,-2 2,0 2,10",
        fill: "none", stroke: "#F6B73C", "stroke-width": "7", "stroke-linecap": "round",
      }, g);
      el("circle", { cx: "2", cy: "23", r: "6.5", fill: "#F6B73C", stroke: "#1D1B1A", "stroke-width": "3.2" }, g);
    } else if (fxType === "exclaim") {
      const pop = 1 + Math.sin(t * 9.0) * 0.08;
      const g = el("g", { transform: `translate(92, -172) scale(${pop.toFixed(3)})` }, group);
      // Impact ticks
      el("path", { d: "M-14,-28 L-24,-38 M14,-28 L24,-38 M0,-34 L0,-46", stroke: "#E63946", "stroke-width": "4", "stroke-linecap": "round" }, g);
      el("rect", { x: "-6", y: "-24", width: "12", height: "32", rx: "6", fill: "#E63946", stroke: "#1D1B1A", "stroke-width": "3.4" }, g);
      el("circle", { cx: "0", cy: "20", r: "6.5", fill: "#E63946", stroke: "#1D1B1A", "stroke-width": "3.4" }, g);
    } else if (fxType === "sparkle") {
      const stars = [
        { x: -108, y: -56, base: 14, ph: 0 },
        { x: 108, y: -96, base: 16, ph: 1.4 },
        { x: -92, y: -136, base: 10, ph: 2.6 },
      ];
      for (const st of stars) {
        const sc = 0.72 + Math.sin(t * 6.0 + st.ph) * 0.28;
        const r = st.base * sc;
        const ri = r * 0.34;
        const g = el("g", { transform: `translate(${st.x}, ${st.y})` }, group);
        el("path", {
          d: `M0,${-r} Q${ri * 0.5},${-ri * 0.5} ${r},0 Q${ri * 0.5},${ri * 0.5} 0,${r} Q${-ri * 0.5},${ri * 0.5} ${-r},0 Q${-ri * 0.5},${-ri * 0.5} 0,${-r} Z`,
          fill: "#FFE066", stroke: "#C98A1A", "stroke-width": "2.4", "stroke-linejoin": "round",
        }, g);
      }
    }
  }

  /**
   * Main Modular Full-Body SVG Puppet Rig class.
   */
  class SvgMascotRig {
    constructor(parentSvgGroup, options = {}) {
      this.parent = parentSvgGroup;
      this.actorId = options.id || "mascot";
      this.seed = this._hashSeed(this.actorId);
      this.skin = global.MascotSkins.get(options.skin || "brand_mascot");
      this._lastHandL = null;
      this._lastHandR = null;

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

    setSkin(skinIdOrObj) {
      this.skin = typeof skinIdOrObj === "string" ? global.MascotSkins.get(skinIdOrObj) : skinIdOrObj;
      this._lastHandL = null;
      this._lastHandR = null;
      this._buildSkeleton();
    }

    _buildSkeleton() {
      this.root.innerHTML = "";
      const s = this.skin;
      const ink = s.ink;
      const bs = s.bodyScale || { x: 1, y: 1 };

      // Ground contact shadow (stays anchored at y=0 even when character jumps!)
      this.shadowEl = el("ellipse", {
        cx: "0", cy: "0", rx: "76", ry: "16",
        fill: "#2A211B", opacity: "0.14",
      }, this.root);

      // Character body container with optional skin proportion scaling + soft studio drop shadow
      this.bodyRoot = el("g", {
        transform: `scale(${bs.x}, ${bs.y})`,
        filter: "url(#mascot-drop-shadow)",
      }, this.root);

      // 1. LEGS (mounted at hip height y = -132)
      this.legsGroup = el("g", { transform: "translate(0, -132)" }, this.bodyRoot);
      this.legL = this._buildLeg(-25, -1, s);
      this.legR = this._buildLeg(25, 1, s);

      // 2. TORSO (mounted at hip center y = -132 so squash/tilt pivots cleanly at waist)
      this.torsoPivot = el("g", { transform: "translate(0, -132)" }, this.bodyRoot);
      this.torsoScale = el("g", {}, this.torsoPivot);

      // Back Arm (viewer's left arm behind torso slightly when angled back; both rendered cleanly)
      this.armL = this._buildArm(-52, -96, -1, s);
      this.torsoArt = el("g", {}, this.torsoScale);
      this._drawTorsoArt(this.torsoArt, s);
      this.armR = this._buildArm(52, -96, 1, s);

      // 3. HEAD (mounted at neck base y = -112 in torso-local coords)
      this.headPivot = el("g", { transform: "translate(0, -112)" }, this.torsoScale);
      this._buildHead(this.headPivot, s);
    }

    _buildLeg(hipX, side, s) {
      const ink = s.ink;
      const hip = el("g", { transform: `translate(${hipX}, 0)` }, this.legsGroup);

      // Upper thigh pants
      el("path", {
        d: "M-19,-4 C-20,16 -19,40 -17,58 L17,58 C19,40 20,16 19,-4 Z",
        fill: s.pants, stroke: ink, "stroke-width": "4.4", "stroke-linejoin": "round",
      }, hip);
      // Inner thigh cel shading
      el("path", {
        d: side < 0 ? "M7,-2 L16,-2 L15,55 L8,55 Z" : "M-16,-2 L-7,-2 L-8,55 L-15,55 Z",
        fill: s.pantsShadow, opacity: "0.55",
      }, hip);
      // Subtle seam crease
      el("path", { d: "M0,10 L0,46", stroke: s.pantsShadow, "stroke-width": "2.2", "stroke-linecap": "round" }, hip);

      // Knee pivot
      const knee = el("g", { transform: "translate(0, 52)" }, hip);
      // Lower leg + rolled pant cuff
      el("path", {
        d: "M-17,0 L-16,46 L16,46 L17,0 Z",
        fill: s.pants, stroke: ink, "stroke-width": "4.4", "stroke-linejoin": "round",
      }, knee);
      // Rolled cuff band (iconic Concept 3 khaki cuff!)
      el("rect", {
        x: "-19", y: "34", width: "38", height: "14", rx: "5",
        fill: s.pantsCuff, stroke: ink, "stroke-width": "4",
      }, knee);
      // Visible ankle sock
      el("rect", {
        x: "-11", y: "48", width: "22", height: "12", rx: "4",
        fill: s.sockColor, stroke: ink, "stroke-width": "3.6",
      }, knee);

      // Ankle / Sneaker pivot
      const foot = el("g", { transform: "translate(0, 60)" }, knee);
      const shoeWrap = el("g", { transform: `scale(${side}, 1)` }, foot);
      // Sneaker upper
      el("path", {
        d: "M-16,-2 C-17,6 -16,16 -12,18 L24,18 C32,18 35,10 29,4 C23,-1 15,-2 11,-4 C3,-6 -12,-6 -16,-2 Z",
        fill: s.shoeMain, stroke: ink, "stroke-width": "4.2", "stroke-linejoin": "round",
      }, shoeWrap);
      // Cream rubber toe cap
      el("path", {
        d: "M16,4 C24,4 32,7 31,14 L17,14 Z",
        fill: s.shoeSole, stroke: ink, "stroke-width": "3", "stroke-linejoin": "round",
      }, shoeWrap);
      // Crisp outsole
      el("path", {
        d: "M-15,13 L31,13 C32,18 28,20 22,20 L-12,20 C-16,20 -17,16 -15,13 Z",
        fill: s.shoeSole, stroke: ink, "stroke-width": "3.8", "stroke-linejoin": "round",
      }, shoeWrap);
      // 3 crisp white sneaker laces
      el("path", {
        d: "M2,1 L9,-1 M5,5 L12,3 M8,9 L15,7",
        stroke: s.shoeLace, "stroke-width": "2.6", "stroke-linecap": "round",
      }, shoeWrap);

      return { hip, knee, foot };
    }

    _buildArm(shX, shY, side, s) {
      const ink = s.ink;
      const shoulder = el("g", { transform: `translate(${shX}, ${shY})` }, this.torsoScale);

      // Upper arm sleeve (rounded cap at shoulder prevents joint gaps!)
      const isShortSleeve = s.outfitStyle === "polo_shirt";
      el("path", {
        d: "M-16,-6 C-17,-16 17,-16 16,-6 L15,46 C15,54 -15,54 -15,46 Z",
        fill: s.outerTop, stroke: ink, "stroke-width": "4.4", "stroke-linejoin": "round",
      }, shoulder);
      // Sleeve shadow strip
      el("path", {
        d: side < 0 ? "M6,-8 L14,-8 L13,46 L6,46 Z" : "M-14,-8 L-6,-8 L-6,46 L-13,46 Z",
        fill: s.outerTopShadow, opacity: "0.6",
      }, shoulder);
      // Inner fold tick
      el("path", { d: "M-8,26 Q0,30 8,26", fill: "none", stroke: s.outerTopDetail, "stroke-width": "2.2", "stroke-linecap": "round" }, shoulder);

      // Elbow pivot
      const elbow = el("g", { transform: "translate(0, 44)" }, shoulder);

      if (s.outfitStyle === "open_overshirt") {
        // Bare skin forearm with iconic rolled navy cuff at elbow (Concept 3!)
        el("path", {
          d: "M-11,4 L-10,46 C-10,51 10,51 10,46 L11,4 Z",
          fill: s.skin, stroke: ink, "stroke-width": "4.0", "stroke-linejoin": "round",
        }, elbow);
        el("path", {
          d: side < 0 ? "M3,8 L9,8 L8,45 L3,45 Z" : "M-9,8 L-3,8 L-3,45 L-8,45 Z",
          fill: s.skinShadow, opacity: "0.45",
        }, elbow);
        // Rolled overshirt sleeve cuff
        el("rect", {
          x: "-17", y: "-6", width: "34", height: "18", rx: "7",
          fill: s.outerTop, stroke: ink, "stroke-width": "4.0",
        }, elbow);
        el("path", { d: "M-12,3 L12,3", stroke: s.outerTopDetail, "stroke-width": "2.2", "stroke-linecap": "round" }, elbow);
      } else if (isShortSleeve) {
        // Bare skin forearm from elbow down
        el("path", {
          d: "M-11,-2 L-10,46 C-10,51 10,51 10,46 L11,-2 Z",
          fill: s.skin, stroke: ink, "stroke-width": "4.0", "stroke-linejoin": "round",
        }, elbow);
      } else {
        // Full sleeve (lab coat)
        el("path", {
          d: "M-14,-4 L-13,44 L13,44 L14,-4 Z",
          fill: s.outerTop, stroke: ink, "stroke-width": "4.2", "stroke-linejoin": "round",
        }, elbow);
        el("rect", { x: "-14", y: "34", width: "28", height: "11", rx: "4", fill: s.outerTopShadow, stroke: ink, "stroke-width": "3.4" }, elbow);
      }

      // Wrist pivot & swappable hand container
      const wrist = el("g", { transform: "translate(0, 46)" }, elbow);
      return { shoulder, elbow, wrist, side };
    }

    _drawTorsoArt(g, s) {
      const ink = s.ink;
      // Waist hip connector band
      el("rect", {
        x: "-44", y: "-14", width: "88", height: "22", rx: "9",
        fill: s.pants, stroke: ink, "stroke-width": "4.2",
      }, g);

      if (s.outfitStyle === "open_overshirt") {
        // Inner Sunflower Yellow Tee
        el("path", {
          d: "M-42,-108 C-26,-116 26,-116 42,-108 L46,-4 C46,4 -46,4 -46,-4 Z",
          fill: s.innerTop, stroke: ink, "stroke-width": "4.4", "stroke-linejoin": "round",
        }, g);
        // Tee shading under lapels + neckline rib
        el("path", { d: "M-19,-110 Q0,-93 19,-110", fill: "none", stroke: s.innerTopShadow, "stroke-width": "4.5", "stroke-linecap": "round" }, g);
        el("path", { d: "M-19,-112 Q0,-97 19,-112", fill: "none", stroke: ink, "stroke-width": "3.8", "stroke-linecap": "round" }, g);
        el("path", { d: "M-6,-52 Q0,-48 6,-52 M-8,-22 Q0,-19 8,-22", fill: "none", stroke: s.innerTopShadow, "stroke-width": "2.4", "stroke-linecap": "round" }, g);

        // Open Deep-Navy Utility Overshirt — Left Panel
        el("path", {
          d: "M-18,-112 L-48,-102 C-54,-98 -56,-84 -55,-64 L-53,-6 C-53,2 -24,4 -18,0 L-20,-78 Z",
          fill: s.outerTop, stroke: ink, "stroke-width": "4.4", "stroke-linejoin": "round",
        }, g);
        // Left panel cel shadow + pocket
        el("path", { d: "M-52,-96 L-44,-96 L-43,-3 L-51,-4 Z", fill: s.outerTopShadow, opacity: "0.65" }, g);
        el("rect", { x: "-46", y: "-66", width: "20", height: "21", rx: "4", fill: s.outerTopShadow, stroke: ink, "stroke-width": "2.8" }, g);
        el("path", { d: "M-46,-59 L-26,-59", stroke: ink, "stroke-width": "2.4" }, g);
        // Left lapel collar
        el("path", {
          d: "M-18,-113 L-35,-96 L-21,-85 L-17,-103 Z",
          fill: s.outerTop, stroke: ink, "stroke-width": "3.6", "stroke-linejoin": "round",
        }, g);

        // Open Deep-Navy Utility Overshirt — Right Panel
        el("path", {
          d: "M18,-112 L48,-102 C54,-98 56,-84 55,-64 L53,-6 C53,2 24,4 18,0 L20,-78 Z",
          fill: s.outerTop, stroke: ink, "stroke-width": "4.4", "stroke-linejoin": "round",
        }, g);
        // Right panel rim highlight + pocket
        el("path", { d: "M44,-96 L51,-96 L50,-4 L43,-3 Z", fill: s.outerTopShadow, opacity: "0.45" }, g);
        el("rect", { x: "26", y: "-66", width: "20", height: "21", rx: "4", fill: s.outerTopShadow, stroke: ink, "stroke-width": "2.8" }, g);
        el("path", { d: "M26,-59 L46,-59", stroke: ink, "stroke-width": "2.4" }, g);
        // Right lapel collar
        el("path", {
          d: "M18,-113 L35,-96 L21,-85 L17,-103 Z",
          fill: s.outerTop, stroke: ink, "stroke-width": "3.6", "stroke-linejoin": "round",
        }, g);

        // Subtle warm shoulder rim highlights
        el("path", { d: "M-47,-98 Q-36,-106 -24,-108", fill: "none", stroke: "#6990C6", "stroke-width": "2.6", "stroke-linecap": "round", opacity: "0.8" }, g);
        el("path", { d: "M24,-108 Q36,-106 47,-98", fill: "none", stroke: "#6990C6", "stroke-width": "2.6", "stroke-linecap": "round", opacity: "0.8" }, g);

        // Signature Glowing Enamel Lightbulb Pin on right chest pocket (Concept 3!)
        if (s.chestPin === "lightbulb") {
          const pin = el("g", { transform: "translate(36, -69)" }, g);
          el("circle", { cx: "0", cy: "-3", r: "14", fill: "url(#mascot-bulb-glow)" }, pin);
          el("path", {
            d: "M0,-12 C6,-12 9,-7 7,-2 C6,1 4,3 4,5 L-4,5 C-4,3 -6,1 -7,-2 C-9,-7 -6,-12 0,-12 Z",
            fill: "#FFE46B", stroke: ink, "stroke-width": "2.4", "stroke-linejoin": "round",
          }, pin);
          el("rect", { x: "-3.5", y: "5", width: "7", height: "4.5", rx: "1.5", fill: "#C8D0DA", stroke: ink, "stroke-width": "2" }, pin);
          el("circle", { cx: "-2.2", cy: "-6.5", r: "2", fill: "#FFFFFF" }, pin);
        }
      } else if (s.outfitStyle === "polo_shirt") {
        // Warm olive polo shirt (Neighbor Uncle)
        el("path", {
          d: "M-48,-104 C-32,-115 32,-115 48,-104 C55,-96 54,-36 52,-4 C52,4 -52,4 -52,-4 C-54,-36 -55,-96 -48,-104 Z",
          fill: s.outerTop, stroke: ink, "stroke-width": "4.4", "stroke-linejoin": "round",
        }, g);
        el("path", { d: "M-50,-92 L-40,-92 L-40,-2 L-49,-2 Z", fill: s.outerTopShadow, opacity: "0.55" }, g);
        // Polo collar & buttoned placket
        el("path", { d: "M-20,-112 L-5,-90 L-32,-92 Z M20,-112 L5,-90 L32,-92 Z", fill: s.collarColor, stroke: ink, "stroke-width": "3.6", "stroke-linejoin": "round" }, g);
        el("rect", { x: "-5", y: "-94", width: "10", height: "30", rx: "3", fill: s.outerTopShadow, stroke: ink, "stroke-width": "2.6" }, g);
        el("circle", { cx: "0", cy: "-84", r: "2.2", fill: "#FFF7E6" }, g);
        el("circle", { cx: "0", cy: "-72", r: "2.2", fill: "#FFF7E6" }, g);
        // Pocket + pen
        el("rect", { x: "20", y: "-64", width: "20", height: "20", rx: "4", fill: s.outerTopShadow, stroke: ink, "stroke-width": "2.6" }, g);
        el("rect", { x: "27", y: "-78", width: "4.5", height: "15", rx: "2", fill: "#E55934", stroke: ink, "stroke-width": "2" }, g);
      } else {
        // White Lab Coat over Teal Shirt + Tie (Expert Doc)
        el("path", {
          d: "M-44,-108 C-26,-116 26,-116 44,-108 L46,-4 C46,4 -46,4 -46,-4 Z",
          fill: s.innerTop, stroke: ink, "stroke-width": "4.2",
        }, g);
        // Tie
        el("path", {
          d: "M-6,-104 L6,-104 L9,-36 L0,-24 L-9,-36 Z",
          fill: s.tieColor || "#E55934", stroke: ink, "stroke-width": "3", "stroke-linejoin": "round",
        }, g);
        // Crisp white lab coat panels
        el("path", {
          d: "M-16,-112 L-48,-102 C-55,-96 -56,-40 -54,2 L-16,4 L-18,-74 Z",
          fill: s.outerTop, stroke: ink, "stroke-width": "4.4", "stroke-linejoin": "round",
        }, g);
        el("path", {
          d: "M16,-112 L48,-102 C55,-96 56,-40 54,2 L16,4 L18,-74 Z",
          fill: s.outerTop, stroke: ink, "stroke-width": "4.4", "stroke-linejoin": "round",
        }, g);
        // Coat lapels
        el("path", { d: "M-16,-112 L-38,-88 L-19,-72 Z M16,-112 L38,-88 L19,-72 Z", fill: s.outerTopShadow, stroke: ink, "stroke-width": "3.4", "stroke-linejoin": "round" }, g);
        // ID Badge
        el("rect", { x: "23", y: "-62", width: "20", height: "14", rx: "3", fill: "#F6B73C", stroke: ink, "stroke-width": "2.4" }, g);
        el("line", { x1: "27", y1: "-55", x2: "39", y2: "-55", stroke: ink, "stroke-width": "2.2" }, g);
      }
    }

    _buildHead(headPivot, s) {
      const ink = s.ink;
      this.headGroup = el("g", {}, headPivot);

      // Neck with chin cast shadow
      el("rect", { x: "-17", y: "-26", width: "34", height: "34", rx: "12", fill: s.skin, stroke: ink, "stroke-width": "4.2" }, this.headGroup);
      el("path", { d: "M-15,-14 Q0,-4 15,-14 L15,-24 L-15,-24 Z", fill: s.skinShadow, opacity: "0.75" }, this.headGroup);

      // Back hair silhouette (full fluffy chibi framing behind face/ears)
      el("path", {
        d: "M-86,-92 C-92,-146 -56,-184 0,-184 C56,-184 92,-146 86,-92 C86,-66 76,-48 64,-44 L-64,-44 C-76,-48 -86,-66 -86,-92 Z",
        fill: s.hairShadow, stroke: ink, "stroke-width": "4.6", "stroke-linejoin": "round",
      }, this.headGroup);

      // Ears (left & right with warm inner curve)
      for (const side of [-1, 1]) {
        const ear = el("g", { transform: `translate(${side * 80}, -78) scale(${side}, 1)` }, this.headGroup);
        el("path", {
          d: "M-4,-15 C14,-18 20,-4 16,10 C13,20 2,22 -4,14 Z",
          fill: s.skin, stroke: ink, "stroke-width": "4.2", "stroke-linejoin": "round",
        }, ear);
        el("path", {
          d: "M2,-6 C9,-6 10,6 3,9",
          fill: "none", stroke: s.skinShadow, "stroke-width": "2.6", "stroke-linecap": "round",
        }, ear);
      }

      // Face oval with soft plump chibi cheeks
      el("path", {
        d: "M-78,-94 C-78,-144 -48,-168 0,-168 C48,-168 78,-144 78,-94 C78,-42 46,-16 0,-16 C-46,-16 -78,-42 -78,-94 Z",
        fill: s.skin, stroke: ink, "stroke-width": "4.6",
      }, this.headGroup);
      // Warm lower-cheek cel shadow crescent
      el("path", {
        d: "M-74,-80 C-68,-34 -38,-20 0,-20 C38,-20 68,-34 74,-80 C70,-42 40,-27 0,-27 C-40,-27 -70,-42 -74,-80 Z",
        fill: s.skinShadow, opacity: "0.42",
      }, this.headGroup);

      // Soft radial cheek blush
      this.blushL = el("ellipse", { cx: "-46", cy: "-54", rx: "21", ry: "13", fill: "url(#mascot-blush-grad)", opacity: "0.45" }, this.headGroup);
      this.blushR = el("ellipse", { cx: "46", cy: "-54", rx: "21", ry: "13", fill: "url(#mascot-blush-grad)", opacity: "0.45" }, this.headGroup);

      // Subtle cute curved nose
      el("path", {
        d: "M-4,-62 Q0,-56 5,-62",
        fill: "none", stroke: s.skinShadow, "stroke-width": "3.0", "stroke-linecap": "round",
      }, this.headGroup);

      // Mouth container (lip-sync + emotion driven)
      this.mouthGroup = el("g", { transform: "translate(0, -40)" }, this.headGroup);

      // Optional mustache (Neighbor Uncle)
      if (s.facialHair === "mustache") {
        this.mustacheEl = el("path", {
          d: "M0,-51 C-10,-55 -24,-51 -27,-42 C-16,-40 -7,-42 0,-45 C7,-42 16,-40 27,-42 C24,-51 10,-55 0,-51 Z",
          fill: s.hair, stroke: ink, "stroke-width": "3.0", "stroke-linejoin": "round",
        }, this.headGroup);
      }

      // Eyes (left & right)
      this.eyeL = el("g", { transform: "translate(-34, -82)" }, this.headGroup);
      this.eyeR = el("g", { transform: "translate(34, -82)" }, this.headGroup);

      // Eyebrows (left & right)
      this.browL = el("g", { transform: "translate(-34, -112)" }, this.headGroup);
      this.browR = el("g", { transform: "translate(34, -112)" }, this.headGroup);
      this.browLPath = el("path", { d: "M-17,2 Q0,-5 16,2", fill: "none", stroke: s.eyebrowColor, "stroke-width": "5.2", "stroke-linecap": "round" }, this.browL);
      this.browRPath = el("path", { d: "M-16,2 Q0,-5 17,2", fill: "none", stroke: s.eyebrowColor, "stroke-width": "5.2", "stroke-linecap": "round" }, this.browR);

      // Glasses (round gold for Concept 3 Brand Mascot, rect dark for Expert Doc)
      this._drawGlasses(this.headGroup, s);

      // Front hair & secondary-motion cowlick tuft
      this._drawFrontHair(this.headGroup, s);

      // Comic FX layer (sweat, ?, !, sparkle)
      this.fxGroup = el("g", {}, this.headGroup);
    }

    _drawGlasses(parent, s) {
      if (!s.glasses || s.glasses.style === "none") return;
      const g = el("g", { transform: "translate(0, -82)" }, parent);
      const fr = s.glasses.frame;
      const frD = s.glasses.frameDark || "#1D1B1A";

      if (s.glasses.style === "round_gold") {
        // Temples
        el("line", { x1: "-80", y1: "-4", x2: "-63", y2: "-2", stroke: frD, "stroke-width": "4.6", "stroke-linecap": "round" }, g);
        el("line", { x1: "63", y1: "-2", x2: "80", y2: "-4", stroke: frD, "stroke-width": "4.6", "stroke-linecap": "round" }, g);
        // Lenses tint + diagonal studio reflection
        for (const cx of [-34, 34]) {
          el("circle", { cx, cy: "0", r: "28", fill: s.glasses.lensTint }, g);
          el("path", { d: `M${cx - 15},-14 L${cx - 6},-21 M${cx - 18},-4 L${cx + 1},-20`, stroke: "#FFFFFF", "stroke-width": "3", "stroke-linecap": "round", opacity: "0.45" }, g);
          // Outer dark ink rim + inner warm gold ring (pops clearly at TikTok phone resolution!)
          el("circle", { cx, cy: "0", r: "28.5", fill: "none", stroke: frD, "stroke-width": "6.2" }, g);
          el("circle", { cx, cy: "0", r: "28.5", fill: "none", stroke: fr, "stroke-width": "3.4" }, g);
        }
        // Delicate curved gold nose bridge
        el("path", { d: "M-6,-2 Q0,-8 6,-2", fill: "none", stroke: frD, "stroke-width": "5.2", "stroke-linecap": "round" }, g);
        el("path", { d: "M-6,-2 Q0,-8 6,-2", fill: "none", stroke: fr, "stroke-width": "2.8", "stroke-linecap": "round" }, g);
      } else if (s.glasses.style === "rect_dark") {
        el("line", { x1: "-80", y1: "-4", x2: "-62", y2: "-4", stroke: fr, "stroke-width": "4.8" }, g);
        el("line", { x1: "62", y1: "-4", x2: "80", y2: "-4", stroke: fr, "stroke-width": "4.8" }, g);
        for (const x of [-62, 6]) {
          el("rect", { x, y: "-22", width: "56", height: "42", rx: "11", fill: s.glasses.lensTint, stroke: fr, "stroke-width": "5.2" }, g);
          el("path", { d: `M${x + 10},-14 L${x + 22},-14`, stroke: "#FFFFFF", "stroke-width": "3", "stroke-linecap": "round", opacity: "0.45" }, g);
        }
        el("line", { x1: "-6", y1: "-4", x2: "6", y2: "-4", stroke: fr, "stroke-width": "5.0" }, g);
      }
    }

    _drawFrontHair(parent, s) {
      const ink = s.ink;
      if (s.hairStyle === "fluffy_cowlick") {
        // Concept 3 tousled fluffy bangs + layered dark-espresso crown
        el("path", {
          d: "M-86,-96 C-92,-132 -76,-162 -54,-170 C-36,-184 26,-188 58,-168 C82,-154 92,-124 86,-96 C78,-108 72,-118 66,-126 C56,-110 44,-118 36,-128 C26,-110 8,-108 0,-124 C-10,-108 -28,-106 -38,-122 C-48,-108 -62,-108 -68,-122 C-74,-112 -80,-104 -86,-96 Z",
          fill: s.hair, stroke: ink, "stroke-width": "4.6", "stroke-linejoin": "round",
        }, parent);
        // Side fluffy spikes
        el("path", {
          d: "M-82,-116 L-96,-110 L-84,-98 M82,-118 L97,-112 L84,-100",
          fill: s.hair, stroke: ink, "stroke-width": "4.2", "stroke-linejoin": "round",
        }, parent);
        // Warm top sheen highlight band
        el("path", {
          d: "M-48,-154 C-22,-168 18,-168 46,-152 C24,-158 -16,-158 -48,-154 Z",
          fill: s.hairHighlight, opacity: "0.75",
        }, parent);
        // Tinted inner hair strand texture lines
        el("path", {
          d: "M-32,-162 Q-26,-142 -28,-126 M6,-166 Q12,-144 8,-124 M42,-156 Q46,-140 42,-124",
          fill: "none", stroke: s.hairShadow, "stroke-width": "2.4", "stroke-linecap": "round",
        }, parent);

        // Signature Twin Bouncy Cowlick Tuft (separate animated pivot for lively secondary motion!)
        this.cowlickPivot = el("g", { transform: "translate(16, -176)" }, parent);
        el("path", {
          d: "M-12,4 C-6,-18 14,-30 28,-24 C18,-16 14,-6 16,2 C24,-10 38,-12 44,-4 C32,2 22,8 10,10 Z",
          fill: s.hair, stroke: ink, "stroke-width": "4.2", "stroke-linejoin": "round",
        }, this.cowlickPivot);
      } else if (s.hairStyle === "parted_uncle") {
        el("path", {
          d: "M-84,-98 C-86,-154 -52,-182 2,-182 C54,-182 86,-152 84,-98 C76,-116 64,-134 42,-142 C10,-136 -28,-132 -54,-144 C-70,-132 -78,-116 -84,-98 Z",
          fill: s.hair, stroke: ink, "stroke-width": "4.6", "stroke-linejoin": "round",
        }, parent);
        // Distinguished silver temple streaks
        el("path", { d: "M-78,-114 Q-70,-124 -62,-122 M64,-124 Q74,-124 80,-112", fill: "none", stroke: "#B8B5B2", "stroke-width": "4", "stroke-linecap": "round" }, parent);
        this.cowlickPivot = el("g", {}, parent);
      } else {
        // Neat side-swept hair (Expert Doc)
        el("path", {
          d: "M-84,-96 C-88,-154 -52,-184 0,-184 C54,-184 88,-152 84,-96 C74,-122 52,-136 22,-138 C-8,-134 -34,-124 -56,-132 C-70,-124 -78,-110 -84,-96 Z",
          fill: s.hair, stroke: ink, "stroke-width": "4.6", "stroke-linejoin": "round",
        }, parent);
        el("path", { d: "M-44,-158 Q0,-170 46,-154", fill: "none", stroke: s.hairHighlight, "stroke-width": "5", "stroke-linecap": "round", opacity: "0.7" }, parent);
        this.cowlickPivot = el("g", {}, parent);
      }
    }

    /**
     * Render deterministic frame state at time `t` (seconds).
     *
     * @param {number} t
     * @param {object} state { x, y, scale, flipX, pose, emotion, action, fx, lookX, lookY }
     * @param {object} lipSync { speaking, viseme, open }
     */
    renderAt(t, state, lipSync = { speaking: false, viseme: "closed", open: 0 }) {
      const x = state.x ?? 0;
      const y = state.y ?? 0;
      const sc = state.scale ?? 1.0;
      const flip = state.flipX ? -1 : 1;

      this.root.setAttribute("transform", `translate(${x.toFixed(1)}, ${y.toFixed(1)}) scale(${(sc * flip).toFixed(3)}, ${sc.toFixed(3)})`);

      const pose = state.poseObj || global.MascotPoses.getPose(state.pose || "idle_talk");
      const finalPose = global.MascotPoses.applyActionAndIdle(pose, state.action || "none", t, this.seed);
      const emotion = global.MascotPoses.getEmotion(state.emotion || "neutral");

      // Ground shadow shrinks smoothly when jumping upward
      const airHeight = Math.max(0, -finalPose.torsoY);
      const shScale = clamp(1 - airHeight / 170, 0.52, 1.05);
      this.shadowEl.setAttribute("transform", `scale(${shScale.toFixed(3)}, ${shScale.toFixed(3)})`);

      // Torso bounce, tilt, squash & stretch
      const ty = -132 + finalPose.torsoY;
      this.torsoPivot.setAttribute("transform", `translate(0, ${ty.toFixed(1)}) rotate(${finalPose.bodyTilt.toFixed(2)})`);
      this.torsoScale.setAttribute("transform", `scale(${finalPose.squashX.toFixed(3)}, ${finalPose.squashY.toFixed(3)})`);

      // Legs (with optional vertical stride lift for natural front-3/4 walk cycles)
      const legOffsetY = Math.min(0, finalPose.torsoY * 0.72);
      this.legsGroup.setAttribute("transform", `translate(0, ${(-132 + legOffsetY).toFixed(1)})`);
      this.legL.hip.setAttribute("transform", `translate(-25, ${(-(finalPose.legLiftL || 0)).toFixed(1)}) rotate(${finalPose.legLUpper.toFixed(2)})`);
      this.legL.knee.setAttribute("transform", `translate(0, 52) rotate(${finalPose.legLLower.toFixed(2)})`);
      this.legL.foot.setAttribute("transform", `translate(0, 60) rotate(${finalPose.footL.toFixed(2)})`);
      this.legR.hip.setAttribute("transform", `translate(25, ${(-(finalPose.legLiftR || 0)).toFixed(1)}) rotate(${finalPose.legRUpper.toFixed(2)})`);
      this.legR.knee.setAttribute("transform", `translate(0, 52) rotate(${finalPose.legRLower.toFixed(2)})`);
      this.legR.foot.setAttribute("transform", `translate(0, 60) rotate(${finalPose.footR.toFixed(2)})`);

      // Arms + swappable hands
      this.armL.shoulder.setAttribute("transform", `translate(-52, -96) rotate(${finalPose.armLUpper.toFixed(2)})`);
      this.armL.elbow.setAttribute("transform", `translate(0, 44) rotate(${finalPose.armLLower.toFixed(2)})`);
      if (this._lastHandL !== finalPose.handL) {
        renderHandContent(this.armL.wrist, finalPose.handL, -1, this.skin);
        this._lastHandL = finalPose.handL;
      }

      this.armR.shoulder.setAttribute("transform", `translate(52, -96) rotate(${finalPose.armRUpper.toFixed(2)})`);
      this.armR.elbow.setAttribute("transform", `translate(0, 44) rotate(${finalPose.armRLower.toFixed(2)})`);
      if (this._lastHandR !== finalPose.handR) {
        renderHandContent(this.armR.wrist, finalPose.handR, 1, this.skin);
        this._lastHandR = finalPose.handR;
      }

      // Head + subtle speaking nod + secondary cowlick spring
      const speakNod = lipSync.speaking ? Math.sin(t * 14) * 1.4 * lipSync.open : 0;
      const hx = finalPose.headX || 0;
      const hy = -112 + (finalPose.headY || 0);
      const hRot = finalPose.headRot + speakNod;
      this.headPivot.setAttribute("transform", `translate(${hx.toFixed(1)}, ${hy.toFixed(1)}) rotate(${hRot.toFixed(2)})`);
      if (this.cowlickPivot) {
        this.cowlickPivot.setAttribute("transform", `translate(16, -176) rotate(${(finalPose.cowlickRot || 0).toFixed(2)})`);
      }

      // Deterministic natural eye blink every ~3.45s (disabled during wide/shocked/panic emotions!)
      const blinkCycle = (t + this.seed * 3.1) % 3.45;
      let blinkAmt = 0;
      if (emotion.eyeMode !== "wide" && emotion.eyeMode !== "panic" && blinkCycle > 3.28) {
        blinkAmt = Math.sin(((blinkCycle - 3.28) / 0.17) * Math.PI);
      }

      // Look direction (state override > emotion default > gentle organic saccade)
      const defLook = emotion.defaultLook || { x: 0, y: 0 };
      const lookX = state.lookX !== undefined ? state.lookX : defLook.x + Math.sin(t * 0.8 + this.seed * 5) * 0.12;
      const lookY = state.lookY !== undefined ? state.lookY : defLook.y;

      renderSingleEye(this.eyeL, emotion, lookX, lookY, blinkAmt, this.skin);
      renderSingleEye(this.eyeR, emotion, lookX, lookY, blinkAmt, this.skin);

      // Eyebrows
      const bL = emotion.browL;
      const bR = emotion.browR;
      this.browL.setAttribute("transform", `translate(-34, ${(-112 + bL.y).toFixed(1)}) rotate(${bL.rot})`);
      this.browR.setAttribute("transform", `translate(34, ${(-112 + bR.y).toFixed(1)}) rotate(${bR.rot})`);

      // Cheek blush intensity
      const bo = (emotion.blushOpacity ?? 0.45).toFixed(2);
      this.blushL.setAttribute("opacity", bo);
      this.blushR.setAttribute("opacity", bo);

      // Mouth: active lip-sync overrides rest mouth smoothly while respecting emotional mood
      const mouthMode = lipSync.speaking ? lipSync.viseme : emotion.restMouth;
      const mouthOpen = lipSync.speaking ? lipSync.open : 0.75;
      renderMouthContent(this.mouthGroup, mouthMode, mouthOpen, emotion.talkMood, this.skin);

      if (this.mustacheEl) {
        const mBob = lipSync.speaking ? -lipSync.open * 2.5 : 0;
        this.mustacheEl.setAttribute("transform", `translate(0, ${mBob.toFixed(1)})`);
      }

      // Comic FX (explicit cue override, or fallback to emotion's defaultFx if not disabled)
      const fx = state.fx !== undefined ? state.fx : emotion.defaultFx || "none";
      renderComicFx(this.fxGroup, fx, t);
    }

    getPropSlot(side = "R") {
      const wrist = side === "L" ? this.armL.wrist : this.armR.wrist;
      return wrist.querySelector(".mascot-prop-slot");
    }

    destroy() {
      if (this.root && this.root.parentNode) {
        this.root.parentNode.removeChild(this.root);
      }
    }
  }

  global.SvgMascotRig = SvgMascotRig;
})(typeof window !== "undefined" ? window : globalThis);
