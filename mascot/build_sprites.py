#!/usr/bin/env python3
"""
Studio V3 ("100% Concept-3 Fidelity") Cutout Puppet Sprite Builder.

Key V3 upgrades over V2:
  1. Whole-Arm Gesture Sprites (Shoulder Ball-Cap -> Sleeve -> Rolled Cuff -> Seamless Forearm -> Chibi Hand)
     for ALL 3 skins (`brand_mascot`, `neighbor_uncle`, `expert_doc`) — ZERO wrist cut seams, ZERO broken elbow cuffs,
     ZERO shoulder bumps, and 100% authentic Concept 3 chibi proportions.
  2. Direct Concept-3 Master Extraction: `arm_thumbs_up` and `arm_relaxed` are extracted directly from
     `brand_mascot_concept.jpg`, and `torso`, `pelvis`, `leg_L`, `leg_R`, `arm_explain_open` from the
     symmetrical `mascot_rig_apose.jpg` master.
  3. Parabolic Chin-Cut on ALL 19 Expression Heads across all 3 skins: removes only the redundant lower neck
     stub below the dark-brown chin jaw-line so every head pivots seamlessly over the torso's collar neck
     with ZERO double-neck outline ticks and ZERO collar gaps.
  4. Authentic AI-Painted Lip-Sync Viseme Sprites (`mouth_mm`, `mouth_aa`, `mouth_oo`, `mouth_ee`, `mouth_smile_open`)
     cropped with cosine-feathered skin blending directly from the aligned AI heads.
"""

import json
import math
from collections import deque
from pathlib import Path
from PIL import Image, ImageDraw

MASCOT_DIR = Path(__file__).resolve().parent
CONCEPT_JPG = MASCOT_DIR / "concept_art" / "brand_mascot_concept.jpg"
RAW_DIR = MASCOT_DIR / "concept_art" / "sheets"
SPRITES_DIR = MASCOT_DIR / "sprites"


def remove_bg_floodfill(
    im_rgb: Image.Image,
    bg_rgb: tuple[int, int, int] | None = None,
    tol: int = 38,
    pad: int = 8,
    crop_tight: bool = True,
) -> Image.Image:
    """
    Border-seeded exterior flood-fill background removal supporting both pure white (#FFFFFF)
    and warm cream (#FEFAEE) studio backgrounds, with 1px warm-ink fringe decontamination.
    Preserves 100% of enclosed interior whites (eye sclera, teeth, sneaker soles, white lab coat).
    """
    w0, h0 = im_rgb.size
    if bg_rgb is None:
        p0 = im_rgb.getpixel((2, 2))
        bg_rgb = (p0[0], p0[1], p0[2])

    padded = Image.new("RGB", (w0 + pad * 2, h0 + pad * 2), bg_rgb)
    padded.paste(im_rgb, (pad, pad))
    w, h = padded.size
    px = padded.load()
    br, bg, bb = bg_rgb

    def matches_bg(r: int, g: int, b: int) -> bool:
        if abs(r - br) + abs(g - bg) + abs(b - bb) <= tol:
            return True
        lum = (r * 299 + g * 587 + b * 114) // 1000
        sat = max(r, g, b) - min(r, g, b)
        return lum >= 232 and sat <= 22

    exterior = bytearray(w * h)
    q: deque[tuple[int, int]] = deque()
    for x in range(w):
        for y in (0, h - 1):
            idx = y * w + x
            if not exterior[idx]:
                exterior[idx] = 1
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            idx = y * w + x
            if not exterior[idx]:
                exterior[idx] = 1
                q.append((x, y))

    while q:
        cx, cy = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = cx + dx, cy + dy
            if 0 <= nx < w and 0 <= ny < h:
                nidx = ny * w + nx
                if not exterior[nidx]:
                    r, g, b = px[nx, ny]
                    if matches_bg(r, g, b):
                        exterior[nidx] = 1
                        q.append((nx, ny))

    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    opx = out.load()

    ring1 = bytearray(w * h)
    for y in range(1, h - 1):
        row = y * w
        for x in range(1, w - 1):
            idx = row + x
            if not exterior[idx]:
                if exterior[idx - 1] or exterior[idx + 1] or exterior[idx - w] or exterior[idx + w]:
                    ring1[idx] = 1

    ink_r, ink_g, ink_b = 50, 33, 27
    for y in range(h):
        row = y * w
        for x in range(w):
            idx = row + x
            if exterior[idx]:
                opx[x, y] = (0, 0, 0, 0)
                continue
            r, g, b = px[x, y]
            if ring1[idx]:
                dist = abs(r - br) + abs(g - bg) + abs(b - bb)
                if dist < 135:
                    alpha = max(0.0, min(1.0, (dist - 18.0) / 115.0))
                    if alpha > 0.08:
                        dr = int(max(0, min(255, (r - br * (1.0 - alpha)) / alpha)))
                        dg = int(max(0, min(255, (g - bg * (1.0 - alpha)) / alpha)))
                        db = int(max(0, min(255, (b - bb * (1.0 - alpha)) / alpha)))
                        if (dr + dg + db) > 510:
                            dr, dg, db = ink_r, ink_g, ink_b
                    else:
                        dr, dg, db = ink_r, ink_g, ink_b
                    opx[x, y] = (dr, dg, db, int(round(alpha * 255)))
                    continue
            opx[x, y] = (r, g, b, 255)

    # Unpad back to original coordinate space first if crop_tight is False
    unpadded = out.crop((pad, pad, pad + w0, pad + h0))
    if not crop_tight:
        return unpadded
    bbox = unpadded.getbbox()
    if not bbox:
        return unpadded
    return unpadded.crop(
        (max(0, bbox[0] - 2), max(0, bbox[1] - 2), min(w0, bbox[2] + 2), min(h0, bbox[3] + 2))
    )


