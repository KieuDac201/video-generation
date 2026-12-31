# Visual Craft & Dynamic Camera Guide for 2D TikTok Explainers

Use this guide when authoring `renderer/index.html`, `renderer/svg_assets.js`, and `renderer/engine.js` so every generated video looks studio-crafted rather than bare geometric clip-art.

---

## 1. Anti-Primitive SVG Art Direction (6-Layer Studio Illustration Craft)

Viewers immediately notice when vector art is too simple (plain ovals, uniform heavy black strokes, flat fills, empty backgrounds). Apply **all six layers** to every hero object and scene, importing the reusable filters from `assets/svg_fx_defs.xml`:

1. **Authentic Sculpted Silhouette:** Use scalloped/serrated edges (leaves, gears, bites), gently cupped or notched curves (petals, hands, collars), and tapered organic cubic Beziers (roots, vines, hair tufts, cables, streams). Never fake a bite or cutout with a flat colored circle pasted over a patterned background — carve the cutout directly into the SVG path outline.
2. **Variable-Weight & Tinted Inner Linework:**
   - Keep outer silhouette contours crisp in dark ink `#1D1B1A` (`stroke-width: 4.5–5.5px`, `stroke-linecap="round"`, `stroke-linejoin="round"`).
   - For **inner micro-details** (hair strands, fabric folds, wood grain, leaf veins, tile grout, eye creases), use thinner **`1.8–2.5px` colored/tinted strokes** (a darker shade of the surface hue, e.g., `#7A4B2A` on warm wood, `#0F6E6A` on teal cloth) instead of heavy black ink everywhere — this instantly elevates art from clip-art to studio animation.
3. **3-Tone Cel Shading + Rim Lighting:**
   - Every hero character and prop gets: (a) a multi-stop linear/radial base gradient, (b) a shaded crescent or split-half core shadow (`opacity: 0.22–0.35`), (c) a crisp **sun-facing rim light** (`stroke="#FFF9E6" stroke-width="3" opacity="0.75"` along the lit edge), and (d) glossy specular teardrops on glass, eyes, metal, or water.
   - Add a slightly darker **back depth layer** behind hero clusters (back foliage behind front foliage, distant hazy hills behind foreground trees).
4. **Rich Character Anatomy & Micro-Details:**
   - **Characters:** Layered hair with highlight sheen bands & stray tufts, ear/nose curves, soft radial blush (`url(#cheek-blush)` instead of hard pink dots), collar/sleeve folds, articulated thumb + fingers on gesturing hands, grounded contact shadows + ambient occlusion under feet.
   - **Cutaway Cross-Sections & Networks:** 3–4 organic wavy strata bands, mineral pebbles, sloped sandy shorelines (never vertical walls between water and land), meandering rivers with curved water ripples, and 3-tier root/vein networks (primary trunks + lateral branches + wispy tertiary strands).
   - **Environmental Storytelling Micro-Props:** Never leave background walls or counters bare — populate with subtle low-contrast props (framed wall art, potted herbs, tile grout lines, window mullions, floating dust motes in sunbeams, floor reflections).
5. **Studio Lighting, Soft Shadows, Glow & Depth-of-Field (`assets/svg_fx_defs.xml`):**
   - Apply `filter="url(#shadow-hero)"` to foreground characters/hero props and `filter="url(#shadow-soft)"` to midground cards/shelves.
   - Apply `filter="url(#glow-soft)"` / `filter="url(#glow-strong)"` to flames, sun halos, optical focal hits, magnetic field loops, and sparkles.
   - Apply `filter="url(#bg-dof-blur)"` to distant backgrounds during tight macro or character close-ups for cinematic depth of field.
   - Overlay a subtle deterministic paper/film grain rect (`filter="url(#storybook-grain)" opacity="0.045"`) across the stage to eliminate flat plastic fills and prevent H.264 color banding.
