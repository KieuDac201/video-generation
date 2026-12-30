#!/usr/bin/env python3
"""
Studio 2D Cutout Puppet Sprite Extractor & Anti-Aliased Alpha Matter.
Processes reference-locked concept sheets into crisp, halo-free transparent WebP puppet parts
plus `mascot/sprites_manifest.js`.

Uses pure Python + Pillow with border-seeded exterior flood-fill + connected-component limb
isolation so interior whites (eyes, teeth, lab coat, shoe soles) remain 100% intact and
secondary skins have zero coat-hem or fingertip artifacts.
"""

import json
import math
from collections import deque
from pathlib import Path
from PIL import Image, ImageDraw

MASCOT_DIR = Path(__file__).resolve().parent
RAW_DIR = MASCOT_DIR / "concept_art" / "sheets"
SPRITES_DIR = MASCOT_DIR / "sprites"


def is_bg_pixel(r: int, g: int, b: int, lum_thresh: int = 226, sat_thresh: int = 24) -> bool:
    lum = (r * 299 + g * 587 + b * 114) // 1000
    sat = max(r, g, b) - min(r, g, b)
    return lum >= lum_thresh and sat <= sat_thresh


def remove_white_bg_floodfill(im_rgb: Image.Image, pad: int = 8) -> Image.Image:
    w0, h0 = im_rgb.size
    padded = Image.new("RGB", (w0 + pad * 2, h0 + pad * 2), (255, 255, 255))
    padded.paste(im_rgb, (pad, pad))
    w, h = padded.size
    px = padded.load()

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
                    if is_bg_pixel(r, g, b):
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

    ink_r, ink_g, ink_b = 46, 30, 25
    for y in range(h):
        row = y * w
        for x in range(w):
            idx = row + x
            if exterior[idx]:
                opx[x, y] = (0, 0, 0, 0)
                continue
            r, g, b = px[x, y]
            if ring1[idx]:
                lum = (r * 299 + g * 587 + b * 114) / 1000.0
                sat = max(r, g, b) - min(r, g, b)
                if lum > 145 and sat < 35:
                    alpha = max(0.0, min(1.0, (242.0 - lum) / 98.0))
                    if alpha > 0.05:
                        dr = int(max(0, min(255, (r - 255.0 * (1.0 - alpha)) / alpha)))
                        dg = int(max(0, min(255, (g - 255.0 * (1.0 - alpha)) / alpha)))
                        db = int(max(0, min(255, (b - 255.0 * (1.0 - alpha)) / alpha)))
                        if (dr + dg + db) > 480:
                            dr, dg, db = ink_r, ink_g, ink_b
                    else:
                        dr, dg, db = ink_r, ink_g, ink_b
                    opx[x, y] = (dr, dg, db, int(round(alpha * 255)))
                    continue
            opx[x, y] = (r, g, b, 255)

    bbox = out.getbbox()
    if not bbox:
        return out
    return out.crop((max(0, bbox[0] - 2), max(0, bbox[1] - 2), min(w, bbox[2] + 2), min(h, bbox[3] + 2)))


def keep_largest_component(im_rgba: Image.Image) -> Image.Image:
    """Keep only the largest opaque connected component, eliminating detached shards/fingertips."""
    w, h = im_rgba.size
    px = im_rgba.load()
    vis = bytearray(w * h)
    best_pixels: list[tuple[int, int]] = []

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
                if len(comp) > len(best_pixels):
                    best_pixels = comp

    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    opx = out.load()
    for x, y in best_pixels:
        opx[x, y] = px[x, y]
    bbox = out.getbbox()
    return out.crop(bbox) if bbox else out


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
                    boxes.append((max(0, x0 * scale - 6), max(0, y0 * scale - 6), min(w, (x1 + 1) * scale + 6), min(h, (y1 + 1) * scale + 6)))
    return boxes


def save_part(rgba: Image.Image, out_path: Path, max_dim: int = 440) -> tuple[int, int]:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    w, h = rgba.size
    if max(w, h) > max_dim:
        sc = max_dim / float(max(w, h))
        rgba = rgba.resize((max(1, int(round(w * sc))), max(1, int(round(h * sc)))), Image.Resampling.LANCZOS)
    rgba.save(out_path, format="WEBP", quality=92, method=6)
    return rgba.size


