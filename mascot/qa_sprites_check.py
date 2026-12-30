#!/usr/bin/env python3
"""
Quick visual audit sheet showing every extracted transparent WebP sprite over a checkerboard/dark
backdrop so we can verify ZERO white halo fringes, ZERO cut gaps, and clean alpha edges.
"""

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw

MASCOT_DIR = Path(__file__).resolve().parent
SPRITES_DIR = MASCOT_DIR / "sprites"
OUT_PATH = MASCOT_DIR / "qa_output" / "qa_raw_sprites_alpha.png"


def make_checker(w: int, h: int, cell: int = 16) -> Image.Image:
    im = Image.new("RGBA", (w, h))
    draw = ImageDraw.Draw(im)
    c1, c2 = (58, 64, 78, 255), (44, 49, 60, 255)
    for y in range(0, h, cell):
        for x in range(0, w, cell):
            col = c1 if ((x // cell) + (y // cell)) % 2 == 0 else c2
            draw.rectangle([x, y, x + cell - 1, y + cell - 1], fill=col)
    return im


def main() -> None:
    files = sorted(SPRITES_DIR.rglob("*.webp"))
    if not files:
        print("No sprites found yet.")
        return
    cols = 6
    cell_w, cell_h = 220, 240
    rows = math.ceil(len(files) / cols)
    sheet = make_checker(cols * cell_w, rows * cell_h)
    draw = ImageDraw.Draw(sheet)

    for idx, fpath in enumerate(files):
        r, c = divmod(idx, cols)
        x0, y0 = c * cell_w, r * cell_h
        im = Image.open(fpath).convert("RGBA")
        im.thumbnail((cell_w - 20, cell_h - 40), Image.Resampling.LANCZOS)
        ox = x0 + (cell_w - im.width) // 2
        oy = y0 + (cell_h - 28 - im.height) // 2
        sheet.alpha_composite(im, (ox, oy))
        label = f"{fpath.parent.name}/{fpath.stem} ({im.width}x{im.height})"
        draw.rectangle([x0, y0 + cell_h - 24, x0 + cell_w - 1, y0 + cell_h - 1], fill=(17, 21, 30, 235))
        draw.text((x0 + 6, y0 + cell_h - 19), label[:30], fill=(246, 183, 60, 255))

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    sheet.convert("RGB").save(OUT_PATH)
    print(f"[SPRITES-QA] Saved {OUT_PATH} ({len(files)} sprites)")


if __name__ == "__main__":
    main()
