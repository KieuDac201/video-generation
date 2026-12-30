/**
 * Unified Pluggable Mascot Adapter & Declarative Scene Cue Stage.
 *
 * Keeps episode.json and Planner blueprints 100% decoupled from the rendering backend:
 *   - Default driver: "svg"  -> SvgRigAdapter (Modular 14-joint SVG Puppet Rig)
 *   - Future driver:  "rive" -> RiveAdapter   (Drop-in @rive-app/canvas State Machine bridge)
 *
 * Usage in renderer/engine.js:
 *   const stage = new MascotStage(svgActorLayerEl);
 *   // Inside window.renderAt(t):
 *   stage.renderSceneActors(timeline, scene, sp, t);
 */
(function (global) {
  function clamp(v, a = 0, b = 1) {
    return Math.max(a, Math.min(b, v));
  }

  function power4Out(u) {
    const c = clamp(u, 0, 1);
    return 1 - Math.pow(1 - c, 4);
  }

  const LOOK_PRESETS = {
    camera: { x: 0, y: 0 },
    left: { x: -0.75, y: 0 },
    right: { x: 0.75, y: 0 },
    up: { x: 0, y: -0.75 },
    up_right: { x: 0.55, y: -0.55 },
    up_left: { x: -0.55, y: -0.55 },
    down: { x: 0, y: 0.65 },
  };

  function resolveLook(lookAt) {
    if (!lookAt) return {};
    if (typeof lookAt === "string" && LOOK_PRESETS[lookAt]) {
      return { lookX: LOOK_PRESETS[lookAt].x, lookY: LOOK_PRESETS[lookAt].y };
    }
    if (typeof lookAt === "object") {
      return { lookX: lookAt.x ?? 0, lookY: lookAt.y ?? 0 };
    }
    return {};
  }

  /**
   * Base Adapter Contract shared by SVG Rig and future Rive (.riv) runtime.
   */
  class MascotAdapter {
    constructor(options = {}) {
      this.id = options.id || "host";
      this.skin = options.skin || "brand_mascot";
      this.driver = "base";
    }
    mount(_container) {
      throw new Error("MascotAdapter.mount() must be implemented");
    }
    setSkin(_skinId) {
      throw new Error("MascotAdapter.setSkin() must be implemented");
    }
    renderAt(_t, _state, _lipSync) {
      throw new Error("MascotAdapter.renderAt() must be implemented");
    }
    destroy() {}
  }

  /**
   * Active SVG Puppet Rig Driver.
   */
  class SvgRigAdapter extends MascotAdapter {
    constructor(options = {}) {
      super(options);
      this.driver = "svg";
      this.rig = null;
    }

    mount(svgGroupContainer) {
      this.rig = new global.SvgMascotRig(svgGroupContainer, {
        id: this.id,
        skin: this.skin,
      });
      return this;
    }

    setSkin(skinId) {
      this.skin = skinId;
      if (this.rig) this.rig.setSkin(skinId);
    }

    renderAt(t, state, lipSync) {
      if (!this.rig) return;
      this.rig.renderAt(t, state, lipSync);
    }

    destroy() {
      if (this.rig) this.rig.destroy();
      this.rig = null;
    }
  }

  /**
   * Drop-in Rive (.riv) Adapter Stub for future skeletal mesh rigs.
   * Accepts the EXACT same declarative state & lipSync contract as SvgRigAdapter.
   *
   * Expected Rive State Machine ("MascotSM") inputs when plugging in a .riv file:
   *   - Number:  poseIndex (0..7), emotionIndex (0..7), visemeIndex (0..5),
   *              mouthOpen (0..1), lookX (-1..1), lookY (-1..1), actionIndex (0..2)
   *   - Trigger: fxSweat, fxQuestion, fxExclaim, fxSparkle
   */
  class RiveAdapter extends MascotAdapter {
    constructor(options = {}) {
      super(options);
      this.driver = "rive";
      this.rivUrl = options.rivUrl || null;
      this.stateMachineName = options.stateMachineName || "MascotSM";
      this._riveInstance = null;
      this._lastT = 0;
    }

    mount(canvasContainer) {
      this.container = canvasContainer;
      if (typeof global.rive === "undefined" || !this.rivUrl) {
        console.warn("[RiveAdapter] @rive-app/canvas not loaded or rivUrl missing; falling back to no-op until .riv asset is provided.");
        return this;
      }
      // Deterministic manual frame stepping (`autoplay: false` + `advance(dt)`) for Playwright 30fps sync
      this._riveInstance = new global.rive.Rive({
        src: this.rivUrl,
        canvas: canvasContainer,
        stateMachines: this.stateMachineName,
        autoplay: false,
      });
      return this;
    }

    setSkin(skinId) {
      this.skin = skinId;
    }

    renderAt(t, state, lipSync) {
      if (!this._riveInstance) return;
      const inputs = this._riveInstance.stateMachineInputs(this.stateMachineName) || [];
      const poses = global.MascotPoses.listPoses();
      const emotions = global.MascotPoses.listEmotions();
      const visemes = global.MascotLipSync.VISEME_LIST;

      const byName = {};
      for (const inp of inputs) byName[inp.name] = inp;
      if (byName.poseIndex) byName.poseIndex.value = Math.max(0, poses.indexOf(state.pose));
      if (byName.emotionIndex) byName.emotionIndex.value = Math.max(0, emotions.indexOf(state.emotion));
      if (byName.visemeIndex) byName.visemeIndex.value = Math.max(0, visemes.indexOf(lipSync.viseme));
      if (byName.mouthOpen) byName.mouthOpen.value = lipSync.open || 0;
      if (byName.lookX) byName.lookX.value = state.lookX ?? 0;
      if (byName.lookY) byName.lookY.value = state.lookY ?? 0;

      const dt = Math.max(0, t - this._lastT);
      this._lastT = t;
      if (typeof this._riveInstance.advance === "function") {
        this._riveInstance.advance(dt);
      }
    }

    destroy() {
      if (this._riveInstance && typeof this._riveInstance.cleanup === "function") {
        this._riveInstance.cleanup();
      }
      this._riveInstance = null;
    }
  }

  /**
   * Declarative Scene Stage Orchestrator.
   * Evaluates `scene.actors[]` cues (triggered by `at_frac` or `at_keyword`),
   * smoothly cross-blends poses over 0.28s, and drives lip-sync automatically.
   */
  class MascotStage {
    constructor(svgLayerEl, options = {}) {
      this.layer = svgLayerEl;
      this.defaultDriver = options.driver || "svg";
      this.actors = new Map();
    }

    _getOrCreateActor(actorDef) {
      const key = `${actorDef.id || "host"}::${actorDef.skin || "brand_mascot"}::${actorDef.driver || this.defaultDriver}`;
      let entry = this.actors.get(key);
      if (!entry) {
        const driver = actorDef.driver || this.defaultDriver;
        const adapter =
          driver === "rive"
            ? new RiveAdapter(actorDef)
            : new SvgRigAdapter(actorDef);
        adapter.mount(this.layer);
        entry = { adapter, key };
        this.actors.set(key, entry);
      }
      return entry.adapter;
    }

    _resolveCueTime(cue, scene) {
      const start = scene.start || 0;
      const dur = Math.max(0.01, (scene.end || start + 5) - start);
      if (cue.at_keyword && scene.keyword_times && scene.keyword_times[cue.at_keyword] !== undefined) {
        const entry = scene.keyword_times[cue.at_keyword];
        return typeof entry === "number" ? entry : (entry.time ?? start);
      }
      if (cue.at_sec !== undefined) return start + cue.at_sec;
      return start + clamp(cue.at_frac ?? 0, 0, 1) * dur;
    }

    /**
     * Evaluate declarative actor state at absolute video time `t`.
     */
    evaluateActorCueState(actorDef, scene, t) {
      const cues = (actorDef.cues && actorDef.cues.length > 0)
        ? actorDef.cues
        : [{ at_frac: 0, pose: actorDef.pose || "idle_talk", emotion: actorDef.emotion || "neutral", speak: actorDef.speak ?? true }];

      const timed = cues
        .map((c) => ({ cue: c, time: this._resolveCueTime(c, scene) }))
        .sort((a, b) => a.time - b.time);

      let activeIdx = 0;
      for (let i = 0; i < timed.length; i++) {
        if (t >= timed[i].time) activeIdx = i;
      }

      const curr = timed[activeIdx];
      const prev = activeIdx > 0 ? timed[activeIdx - 1] : curr;

      // Smooth 0.28s pose transition between consecutive cues
      const transDur = 0.28;
      const u = prev === curr ? 1 : power4Out((t - curr.time) / transDur);
      const poseA = global.MascotPoses.getPose(prev.cue.pose || actorDef.pose || "idle_talk");
      const poseB = global.MascotPoses.getPose(curr.cue.pose || actorDef.pose || "idle_talk");
      const blendedPose = u >= 0.999 ? poseB : global.MascotPoses.blendPose(poseA, poseB, u);

      const x = curr.cue.x !== undefined ? curr.cue.x : (actorDef.x ?? 540);
      const y = curr.cue.y !== undefined ? curr.cue.y : (actorDef.y ?? 1260);
      const scale = curr.cue.scale !== undefined ? curr.cue.scale : (actorDef.scale ?? 1.0);
      const flipX = curr.cue.flipX !== undefined ? curr.cue.flipX : !!actorDef.flipX;
      const look = resolveLook(curr.cue.lookAt ?? actorDef.lookAt);

      return {
        x,
        y,
        scale,
        flipX,
        pose: curr.cue.pose || actorDef.pose || "idle_talk",
        poseObj: blendedPose,
        emotion: curr.cue.emotion || actorDef.emotion || "neutral",
        action: curr.cue.action || actorDef.action || "none",
        fx: curr.cue.fx !== undefined ? curr.cue.fx : actorDef.fx,
        speak: curr.cue.speak !== undefined ? curr.cue.speak : (actorDef.speak ?? true),
        ...look,
      };
    }

    /**
     * Render all actors declared on `scene.actors[]` at time `t`, hiding inactive ones cleanly.
     */
    renderSceneActors(timeline, scene, _sceneProgress, t) {
      const activeKeys = new Set();
      const actorDefs = (scene && Array.isArray(scene.actors)) ? scene.actors : [];

      for (const actorDef of actorDefs) {
        const adapter = this._getOrCreateActor(actorDef);
        const key = `${actorDef.id || "host"}::${actorDef.skin || "brand_mascot"}::${actorDef.driver || this.defaultDriver}`;
        activeKeys.add(key);

        if (adapter.rig && adapter.rig.root) {
          adapter.rig.root.style.display = "";
        }

        const state = this.evaluateActorCueState(actorDef, scene, t);
        const lipSync = global.MascotLipSync.evaluateAt(timeline, scene, t, state.speak);
        adapter.renderAt(t, state, lipSync);
      }

      // Hide actors belonging to other scenes
      for (const [k, entry] of this.actors.entries()) {
        if (!activeKeys.has(k) && entry.adapter.rig && entry.adapter.rig.root) {
          entry.adapter.rig.root.style.display = "none";
        }
      }
    }

    clear() {
      for (const entry of this.actors.values()) entry.adapter.destroy();
      this.actors.clear();
    }
  }

  global.MascotAdapter = MascotAdapter;
  global.SvgRigAdapter = SvgRigAdapter;
  global.RiveAdapter = RiveAdapter;
  global.MascotStage = MascotStage;
})(typeof window !== "undefined" ? window : globalThis);