6. **Atmospheric World & Overdraw Margin:**
   - Give backgrounds layered depth: multi-stop sky/radial glow, diagonal soft sunbeams (`15–25%` opacity), multi-depth clouds with shaded undersides, skyline/mountain silhouettes, gliding birds or sea life.
   - **CRITICAL OVERDRAW RULE:** Because the virtual camera zooms out to `0.88x`, pans horizontally/vertically, and tilts `±1.8°`, always draw background sky, walls, railings, and floors across **`x = -500..1600`, `y = -500..2400`** so blank canvas borders NEVER appear during camera movement.

---

## 2. Phone-First Visual Excellence & Signature Explainer Patterns

Design every frame primarily for a vertical mobile screen:
- **Single clear focal point per frame** with unmistakable visual hierarchy, strong contrast, crisp legible text, and zero distracting decorative clutter.
- **Purposeful motion only:** Camera moves and animations must clarify narration, knowledge, or emotion—never shake or zoom mechanically on a fixed timer.
- **Mascot Optionality:** Show Brand Mascot Rig V3 when it adds storytelling, reaction, or warmth. Allow the mascot to **exit frame** during dense Visual Aha Moment diagrams, and omit it completely whenever `mascot_enabled: false` (e.g., user requests no mascot).
- **Three Mandatory Visual Tests:** (1) *First Frame Test* (`0.05s` stops scroll), (2) *Mute Test* (main progression & Visual Aha Moment clear with zero sound), (3) *Phone Test* (crisp on `kf_phone_sheet.png`).

Combine these four proven retention devices flexibly according to episode length:
- **Persistent Anchor World + Cutaway:** Keep one recognizable hero environment (e.g., balcony pot cutaway, ocean-to-mountain cross-section, desk/device cutaway) so viewers stay spatially anchored between tips. Keep hero clouds/subjects below `y = 560` whenever top `step_badge` (`y = 215`) or `cta_card` (`top: 525px`) is visible.
- **Animated Micro-Guides:** Use scrolling dashed lines/ellipses (`stroke-dasharray="18 14"` with `stroke-dashoffset = -(t * 50) % 32`) backed by a subtle dark-ink stroke (`#1D1B1A`) so cycle arrows pop clearly against any sky color, paired with crisp white pill callouts (`2–4 words`) and green check / red cross badges.
- **Circular Macro Callouts (`r = 345–378`, centered at `x=540, y=745`):** Dim the world slightly (`rgba(24,34,48,0.34)`), pop a framed circular lens over the upper-middle canvas to show close-up science (e.g., smiling seeds, brush sweeping pollen, chemical/mechanical reaction, progressive color change), and pair with live infographic gauges (animated thermometer, droplet counter badge).
- **Framed Pop-Up Inset Cards (`y = 275..805`, double white `14px` + dark ink `6px` border, `rx = 34`):** Use for vivid contrasts (comic sunburst card for a common mistake; atmospheric night/environment card with animated gauge/thermometer for environmental factors).

---

## 3. Dynamic Virtual Camera Choreography (Never Hold a Static Shot!)

Every scene MUST drive `#camera-world` through `CameraKit.evalCamera(keyframes, sp, t)` with continuous zoom, pan, and gentle breathing drift:

| Scene Archetype | Recommended Camera Trajectory (`s` = zoom, `x, y` = focus, `r` = tilt deg) |
|---|---|
| **Hook (Result vs. Problem)** | Start tight macro `1.55x` panning across the hero payoff → pull wide `0.94x` → dramatic punch-zoom `1.34x` with `-1.6°` tilt on the failure/twist. |
| **Precision Alignment / Mechanics** | Medium `1.02x` → deep zoom `1.66x` right onto the critical alignment line → pan up `1.50x` to follow tool action (scissors/hand) → tilt down `1.48x` tracking underground/internal growth. |
| **Side Branch / Pruning / Filtering** | Establish `0.98x` → pan right & zoom in `1.56x` onto the target branch/item → pull back `1.06x` showing the restored healthy subject. |
| **Before/After Transformation** | Tight pan across overcrowded/broken state `1.50x` → pull back `1.06x` as fix is applied → punch back in `1.44x` as blooms/results pop open. |
| **Macro & Pop-Up Beats** | Gently drift the background world (`1.00x → 1.24x`) AND apply internal smooth zoom (`0.94x → 1.15x`) + subtle focus pan inside the macro lens or pop-up card itself. |
| **Dual-Object / Comparison** | Start tight on object A (`1.26x`) → track smoothly across to object B (`1.14x`) → zoom into object B's key detail (`1.44x`) → pull wide (`0.92x`) framing both side-by-side. |
| **Payoff & Loop CTA** | Start wide sunlit reveal (`0.88x`, `-0.9°`) → smooth heroic push-in (`1.15x`, `0°`) framing the full thriving result cleanly below the upper CTA card. |