def keep_largest_component(im_rgba: Image.Image) -> Image.Image:
    w, h = im_rgba.size
    px = im_rgba.load()
    vis = bytearray(w * h)
    best: list[tuple[int, int]] = []
    for y in range(h):
        for x in range(w):
            idx = y * w + x
            if not vis[idx] and px[x, y][3] > 20:
                q = deque([(x, y)])
                vis[idx] = 1
                comp = [(x, y)]
                while q:
                    cx, cy = q.popleft()
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        nx, ny = cx + dx, cy + dy
                        if 0 <= nx < w and 0 <= ny < h:
                            nidx = ny * w + nx
                            if not vis[nidx] and px[nx, ny][3] > 20:
                                vis[nidx] = 1
                                q.append((nx, ny))
                                comp.append((nx, ny))
                if len(comp) > len(best):
                    best = comp
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    opx = out.load()
    for x, y in best:
        opx[x, y] = px[x, y]
    bb = out.getbbox()
    return out.crop(bb) if bb else out


def find_islands(im_rgb: Image.Image, scale: int = 4, min_area: int = 600) -> list[tuple[int, int, int, int]]:
    w, h = im_rgb.size
    sw, sh = w // scale, h // scale
    small = im_rgb.resize((sw, sh), Image.Resampling.BILINEAR)
    spx = small.load()
    vis = [[False] * sw for _ in range(sh)]
    boxes = []
    for y in range(sh):
        for x in range(sw):
            r, g, b = spx[x, y]
            if not vis[y][x] and (r < 240 or g < 240 or b < 240):
                q = deque([(x, y)])
                vis[y][x] = True
                x0 = x1 = x
                y0 = y1 = y
                cnt = 0
                while q:
                    cx, cy = q.popleft()
                    cnt += 1
                    x0 = min(x0, cx)
                    x1 = max(x1, cx)
                    y0 = min(y0, cy)
                    y1 = max(y1, cy)
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        nx, ny = cx + dx, cy + dy
                        if 0 <= nx < sw and 0 <= ny < sh and not vis[ny][nx]:
                            nr, ng, nb = spx[nx, ny]
                            if nr < 240 or ng < 240 or nb < 240:
                                vis[ny][nx] = True
                                q.append((nx, ny))
                if cnt * scale * scale >= min_area:
                    boxes.append(
                        (
                            max(0, x0 * scale - 6),
                            max(0, y0 * scale - 6),
                            min(w, (x1 + 1) * scale + 6),
                            min(h, (y1 + 1) * scale + 6),
                        )
                    )
    return boxes


def trim_neck_below_chin(head_rgba: Image.Image) -> Image.Image:
    """
    Detect the dark-brown chin contour arc at the bottom center of a head sprite and
    surgically erase ONLY the redundant neck stub below that chin jaw-line!
    Guarantees 100% consistent chin-bottom alignment and zero double-neck ticks.
    """
    im = head_rgba.copy()
    w, h = im.size
    px = im.load()
    cx = w // 2

    # Find the lowest dark brown chin outline pixel at x = cx (excluding bottom 12px neck-stump edge!)
    chin_y = int(h * 0.90)
    for y in range(int(h * 0.76), h - 12):
        r, g, b, a = px[cx, y]
        lum = (r * 299 + g * 587 + b * 114) // 1000
        if a > 180 and lum < 145:
            chin_y = y

    # Walk outward left and right from cx along the actual dark-brown jaw ink contour
    # so zero neck skin pixels ever dangle below the curved chibi chin!
    neck_half_w = int(w * 0.28)
    jaw_y_map: dict[int, int] = {cx: chin_y}

    for direction in (-1, 1):
        prev_y = chin_y
        for step in range(1, neck_half_w + 1):
            x = cx + direction * step
            if x < 0 or x >= w:
                break
            found_y = None
            lo = max(int(h * 0.68), prev_y - 4)
            hi = min(h - 1, prev_y + 2)
            for y in range(hi, lo - 1, -1):
                r, g, b, a = px[x, y]
                lum = (r * 299 + g * 587 + b * 114) // 1000
                if a > 150 and lum < 155:
                    found_y = y
                    break
            if found_y is not None:
                prev_y = found_y
            else:
                dx = step
                prev_y = min(prev_y, int(round(chin_y - 0.0045 * dx * dx)))
            jaw_y_map[x] = prev_y

    for x, jy in jaw_y_map.items():
        for y in range(max(0, jy + 1), h):
            px[x, y] = (0, 0, 0, 0)

    bb = im.getbbox()
    return im.crop(bb) if bb else im


def remove_cuff_yellow_button(arm_rgba: Image.Image) -> Image.Image:
    """Remove the tiny yellow cuff dot on Whole-Arms Sheet 2 so 100% of cuffs match Concept 3 clean denim cuffs."""
    im = arm_rgba.copy()
    w, h = im.size
    px = im.load()
    # Find yellow/gold button pixels surrounded by blue cuff (NOT warm peach skin!)
    # First detect pixels that are clearly blue denim (b > r + 18)
    blue_mask = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a > 100 and b > r + 16:
                blue_mask[y][x] = True

    # Any small cluster within 14px of blue pixels on BOTH sides that is yellow (r>175, g>140, b<120) or its dark ring
    to_replace = []
    for y in range(8, h - 8):
        for x in range(8, w - 8):
            r, g, b, a = px[x, y]
            if a < 100:
                continue
            # Check if enclosed inside blue cuff (blue pixels exist at x±14 or y±14 on opposite sides)
            has_L = any(blue_mask[y][max(0, x - d)] for d in range(4, 18))
            has_R = any(blue_mask[y][min(w - 1, x + d)] for d in range(4, 18))
            has_U = any(blue_mask[max(0, y - d)][x] for d in range(4, 18))
            has_D = any(blue_mask[min(h - 1, y + d)][x] for d in range(4, 18))
            if (has_L and has_R) and (has_U and has_D):
                # Non-blue anomaly inside cuff (yellow dot + its dark border)
                if not (b > r + 14):
                    to_replace.append((x, y))

    for x, y in to_replace:
        px[x, y] = (117, 143, 181, 255)  # exact Concept 3 light-blue rolled denim cuff fill
    return im


