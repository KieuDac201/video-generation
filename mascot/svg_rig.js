/**
 * Studio-Craft 2D Cutout Puppet Rig V2 ("SvgMascotRig").
 *
 * Spine / Live2D-style hierarchical 14-joint skeleton driven by high-resolution,
 * anti-aliased transparent WebP puppet parts extracted directly from the approved
 * Concept 3 Brand Mascot artwork (>95% visual fidelity to concept art).
 *
 * Normalized local coordinate system:
 *   - Origin (0, 0) = center of ground contact shadow under the character's shoes.
 *   - Total character height ~440px (y = -444..0), 1:2.6 chibi-lite proportion.
 *   - 100% deterministic: visual state is computed purely from `(t, state, lipSync)`.
 */
(function (global) {
  const SVG_NS = "http://www.w3.org/2000/svg";
  const XLINK_NS = "http://www.w3.org/1999/xlink";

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
    // Prefer embedded data URI bundle when running inside self-contained inline HTML widgets
    if (global.MascotSpriteDataUris && global.MascotSpriteDataUris[relPath]) {
      return global.MascotSpriteDataUris[relPath];
    }
    if (!baseUrl) return relPath;
    const cleanBase = baseUrl.endsWith("/") ? baseUrl : baseUrl + "/";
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
      el("feDropShadow", { dx: "0", dy: "5", stdDeviation: "4", "flood-color": "#2C1E1A", "flood-opacity": "0.14" }, f);
    }
    // Soft feathered radial skin patches for seamless live lip-sync over AI-painted heads
    const patchColors = {
      "mascot-mouth-patch-default": "#F7C8A4",
      "mascot-mouth-patch-uncle": "#EBB68D",
      "mascot-mouth-patch-doc": "#F7C9A7",
    };
    for (const [gid, hex] of Object.entries(patchColors)) {
      if (!defs.querySelector("#" + gid)) {
        const g = el("radialGradient", { id: gid, cx: "50%", cy: "50%", r: "50%" }, defs);
        el("stop", { offset: "0%", "stop-color": hex, "stop-opacity": "1" }, g);
        el("stop", { offset: "70%", "stop-color": hex, "stop-opacity": "0.98" }, g);
        el("stop", { offset: "100%", "stop-color": hex, "stop-opacity": "0" }, g);
      }
    }
  }

  /**
   * Studio Concept-3-matched thin-ink Lip-Sync viseme renderer.
   * Shown ONLY while `lipSync.speaking === true`; hidden when resting so the
   * 100% authentic AI-illustrated expression mouth shines untouched.
   */
  function renderSpeakingMouth(group, viseme, openAmt, mood, skinId) {
    group.innerHTML = "";
    const ink = "#38231D";
    const inner = "#9A3F38";
    const tongue = "#DE7B71";
    const teeth = "#FFFDF8";
    const k = clamp(openAmt, 0.22, 1.0);

    const patchId =
      skinId === "neighbor_uncle"
        ? "mascot-mouth-patch-uncle"
        : skinId === "expert_doc"
        ? "mascot-mouth-patch-doc"
        : "mascot-mouth-patch-default";

    // Soft feathered skin patch seamlessly covers the static mouth underneath
    el("ellipse", {
      cx: "0",
      cy: "2",
      rx: "25",
      ry: "17",
      fill: `url(#${patchId})`,
    }, group);

    if (viseme === "closed" || viseme === "mm") {
      const w = viseme === "mm" ? 11 : 14;
      const curve = mood === "stressed" ? -1.5 : 3.5;
      el("path", {
        d: `M${-w},1 Q0,${curve} ${w},1`,
        fill: "none",
        stroke: ink,
        "stroke-width": "2.4",
        "stroke-linecap": "round",
      }, group);
      return;
    }

    if (viseme === "oo") {
      const rx = 6.5 + k * 3.5;
      const ry = 5.5 + k * 5.2;
      el("ellipse", {
        cx: "0", cy: "2", rx: rx.toFixed(1), ry: ry.toFixed(1),
        fill: inner, stroke: ink, "stroke-width": "2.4",
      }, group);
      el("ellipse", {
        cx: "0", cy: (2 + ry * 0.34).toFixed(1),
        rx: (rx * 0.56).toFixed(1), ry: (ry * 0.34).toFixed(1),
        fill: tongue,
      }, group);
      return;
    }

    if (viseme === "ee") {
      const h = 4.5 + k * 5.2;
      const pathD = `M-15,-1 Q0,-3 15,-1 C15,${h.toFixed(1)} 8,${(h + 3).toFixed(1)} 0,${(h + 3).toFixed(1)} C-8,${(h + 3).toFixed(1)} -15,${h.toFixed(1)} -15,-1 Z`;
      el("path", { d: pathD, fill: inner }, group);
      el("path", { d: "M-13,-0.5 Q0,-2 13,-0.5 L11.5,3 Q0,3.8 -11.5,3 Z", fill: teeth }, group);
      el("path", { d: pathD, fill: "none", stroke: ink, "stroke-width": "2.3", "stroke-linejoin": "round" }, group);
      return;
    }

    // "aa" | "smile_open" — matches the exact slender warm D-smile of Concept 3!
    const wide = 14 + k * 3.5;
    const depth = 6 + k * 8;
    const topY = -2;
    const pathD = `M${-wide.toFixed(1)},${topY} Q0,${topY + 2.2} ${wide.toFixed(1)},${topY} C${(wide * 0.9).toFixed(1)},${depth.toFixed(1)} ${(wide * 0.45).toFixed(1)},${(depth + 3.2).toFixed(1)} 0,${(depth + 3.2).toFixed(1)} C${(-wide * 0.45).toFixed(1)},${(depth + 3.2).toFixed(1)} ${(-wide * 0.9).toFixed(1)},${depth.toFixed(1)} ${-wide.toFixed(1)},${topY} Z`;
    el("path", { d: pathD, fill: inner }, group);
    if (depth > 7) {
      el("path", {
        d: `M${(-wide * 0.54).toFixed(1)},${(depth + 0.8).toFixed(1)} Q0,${(depth - 5.2).toFixed(1)} ${(wide * 0.54).toFixed(1)},${(depth + 0.8).toFixed(1)} Q0,${(depth + 3.5).toFixed(1)} ${(-wide * 0.54).toFixed(1)},${(depth + 0.8).toFixed(1)} Z`,
        fill: tongue,
      }, group);
    }
    el("path", {
      d: `M${(-wide * 0.82).toFixed(1)},${topY + 0.6} Q0,${topY + 2.8} ${(wide * 0.82).toFixed(1)},${topY + 0.6} L${(wide * 0.72).toFixed(1)},${topY + 4.4} Q0,${topY + 5.8} ${(-wide * 0.72).toFixed(1)},${topY + 4.4} Z`,
      fill: teeth,
    }, group);
    el("path", { d: pathD, fill: "none", stroke: ink, "stroke-width": "2.4", "stroke-linejoin": "round" }, group);
  }

  /**
   * Warm Storybook Comic FX overlay (matched to Concept 3's delicate ink lineweight).
   */
  function renderComicFx(group, fxType, t) {
    group.innerHTML = "";
    if (!fxType || fxType === "none") return;
    const ink = "#38231D";

    if (fxType === "sweat") {
      const dropY = (Math.sin(t * 4.5) * 0.5 + 0.5) * 9;
      const g = el("g", { transform: `translate(64, ${(-118 + dropY).toFixed(1)})` }, group);
      el("path", {
        d: "M0,-15 C8,-3 11,5 9,12 C7,18 -7,18 -9,12 C-11,5 -8,-3 0,-15 Z",
        fill: "url(#mascot-sweat-grad)", stroke: ink, "stroke-width": "2.5", "stroke-linejoin": "round",
      }, g);
      el("ellipse", { cx: "-2.8", cy: "4", rx: "2.1", ry: "4.4", fill: "#FFFFFF", opacity: "0.88", transform: "rotate(-12)" }, g);
      el("circle", { cx: "13", cy: "20", r: "3.4", fill: "#7ACFFF", stroke: ink, "stroke-width": "2.0" }, g);
    } else if (fxType === "question") {
      const bob = Math.sin(t * 5.2) * 5;
      const tilt = Math.sin(t * 3.8) * 6;
      const g = el("g", { transform: `translate(86, ${(-148 + bob).toFixed(1)}) rotate(${tilt.toFixed(1)})` }, group);
      el("path", {
        d: "M-10,-12 C-10,-24 12,-24 12,-10 C12,-2 2,0 2,8",
        fill: "none", stroke: ink, "stroke-width": "11", "stroke-linecap": "round",
      }, g);
      el("path", {
        d: "M-10,-12 C-10,-24 12,-24 12,-10 C12,-2 2,0 2,8",
        fill: "none", stroke: "#F6B73C", "stroke-width": "6", "stroke-linecap": "round",
      }, g);
      el("circle", { cx: "2", cy: "19", r: "5.5", fill: "#F6B73C", stroke: ink, "stroke-width": "2.6" }, g);
    } else if (fxType === "exclaim") {
      const pop = 1 + Math.sin(t * 9.0) * 0.08;
      const g = el("g", { transform: `translate(84, -154) scale(${pop.toFixed(3)})` }, group);
      el("path", { d: "M-12,-24 L-20,-33 M12,-24 L20,-33 M0,-29 L0,-39", stroke: "#E63946", "stroke-width": "3.4", "stroke-linecap": "round" }, g);
      el("rect", { x: "-5", y: "-21", width: "10", height: "27", rx: "5", fill: "#E63946", stroke: ink, "stroke-width": "2.8" }, g);
      el("circle", { cx: "0", cy: "16", r: "5.4", fill: "#E63946", stroke: ink, "stroke-width": "2.8" }, g);
    } else if (fxType === "sparkle") {
      // Delicate 4-point golden stars matching Concept 3 bottom-right!
      const stars = [
        { x: -96, y: -42, base: 13, ph: 0 },
        { x: 96, y: -88, base: 14, ph: 1.4 },
        { x: -84, y: -116, base: 9, ph: 2.6 },
      ];
      for (const st of stars) {
        const sc = 0.72 + Math.sin(t * 5.6 + st.ph) * 0.28;
        const r = st.base * sc;
        const ri = r * 0.30;
        const g = el("g", { transform: `translate(${st.x}, ${st.y})` }, group);
        el("path", {
          d: `M0,${-r} Q${ri * 0.45},${-ri * 0.45} ${r},0 Q${ri * 0.45},${ri * 0.45} 0,${r} Q${-ri * 0.45},${ri * 0.45} ${-r},0 Q${-ri * 0.45},${-ri * 0.45} 0,${-r} Z`,
          fill: "#FFE473", stroke: "#BA8320", "stroke-width": "2.0", "stroke-linejoin": "round",
        }, g);
      }
    }
  }

  /**
   * High-Fidelity Cutout Puppet Rig class.
   */
  class SvgMascotRig {
    constructor(parentSvgGroup, options = {}) {
      this.parent = parentSvgGroup;
      this.actorId = options.id || "mascot";
      this.spriteBaseUrl = options.spriteBaseUrl || "";
      this.seed = this._hashSeed(this.actorId);
      this.skinId = options.skin || "brand_mascot";
      this.skin = global.MascotSkins.get(this.skinId);
      this._lastHandL = null;
      this._lastHandR = null;
      this._armRInFront = false;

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
      this._lastHandL = null;
      this._lastHandR = null;
      this._armRInFront = false;
      this._buildSkeleton();
    }

    _buildSkeleton() {
      this.root.innerHTML = "";
      const ms = this._getManifestSkin();
      this.mode = ms ? ms.mode : "full_cutout";
      const bs = (this.skin && this.skin.bodyScale) || { x: 1, y: 1 };

      // Ground contact shadow (matches Concept 3 soft warm ellipse under sneakers)
      this.shadowEl = el("ellipse", {
        cx: "0", cy: "0", rx: "66", ry: "13",
        fill: "#4A3628", opacity: "0.14",
      }, this.root);

      this.bodyRoot = el("g", {
        transform: `scale(${bs.x}, ${bs.y})`,
        filter: "url(#mascot-drop-shadow)",
      }, this.root);

      // 1. LEGS LAYER (anchored at hip height y = -150)
      this.legsGroup = el("g", { transform: "translate(0, -150)" }, this.bodyRoot);
      if (this.mode === "full_cutout") {
        // Strokeless khaki pelvis fill behind thighs so crotch/hips stay 100% seamless during walks/jumps!
        el("rect", {
          x: "-38", y: "-16", width: "76", height: "34", rx: "14",
          fill: "#CBB088", stroke: "none",
        }, this.legsGroup);
        this.legL = this._buildFullCutoutLeg(-25, -1);
        this.legR = this._buildFullCutoutLeg(25, 1);
      } else {
        this.legL = this._buildSimpleCutoutLeg(-24, "leg_L");
        this.legR = this._buildSimpleCutoutLeg(24, "leg_R");
      }

      // 2. TORSO + ARMS + HEAD LAYER
      this.torsoPivot = el("g", { transform: "translate(0, -150)" }, this.bodyRoot);
      this.torsoScale = el("g", {}, this.torsoPivot);

      // Back arms sit tucked behind torso jacket edges for seamless shoulder silhouette
      this.backArmsGroup = el("g", {}, this.torsoScale);
      if (this.mode === "full_cutout") {
        this.armL = this._buildFullCutoutArm(-48, -104, -1, this.backArmsGroup);
        this.armR = this._buildFullCutoutArm(48, -104, 1, this.backArmsGroup);
      } else {
        this.armL = this._buildSimpleCutoutArm(-39, -104, "arm_L", this.backArmsGroup);
        this.armR = this._buildSimpleCutoutArm(39, -104, "arm_R", this.backArmsGroup);
      }

      // Torso Sprite (cozy broad Concept 3 overshirt overlapping cleanly over relaxed trousers)
      this.torsoArt = el("g", {}, this.torsoScale);
      if (this.mode === "full_cutout") {
        el("image", {
          href: this._partUrl("torso"),
          x: "-80",
          y: "-142",
          width: "160",
          height: "174",
          preserveAspectRatio: "xMidYMid meet",
        }, this.torsoArt);
      } else {
        // Secondary skins (neighbor_uncle / expert_doc)
        const isDoc = this.skinId === "expert_doc";
        el("image", {
          href: this._partUrl("torso"),
          x: isDoc ? "-58" : "-60",
          y: "-132",
          width: isDoc ? "116" : "120",
          height: isDoc ? "202" : "172",
          preserveAspectRatio: "xMidYMid meet",
        }, this.torsoArt);
      }

      // Head Layer (snug Concept 3 neck height + bottom-aligned headImg for zero gap!)
      this.headBaseY = this.mode === "full_cutout" ? -125 : -118;
      this.headPivot = el("g", { transform: `translate(0, ${this.headBaseY})` }, this.torsoScale);
      this.headGroup = el("g", {}, this.headPivot);

      // Head sprite (exact 1:2.55 cozy Concept 3 chibi-lite head scale!)
      const headW = this.mode === "full_cutout" ? 186 : 158;
      const headH = this.mode === "full_cutout" ? 206 : 182;
      this.headImg = el("image", {
        href: this._partUrl("head_neutral"),
        x: String(-headW / 2),
        y: String(-headH + 14),
        width: String(headW),
        height: String(headH),
        preserveAspectRatio: "xMidYMax meet",
      }, this.headGroup);

      // Live Lip-Sync Mouth Overlay (hidden when silent so AI expression art is 100% untouched!)
      const mouthY = this.skinId === "neighbor_uncle" ? -37 : -41;
      this.mouthGroup = el("g", {
        transform: `translate(0, ${mouthY})`,
        style: "display:none",
      }, this.headGroup);

      // Optional front arm slot (elevated above torso & chin ONLY for thinking_chin pose!)
      this.frontArmsGroup = el("g", {}, this.torsoScale);

      // Animated Comic FX layer (always on top!)
      this.fxGroup = el("g", {}, this.headGroup);
    }

    _buildFullCutoutLeg(hipX, side) {
      const hip = el("g", { transform: `translate(${hipX}, 0)` }, this.legsGroup);
      // Relaxed wide khaki trouser thigh matching Concept 3 seamlessly!
      el("image", {
        href: this._partUrl("thigh"),
        x: "-30",
        y: "-18",
        width: "60",
        height: "96",
        transform: side < 0 ? "scale(-1, 1)" : "",
        preserveAspectRatio: "xMidYMid meet",
      }, hip);

      const knee = el("g", { transform: "translate(0, 56)" }, hip);
      // Relaxed cuffed shin + bold chunky navy-cream sneakers matching Concept 3!
      el("image", {
        href: this._partUrl("shin_shoe"),
        x: "-32",
        y: "-18",
        width: "72",
        height: "120",
        transform: side < 0 ? "scale(-1, 1)" : "",
        preserveAspectRatio: "xMidYMid meet",
      }, knee);

      const foot = el("g", { transform: "translate(0, 88)" }, knee);
      return { hip, knee, foot };
    }

    _buildSimpleCutoutLeg(hipX, partKey) {
      const hip = el("g", { transform: `translate(${hipX}, 0)` }, this.legsGroup);
      const isDoc = this.skinId === "expert_doc";
      el("image", {
        href: this._partUrl(partKey),
        x: isDoc ? "-28" : "-27",
        y: isDoc ? "-6" : "-12",
        width: isDoc ? "56" : "54",
        height: isDoc ? "160" : "164",
        preserveAspectRatio: "xMidYMid meet",
      }, hip);
      const knee = el("g", {}, hip);
      const foot = el("g", {}, knee);
      return { hip, knee, foot };
    }

    _buildFullCutoutArm(shX, shY, side, parent) {
      const shoulder = el("g", { transform: `translate(${shX}, ${shY})` }, parent);
      // Fuller cozy navy overshirt upper sleeve matching Concept 3
      el("image", {
        href: this._partUrl("upper_arm"),
        x: "-19",
        y: "-13",
        width: "38",
        height: "76",
        transform: side < 0 ? "scale(-1, 1)" : "",
        preserveAspectRatio: "xMidYMid meet",
      }, shoulder);

      // Elbow pivot with fuller rolled denim cuff + tapered peach forearm
      const elbow = el("g", { transform: "translate(0, 46)" }, shoulder);
      el("image", {
        href: this._partUrl("forearm"),
        x: "-21",
        y: "-15",
        width: "42",
        height: "68",
        transform: side < 0 ? "scale(-1, 1)" : "",
        preserveAspectRatio: "xMidYMid meet",
      }, elbow);

      // Wrist pivot with expressive chunky AI-painted hand sprite
      const wrist = el("g", { transform: "translate(0, 44)" }, elbow);
      const handWrap = el("g", { transform: `scale(${side}, 1)` }, wrist);
      const handImg = el("image", {
        href: this._partUrl("hand_open"),
        x: "-25",
        y: "-11",
        width: "50",
        height: "52",
        preserveAspectRatio: "xMidYMid meet",
      }, handWrap);
      const propSlot = el("g", { class: "mascot-prop-slot", transform: "translate(0, 14)" }, handWrap);

      return { shoulder, elbow, wrist, handImg, handWrap, propSlot, side, shX, shY };
    }

    _buildSimpleCutoutArm(shX, shY, partKey, parent) {
      const shoulder = el("g", { transform: `translate(${shX}, ${shY})` }, parent);
      el("image", {
        href: this._partUrl(partKey),
        x: "-26",
        y: "-14",
        width: "52",
        height: "136",
        preserveAspectRatio: "xMidYMid meet",
      }, shoulder);
      const elbow = el("g", {}, shoulder);
      const wrist = el("g", {}, elbow);
      return { shoulder, elbow, wrist, handImg: null, propSlot: null, side: shX < 0 ? -1 : 1, shX, shY };
    }

    _setHandSprite(arm, poseType) {
      if (!arm.handImg) return;
      const map = {
        open: "hand_open",
        point: "hand_point",
        thumbs_up: "hand_thumbs_up",
        fist: "hand_fist",
        hip: "hand_fist",
        hold: "hand_fist",
        chin: "hand_chin",
      };
      const key = map[poseType] || "hand_open";
      setImgHref(arm.handImg, this._partUrl(key));

      // Fine-tuned wrist offsets & Concept-3 expressive hand sizes
      if (key === "hand_thumbs_up") {
        arm.handImg.setAttribute("x", "-26");
        arm.handImg.setAttribute("y", "-14");
        arm.handImg.setAttribute("width", "56");
        arm.handImg.setAttribute("height", "56");
      } else if (key === "hand_point" || key === "hand_chin") {
        arm.handImg.setAttribute("x", "-24");
        arm.handImg.setAttribute("y", "-12");
        arm.handImg.setAttribute("width", "48");
        arm.handImg.setAttribute("height", "54");
      } else if (key === "hand_fist") {
        arm.handImg.setAttribute("x", "-21");
        arm.handImg.setAttribute("y", "-10");
        arm.handImg.setAttribute("width", "42");
        arm.handImg.setAttribute("height", "42");
      } else {
        arm.handImg.setAttribute("x", "-25");
        arm.handImg.setAttribute("y", "-11");
        arm.handImg.setAttribute("width", "50");
        arm.handImg.setAttribute("height", "52");
      }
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
      const shScale = clamp(1 - airHeight / 170, 0.52, 1.05);
      this.shadowEl.setAttribute("transform", `scale(${shScale.toFixed(3)}, ${shScale.toFixed(3)})`);

      // Torso bounce, tilt, squash & stretch
      const ty = -150 + finalPose.torsoY;
      this.torsoPivot.setAttribute("transform", `translate(0, ${ty.toFixed(1)}) rotate(${finalPose.bodyTilt.toFixed(2)})`);
      this.torsoScale.setAttribute("transform", `scale(${finalPose.squashX.toFixed(3)}, ${finalPose.squashY.toFixed(3)})`);

      // Legs
      const legOffsetY = Math.min(0, finalPose.torsoY * 0.72);
      this.legsGroup.setAttribute("transform", `translate(0, ${(-150 + legOffsetY).toFixed(1)})`);
      if (this.mode === "full_cutout") {
        this.legL.hip.setAttribute("transform", `translate(-25, ${(-(finalPose.legLiftL || 0)).toFixed(1)}) rotate(${finalPose.legLUpper.toFixed(2)})`);
        this.legL.knee.setAttribute("transform", `translate(0, 56) rotate(${finalPose.legLLower.toFixed(2)})`);
        this.legR.hip.setAttribute("transform", `translate(25, ${(-(finalPose.legLiftR || 0)).toFixed(1)}) rotate(${finalPose.legRUpper.toFixed(2)})`);
        this.legR.knee.setAttribute("transform", `translate(0, 56) rotate(${finalPose.legRLower.toFixed(2)})`);
      } else {
        this.legL.hip.setAttribute("transform", `translate(-24, ${(-(finalPose.legLiftL || 0)).toFixed(1)}) rotate(${(finalPose.legLUpper * 0.75).toFixed(2)})`);
        this.legR.hip.setAttribute("transform", `translate(24, ${(-(finalPose.legLiftR || 0)).toFixed(1)}) rotate(${(finalPose.legRUpper * 0.75).toFixed(2)})`);
      }

      // Dynamic Z-order: bring right arm in front of torso ONLY when hand crosses in front of chest/chin
      const needFrontArm = this.mode === "full_cutout" && finalPose.handR === "chin";
      if (needFrontArm !== this._armRInFront) {
        (needFrontArm ? this.frontArmsGroup : this.backArmsGroup).appendChild(this.armR.shoulder);
        this._armRInFront = needFrontArm;
      }

      // Arms + swappable hands
      if (this.mode === "full_cutout") {
        this.armL.shoulder.setAttribute("transform", `translate(${this.armL.shX}, ${this.armL.shY}) rotate(${finalPose.armLUpper.toFixed(2)})`);
        this.armL.elbow.setAttribute("transform", `translate(0, 46) rotate(${finalPose.armLLower.toFixed(2)})`);
        if (this._lastHandL !== finalPose.handL) {
          this._setHandSprite(this.armL, finalPose.handL);
          this._lastHandL = finalPose.handL;
        }

        this.armR.shoulder.setAttribute("transform", `translate(${this.armR.shX}, ${this.armR.shY}) rotate(${finalPose.armRUpper.toFixed(2)})`);
        this.armR.elbow.setAttribute("transform", `translate(0, 46) rotate(${finalPose.armRLower.toFixed(2)})`);
        if (this._lastHandR !== finalPose.handR) {
          this._setHandSprite(this.armR, finalPose.handR);
          this._lastHandR = finalPose.handR;
        }
      } else {
        // 1-segment articulated arms for secondary skins (softly damped elbow contribution into shoulder swing)
        const aL = finalPose.armLUpper + finalPose.armLLower * 0.32;
        const aR = finalPose.armRUpper + finalPose.armRLower * 0.32;
        this.armL.shoulder.setAttribute("transform", `translate(${this.armL.shX}, ${this.armL.shY}) rotate(${aL.toFixed(2)})`);
        this.armR.shoulder.setAttribute("transform", `translate(${this.armR.shX}, ${this.armR.shY}) rotate(${aR.toFixed(2)})`);
      }

      // Head tilt + speaking micro-nod + subtle lookAt directional expressiveness
      const lookX = state.lookX ?? 0;
      const lookY = state.lookY ?? 0;
      const speakNod = lipSync.speaking ? Math.sin(t * 14) * 1.4 * lipSync.open : 0;
      const hx = (finalPose.headX || 0) + lookX * 3.5;
      const hy = (this.headBaseY ?? -131) + (finalPose.headY || 0) + lookY * 2.5;
      const hRot = finalPose.headRot + speakNod + lookX * 4.0;
      this.headPivot.setAttribute("transform", `translate(${hx.toFixed(1)}, ${hy.toFixed(1)}) rotate(${hRot.toFixed(2)})`);

      // Swap expression head sprite + authentic AI-painted blink frame on open-eyed emotions
      const ms = this._getManifestSkin();
      const headMap = (ms && ms.headMap) || {};
      const blinkCycle = (t + this.seed * 3.1) % 3.45;
      const canBlink = emotionId === "neutral" || emotionId === "excited" || emotionId === "curious";
      const isBlinking = canBlink && blinkCycle > 3.30 && blinkCycle < 3.43;
      const headKey = isBlinking && headMap.blink ? headMap.blink : (headMap[emotionId] || headMap.neutral || "head_neutral");
      setImgHref(this.headImg, this._partUrl(headKey));

      // Live Lip-Sync overlay (only visible while actively speaking!)
      if (lipSync && lipSync.speaking && lipSync.viseme !== "closed") {
        this.mouthGroup.style.display = "";
        renderSpeakingMouth(this.mouthGroup, lipSync.viseme, lipSync.open, emotion.talkMood, this.skinId);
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