### Pure Determinism Rule
Never use CSS `@keyframes`, `requestAnimationFrame`, `Date.now()`, or unseeded `Math.random()` for scene animation. Compute **100% of visual state purely from `t` (seconds)** inside `window.renderAt(t)` so multi-process parallel Chromium rendering produces frame-perfect, byte-identical 30fps video synced to the millisecond with audio.

---

## 4. Motion Craft, Transitions & Anti-Banding Polish

1. **Ease by Role (Arrive Slow, Leave Clean):**
   - **Arrivals:** use long-tailed `CameraKit.expoOut` / `power4Out` or closed-form `CameraKit.spring(t, damping, omega)` (`0.7–0.85` crisp UI, `0.4–0.6` playful cartoon; only bounce position/scale, never opacity/color).
   - **Camera & Color Floods:** use `CameraKit.power2InOut`.
   - **Exits:** use `CameraKit.power3In` and make exits **40–50% shorter** than entrances.
   - **Overlap & Stagger:** start the next element when the previous is **30–50% done**; stagger word/list entrances by `60–120ms`.
   - **Dead-Still Landed Text:** once a title or callout pill lands, keep it **dead still** (no idle floating/breathing loops on UI text — let the world or camera carry motion).
2. **Transitions with a Cause & Directional Motion Blur:**
   - Prefer motivated transitions over uniform hard cuts: *Object becomes the world* (card/droplet expands past frame to reveal next scene), *Colour flood* (hero stays while background floods in `0.4s`), *Whip pan* with velocity-driven SVG blur (`CameraKit.evalCameraWithVelocity` + `CameraKit.applyMotionBlur(feGaussianBlurEl, cam.vx, cam.vy)`), or a 3-frame *Dip cut* (`40%` darken).
3. **Explainer Storytelling Devices:**
   - **One Diagram That Grows:** reveal each part when the voice names it rather than dumping the entire finished diagram at `t = 0`.
   - **Leader Lines:** anchor callout pills to moving focal parts with thin ink leader lines + endpoint dots when precision matters.
   - **Beat Grid:** align key pops/transitions to the BGM rhythm via `CameraKit.beatTime(idx, bpm, fps)` (index-based rounding prevents cumulative drift).
4. **H.264 Video Compression & Theme Discipline:**
   - Prefer **radial gradients** or solid fills + local glows over wide dark linear gradients to avoid H.264 color banding.
   - Keep atmospheric accents/rays at **`15–25%` opacity** minimum (`5%` vanishes after TikTok re-encoding) and declare palette/font tokens as CSS custom properties on `:root`.

---

## 5. Story-Driven 2D Characters & Callback Framing

To turn a dry how-to diagram into a high-retention TikTok story:
- **Expressive Minimalist 2D Characters:** Draw a clean, readable cartoon protagonist (and optional neighbor/foil character) with `#1D1B1A` ink outlines, clear silhouettes (hair, shirt/collar, hand gestures), and **expressive facial states** driven by scene progress (`shocked/sweating` in Act 1, `curious/taking notes` in Act 2, `proud/smiling` in Act 3).
- **Comic Emotion Cues:** Pair character reactions with instant visual shorthand — blue sweat drop, radial comic shock lines, thought/speech bubbles, rewind clock/calendar flashback ripple (`⏪ 60 ngày trước`), or sparkling eyes.
- **Visual Story Callback:** Mirror the framing of Scene 1 in the Final Scene with the roles/outcomes reversed (e.g., Scene 1: protagonist slumped beside bare tree peering at neighbor's blooming pot → Final Scene: neighbor peering over the same fence in shock at protagonist's radiant blooming tree).