def soft_round_alpha_cap(im_rgba: Image.Image, cut_side: str, depth: int = 22) -> Image.Image:
    im = im_rgba.copy()
    w, h = im.size
    px = im.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            if cut_side == "top" and y < depth:
                u = y / float(depth)
                dx = abs(x - w / 2.0) / max(1.0, w / 2.0)
                if dx * dx + (1.0 - u) * (1.0 - u) > 1.0:
                    px[x, y] = (r, g, b, 0)
            elif cut_side == "bottom" and y > h - depth:
                u = (h - 1 - y) / float(depth)
                dx = abs(x - w / 2.0) / max(1.0, w / 2.0)
                if dx * dx + (1.0 - u) * (1.0 - u) > 1.0:
                    px[x, y] = (r, g, b, 0)
    return im


def slice_apose_skin(sheet_path: Path, skin_id: str, arm_angle_deg: float = 36.0) -> dict:
    """
    Surgically slice a combined character sheet (Left: Full Front A-Pose, Right: 2x2 Heads)
    using armpit-socket ray separation + largest connected component filtering so there are
    ZERO coat-hem shards and ZERO detached fingertips.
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

    for name, box in zip(["proud", "shocked", "happy", "curious"], ordered_heads):
        h_rgba = remove_white_bg_floodfill(im.crop(box))
        save_part(h_rgba, out_dir / f"head_{name}.webp", max_dim=360)
        parts[f"head_{name}"] = f"sprites/{skin_id}/head_{name}.webp"

    body_rgba = remove_white_bg_floodfill(im.crop(body_box))
    bw, bh = body_rgba.size
    bpx = body_rgba.load()
    cx = bw // 2

    # 1. Find neck y (narrowest span in 28%..42% height)
    neck_y = int(bh * 0.34)
    min_span = bw
    for y in range(int(bh * 0.28), int(bh * 0.42)):
        xs = [x for x in range(bw) if bpx[x, y][3] > 128]
        if xs and (xs[-1] - xs[0]) < min_span:
            min_span = xs[-1] - xs[0]
            neck_y = y

    head_neutral = keep_largest_component(body_rgba.crop((0, 0, bw, min(bh, neck_y + 18))))
    save_part(head_neutral, out_dir / "head_neutral.webp", max_dim=360)
    parts["head_neutral"] = f"sprites/{skin_id}/head_neutral.webp"

    # 2. Find exact armpit gap y & torso edges (first row below shoulders with 3 distinct horizontal spans!)
    armpit_y = int(bh * 0.50)
    torso_lx, torso_rx = int(bw * 0.31), int(bw * 0.69)
    for y in range(int(bh * 0.44), int(bh * 0.62)):
        spans = []
        in_s = False
        s0 = 0
        for x in range(bw):
            if bpx[x, y][3] > 128 and not in_s:
                in_s = True
                s0 = x
            elif bpx[x, y][3] <= 128 and in_s:
                in_s = False
                if x - s0 > 14:
                    spans.append((s0, x - 1))
        if in_s and bw - s0 > 14:
            spans.append((s0, bw - 1))
        if len(spans) >= 3:
            mid = min(spans, key=lambda sp: abs((sp[0] + sp[1]) / 2 - cx))
            armpit_y = y
            torso_lx, torso_rx = mid[0], mid[1]
            break

    # 3. Find crotch/leg split y
    crotch_y = int(bh * 0.72)
    for y in range(int(bh * 0.58), int(bh * 0.84)):
        if bpx[cx, y][3] < 40:
            crotch_y = y
            break
    hip_y = max(int(bh * 0.58), crotch_y - int(bh * 0.08))

    # 4. Separate Torso vs Arms cleanly via surgical diagonal shoulder cuts!
    # Create a working copy without head (above neck_y-4) and without lower legs (below crotch_y+12)
    upper = body_rgba.copy()
    upx = upper.load()
    for y in range(0, max(0, neck_y - 4)):
        for x in range(bw):
            upx[x, y] = (0, 0, 0, 0)
    # Erase a crisp 5px-wide diagonal slash through each shoulder socket ONLY (from collar shoulder down to armpit)
    draw_cut = ImageDraw.Draw(upper)
    sh_top_y = neck_y + int(bh * 0.01)
    # Left shoulder slash: (torso_lx + 10, sh_top_y) -> (torso_lx - 2, armpit_y + 4)
    draw_cut.line([(torso_lx + 12, sh_top_y), (torso_lx - 2, armpit_y + 6)], fill=(0, 0, 0, 0), width=6)
    # Right shoulder slash: (torso_rx - 12, sh_top_y) -> (torso_rx + 2, armpit_y + 6)
    draw_cut.line([(torso_rx - 12, sh_top_y), (torso_rx + 2, armpit_y + 6)], fill=(0, 0, 0, 0), width=6)

    # Now flood-fill from seed points inside Torso, Left Arm, and Right Arm!
    def extract_seeded_component(src_im: Image.Image, seed_x: int, seed_y: int) -> Image.Image:
        w, h = src_im.size
        spx = src_im.load()
        # Find nearest opaque pixel to seed
        sx, sy = seed_x, seed_y
        if spx[sx, sy][3] <= 20:
            found = False
            for rad in range(1, 50):
                for dy in range(-rad, rad + 1, 2):
                    for dx in range(-rad, rad + 1, 2):
                        nx, ny = seed_x + dx, seed_y + dy
                        if 0 <= nx < w and 0 <= ny < h and spx[nx, ny][3] > 20:
                            sx, sy = nx, ny
                            found = True
                            break
                    if found:
                        break
                if found:
                    break
        vis = bytearray(w * h)
        q = deque([(sx, sy)])
        vis[sy * w + sx] = 1
        out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        opx = out.load()
        while q:
            qx, qy = q.popleft()
            opx[qx, qy] = spx[qx, qy]
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = qx + dx, qy + dy
                if 0 <= nx < w and 0 <= ny < h:
                    nidx = ny * w + nx
                    if not vis[nidx] and spx[nx, ny][3] > 20:
                        vis[nidx] = 1
                        q.append((nx, ny))
        bb = out.getbbox()
        return out.crop(bb) if bb else out

    # Torso: clip bottom right at crotch_y + 10 (or slightly below coat hem for expert_doc)
    torso_src = upper.copy()
    tspx = torso_src.load()
    torso_bottom = int(bh * 0.75) if skin_id == "expert_doc" else min(bh, crotch_y + 8)
    for y in range(torso_bottom, bh):
        for x in range(bw):
            tspx[x, y] = (0, 0, 0, 0)
    torso_rgba = extract_seeded_component(torso_src, cx, int((neck_y + crotch_y) * 0.5))
    save_part(torso_rgba, out_dir / "torso.webp", max_dim=360)
    parts["torso"] = f"sprites/{skin_id}/torso.webp"

    # Left & Right Arms: seed cleanly out on each forearm (y = armpit_y + 20, x near outer arms)
    arm_l_raw = extract_seeded_component(upper, max(10, torso_lx - 38), min(bh - 10, armpit_y + 24))
    arm_r_raw = extract_seeded_component(upper, min(bw - 10, torso_rx + 38), min(bh - 10, armpit_y + 24))

    for side_name, arm_raw, rot_deg in [("arm_L", arm_l_raw, arm_angle_deg), ("arm_R", arm_r_raw, -arm_angle_deg)]:
        arm_rot = arm_raw.rotate(rot_deg, resample=Image.Resampling.BICUBIC, expand=True)
        rb = arm_rot.getbbox()
        if rb:
            arm_rot = arm_rot.crop(rb)
        arm_rot = soft_round_alpha_cap(arm_rot, "top", depth=18)
        save_part(arm_rot, out_dir / f"{side_name}.webp", max_dim=320)
        parts[side_name] = f"sprites/{skin_id}/{side_name}.webp"

    # Legs: isolate ONLY each trouser+shoe column inside torso width (completely excludes hands & coat skirt!)
    leg_top = int(bh * 0.71) if skin_id == "expert_doc" else hip_y
    pad_leg = 8
    for side_name, x0, x1 in [
        ("leg_L", max(0, torso_lx - pad_leg), cx + 2),
        ("leg_R", cx - 2, min(bw, torso_rx + pad_leg)),
    ]:
        leg_crop = body_rgba.crop((x0, leg_top, x1, bh))
        leg_clean = keep_largest_component(leg_crop)
        leg_clean = soft_round_alpha_cap(leg_clean, "top", depth=16)
        save_part(leg_clean, out_dir / f"{side_name}.webp", max_dim=320)
        parts[side_name] = f"sprites/{skin_id}/{side_name}.webp"

    return {
        "mode": "simple_cutout",
        "parts": parts,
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
        "mouthAnchor": {
            "x": 0,
            "y": -34,
            "skinPatch": "#EBB68D" if skin_id == "neighbor_uncle" else "#F7C9A7",
            "ink": "#38231D",
        },
    }


def build_brand_mascot() -> dict:
    out_dir = SPRITES_DIR / "brand_mascot"
    out_dir.mkdir(parents=True, exist_ok=True)
    parts: dict[str, str] = {}

    grid_specs = [
        (RAW_DIR / "mascot_rig_heads_1.jpg", ["neutral", "happy", "excited", "curious"]),
        (RAW_DIR / "mascot_rig_heads_2.jpg", ["thinking", "shocked", "sweat_panic", "proud"]),
    ]
    for path, names in grid_specs:
        im = Image.open(path).convert("RGB")
        w, h = im.size
        quads = [(0, 0, w // 2, h // 2), (w // 2, 0, w, h // 2), (0, h // 2, w // 2, h), (w // 2, h // 2, w, h)]
        for name, qbox in zip(names, quads):
            rgba = remove_white_bg_floodfill(im.crop(qbox))
            save_part(rgba, out_dir / f"head_{name}.webp", max_dim=400)
            parts[f"head_{name}"] = f"sprites/brand_mascot/head_{name}.webp"

    parts_im = Image.open(RAW_DIR / "mascot_rig_parts.jpg").convert("RGB")
    p_islands = find_islands(parts_im)
    p_islands.sort(key=lambda b: b[0])
    torso_box = p_islands[0]
    hand_boxes = sorted(p_islands[1:], key=lambda b: (b[1] // 180, b[0]))

    torso_rgba = remove_white_bg_floodfill(parts_im.crop(torso_box))
    # Trim the flat-cut khaki shorts skirt below the jacket hem (~83% down) so the relaxed
    # khaki trouser legs flow cleanly straight from under the jacket with ZERO shorts ledge!
    tw, th = torso_rgba.size
    tpx = torso_rgba.load()
    jacket_hem_y = int(th * 0.855)
    # Keep full navy jacket panels down to their natural tips; trim only the lower flat khaki cutoff
    for y in range(jacket_hem_y, th):
        for x in range(tw):
            r, g, b, a = tpx[x, y]
            if a == 0:
                continue
            # Khaki pants pixels are warm tan (r > b + 20 and r > 130); navy jacket pixels have b >= r
            if r > b + 16 and r > 120:
                tpx[x, y] = (0, 0, 0, 0)
            elif y > int(th * 0.88) and (r < 95 and g < 80 and b < 75):
                # Also remove dark brown trouser outline pixels sticking out below khaki trim
                tpx[x, y] = (0, 0, 0, 0)
    tb = torso_rgba.getbbox()
    if tb:
        torso_rgba = torso_rgba.crop(tb)
    save_part(torso_rgba, out_dir / "torso.webp", max_dim=420)
    parts["torso"] = "sprites/brand_mascot/torso.webp"

    # Normalize all 5 hands so WRIST is at 12 o'clock (top) and fingers extend cleanly straight DOWN along +Y!
    hand_specs = [
        ("hand_open", -154),      # wrist at top-center, palm+fingers spread cleanly downward (+Y)
        ("hand_point", -154),     # wrist at top-center, index finger shoots straight along +Y!
        ("hand_thumbs_up", -125), # wrist at top, thumb angles out so raised arm points thumb straight UP!
        ("hand_fist", -152),      # wrist at top-center, crisp fist below
        ("hand_chin", -148),      # wrist at top-center, index finger extends straight along +Y toward chin!
    ]
    for (hname, rot_deg), hbox in zip(hand_specs, hand_boxes):
        hrgba = remove_white_bg_floodfill(parts_im.crop(hbox))
        hrot = hrgba.rotate(rot_deg, resample=Image.Resampling.BICUBIC, expand=True)
        hb = hrot.getbbox()
        if hb:
            hrot = hrot.crop(hb)
        save_part(hrot, out_dir / f"{hname}.webp", max_dim=220)
        parts[hname] = f"sprites/brand_mascot/{hname}.webp"

    limbs_im = Image.open(RAW_DIR / "mascot_rig_limbs.jpg").convert("RGB")
    l_islands = find_islands(limbs_im)
    top_row = sorted([b for b in l_islands if (b[1] + b[3]) / 2 < 430], key=lambda b: b[0])
    bot_row = sorted([b for b in l_islands if (b[1] + b[3]) / 2 >= 430], key=lambda b: b[0])

    upper_arm_rgba = remove_white_bg_floodfill(limbs_im.crop(top_row[0]))
    forearm_full = remove_white_bg_floodfill(limbs_im.crop(top_row[1]))
    blink_head_rgba = remove_white_bg_floodfill(limbs_im.crop(top_row[2]))
    thigh_rgba = remove_white_bg_floodfill(limbs_im.crop(bot_row[0]))
    shin_shoe_rgba = remove_white_bg_floodfill(limbs_im.crop(bot_row[1]))

    # Trim forearm cleanly right at the top of the rolled cuff (~43% down) so elbow sits right inside cuff
    fw, fh = forearm_full.size
    forearm_trim = forearm_full.crop((0, int(fh * 0.42), fw, fh))
    fb = forearm_trim.getbbox()
    if fb:
        forearm_trim = forearm_trim.crop(fb)

    save_part(upper_arm_rgba, out_dir / "upper_arm.webp", max_dim=280)
    save_part(forearm_trim, out_dir / "forearm.webp", max_dim=280)
    save_part(blink_head_rgba, out_dir / "head_blink.webp", max_dim=400)
    save_part(thigh_rgba, out_dir / "thigh.webp", max_dim=280)
    save_part(shin_shoe_rgba, out_dir / "shin_shoe.webp", max_dim=320)

    parts["upper_arm"] = "sprites/brand_mascot/upper_arm.webp"
    parts["forearm"] = "sprites/brand_mascot/forearm.webp"
    parts["head_blink"] = "sprites/brand_mascot/head_blink.webp"
    parts["thigh"] = "sprites/brand_mascot/thigh.webp"
    parts["shin_shoe"] = "sprites/brand_mascot/shin_shoe.webp"

    return {
        "mode": "full_cutout",
        "parts": parts,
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
        "mouthAnchor": {
            "x": 0,
            "y": -34,
            "skinPatch": "#F7C8A4",
            "ink": "#38231D",
        },
    }


def main() -> None:
    manifest = {
        "version": "2.0-cutout-rig",
        "skins": {
            "brand_mascot": build_brand_mascot(),
            "neighbor_uncle": slice_apose_skin(RAW_DIR / "skin_neighbor_uncle_sheet.jpg", "neighbor_uncle", 36.0),
            "expert_doc": slice_apose_skin(RAW_DIR / "skin_expert_doc_sheet.jpg", "expert_doc", 36.0),
        },
    }

    manifest_js = (
        "/** Auto-generated Cutout Puppet Sprite Manifest (run `python3 mascot/build_sprites.py`). */\n"
        f"window.MascotSpriteManifest = {json.dumps(manifest, ensure_ascii=False, indent=2)};\n"
    )
    (MASCOT_DIR / "sprites_manifest.js").write_text(manifest_js, encoding="utf-8")

    total_bytes = sum(p.stat().st_size for p in SPRITES_DIR.rglob("*.webp"))
    n_files = sum(1 for _ in SPRITES_DIR.rglob("*.webp"))
    print(f"[SPRITES] Extracted {n_files} transparent WebP puppet parts ({total_bytes / 1024:.1f} KB total)")


if __name__ == "__main__":
    main()