def add_shoulder_ball_cap(
    arm_rgba: Image.Image,
    cap_cx: int,
    cap_cy: int,
    radius: int,
    fill_rgba: tuple[int, int, int, int],
) -> tuple[Image.Image, int, int]:
    """
    Prepend a smooth circular ball-joint shoulder cap UNDERNEATH `arm_rgba` centered at (cap_cx, cap_cy),
    expanding canvas if needed, and return `(new_rgba, new_pivot_x, new_pivot_y)`.
    """
    pad = radius + 6
    nw, nh = arm_rgba.width + pad * 2, arm_rgba.height + pad * 2
    canvas = Image.new("RGBA", (nw, nh), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)
    cx, cy = cap_cx + pad, cap_cy + pad
    draw.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], fill=fill_rgba)
    canvas.alpha_composite(arm_rgba, (pad, pad))

    bb = canvas.getbbox()
    if not bb:
        return canvas, cx, cy
    cropped = canvas.crop(bb)
    return cropped, cx - bb[0], cy - bb[1]


def save_webp(
    rgba: Image.Image,
    out_path: Path,
    max_dim: int = 440,
    pivot: tuple[float, float] | None = None,
) -> tuple[tuple[int, int], tuple[float, float]]:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    w, h = rgba.size
    px, py = pivot if pivot is not None else (w / 2.0, h / 2.0)
    if max(w, h) > max_dim:
        sc = max_dim / float(max(w, h))
        nw, nh = max(1, int(round(w * sc))), max(1, int(round(h * sc)))
        rgba = rgba.resize((nw, nh), Image.Resampling.LANCZOS)
        px, py = px * sc, py * sc
        w, h = nw, nh
    rgba.save(out_path, format="WEBP", quality=93, method=6)
    return (w, h), (round(px / w, 4), round(py / h, 4))


