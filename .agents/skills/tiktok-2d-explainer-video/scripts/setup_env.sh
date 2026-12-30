#!/usr/bin/env bash
# Cross-platform environment bootstrap for TikTok 2D Explainer Video Pipeline (Linux & macOS).
# Installs FFmpeg, Python venv + pinned dependencies (edge-tts, numpy, scipy, playwright, Pillow),
# Chromium browser, offline Vietnamese-ready Google Fonts (fixed relative URLs), and runs preflight checks.
#
# Usage: bash scripts/setup_env.sh <project_dir> [--no-venv]

set -euo pipefail

PROJECT_DIR="${1:-.}"
USE_VENV=1
if [[ "${2:-}" == "--no-venv" ]]; then
  USE_VENV=0
fi

OS_NAME="$(uname -s)"
mkdir -p "$PROJECT_DIR"/{config,scripts,renderer/fonts,build,output,analytics}

# 1. Ensure FFmpeg & FFprobe (Linux apt-get / macOS Homebrew)
if ! command -v ffmpeg >/dev/null 2>&1 || ! command -v ffprobe >/dev/null 2>&1; then
  echo "[SETUP] Installing ffmpeg..."
  if [[ "$OS_NAME" == "Darwin" ]]; then
    if command -v brew >/dev/null 2>&1; then
      brew install ffmpeg
    else
      echo "[SETUP ERROR] Homebrew not found on macOS. Please install ffmpeg via 'brew install ffmpeg'." >&2
      exit 1
    fi
  elif command -v apt-get >/dev/null 2>&1; then
    sudo apt-get update -qq
    sudo apt-get install -y -qq ffmpeg
  else
    echo "[SETUP ERROR] Unsupported package manager. Please install ffmpeg manually." >&2
    exit 1
  fi
fi

# 2. Setup Python interpreter (project .venv by default unless --no-venv or already in a venv)
PY_BIN="python3"
if [[ "$USE_VENV" -eq 1 && -z "${VIRTUAL_ENV:-}" ]]; then
  VENV_DIR="$PROJECT_DIR/.venv"
  if [[ ! -d "$VENV_DIR" ]]; then
    echo "[SETUP] Creating Python virtual environment at $VENV_DIR..."
    python3 -m venv "$VENV_DIR"
  fi
  PY_BIN="$VENV_DIR/bin/python"
fi

echo "[SETUP] Ensuring Python media & browser stack (edge-tts, numpy, scipy, playwright, Pillow)..."
if ! "$PY_BIN" -c "import edge_tts, numpy, scipy, playwright, PIL" 2>/dev/null; then
  "$PY_BIN" -m pip install --quiet --upgrade pip
  "$PY_BIN" -m pip install --quiet \
    "edge-tts>=6.1.12,<8.0" \
    "numpy>=1.26,<3.0" \
    "scipy>=1.11,<2.0" \
    "playwright>=1.45,<2.0" \
    "Pillow>=10.0,<12.0"
fi

# 3. Ensure Chromium is available for Playwright rendering
HAS_SYSTEM_CHROME=0
for cand in \
  "/usr/bin/google-chrome-stable" \
  "/usr/bin/google-chrome" \
  "/usr/bin/chromium" \
  "/usr/bin/chromium-browser" \
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  "/Applications/Chromium.app/Contents/MacOS/Chromium"; do
  if [[ -x "$cand" ]]; then
    HAS_SYSTEM_CHROME=1
    break
  fi
done

if [[ "$HAS_SYSTEM_CHROME" -eq 0 ]]; then
  echo "[SETUP] Installing Playwright Chromium browser..."
  "$PY_BIN" -m playwright install chromium
fi

# 4. Download offline full-charset Vietnamese TTF fonts & fix relative CSS URLs (`./<file>`)
echo "[SETUP] Downloading offline full-charset TTF fonts (Baloo 2 & Be Vietnam Pro)..."
"$PY_BIN" - "$PROJECT_DIR/renderer/fonts" <<'PY'
import re
import sys
import urllib.request
from pathlib import Path

fonts_dir = Path(sys.argv[1])
fonts_dir.mkdir(parents=True, exist_ok=True)
css_path = fonts_dir / "fonts.css"

if css_path.exists() and any(fonts_dir.glob("*.ttf")):
    existing = css_path.read_text(encoding="utf-8")
    # Auto-heal legacy buggy path `url('fonts/...')` -> `url('./...')`
    if "url('fonts/" in existing or 'url("fonts/' in existing:
        fixed = existing.replace("url('fonts/", "url('./").replace('url("fonts/', 'url("./')
        css_path.write_text(fixed, encoding="utf-8")
        print("[SETUP] Fixed relative font paths in existing renderer/fonts/fonts.css -> './*.ttf'")
    else:
        print("[SETUP] Fonts already present and valid, skipping download.")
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
    # IMPORTANT: fonts.css lives inside renderer/fonts/, so relative URL MUST be './<fname>'
    local_css.append(
        f"@font-face {{\n  font-family: '{fam}';\n  font-style: normal;\n  font-weight: {wt};\n  src: url('./{fname}') format('{fmt}');\n}}"
    )
    print(f"[SETUP] Downloaded {fname} ({fpath.stat().st_size} bytes)")

if not local_css:
    raise RuntimeError("No @font-face rules were downloaded from Google Fonts!")

css_path.write_text("\n\n".join(local_css) + "\n", encoding="utf-8")
PY

# 5. Pre-flight verification (FFmpeg, FFprobe, Python deps, fonts.css relative paths)
echo "[SETUP] Running pre-flight checks..."
ffmpeg -version | head -n 1
ffprobe -version | head -n 1
"$PY_BIN" - "$PROJECT_DIR/renderer/fonts" <<'PY'
import sys
from pathlib import Path
import edge_tts, numpy, scipy, playwright, PIL

fonts_dir = Path(sys.argv[1])
css_text = (fonts_dir / "fonts.css").read_text(encoding="utf-8")
assert "url('./" in css_text and "url('fonts/" not in css_text, "fonts.css contains invalid relative font path!"
ttfs = list(fonts_dir.glob("*.ttf"))
assert len(ttfs) >= 2, f"Expected >=2 TTF fonts, found {len(ttfs)}"
print(f"[PREFLIGHT OK] Python stack ready, {len(ttfs)} offline TTF fonts verified in {fonts_dir}")
PY

echo "[SETUP] Environment ready in $PROJECT_DIR (Python: $PY_BIN)"
