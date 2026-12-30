#!/usr/bin/env python3
"""
Automated Visual QA Contact Sheet Generator for the Brand Mascot Rig.
Renders 2 high-resolution PNG contact sheets directly via Playwright Headless Chromium:
  1. qa_emotions_skins_lipsync.png:
       - All 8 Emotions (tight portrait framing on Brand Mascot)
       - All 3 Skins (full-body side-by-side: brand_mascot, neighbor_uncle, expert_doc)
       - All 6 Lip-Sync Visemes (closed, mm, aa, oo, ee, smile_open)
  2. qa_poses_actions.png:
       - All 8 Full-Body Poses + 2 Procedural Actions (walk_in, celebrate_jump)

Usage:
  python3 mascot/qa_contact_sheet.py [output_dir]
"""

import shutil
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright


def find_chrome() -> str | None:
    for cand in [
        "/usr/bin/google-chrome-stable",
        "/usr/bin/google-chrome",
        "/usr/bin/chromium",
        "/usr/bin/chromium-browser",
    ]:
        if Path(cand).exists():
            return cand
    return shutil.which("google-chrome-stable") or shutil.which("google-chrome") or shutil.which("chromium")


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8" />
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    background: #1B1F2A;
    color: #F4F6FA;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    padding: 24px;
    width: 1600px;
  }
  h1 { font-size: 26px; font-weight: 800; margin-bottom: 6px; color: #FFE082; }
  .sub { font-size: 14px; color: #A8B3C7; margin-bottom: 20px; }
  .section-title {
    font-size: 16px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.08em;
    color: #F6B73C; margin: 18px 0 10px 0;
  }
  .grid { display: grid; gap: 14px; }
  .grid-4 { grid-template-columns: repeat(4, 1fr); }
  .grid-5 { grid-template-columns: repeat(5, 1fr); }
  .grid-6 { grid-template-columns: repeat(6, 1fr); }
  .grid-3 { grid-template-columns: repeat(3, 1fr); }
  .card {
    background: radial-gradient(circle at 50% 35%, #FFFDF8 0%, #F6EDE0 100%);
    border-radius: 16px;
    border: 2.5px solid rgba(255, 255, 255, 0.16);
    overflow: hidden;
    display: flex;
    flex-direction: column;
  }
  .card svg { width: 100%; display: block; }
  .card .cap {
    background: #11151E;
    color: #F4F6FA;
    padding: 8px 12px;
    font-size: 14px;
    font-weight: 700;
    text-align: center;
    border-top: 1px solid rgba(255, 255, 255, 0.1);
  }
  .card .cap span { color: #F6B73C; font-weight: 600; font-size: 12px; display: block; margin-top: 2px; }
</style>
</head>
<body>
  <h1 id="sheet-title"></h1>
  <div id="sheet-sub" class="sub"></div>
  <div id="root"></div>

  <script src="sprites_manifest.js"></script>
  <script src="skins.js"></script>
  <script src="poses.js"></script>
  <script src="lipsync.js"></script>
  <script src="svg_rig.js"></script>
  <script src="mascot_adapter.js"></script>
  <script>
    const SVG_NS = "http://www.w3.org/2000/svg";
    function addCard(gridEl, title, subtitle, viewBox, renderFn) {
      const card = document.createElement("div");
      card.className = "card";
      const svg = document.createElementNS(SVG_NS, "svg");
      svg.setAttribute("viewBox", viewBox);
      const g = document.createElementNS(SVG_NS, "g");
      svg.appendChild(g);
      card.appendChild(svg);
      const cap = document.createElement("div");
      cap.className = "cap";
      cap.innerHTML = `${title}${subtitle ? `<span>${subtitle}</span>` : ""}`;
      card.appendChild(cap);
      gridEl.appendChild(card);
      renderFn(g);
    }

    window.renderSheet = function (sheetType) {
      const root = document.getElementById("root");
      root.innerHTML = "";

      if (sheetType === "emotions_skins") {
        document.getElementById("sheet-title").textContent = "QA Sheet 1 — 8 Emotions · 3 Skins · 6 Lip-Sync Visemes";
        document.getElementById("sheet-sub").textContent = "Brand Mascot Rig V3 (Studio Whole-Arm Cutout Puppet · 100% Concept 3)";

        // Section 1: 8 Emotions (tight head+shoulders portrait)
        const t1 = document.createElement("div");
        t1.className = "section-title";
        t1.textContent = "1. 8 Biểu cảm + Comic FX (Brand Mascot)";
        root.appendChild(t1);
        const g1 = document.createElement("div");
        g1.className = "grid grid-4";
        root.appendChild(g1);

        for (const [emoId, emoObj] of Object.entries(MascotPoses.EMOTIONS)) {
          addCard(g1, emoId, emoObj.label, "-175 -485 350 285", (layer) => {
            const rig = new SvgMascotRig(layer, { id: `emo_${emoId}`, skin: "brand_mascot" });
            rig.renderAt(0.42, { x: 0, y: 0, scale: 1.0, pose: "idle_talk", emotion: emoId }, { speaking: false, viseme: "closed", open: 0 });
          });
        }

        // Section 2: 3 Skins full-body
        const t2 = document.createElement("div");
        t2.className = "section-title";
        t2.textContent = "2. 3 Skin dùng chung 1 bộ xương Rig (Full-Body)";
        root.appendChild(t2);
        const g2 = document.createElement("div");
        g2.className = "grid grid-3";
        root.appendChild(g2);

        const skinDemos = [
          { skin: "brand_mascot", pose: "thumbs_up", emotion: "happy" },
          { skin: "neighbor_uncle", pose: "explain_open", emotion: "proud" },
          { skin: "expert_doc", pose: "point_up", emotion: "curious" },
        ];
        for (const sd of skinDemos) {
          const sk = MascotSkins.get(sd.skin);
          addCard(g2, sk.id, sk.displayName, "-225 -485 450 515", (layer) => {
            const rig = new SvgMascotRig(layer, { id: `sk_${sd.skin}`, skin: sd.skin });
            rig.renderAt(0.35, { x: 0, y: 0, scale: 1.0, pose: sd.pose, emotion: sd.emotion }, { speaking: false, viseme: "closed", open: 0 });
          });
        }

        // Section 3: 6 Lip-Sync Visemes
        const t3 = document.createElement("div");
        t3.className = "section-title";
        t3.textContent = "3. 6 Khẩu hình Lip-Sync tiếng Việt (Hybrid RMS + Vowel Visemes)";
        root.appendChild(t3);
        const g3 = document.createElement("div");
        g3.className = "grid grid-6";
        root.appendChild(g3);

        for (const vis of MascotLipSync.VISEME_LIST) {
          addCard(g3, vis, vis === "closed" ? "im lặng" : "đang nói", "-140 -450 280 225", (layer) => {
            const rig = new SvgMascotRig(layer, { id: `vis_${vis}`, skin: "brand_mascot" });
            rig.renderAt(0.25, { x: 0, y: 0, scale: 1.0, pose: "idle_talk", emotion: "neutral", fx: "none" }, { speaking: vis !== "closed", viseme: vis, open: 0.88 });
          });
        }
      } else {
        document.getElementById("sheet-title").textContent = "QA Sheet 2 — 8 Full-Body Poses & 2 Procedural Actions";
        document.getElementById("sheet-sub").textContent = "Kiểm tra khớp vai, khuỷu tay, bàn tay, đầu gối, bàn chân & trạng thái chuyển động";

        const t1 = document.createElement("div");
        t1.className = "section-title";
        t1.textContent = "1. 8 Tư thế chuẩn (Poses)";
        root.appendChild(t1);
        const g1 = document.createElement("div");
        g1.className = "grid grid-4";
        root.appendChild(g1);

        const poseEmoMap = {
          idle_talk: "neutral",
          explain_open: "happy",
          point_up: "excited",
          point_side: "curious",
          thinking_chin: "thinking",
          shocked_hands_up: "shocked",
          thumbs_up: "proud",
          hold_prop: "happy",
        };
        for (const [poseId, poseObj] of Object.entries(MascotPoses.POSES)) {
          addCard(g1, poseId, poseObj.label, "-215 -470 430 500", (layer) => {
            const rig = new SvgMascotRig(layer, { id: `p_${poseId}`, skin: "brand_mascot" });
            rig.renderAt(0.4, { x: 0, y: 0, scale: 1.0, pose: poseId, emotion: poseEmoMap[poseId] || "neutral" }, { speaking: false, viseme: "closed", open: 0 });
          });
        }

        const t2 = document.createElement("div");
        t2.className = "section-title";
        t2.textContent = "2. 2 Hành động chuyển động (Walk Cycle & Celebrate Jump)";
        root.appendChild(t2);
        const g2 = document.createElement("div");
        g2.className = "grid grid-4";
        root.appendChild(g2);

        const actionFrames = [
          { action: "walk_in", t: 0.2, title: "walk_in (t=0.20s)", sub: "Nhịp bước chân trái" },
          { action: "walk_in", t: 0.6, title: "walk_in (t=0.60s)", sub: "Nhịp bước chân phải" },
          { action: "celebrate_jump", t: 0.05, title: "celebrate_jump (crouch)", sub: "Nén lấy đà (squash)" },
          { action: "celebrate_jump", t: 0.29, title: "celebrate_jump (apex)", sub: "Bật nhảy đỉnh (stretch)" },
        ];
        for (const af of actionFrames) {
          addCard(g2, af.title, af.sub, "-215 -510 430 540", (layer) => {
            const rig = new SvgMascotRig(layer, { id: `act_${af.title}`, skin: "brand_mascot" });
            rig.renderAt(af.t, { x: 0, y: 0, scale: 1.0, pose: "idle_talk", emotion: "excited", action: af.action }, { speaking: false, viseme: "closed", open: 0 });
          });
        }
      }
    };
  </script>
</body>
</html>
"""


def main() -> None:
    mascot_dir = Path(__file__).resolve().parent
    out_dir = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else mascot_dir / "qa_output"
    out_dir.mkdir(parents=True, exist_ok=True)

    harness_html = mascot_dir / "_qa_harness.html"
    harness_html.write_text(HTML_TEMPLATE, encoding="utf-8")

    launch_kwargs = {
        "headless": True,
        "args": ["--no-sandbox", "--disable-setuid-sandbox", "--disable-dev-shm-usage"],
    }
    exe = find_chrome()
    if exe:
        launch_kwargs["executable_path"] = exe

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(**launch_kwargs)
            page = browser.new_page(viewport={"width": 1600, "height": 1200}, device_scale_factor=1)
            page.goto(harness_html.as_uri(), wait_until="load")

            for sheet_key, fname in [
                ("emotions_skins", "qa_emotions_skins_lipsync.png"),
                ("poses_actions", "qa_poses_actions.png"),
            ]:
                page.evaluate("(k) => window.renderSheet(k)", sheet_key)
                page.wait_for_timeout(450)
                out_path = out_dir / fname
                page.screenshot(path=str(out_path), full_page=True)
                print(f"[QA] Saved {out_path}")

            browser.close()
    finally:
        harness_html.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