def build_ai_lipsync_mouths(heads_dir: Path, out_dir: Path) -> dict[str, str]:
    """
    Extract 5 authentic AI-painted Concept 3 mouth viseme patches (`mm`, `aa`, `oo`, `ee`, `smile_open`)
    from the aligned chin-cut AI expression heads with a smooth cosine-feathered cheek alpha mask!
    """
    sources = {
        "mm": Image.open(heads_dir / "head_neutral.webp").convert("RGBA"),
        "aa": Image.open(heads_dir / "head_excited.webp").convert("RGBA"),
        "oo": Image.open(heads_dir / "head_curious.webp").convert("RGBA"),
        "smile_open": Image.open(heads_dir / "head_happy.webp").convert("RGBA"),
    }
    # Build "ee" by vertically compressing excited mouth slightly (0.68x height) over neutral skin!
    neu = sources["mm"]
    exc = sources["aa"]
    nw, nh = neu.size

    # In a chin-cut Brand Mascot head (~352x368), mouth center is right at (w*0.50, h*0.814)!
    mcx, mcy = int(nw * 0.50), int(nh * 0.814)
    rx, ry = int(nw * 0.145), int(nh * 0.068)

    ee_head = neu.copy()
    # Paste vertically compressed strip of exc mouth onto neu
    strip_w, strip_h = rx * 2, ry * 2
    exc_strip = exc.crop((mcx - rx, mcy - ry, mcx + rx, mcy + ry))
    comp_h = int(strip_h * 0.68)
    exc_comp = exc_strip.resize((strip_w, comp_h), Image.Resampling.LANCZOS)
    ee_head.paste(exc_comp, (mcx - rx, mcy - comp_h // 2))
    sources["ee"] = ee_head

    viseme_paths: dict[str, str] = {}
    for vname, src in sources.items():
        sw, sh = src.size
        cx, cy = int(sw * 0.50), int(sh * 0.814)
        vrx, vry = int(sw * 0.145), int(sh * 0.068)
        patch = Image.new("RGBA", (vrx * 2, vry * 2), (0, 0, 0, 0))
        spx = src.load()
        ppx = patch.load()
        for py in range(vry * 2):
            for px_i in range(vrx * 2):
                sx = max(0, min(sw - 1, cx - vrx + px_i))
                sy = max(0, min(sh - 1, cy - vry + py))
                dx = (px_i - vrx) / float(vrx)
                dy = (py - vry) / float(vry)
                d = math.sqrt(dx * dx + dy * dy)
                if d >= 1.0:
                    continue
                # Full opaque inner 65% core, smooth cosine feather from 0.65..1.0
                if d <= 0.65:
                    fade = 1.0
                else:
                    u = (d - 0.65) / 0.35
                    fade = 0.5 * (1.0 + math.cos(math.pi * u))
                r, g, b, a = spx[sx, sy]
                ppx[px_i, py] = (r, g, b, int(round(a * fade)))
        out_p = out_dir / f"mouth_{vname}.webp"
        patch.save(out_p, format="WEBP", quality=94, method=6)
        viseme_paths[vname] = f"sprites/brand_mascot/mouth_{vname}.webp"

    return viseme_paths


def build_brand_mascot() -> dict:
    out_dir = SPRITES_DIR / "brand_mascot"
    out_dir.mkdir(parents=True, exist_ok=True)
    parts: dict[str, str] = {}
    arms_meta: dict[str, dict] = {}

    # 1. Extract ALL 8 Expression Heads + 1 Blink Head, applying surgical Contour Chin-Cut!
    grid_specs = [
        (RAW_DIR / "mascot_rig_heads_1.jpg", ["neutral", "happy", "excited", "curious"]),
        (RAW_DIR / "mascot_rig_heads_2.jpg", ["thinking", "shocked", "sweat_panic", "proud"]),
    ]
    for path, names in grid_specs:
        im = Image.open(path).convert("RGB")
        w, h = im.size
        quads = [(0, 0, w // 2, h // 2), (w // 2, 0, w, h // 2), (0, h // 2, w // 2, h), (w // 2, h // 2, w, h)]
        for name, qbox in zip(names, quads):
            rgba = trim_neck_below_chin(remove_bg_floodfill(im.crop(qbox), (255, 255, 255)))
            save_webp(rgba, out_dir / f"head_{name}.webp", max_dim=400)
            parts[f"head_{name}"] = f"sprites/brand_mascot/head_{name}.webp"

    limbs_im = Image.open(RAW_DIR / "mascot_rig_limbs.jpg").convert("RGB")
    l_islands = find_islands(limbs_im)
    top_row = sorted([b for b in l_islands if (b[1] + b[3]) / 2 < 430], key=lambda b: b[0])
    blink_rgba = trim_neck_below_chin(remove_bg_floodfill(limbs_im.crop(top_row[2]), (255, 255, 255)))
    save_webp(blink_rgba, out_dir / "head_blink.webp", max_dim=400)
    parts["head_blink"] = "sprites/brand_mascot/head_blink.webp"

    # Build 5 authentic AI-painted lip-sync mouth patches from the aligned chin-cut heads!
    mouth_parts = build_ai_lipsync_mouths(out_dir, out_dir)
    parts.update(mouth_parts)

    # 2. Extract Master Symmetrical Torso, Pelvis, Legs+Sneakers & `arm_explain_open` from `mascot_rig_apose.jpg`!
    ap_rgb = Image.open(RAW_DIR / "mascot_rig_apose.jpg").convert("RGB")
    ap_rgba = remove_bg_floodfill(ap_rgb, (255, 255, 255), crop_tight=False)
    aw, ah = ap_rgba.size

    # 2a. Torso (`y = 416..745`, excluding `y=408..415` chin outline and preserving 100% of curved jacket/tee hem + dark ink!)
    torso_canvas = ap_rgba.copy()
    tpx = torso_canvas.load()

    # Precompute garment core mask (blue denim jacket + yellow tee) in waist band y = 696..746
    garment_core = set()
    for y in range(696, 747):
        for x in range(295, 570):
            r, g, b, a = tpx[x, y]
            if a == 0:
                continue
            is_blue_jacket = b > r + 12
            is_yellow_tee = (y <= 710) and (r > 190) and ((r - b) > 110)
            if is_blue_jacket or is_yellow_tee:
                garment_core.add((x, y))

    for y in range(ah):
        for x in range(aw):
            if y < 416 or y > 745:
                tpx[x, y] = (0, 0, 0, 0)
                continue
            # Curved shoulder stitch boundaries:
            u = max(0.0, min(1.0, (y - 456) / 140.0))
            left_seam = int(330 - 17 * math.sin(u * math.pi * 0.5)) if y < 600 else 300
            right_seam = 864 - left_seam
            if x < left_seam or x > right_seam:
                tpx[x, y] = (0, 0, 0, 0)
                continue
            # Smooth out the sharp cel-shadow step on the middle of the neck (y=424..436, x=401..463)
            # so there is never an artificial horizontal ring across the neck!
            if 420 <= y <= 438 and 400 <= x <= 464:
                r, g, b, a = tpx[x, y]
                lum = (r * 299 + g * 587 + b * 114) // 1000
                if a > 200 and lum > 145:
                    t_blend = max(0.0, min(1.0, (y - 420) / 16.0))
                    nr = int(round(230 * (1 - t_blend) + 252 * t_blend))
                    ng = int(round(160 * (1 - t_blend) + 204 * t_blend))
                    nb = int(round(124 * (1 - t_blend) + 158 * t_blend))
                    tpx[x, y] = (nr, ng, nb, a)
            # Below y >= 700: preserve blue jacket, yellow tee, and their 4px dark-ink hem borders; erase khaki trousers!
            if y >= 700:
                r, g, b, a = tpx[x, y]
                if a == 0:
                    continue
                if (x, y) in garment_core:
                    continue
                lum = (r * 299 + g * 587 + b * 114) // 1000
                is_khaki_fill = (r > b + 40) and (lum > 116)
                near_garment = False
                if not is_khaki_fill:
                    for dy in range(-4, 5):
                        for dx in range(-3, 4):
                            if (x + dx, y + dy) in garment_core:
                                near_garment = True
                                break
                        if near_garment:
                            break
                if not near_garment:
                    tpx[x, y] = (0, 0, 0, 0)
    torso_clean = keep_largest_component(torso_canvas)
    save_webp(torso_clean, out_dir / "torso.webp", max_dim=420)
    parts["torso"] = "sprites/brand_mascot/torso.webp"

    # 2b. Khaki Pelvis Bridge (`y = 708..792`, `x = 320..544`) — pure khaki waistband + J-fly stitch (no navy jacket corners!)
    pelvis_crop = ap_rgba.crop((320, 708, 544, 792))
    ppx = pelvis_crop.load()
    pw, ph = pelvis_crop.size
    for y in range(ph):
        for x in range(pw):
            r, g, b, a = ppx[x, y]
            if a == 0:
                continue
            if b > r + 10:
                # Replace navy jacket overlap corners with warm khaki (#C6AA80) so pelvis is 100% khaki
                ppx[x, y] = (198, 170, 128, 255)
            elif r > 215 and g > 155 and b < 110:
                ppx[x, y] = (198, 170, 128, 255)
    save_webp(pelvis_crop, out_dir / "pelvis.webp", max_dim=300)
    parts["pelvis"] = "sprites/brand_mascot/pelvis.webp"

    # 2c. Left & Right Relaxed Trousers + Chunky Navy-Cream Sneakers (`y = 772..1104`)
    for leg_name, x0, x1, cap_x in [("leg_L", 276, 432, 102), ("leg_R", 432, 588, 54)]:
        leg_c = keep_largest_component(ap_rgba.crop((x0, 774, x1, 1104)))
        # Add smooth khaki hip ball-cap at top of thigh so walking/jumping never shows a hip gap!
        lw, lh = leg_c.size
        leg_capped, _, _ = add_shoulder_ball_cap(leg_c, lw // 2, 16, 36, (198, 170, 128, 255))
        save_webp(leg_capped, out_dir / f"{leg_name}.webp", max_dim=380)
        parts[leg_name] = f"sprites/brand_mascot/{leg_name}.webp"

    # 2d. `arm_explain_open` (from `mascot_rig_apose.jpg` right outstretched 40° arm!)
    arm_exp_canvas = Image.new("RGBA", (aw, ah), (0, 0, 0, 0))
    epx = arm_exp_canvas.load()
    for y in range(458, 748):
        u = max(0.0, min(1.0, (y - 456) / 140.0))
        right_seam = 864 - (int(330 - 17 * math.sin(u * math.pi * 0.5)) if y < 600 else 300)
        for x in range(right_seam - 4, aw):
            epx[x, y] = ap_rgba.getpixel((x, y))
    arm_exp_raw = keep_largest_component(arm_exp_canvas)
    # Shoulder socket center on cropped `arm_explain_open` is near top-left (x=18, y=42)
    arm_exp_cap, px_e, py_e = add_shoulder_ball_cap(arm_exp_raw, 18, 42, 32, (44, 75, 120, 255))
    (ew, eh), (epx_n, epy_n) = save_webp(arm_exp_cap, out_dir / "arm_explain_open.webp", max_dim=340, pivot=(px_e, py_e))
    parts["arm_explain_open"] = "sprites/brand_mascot/arm_explain_open.webp"
    # Scale factor from apose (1040px tall -> 418px body height) is 0.402
    sc_ap = 0.415 * (arm_exp_cap.width / float(ew))
    arms_meta["explain_open"] = {
        "part": "arm_explain_open",
        "w": round(ew * sc_ap, 1),
        "h": round(eh * sc_ap, 1),
        "px": epx_n,
        "py": epy_n,
    }

    # 3. Extract Original Concept-3 Master Arms (`arm_thumbs_up` & `arm_relaxed`) directly from `brand_mascot_concept.jpg`!
    c3_full = Image.open(CONCEPT_JPG).convert("RGB").crop((40, 40, 500, 840))
    c3_bg = c3_full.getpixel((5, 5))
    c3_rgba = remove_bg_floodfill(c3_full, c3_bg, tol=40, crop_tight=False)
    cw, ch = c3_rgba.size
    # Concept 3 body scale factor to match our 440px rig (c3 height 728px -> 440/728 = 0.6044)
    K_C3 = 0.604

    # 3a. `arm_thumbs_up` (c3 left arm: x = 55..196, y = 268..434)
    th_canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    thpx = th_canvas.load()
    for y in range(266, 436):
        # Curved shoulder seam on c3 left shoulder: (196, 326) -> (188, 372) -> (181, 422)
        seam_x = int(round(196 - max(0, (y - 326)) * 0.16))
        for x in range(50, min(cw, seam_x + 1)):
            thpx[x, y] = c3_rgba.getpixel((x, y))
    th_raw = keep_largest_component(th_canvas)
    # Flip horizontally ONCE so canonical sprite is viewer's RIGHT arm (flips right back on armL!)
    th_right = th_raw.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    # Shoulder root on flipped sprite: place modest r=17 ball-cap slightly deeper/lower at (16, 94) so it NEVER pokes above shoulder slope!
    th_cap, px_t, py_t = add_shoulder_ball_cap(th_right, 16, 94, 17, (44, 75, 120, 255))
    (tw_s, th_s), (tpx_n, tpy_n) = save_webp(th_cap, out_dir / "arm_thumbs_up.webp", max_dim=340, pivot=(px_t, py_t))
    parts["arm_thumbs_up"] = "sprites/brand_mascot/arm_thumbs_up.webp"
    sc_t = 0.65 * (th_cap.width / float(tw_s))
    arms_meta["thumbs_up"] = {
        "part": "arm_thumbs_up",
        "w": round(tw_s * sc_t, 1),
        "h": round(th_s * sc_t, 1),
        "px": tpx_n,
        "py": tpy_n,
    }

    # 3b. `arm_relaxed` (c3 right hanging arm: x = 346..422, y = 326..568)
    rl_canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    rlpx = rl_canvas.load()
    for y in range(326, 568):
        if y < 468:
            seam_x = int(round(347 + ((y - 328) / 140.0) * 13))
        else:
            seam_x = 361
        for x in range(seam_x, min(cw, 425)):
            rlpx[x, y] = c3_rgba.getpixel((x, y))
    rl_raw = keep_largest_component(rl_canvas)
    rl_cap, px_r, py_r = add_shoulder_ball_cap(rl_raw, 12, 34, 18, (44, 75, 120, 255))
    (rw_s, rh_s), (rpx_n, rpy_n) = save_webp(rl_cap, out_dir / "arm_relaxed.webp", max_dim=340, pivot=(px_r, py_r))
    parts["arm_relaxed"] = "sprites/brand_mascot/arm_relaxed.webp"
    sc_r = 0.65 * (rl_cap.width / float(rw_s))
    arms_meta["relaxed"] = {
        "part": "arm_relaxed",
        "w": round(rw_s * sc_r, 1),
        "h": round(rh_s * sc_r, 1),
        "px": rpx_n,
        "py": rpy_n,
    }

    # 4. Extract 4 Studio Whole-Arm Gestures from `mascot_whole_arms_2.jpg`!
    wa2_im = Image.open(RAW_DIR / "mascot_whole_arms_2.jpg").convert("RGB")
    K_WA2 = 0.295

    # 4a. `point_side` (x=80..548, y=208..408)
    ps_raw = remove_cuff_yellow_button(keep_largest_component(remove_bg_floodfill(wa2_im.crop((80, 208, 548, 408)), (255, 255, 255))))
    ps_cap, px_ps, py_ps = add_shoulder_ball_cap(ps_raw, 36, 112, 46, (44, 75, 120, 255))
    (psw, psh), (ps_px, ps_py) = save_webp(ps_cap, out_dir / "arm_point_side.webp", max_dim=340, pivot=(px_ps, py_ps))
    parts["arm_point_side"] = "sprites/brand_mascot/arm_point_side.webp"
    sc_ps = K_WA2 * (ps_cap.width / float(psw))
    arms_meta["point_side"] = {
        "part": "arm_point_side",
        "w": round(psw * sc_ps, 1),
        "h": round(psh * sc_ps, 1),
        "px": ps_px,
        "py": ps_py,
    }

    # 4b. `raised_high` (x=580..944, y=76..496)
    rh_raw = remove_cuff_yellow_button(keep_largest_component(remove_bg_floodfill(wa2_im.crop((580, 76, 944, 496)), (255, 255, 255))))
    rh_cap, px_rh, py_rh = add_shoulder_ball_cap(rh_raw, 48, 338, 46, (44, 75, 120, 255))
    (rhw, rhh), (rh_px, rh_py) = save_webp(rh_cap, out_dir / "arm_raised_high.webp", max_dim=340, pivot=(px_rh, py_rh))
    parts["arm_raised_high"] = "sprites/brand_mascot/arm_raised_high.webp"
    sc_rh = K_WA2 * (rh_cap.width / float(rhw))
    arms_meta["raised_high"] = {
        "part": "arm_raised_high",
        "w": round(rhw * sc_rh, 1),
        "h": round(rhh * sc_rh, 1),
        "px": rh_px,
        "py": rh_py,
    }

    # 4c. `hip` (x=116..384, y=544..948)
    hip_raw = remove_cuff_yellow_button(keep_largest_component(remove_bg_floodfill(wa2_im.crop((116, 544, 384, 948)), (255, 255, 255))))
    hip_right = hip_raw.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    hip_cap, px_hp, py_hp = add_shoulder_ball_cap(hip_right, 48, 64, 44, (44, 75, 120, 255))
    (hpw, hph), (hp_px, hp_py) = save_webp(hip_cap, out_dir / "arm_hip.webp", max_dim=340, pivot=(px_hp, py_hp))
    parts["arm_hip"] = "sprites/brand_mascot/arm_hip.webp"
    sc_hp = K_WA2 * (hip_cap.width / float(hpw))
    arms_meta["hip"] = {
        "part": "arm_hip",
        "w": round(hpw * sc_hp, 1),
        "h": round(hph * sc_hp, 1),
        "px": hp_px,
        "py": hp_py,
    }

    # 4d. `chin_think` (x=588..912, y=584..928) — softly feather right-edge shoulder seam so it merges invisibly into jacket!
    ct_raw = remove_cuff_yellow_button(keep_largest_component(remove_bg_floodfill(wa2_im.crop((588, 584, 912, 928)), (255, 255, 255))))
    ctpx = ct_raw.load()
    for y in range(ct_raw.height):
        for x in range(max(0, ct_raw.width - 28), ct_raw.width):
            r, g, b, a = ctpx[x, y]
            if a > 0:
                fade = max(0.0, min(1.0, (ct_raw.width - 4 - x) / 22.0))
                ctpx[x, y] = (r, g, b, int(round(a * fade)))
    (ctw, cth), (ct_px, ct_py) = save_webp(ct_raw, out_dir / "arm_chin_think.webp", max_dim=340, pivot=(268, 168))
    parts["arm_chin_think"] = "sprites/brand_mascot/arm_chin_think.webp"
    sc_ct = K_WA2 * (ct_raw.width / float(ctw))
    arms_meta["chin_think"] = {
        "part": "arm_chin_think",
        "w": round(ctw * sc_ct, 1),
        "h": round(cth * sc_ct, 1),
        "px": ct_px,
        "py": ct_py,
        "inFront": True,
        "noSideMirror": True,
    }

    return {
        "mode": "whole_arm_v3",
        "parts": parts,
        "arms": arms_meta,
        "headMap": {
            "neutral": "head_neutral",
            "happy": "head_happy",
            "excited": "head_excited",
            "curious": "head_curious",
            "thinking": "head_thinking",
            "shocked": "head_shocked",
            "sweat_panic": "head_sweat_panic",
            "proud": "head_proud",
            "blink": "head_blink",
        },
        "visemeSprites": {
            "mm": "mouth_mm",
            "aa": "mouth_aa",
            "oo": "mouth_oo",
            "ee": "mouth_ee",
            "smile_open": "mouth_smile_open",
        },
    }


def build_secondary_skin(
    sheet_path: Path,
    skin_id: str,
    arm_islands: list[tuple[str, tuple[int, int, int, int], tuple[int, int], float]],
    sec_arms_im: Image.Image,
    cap_rgb: tuple[int, int, int, int],
) -> dict:
    """
    Build studio V3 secondary skin (`neighbor_uncle` or `expert_doc`) with:
      - Chin-cut expression heads (ZERO neck gap across all 5 heads!)
      - Clean torso + legs
      - 3 seamless Whole-Arm Gesture Sprites (`relaxed`, `explain_open`, `point_up`/`thumbs_up`)
    """
    im = Image.open(sheet_path).convert("RGB")
    islands = find_islands(im)
    islands.sort(key=lambda b: b[0])
    body_box = islands[0]
    head_boxes = islands[1:]
    mid_y = sum((b[1] + b[3]) / 2 for b in head_boxes) / max(1, len(head_boxes))
    top_heads = sorted([b for b in head_boxes if (b[1] + b[3]) / 2 < mid_y], key=lambda b: b[0])
    bot_heads = sorted([b for b in head_boxes if (b[1] + b[3]) / 2 >= mid_y], key=lambda b: b[0])
    ordered_heads = top_heads + bot_heads

    out_dir = SPRITES_DIR / skin_id
    out_dir.mkdir(parents=True, exist_ok=True)
    parts: dict[str, str] = {}
    arms_meta: dict[str, dict] = {}

    # 1. Chin-cut all 4 grid heads!
    for name, box in zip(["proud", "shocked", "happy", "curious"], ordered_heads):
        h_rgba = trim_neck_below_chin(remove_bg_floodfill(im.crop(box), (255, 255, 255)))
        save_webp(h_rgba, out_dir / f"head_{name}.webp", max_dim=360)
        parts[f"head_{name}"] = f"sprites/{skin_id}/head_{name}.webp"

    body_rgba = remove_bg_floodfill(im.crop(body_box), (255, 255, 255))
    bw, bh = body_rgba.size
    bpx = body_rgba.load()
    cx = bw // 2

    # Find neck pinch y
    neck_y = int(bh * 0.34)
    min_span = bw
    for y in range(int(bh * 0.28), int(bh * 0.42)):
        xs = [x for x in range(bw) if bpx[x, y][3] > 128]
        if xs and (xs[-1] - xs[0]) < min_span:
            min_span = xs[-1] - xs[0]
            neck_y = y

    # Chin-cut neutral head too so ALL 5 heads share identical chin-bottom anchor!
    head_neu = trim_neck_below_chin(keep_largest_component(body_rgba.crop((0, 0, bw, min(bh, neck_y + 16)))))
    save_webp(head_neu, out_dir / "head_neutral.webp", max_dim=360)
    parts["head_neutral"] = f"sprites/{skin_id}/head_neutral.webp"

    # Find armpits & torso edges
    armpit_y = int(bh * 0.50)
    torso_lx, torso_rx = int(bw * 0.31), int(bw * 0.69)
    for y in range(int(bh * 0.44), int(bh * 0.62)):
        spans = []
        in_s, s0 = False, 0
        for x in range(bw):
            if bpx[x, y][3] > 128 and not in_s:
                in_s, s0 = True, x
            elif bpx[x, y][3] <= 128 and in_s:
                in_s = False
                if x - s0 > 14:
                    spans.append((s0, x - 1))
        if in_s and bw - s0 > 14:
            spans.append((s0, bw - 1))
        if len(spans) >= 3:
            mid = min(spans, key=lambda sp: abs((sp[0] + sp[1]) / 2 - cx))
            armpit_y, torso_lx, torso_rx = y, mid[0], mid[1]
            break

    crotch_y = int(bh * 0.72)
    for y in range(int(bh * 0.58), int(bh * 0.84)):
        if bpx[cx, y][3] < 40:
            crotch_y = y
            break
    hip_y = max(int(bh * 0.58), crotch_y - int(bh * 0.08))

    # Extract Torso INCLUDING full neck up to `neck_y - 12` so chin sits seamlessly over neck!
    upper = body_rgba.copy()
    upx = upper.load()
    for y in range(0, max(0, neck_y - 14)):
        for x in range(bw):
            upx[x, y] = (0, 0, 0, 0)
    draw_cut = ImageDraw.Draw(upper)
    sh_top_y = neck_y + int(bh * 0.01)
    draw_cut.line([(torso_lx + 12, sh_top_y), (torso_lx - 2, armpit_y + 6)], fill=(0, 0, 0, 0), width=6)
    draw_cut.line([(torso_rx - 12, sh_top_y), (torso_rx + 2, armpit_y + 6)], fill=(0, 0, 0, 0), width=6)

    torso_bottom = int(bh * 0.75) if skin_id == "expert_doc" else min(bh, crotch_y + 8)
    for y in range(torso_bottom, bh):
        for x in range(bw):
            upx[x, y] = (0, 0, 0, 0)
    # Mask out outer arms outside torso_lx..torso_rx below armpit_y
    for y in range(sh_top_y, torso_bottom):
        for x in range(bw):
            if x < torso_lx - 4 or x > torso_rx + 4:
                upx[x, y] = (0, 0, 0, 0)
    torso_clean = keep_largest_component(upper)
    save_webp(torso_clean, out_dir / "torso.webp", max_dim=360)
    parts["torso"] = f"sprites/{skin_id}/torso.webp"

    # Legs with hip ball-caps (strip white lab-coat skirt hem on expert_doc and green polo sliver on neighbor_uncle!)
    leg_top = int(bh * 0.765) if skin_id == "expert_doc" else hip_y
    leg_cap_col = (57, 68, 82, 255) if skin_id == "expert_doc" else (110, 86, 68, 255)
    for side_name, x0, x1 in [("leg_L", max(0, torso_lx - 6), cx + 2), ("leg_R", cx - 2, min(bw, torso_rx + 6))]:
        leg_raw = body_rgba.crop((x0, leg_top, x1, bh))
        lpx = leg_raw.load()
        lw, lh = leg_raw.size
        for y in range(int(lh * 0.45)):
            for x in range(lw):
                r, g, b, a = lpx[x, y]
                if a == 0:
                    continue
                if skin_id == "expert_doc" and (r > 185 and g > 190 and b > 195):
                    # Erase white lab-coat skirt hem corner from dark charcoal pants
                    lpx[x, y] = (0, 0, 0, 0)
                elif skin_id == "neighbor_uncle" and (g > r + 4):
                    # Replace green polo hem pixels at hip top with warm brown trouser fill
                    lpx[x, y] = (110, 86, 68, 255)
        leg_clean = keep_largest_component(leg_raw)
        cap_r = 28 if skin_id == "expert_doc" else 24
        leg_capped, _, _ = add_shoulder_ball_cap(leg_clean, leg_clean.width // 2, 10, cap_r, leg_cap_col)
        save_webp(leg_capped, out_dir / f"{side_name}.webp", max_dim=320)
        parts[side_name] = f"sprites/{skin_id}/{side_name}.webp"

    # Extract 3 Studio Whole-Arm Gesture Sprites from `secondary_skins_arms.jpg`!
    for arm_key, box, (piv_x, piv_y), sc_arm in arm_islands:
        arm_crop_rgb = sec_arms_im.crop(box)
        if skin_id == "expert_doc":
            # Seal the un-outlined open white shoulder aperture with cool ice-grey (#DAE3EE) BEFORE flood-fill
            # so exterior white background never bleeds into the pure white lab-coat sleeve!
            seal_draw = ImageDraw.Draw(arm_crop_rgb)
            if arm_key == "relaxed":
                seal_draw.line([(92, 9), (114, 110)], fill=(216, 226, 238), width=5)
            elif arm_key == "explain_open":
                seal_draw.line([(26, 6), (13, 115)], fill=(216, 226, 238), width=5)
            elif arm_key == "point_up":
                seal_draw.line([(21, 68), (14, 176)], fill=(216, 226, 238), width=5)
        raw_arm = keep_largest_component(remove_bg_floodfill(arm_crop_rgb, (255, 255, 255)))
        if arm_key == "relaxed":
            # Column 1 relaxed arm is a viewer's LEFT arm (shoulder at top-right); flip so canonical is RIGHT arm!
            raw_arm = raw_arm.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            piv_x = raw_arm.width - piv_x
        capped, cpx, cpy = add_shoulder_ball_cap(raw_arm, piv_x, piv_y, 28, cap_rgb)
        (aw_s, ah_s), (apx_n, apy_n) = save_webp(capped, out_dir / f"arm_{arm_key}.webp", max_dim=320, pivot=(cpx, cpy))
        parts[f"arm_{arm_key}"] = f"sprites/{skin_id}/arm_{arm_key}.webp"
        sc_f = sc_arm * (capped.width / float(aw_s))
        arms_meta[arm_key] = {
            "part": f"arm_{arm_key}",
            "w": round(aw_s * sc_f, 1),
            "h": round(ah_s * sc_f, 1),
            "px": apx_n,
            "py": apy_n,
        }

    return {
        "mode": "whole_arm_secondary_v3",
        "parts": parts,
        "arms": arms_meta,
        "headMap": {
            "neutral": "head_neutral",
            "happy": "head_happy",
            "excited": "head_happy",
            "curious": "head_curious",
            "thinking": "head_curious",
            "shocked": "head_shocked",
            "sweat_panic": "head_shocked",
            "proud": "head_proud",
            "blink": "head_happy",
        },
    }


def main() -> None:
    # Clean old sprites so no stale V2 limb fragments remain
    if SPRITES_DIR.exists():
        for p in SPRITES_DIR.rglob("*.webp"):
            p.unlink()

    sec_arms_im = Image.open(RAW_DIR / "secondary_skins_arms.jpg").convert("RGB")

    uncle_arms = [
        ("relaxed", (150, 54, 286, 422), (96, 36), 0.40),
        ("explain_open", (410, 66, 698, 326), (34, 42), 0.40),
        ("thumbs_up", (758, 86, 1038, 298), (34, 48), 0.40),
    ]
    doc_arms = [
        ("relaxed", (142, 454, 266, 822), (88, 38), 0.40),
        ("explain_open", (426, 474, 706, 730), (34, 44), 0.40),
        ("point_up", (778, 442, 1034, 698), (30, 88), 0.40),
    ]

    manifest = {
        "version": "3.0-whole-arm-studio-rig",
        "skins": {
            "brand_mascot": build_brand_mascot(),
            "neighbor_uncle": build_secondary_skin(
                RAW_DIR / "skin_neighbor_uncle_sheet.jpg",
                "neighbor_uncle",
                uncle_arms,
                sec_arms_im,
                (76, 122, 90, 255),
            ),
            "expert_doc": build_secondary_skin(
                RAW_DIR / "skin_expert_doc_sheet.jpg",
                "expert_doc",
                doc_arms,
                sec_arms_im,
                (238, 244, 250, 255),
            ),
        },
    }

    manifest_js = (
        "/** Auto-generated Studio V3 Cutout Puppet Sprite Manifest (`python3 mascot/build_sprites.py`). */\n"
        f"window.MascotSpriteManifest = {json.dumps(manifest, ensure_ascii=False, indent=2)};\n"
    )
    (MASCOT_DIR / "sprites_manifest.js").write_text(manifest_js, encoding="utf-8")

    total_bytes = sum(p.stat().st_size for p in SPRITES_DIR.rglob("*.webp"))
    n_files = sum(1 for _ in SPRITES_DIR.rglob("*.webp"))
    print(f"[SPRITES-V3] Built {n_files} studio WebP sprites ({total_bytes / 1024:.1f} KB total)")


if __name__ == "__main__":
    main()
