#!/usr/bin/env python3
"""
Builds a 100% self-contained single-file bundle of the V2 Cutout Puppet Rig
(inlining compact 190px WebP Data URIs + JS runtime) for:
  1. `mascot/rig_studio_standalone.html` (double-click offline local studio)
  2. Optional target preview HTML containing `/*__MASCOT_ENGINE_BUNDLE__*/`
Also generates `mascot/qa_output/qa_concept_vs_rig.png` side-by-side comparison.
"""

import base64
import io
import json
import shutil
import sys
from pathlib import Path
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

MASCOT_DIR = Path(__file__).resolve().parent
SPRITES_DIR = MASCOT_DIR / "sprites"


def build_data_uri_map(max_dim: int = 190, quality: int = 82) -> dict[str, str]:
    uri_map: dict[str, str] = {}
    for fpath in sorted(SPRITES_DIR.rglob("*.webp")):
        rel = fpath.relative_to(MASCOT_DIR).as_posix()
        im = Image.open(fpath).convert("RGBA")
        if max(im.size) > max_dim:
            im.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, format="WEBP", quality=quality, method=6)
        b64 = base64.b64encode(buf.getvalue()).decode("ascii")
        uri_map[rel] = f"data:image/webp;base64,{b64}"
    return uri_map


def build_engine_js_bundle(max_dim: int = 190, quality: int = 82) -> str:
    uri_map = build_data_uri_map(max_dim=max_dim, quality=quality)
    parts = [
        f"window.MascotSpriteDataUris = {json.dumps(uri_map, separators=(',', ':'))};",
    ]
    for fname in ["sprites_manifest.js", "skins.js", "poses.js", "lipsync.js", "svg_rig.js", "mascot_adapter.js"]:
        parts.append((MASCOT_DIR / fname).read_text(encoding="utf-8"))
    return "\n\n".join(parts)


def find_chrome() -> str | None:
    for cand in ["/usr/bin/google-chrome-stable", "/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser"]:
        if Path(cand).exists():
            return cand
    return shutil.which("google-chrome-stable") or shutil.which("google-chrome") or shutil.which("chromium")


def build_concept_vs_rig_comparison(out_path: Path) -> None:
    """Render side-by-side comparison: Original AI Concept 3 vs Live Rigged V2 Cutout Puppet."""
    concept = Image.open(MASCOT_DIR / "concept_art/brand_mascot_concept.jpg").convert("RGB")
    qa2 = Image.open(MASCOT_DIR / "qa_output/qa_poses_actions.png").convert("RGB")
    qa1 = Image.open(MASCOT_DIR / "qa_output/qa_emotions_skins_lipsync.png").convert("RGB")

    # Render a fresh crisp 480x620 PNG of the live rigged Brand Mascot in Concept 3 thumbs-up pose!
    harness = MASCOT_DIR / "_cmp_harness.html"
    harness.write_text(
        """<!DOCTYPE html><html><body style="margin:0;background:#FFFBF2">
        <svg viewBox="-210 -480 420 525" width="480" height="600" xmlns="http://www.w3.org/2000/svg">
          <g id="layer"></g>
        </svg>
        <script src="sprites_manifest.js"></script>
        <script src="skins.js"></script>
        <script src="poses.js"></script>
        <script src="lipsync.js"></script>
        <script src="svg_rig.js"></script>
        <script>
          const r = new SvgMascotRig(document.getElementById("layer"), { skin: "brand_mascot" });
          r.renderAt(0.35, { x:0, y:0, scale:1, pose:"thumbs_up", emotion:"excited", fx:"none" }, { speaking:false, viseme:"closed", open:0 });
        </script></body></html>""",
        encoding="utf-8",
    )
    rig_shot = MASCOT_DIR / "qa_output/_rig_thumbs.png"
    launch_kwargs = {"headless": True, "args": ["--no-sandbox", "--disable-setuid-sandbox", "--disable-dev-shm-usage"]}
    exe = find_chrome()
    if exe:
        launch_kwargs["executable_path"] = exe
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(**launch_kwargs)
            pg = b.new_page(viewport={"width": 480, "height": 600}, device_scale_factor=1)
            pg.goto(harness.as_uri(), wait_until="load")
            pg.wait_for_timeout(350)
            pg.screenshot(path=str(rig_shot))
            b.close()
    finally:
        harness.unlink(missing_ok=True)

    cw, ch = concept.size
    concept_left = concept.crop((int(cw * 0.04), int(ch * 0.04), int(cw * 0.44), int(ch * 0.96)))
    concept_left = concept_left.resize((480, 600), Image.Resampling.LANCZOS)
    rig_im = Image.open(rig_shot).convert("RGB")
    rig_shot.unlink(missing_ok=True)

    canvas = Image.new("RGB", (1020, 690), (24, 28, 38))
    draw = ImageDraw.Draw(canvas)
    canvas.paste(concept_left, (20, 68))
    canvas.paste(rig_im, (520, 68))
    draw.text((130, 26), "ORIGINAL AI CONCEPT 3 (STATIC ART)", fill=(255, 224, 130))
    draw.text((595, 26), "BRAND MASCOT RIG V2 (14-JOINT LIVE PUPPET)", fill=(120, 232, 168))
    canvas.save(out_path)
    print(f"[CMP] Saved side-by-side comparison to {out_path}")


def main() -> None:
    bundle = build_engine_js_bundle(max_dim=195, quality=82)

    # 1. Inject into target inline artifact HTML if passed as CLI arg
    if len(sys.argv) >= 2:
        target = Path(sys.argv[1])
        html = target.read_text(encoding="utf-8")
        if "/*__MASCOT_ENGINE_BUNDLE__*/" in html:
            target.write_text(html.replace("/*__MASCOT_ENGINE_BUNDLE__*/", bundle), encoding="utf-8")
            print(f"[BUNDLE] Embedded self-contained V2 rig into {target} ({target.stat().st_size / 1024:.1f} KB)")

    # 2. Build side-by-side comparison PNG
    build_concept_vs_rig_comparison(MASCOT_DIR / "qa_output" / "qa_concept_vs_rig.png")


if __name__ == "__main__":
    main()
