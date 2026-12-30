#!/usr/bin/env bash
# Install media dependencies (ffmpeg, edge-tts, numpy, scipy) and download offline Vietnamese-ready Google Fonts.
# Usage: bash scripts/setup_env.sh <project_dir>

set -euo pipefail

PROJECT_DIR="${1:-.}"
mkdir -p "$PROJECT_DIR"/{config,scripts,renderer/fonts,build,output}

if ! command -v ffmpeg >/dev/null 2>&1; then
  echo "[SETUP] Installing ffmpeg..."
  sudo apt-get update -qq
  sudo apt-get install -y -qq ffmpeg
fi

echo "[SETUP] Ensuring Python audio stack (edge-tts, numpy, scipy)..."
python3 -c "import edge_tts, numpy, scipy" 2>/dev/null || pip install --quiet edge-tts numpy scipy

echo "[SETUP] Downloading offline full-charset TTF fonts (Baloo 2 & Be Vietnam Pro)..."
python3 - "$PROJECT_DIR/renderer/fonts" <<'PY'
import re, sys, urllib.request
from pathlib import Path

fonts_dir = Path(sys.argv[1])
fonts_dir.mkdir(parents=True, exist_ok=True)
css_path = fonts_dir / "fonts.css"

if css_path.exists() and any(fonts_dir.glob("*.ttf")):
    print("[SETUP] Fonts already present, skipping download.")
    sys.exit(0)

# Plain Mozilla/5.0 User-Agent requests full-charset TTFs from Google Fonts (complete Vietnamese diacritics)
url = "https://fonts.googleapis.com/css2?family=Baloo+2:wght@700;800&family=Be+Vietnam+Pro:wght@600;700;800;900&display=swap"
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
css = urllib.request.urlopen(req, timeout=20).read().decode("utf-8")

local_css = []
for block in re.findall(r"@font-face\s*\{[^}]+\}", css):
    fam_m = re.search(r"font-family:\s*'([^']+)'", block)
    wt_m = re.search(r"font-weight:\s*(\d+)", block)
    src_m = re.search(r"url\((https://[^)]+)\)", block)
    if not (fam_m and wt_m and src_m):
        continue
    fam, wt, furl = fam_m.group(1), wt_m.group(1), src_m.group(1)
    ext = "ttf" if furl.endswith(".ttf") else "woff2"
    fname = f"{fam.lower().replace(' ', '_')}_{wt}.{ext}"
    fpath = fonts_dir / fname
    urllib.request.urlretrieve(furl, fpath)
    fmt = "truetype" if ext == "ttf" else "woff2"
    local_css.append(
        f"@font-face {{\n  font-family: '{fam}';\n  font-style: normal;\n  font-weight: {wt};\n  src: url('fonts/{fname}') format('{fmt}');\n}}"
    )
    print(f"[SETUP] Downloaded {fname} ({fpath.stat().st_size} bytes)")

css_path.write_text("\n\n".join(local_css) + "\n", encoding="utf-8")
PY

echo "[SETUP] Environment ready in $PROJECT_DIR"
