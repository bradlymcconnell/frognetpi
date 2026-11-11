#!/usr/bin/env python3
"""
Generate all FrogNet-Pi visual assets:
  1. Frog-based logos & icons:
     - homepage/images/bnp.png       ("FrogNET [frog/lily] Pi" banner)
     - homepage/images/bird.png      (85x85 treefrog mascot icon)
     - homepage/images/bird.svg      (vector treefrog icon)
     - homepage/images/favicon.ico   (multi-size favicon)
     - assets/favicon.png            (128x128 favicon)
     - frontend/favicon.png          (128x128 favicon)
  2. Empty Lily Pad illustrations:
     - frontend/nest.webp            (watercolor empty lily pad for 0 detections)
     - frontend/lilypad.webp         (alias copy)
     - frontend/nest-eggs.webp       (lily pad with lotus bud & water droplets)
  3. All 41 BirdNET V2.4 Frog & Toad species illustrations (Pose 1: resting/calling, Pose 2: leaping):
     - assets/illustrations/<slug>.png
     - assets/illustrations/<slug>-2.png
"""
from __future__ import annotations
import hashlib
import math
import random
from pathlib import Path
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]


def load_font(size: int, bold: bool = False):
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/Library/Fonts/Arial.ttf",
    ]
    for c in candidates:
        if Path(c).exists():
            try:
                return ImageFont.truetype(c, size)
            except Exception:
                pass
    return ImageFont.load_default()


def catmull_rom_chain(points: list[tuple[float, float]], closed: bool = True, samples_per_seg: int = 20) -> list[tuple[float, float]]:
    """Interpolate a smooth organic spline through control points."""
    pts = list(points)
    n = len(pts)
    if n < 3:
        return pts
    if closed:
        pts = [pts[-1]] + pts + [pts[0], pts[1]]
    else:
        pts = [pts[0]] + pts + [pts[-1]]

    out: list[tuple[float, float]] = []
    limit = len(pts) - 3
    for i in range(limit):
        p0, p1, p2, p3 = pts[i], pts[i + 1], pts[i + 2], pts[i + 3]
        for s in range(samples_per_seg):
            t = s / float(samples_per_seg)
            t2 = t * t
            t3 = t2 * t
            x = 0.5 * (
                (2.0 * p1[0])
                + (-p0[0] + p2[0]) * t
                + (2.0 * p0[0] - 5.0 * p1[0] + 4.0 * p2[0] - p3[0]) * t2
                + (-p0[0] + 3.0 * p1[0] - 3.0 * p2[0] + p3[0]) * t3
            )
            y = 0.5 * (
                (2.0 * p1[1])
                + (-p0[1] + p2[1]) * t
                + (2.0 * p0[1] - 5.0 * p1[1] + 4.0 * p2[1] - p3[1]) * t2
                + (-p0[1] + 3.0 * p1[1] - 3.0 * p2[1] + p3[1]) * t3
            )
            out.append((x, y))
    if not closed:
        out.append(points[-1])
    else:
        out.append(out[0])
    return out


def draw_sumi_stroke(draw: ImageDraw.ImageDraw, pts: list[tuple[float, float]], color: tuple, min_w: float = 2.0, max_w: float = 7.0, taper: bool = True):
    """Draw a variable-width organic sumi-e ink brush stroke along a point chain."""
    n = len(pts)
    if n < 2:
        return
    for i in range(n - 1):
        u = i / max(1, n - 2)
        if taper:
            bell = math.sin(u * math.pi)
            w = min_w + (max_w - min_w) * (bell ** 0.7)
        else:
            w = min_w + (max_w - min_w) * (0.5 + 0.5 * math.sin(u * math.pi * 2.0))
        r = w * 0.5
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        draw.line([(x0, y0), (x1, y1)], fill=color, width=max(1, int(round(w))))
        draw.ellipse([x0 - r, y0 - r, x0 + r, y0 + r], fill=color)


def generate_frog_icon_svg(path: Path) -> None:
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128" width="128" height="128">
  <defs>
    <linearGradient id="padGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#2e7d32"/>
      <stop offset="100%" stop-color="#1b5e20"/>
    </linearGradient>
    <linearGradient id="frogGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#66bb6a"/>
      <stop offset="100%" stop-color="#2e7d32"/>
    </linearGradient>
  </defs>
  <!-- Lily pad base -->
  <path d="M 64 14 A 50 50 0 1 0 112 78 L 64 68 L 108 52 A 50 50 0 0 0 64 14 Z" fill="url(#padGrad)" stroke="#144318" stroke-width="3"/>
  <!-- Frog body -->
  <ellipse cx="62" cy="70" rx="28" ry="24" fill="url(#frogGrad)" stroke="#1b4d20" stroke-width="2.5"/>
  <!-- Frog belly / throat sac -->
  <ellipse cx="62" cy="74" rx="19" ry="14" fill="#dce775" opacity="0.9"/>
  <!-- Hind legs -->
  <path d="M 35 76 Q 20 68 26 88 Q 32 94 42 88" fill="#43a047" stroke="#1b4d20" stroke-width="2.5" stroke-linecap="round"/>
  <path d="M 89 76 Q 104 68 98 88 Q 92 94 82 88" fill="#43a047" stroke="#1b4d20" stroke-width="2.5" stroke-linecap="round"/>
  <!-- Eyes -->
  <circle cx="46" cy="46" r="11" fill="#66bb6a" stroke="#1b4d20" stroke-width="2.5"/>
  <circle cx="78" cy="46" r="11" fill="#66bb6a" stroke="#1b4d20" stroke-width="2.5"/>
  <circle cx="46" cy="46" r="7" fill="#fdd835"/>
  <circle cx="78" cy="46" r="7" fill="#fdd835"/>
  <ellipse cx="46" cy="46" rx="2.8" ry="5.5" fill="#111"/>
  <ellipse cx="78" cy="46" rx="2.8" ry="5.5" fill="#111"/>
  <circle cx="44" cy="43" r="2" fill="#fff"/>
  <circle cx="76" cy="43" r="2" fill="#fff"/>
  <!-- Smile & nostrils -->
  <circle cx="57" cy="56" r="1.6" fill="#1b4d20"/>
  <circle cx="67" cy="56" r="1.6" fill="#1b4d20"/>
  <path d="M 44 64 Q 62 74 80 64" fill="none" stroke="#1b4d20" stroke-width="2.8" stroke-linecap="round"/>
</svg>
"""
    path.write_text(svg)


def draw_frog_emblem(size: int = 256) -> Image.Image:
    """Render a crisp anti-aliased frog-on-lilypad icon."""
    S = size * 2
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    cx, cy = S // 2, S // 2

    pad_r = int(S * 0.43)
    d.pieslice(
        [cx - pad_r, cy - pad_r + int(S * 0.04), cx + pad_r, cy + pad_r + int(S * 0.04)],
        start=28,
        end=358,
        fill=(36, 112, 50, 255),
        outline=(20, 68, 30, 255),
        width=max(2, S // 42),
    )
    for angle in range(55, 340, 45):
        rad = math.radians(angle)
        x2 = cx + int(pad_r * 0.82 * math.cos(rad))
        y2 = cy + int(S * 0.04) + int(pad_r * 0.82 * math.sin(rad))
        d.line([(cx, cy + int(S * 0.04)), (x2, y2)], fill=(58, 145, 72, 190), width=max(2, S // 64))

    leg_w, leg_h = int(S * 0.16), int(S * 0.22)
    d.ellipse(
        [cx - int(S * 0.34), cy + int(S * 0.02), cx - int(S * 0.34) + leg_w, cy + int(S * 0.02) + leg_h],
        fill=(62, 158, 72, 255),
        outline=(22, 72, 28, 255),
        width=max(2, S // 48),
    )
    d.ellipse(
        [cx + int(S * 0.34) - leg_w, cy + int(S * 0.02), cx + int(S * 0.34), cy + int(S * 0.02) + leg_h],
        fill=(62, 158, 72, 255),
        outline=(22, 72, 28, 255),
        width=max(2, S // 48),
    )

    bw, bh = int(S * 0.48), int(S * 0.40)
    d.ellipse(
        [cx - bw // 2, cy - int(bh * 0.38), cx + bw // 2, cy + int(bh * 0.62)],
        fill=(82, 184, 88, 255),
        outline=(22, 72, 28, 255),
        width=max(2, S // 44),
    )

    vw, vh = int(S * 0.34), int(S * 0.24)
    d.ellipse(
        [cx - vw // 2, cy - int(vh * 0.10), cx + vw // 2, cy + int(vh * 0.90)],
        fill=(228, 238, 132, 255),
        outline=(140, 165, 65, 255),
        width=max(1, S // 70),
    )

    er = int(S * 0.105)
    for ex in (cx - int(S * 0.145), cx + int(S * 0.145)):
        ey = cy - int(S * 0.15)
        d.ellipse([ex - er, ey - er, ex + er, ey + er], fill=(82, 184, 88, 255), outline=(22, 72, 28, 255), width=max(2, S // 48))
        ir = int(er * 0.72)
        d.ellipse([ex - ir, ey - ir, ex + ir, ey + ir], fill=(248, 202, 42, 255), outline=(90, 62, 12, 255), width=max(1, S // 80))
        pw, ph = int(ir * 0.42), int(ir * 0.78)
        d.ellipse([ex - pw, ey - ph, ex + pw, ey + ph], fill=(18, 20, 18, 255))
        hr = max(2, int(ir * 0.25))
        d.ellipse([ex - int(ir * 0.35) - hr, ey - int(ir * 0.35) - hr, ex - int(ir * 0.35) + hr, ey - int(ir * 0.35) + hr], fill=(255, 255, 255, 240))

    d.arc(
        [cx - int(S * 0.17), cy - int(S * 0.10), cx + int(S * 0.17), cy + int(S * 0.08)],
        start=18,
        end=162,
        fill=(22, 72, 28, 255),
        width=max(2, S // 46),
    )
    for tx in (cx - int(S * 0.16), cx - int(S * 0.11), cx + int(S * 0.11), cx + int(S * 0.16)):
        ty = cy + int(S * 0.24)
        tr = int(S * 0.026)
        d.ellipse([tx - tr, ty - tr, tx + tr, ty + tr], fill=(242, 138, 48, 255), outline=(22, 72, 28, 255), width=max(1, S // 90))

    return im.resize((size, size), Image.LANCZOS)


def generate_bnp_banner(path: Path) -> None:
    """Create the 'FrogNET [frog] Pi' header banner matching BirdNET-Pi's bnp.png (960x210)."""
    W, H = 960, 210
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    font = load_font(128, bold=True)

    d.text((22, 32), "FrogNET", font=font, fill=(18, 24, 19, 255))
    emblem = draw_frog_emblem(176)
    im.alpha_composite(emblem, (588, 17))
    d.text((778, 32), "Pi", font=font, fill=(18, 24, 19, 255))

    im.save(path, "PNG")


def generate_empty_lilypad(path_webp: Path, with_bud: bool = False) -> None:
    """Generate a naturalist watercolor empty lily pad illustration on transparent ground."""
    W, H = 900, 620
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    cx, cy = W // 2, H // 2 + 12
    rx, ry = 350, 215

    # Soft pond ripple rings beneath the lily pad
    ripple = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ripple)
    for r_scale, alpha in [(1.14, 34), (1.06, 52)]:
        rd.ellipse(
            [cx - int(rx * r_scale), cy - int(ry * r_scale) + 10, cx + int(rx * r_scale), cy + int(ry * r_scale) + 14],
            outline=(118, 146, 126, alpha),
            width=4,
        )
    ripple = ripple.filter(ImageFilter.GaussianBlur(3))
    im.alpha_composite(ripple)

    pad_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px = pad_layer.load()

    notch_deg = 32.0
    notch_half_deg = 17.0
    notch_angle = math.radians(notch_deg)
    notch_half_width = math.radians(notch_half_deg)

    for y in range(cy - ry - 25, cy + ry + 25):
        for x in range(cx - rx - 25, cx + rx + 25):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            dist = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)

            wobble = (
                0.025 * math.sin(ang * 7 + 0.5)
                + 0.015 * math.cos(ang * 13 - 1.1)
                + 0.010 * math.sin(ang * 21 + 2.0)
            )
            eff_r = 1.0 + wobble

            ang_diff = (ang - notch_angle + math.pi) % (2 * math.pi) - math.pi
            in_notch = abs(ang_diff) < notch_half_width * (0.35 + 0.65 * dist) and dist > 0.07

            if dist <= eff_r and not in_notch:
                edge_t = max(0.0, min(1.0, (dist - 0.72) / 0.28))
                noise = (
                    math.sin(x * 0.045 + y * 0.03) * 8
                    + math.cos(x * 0.09 - y * 0.07) * 5
                )
                r = int(88 + 52 * edge_t + 16 * (1 - dist) + noise)
                g = int(128 - 10 * edge_t + 26 * (1 - dist) + noise)
                b = int(72 - 12 * edge_t + 8 * (1 - dist) + noise * 0.5)

                alpha = 248
                if dist > eff_r - 0.035:
                    alpha = int(248 * max(0.0, (eff_r - dist) / 0.035))
                elif abs(ang_diff) < notch_half_width * (0.35 + 0.65 * dist) + 0.035 and dist > 0.07:
                    alpha = int(248 * max(0.0, (abs(ang_diff) - notch_half_width * (0.35 + 0.65 * dist)) / 0.035))

                px[x, y] = (max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b)), alpha)

    im.alpha_composite(pad_layer)

    vein_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vein_layer)

    num_veins = 18
    for i in range(num_veins):
        ang = -math.pi + (2 * math.pi * i / num_veins)
        ang_diff = (ang - notch_angle + math.pi) % (2 * math.pi) - math.pi
        if abs(ang_diff) < notch_half_width * 1.15:
            continue
        pts = []
        steps = 24
        for s in range(1, steps + 1):
            t = (s / steps) * 0.88
            curve = 0.05 * math.sin(t * math.pi) * (1 if i % 2 == 0 else -1)
            vx = cx + int(rx * t * math.cos(ang + curve))
            vy = cy + int(ry * t * math.sin(ang + curve))
            pts.append((vx, vy))
        vd.line(pts, fill=(142, 168, 102, 165), width=3)
        if len(pts) >= 16:
            mx, my = pts[14]
            for side in (-0.22, 0.22):
                fx = cx + int(rx * 0.90 * math.cos(ang + side))
                fy = cy + int(ry * 0.90 * math.sin(ang + side))
                vd.line([(mx, my), (fx, fy)], fill=(132, 156, 94, 120), width=2)

    # Continuous perimeter starting from one lip of the V-notch around the circle to the other lip
    center_pt = (cx + int(rx * 0.07 * math.cos(notch_angle)), cy + int(ry * 0.07 * math.sin(notch_angle)))
    outline_pts = [center_pt]
    start_deg = int(round(notch_deg + notch_half_deg))
    end_deg = int(round(notch_deg + 360.0 - notch_half_deg))
    for deg in range(start_deg, end_deg + 1, 2):
        ang = math.radians(deg)
        wobble = (
            0.025 * math.sin(ang * 7 + 0.5)
            + 0.015 * math.cos(ang * 13 - 1.1)
            + 0.010 * math.sin(ang * 21 + 2.0)
        )
        ox = cx + int(rx * (1.0 + wobble) * math.cos(ang))
        oy = cy + int(ry * (1.0 + wobble) * math.sin(ang))
        outline_pts.append((ox, oy))
    outline_pts.append(center_pt)
    draw_sumi_stroke(vd, outline_pts, (48, 42, 32, 225), min_w=3.0, max_w=5.5, taper=False)

    # Glistening dew drops
    dewdrops = [(-110, -45, 14), (85, -70, 11), (-45, 65, 12), (140, -25, 9)]
    for dx, dy, dr in dewdrops:
        gx, gy = cx + dx, cy + dy
        vd.ellipse([gx - dr, gy - int(dr * 0.8) + 3, gx + dr, gy + int(dr * 0.8) + 3], fill=(35, 55, 30, 85))
        vd.ellipse([gx - dr, gy - int(dr * 0.8), gx + dr, gy + int(dr * 0.8)], fill=(195, 222, 198, 180), outline=(55, 78, 52, 200), width=2)
        vd.ellipse([gx - dr // 2, gy - dr // 2, gx - 1, gy - 1], fill=(255, 255, 255, 230))

    if with_bud:
        bx, by = cx - 20, cy - 15
        for pet_ang, pet_col in [(-28, (218, 168, 172, 240)), (28, (218, 168, 172, 240)), (-12, (238, 196, 198, 250)), (12, (238, 196, 198, 250)), (0, (248, 224, 220, 255))]:
            petal = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
            pd = ImageDraw.Draw(petal)
            pd.ellipse([48, 18, 92, 110], fill=pet_col, outline=(72, 52, 48, 210), width=2)
            petal = petal.rotate(pet_ang, resample=Image.BICUBIC, center=(70, 95))
            vein_layer.alpha_composite(petal, (bx - 70, by - 85))

    im.alpha_composite(vein_layer)
    im.save(path_webp, "WEBP", quality=92)


SPECIES_PROFILES = [
    # Treefrogs (Dryophytes / Hyliola)
    ("Dryophytes cinereus", "Green Treefrog", "treefrog", (76, 168, 74), (48, 118, 48), (245, 238, 182), "stripe"),
    ("Dryophytes squirellus", "Squirrel Treefrog", "treefrog", (112, 162, 78), (74, 110, 52), (232, 224, 176), "mottled"),
    ("Dryophytes gratiosus", "Barking Treefrog", "treefrog", (86, 152, 72), (48, 88, 42), (228, 222, 175), "spots"),
    ("Dryophytes femoralis", "Pine Woods Treefrog", "treefrog", (138, 98, 68), (82, 54, 36), (238, 184, 72), "blotches"),
    ("Dryophytes chrysoscelis", "Cope's Gray Treefrog", "treefrog", (142, 146, 136), (78, 82, 74), (242, 186, 52), "lichen"),
    ("Dryophytes versicolor", "Gray Treefrog", "treefrog", (132, 138, 130), (70, 76, 68), (240, 182, 48), "lichen"),
    ("Dryophytes avivoca", "Bird-voiced Treefrog", "treefrog", (118, 148, 108), (64, 86, 58), (212, 232, 162), "lichen"),
    ("Dryophytes andersonii", "Pine Barrens Treefrog", "treefrog", (68, 158, 72), (112, 52, 108), (246, 198, 68), "stripe"),
    ("Dryophytes arenicolor", "Canyon Treefrog", "treefrog", (158, 142, 118), (96, 82, 64), (232, 192, 92), "spots"),
    ("Hyliola regilla", "Pacific Chorus Frog", "treefrog", (98, 154, 82), (46, 52, 42), (224, 214, 168), "eyemask"),

    # Greenhouse / Rain Frog (Eleutherodactylus)
    ("Eleutherodactylus planirostris", "Greenhouse Frog", "chorus", (148, 104, 72), (88, 56, 36), (218, 178, 138), "dorsolateral"),

    # Narrow-mouthed Toads (Gastrophryne)
    ("Gastrophryne carolinensis", "Eastern Narrow-mouthed Toad", "narrow", (128, 96, 76), (72, 52, 40), (196, 168, 142), "mottled"),
    ("Gastrophryne olivacea", "Great Plains Narrow-mouthed Toad", "narrow", (134, 132, 98), (82, 80, 58), (212, 206, 168), "plain"),

    # True Toads (Anaxyrus / Incilius)
    ("Anaxyrus terrestris", "Southern Toad", "toad", (146, 102, 72), (82, 52, 34), (218, 198, 156), "warts"),
    ("Anaxyrus quercicus", "Oak Toad", "toad", (118, 96, 74), (58, 42, 30), (242, 224, 148), "midstripe"),
    ("Anaxyrus americanus", "American Toad", "toad", (138, 104, 72), (76, 52, 32), (224, 204, 158), "warts"),
    ("Anaxyrus fowleri", "Fowler's Toad", "toad", (142, 128, 98), (74, 64, 46), (228, 218, 182), "warts"),
    ("Anaxyrus woodhousii", "Woodhouse's Toad", "toad", (148, 134, 102), (82, 70, 50), (232, 220, 178), "midstripe"),
    ("Anaxyrus cognatus", "Great Plains Toad", "toad", (144, 136, 106), (68, 78, 52), (228, 220, 184), "blotches"),
    ("Anaxyrus speciosus", "Texas Toad", "toad", (148, 132, 104), (86, 72, 54), (226, 214, 176), "warts"),
    ("Anaxyrus houstonensis", "Houston Toad", "toad", (136, 112, 84), (74, 58, 42), (220, 204, 166), "warts"),
    ("Anaxyrus microscaphus", "Arizona Toad", "toad", (152, 128, 98), (92, 74, 54), (228, 212, 176), "warts"),
    ("Anaxyrus canorus", "Yosemite Toad", "toad", (124, 118, 82), (62, 56, 36), (216, 206, 164), "blotches"),
    ("Incilius valliceps", "Gulf Coast Toad", "toad", (132, 106, 74), (62, 46, 30), (236, 214, 158), "midstripe"),

    # True Pond Frogs (Lithobates)
    ("Lithobates catesbeianus", "American Bullfrog", "truefrog", (78, 118, 62), (48, 74, 38), (226, 222, 164), "mottled"),
    ("Lithobates clamitans", "Green Frog", "truefrog", (84, 128, 66), (52, 78, 38), (234, 224, 152), "dorsolateral"),
    ("Lithobates palustris", "Pickerel Frog", "truefrog", (142, 118, 78), (68, 48, 30), (242, 196, 68), "squares"),
    ("Lithobates sylvaticus", "Wood Frog", "truefrog", (148, 104, 76), (48, 34, 26), (228, 212, 184), "eyemask"),

    # Cricket & Chorus Frogs (Acris / Pseudacris)
    ("Acris gryllus", "Southern Cricket Frog", "chorus", (126, 112, 82), (66, 88, 48), (224, 214, 178), "triangle"),
    ("Acris crepitans", "Northern Cricket Frog", "chorus", (122, 116, 86), (62, 82, 46), (222, 212, 176), "triangle"),
    ("Pseudacris ocularis", "Little Grass Frog", "chorus", (146, 118, 84), (78, 56, 38), (234, 220, 186), "eyemask"),
    ("Pseudacris nigrita", "Southern Chorus Frog", "chorus", (132, 118, 92), (64, 54, 40), (224, 212, 178), "tristripes"),
    ("Pseudacris ornata", "Ornate Chorus Frog", "chorus", (142, 102, 76), (72, 46, 32), (236, 204, 142), "blotches"),
    ("Pseudacris crucifer", "Spring Peeper", "chorus", (152, 116, 82), (82, 56, 36), (234, 214, 168), "xcross"),
    ("Pseudacris feriarum", "Upland Chorus Frog", "chorus", (138, 112, 82), (72, 54, 38), (226, 212, 176), "tristripes"),
    ("Pseudacris brimleyi", "Brimley's Chorus Frog", "chorus", (144, 116, 80), (68, 48, 32), (232, 212, 162), "tristripes"),
    ("Pseudacris clarkii", "Spotted Chorus Frog", "chorus", (136, 132, 102), (68, 114, 62), (228, 220, 184), "spots"),
    ("Pseudacris streckeri", "Strecker's Chorus Frog", "chorus", (138, 126, 104), (68, 82, 52), (226, 216, 182), "blotches"),
    ("Pseudacris triseriata", "Striped Chorus Frog", "chorus", (134, 114, 84), (68, 52, 36), (226, 214, 178), "tristripes"),

    # Spadefoot Toads (Scaphiopus / Spea)
    ("Scaphiopus couchii", "Couch's Spadefoot", "spadefoot", (148, 142, 78), (74, 68, 34), (234, 226, 172), "mottled"),
    ("Spea bombifrons", "Plains Spadefoot", "spadefoot", (142, 134, 108), (78, 72, 56), (228, 220, 188), "spots"),
]


def slugify(sci: str) -> str:
    return "-".join(sci.lower().split())


def apply_kacho_e_watercolor(base_im: Image.Image, seed: int) -> Image.Image:
    """Apply Edo-period kachō-e watercolor pigment wash & paper tooth modulation."""
    arr = np.array(base_im, dtype=np.float32)
    h, w, _ = arr.shape
    yy, xx = np.mgrid[0:h, 0:w]
    phase = (seed % 997) * 0.013

    # Soft low-frequency watercolor wash + fine mulberry paper grain
    wash = (
        np.sin(xx * 0.018 + yy * 0.014 + phase) * 9.0
        + np.cos(xx * 0.037 - yy * 0.029 - phase) * 6.0
        + np.sin((xx + yy) * 0.11 + phase) * 3.5
    )
    # Darken slightly toward bottom of specimen for natural volume
    alpha_mask = arr[:, :, 3] > 10
    if np.any(alpha_mask):
        ys = np.where(alpha_mask)[0]
        y_min, y_max = ys.min(), max(ys.min() + 1, ys.max())
        v_grad = (yy - y_min) / float(y_max - y_min)
        shading = (0.5 - v_grad) * 18.0
    else:
        shading = 0.0

    delta = wash + shading
    for c in range(3):
        arr[:, :, c] = np.clip(arr[:, :, c] + delta, 0, 255)

    return Image.fromarray(arr.astype(np.uint8), "RGBA")


def draw_frog_cutout(sci: str, com: str, morph: str, base_rgb: tuple, dark_rgb: tuple, accent_rgb: tuple, pattern: str, pose: int = 1) -> Image.Image:
    """
    Render an Edo-period kachō-e / naturalist watercolor & sumi-e ink illustration
    using smooth organic Catmull-Rom spline anatomy at 2x supersampling.
    """
    W, H = 960, 720
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    seed = int(hashlib.md5(f"{sci}-{pose}".encode()).hexdigest()[:8], 16)
    rng = random.Random(seed)

    ink = (36, 30, 24, 242)
    ink_soft = (48, 40, 32, 165)
    b_col = (*base_rgb, 255)
    d_col = (*dark_rgb, 240)
    a_col = (*accent_rgb, 250)
    belly_col = (
        min(248, int(accent_rgb[0] * 0.90 + 28)),
        min(245, int(accent_rgb[1] * 0.90 + 24)),
        min(232, int(accent_rgb[2] * 0.85 + 20)),
        255,
    )

    # Morphological variations (snout sharpness, back hump height, body bulk)
    if morph == "toad":
        hump_dy, belly_drop, snout_len, eye_r = -42, 42, -18, 30
    elif morph == "narrow":
        hump_dy, belly_drop, snout_len, eye_r = -36, 38, 28, 20
    elif morph == "truefrog":
        hump_dy, belly_drop, snout_len, eye_r = -22, 18, 14, 31
    elif morph == "spadefoot":
        hump_dy, belly_drop, snout_len, eye_r = -34, 34, -12, 32
    elif morph == "chorus":
        hump_dy, belly_drop, snout_len, eye_r = -10, 8, 8, 25
    else:  # treefrog
        hump_dy, belly_drop, snout_len, eye_r = -16, 12, 4, 32

    if pose == 1:
        # =====================================================================
        # POSE 1: Perched / Resting Naturalist Profile (3/4 view facing left)
        # =====================================================================
        # 1. Far-side forelimb (tucked slightly left-front)
        far_arm_ctrl = [
            (310, 415), (275, 465), (242, 515), (212, 522),
            (252, 528), (295, 518), (332, 455),
        ]
        far_arm_poly = catmull_rom_chain(far_arm_ctrl, closed=True)
        d.polygon(far_arm_poly, fill=d_col)
        draw_sumi_stroke(d, far_arm_poly, ink, min_w=3.0, max_w=6.0, taper=False)

        # 2. Continuous organic body + head + snout + throat contour
        sx = 185 - snout_len  # Snout tip X
        body_ctrl = [
            (sx, 338),                         # Snout tip
            (sx + 28, 286),                    # Canthus rostralis (snout bridge)
            (272, 246),                        # Supraorbital brow mound
            (355, 232 + hump_dy * 0.5),        # Suprascapular back arch
            (485, 224 + hump_dy),              # Dorsal sacral hump
            (615, 268 + hump_dy * 0.4),        # Urostyle slope toward rear
            (695, 362),                        # Posterior vent curve
            (668, 442 + belly_drop * 0.4),     # Lower flank
            (525, 468 + belly_drop),           # Soft rounded abdomen
            (365, 458 + belly_drop * 0.7),     # Chest / pectoral curve
            (262, 434 + belly_drop * 0.4),     # Inflated calling throat sac
            (sx + 18, 384),                    # Lower jaw lip
        ]
        body_poly = catmull_rom_chain(body_ctrl, closed=True)
        d.polygon(body_poly, fill=b_col)

        # 3. Cream/buff underbelly & vocal sac wash inside the body
        belly_ctrl = [
            (sx + 16, 376),
            (275, 368),
            (425, 382),
            (585, 398),
            (668, 435 + belly_drop * 0.4),
            (525, 466 + belly_drop),
            (365, 456 + belly_drop * 0.7),
            (262, 432 + belly_drop * 0.4),
        ]
        belly_poly = catmull_rom_chain(belly_ctrl, closed=True)
        d.polygon(belly_poly, fill=belly_col)

        # 4. Species diagnostic markings on torso & head
        if pattern == "stripe":
            stripe_pts = catmull_rom_chain([(sx + 12, 355), (325, 352), (485, 372), (635, 395)], closed=False)
            draw_sumi_stroke(d, stripe_pts, a_col, min_w=10.0, max_w=18.0, taper=True)
            draw_sumi_stroke(d, [(x, y + 8) for x, y in stripe_pts], d_col, min_w=4.0, max_w=8.0, taper=True)
        elif pattern == "dorsolateral":
            ridge_pts = catmull_rom_chain([(315, 272), (455, 258 + hump_dy * 0.6), (645, 338)], closed=False)
            draw_sumi_stroke(d, ridge_pts, a_col, min_w=8.0, max_w=14.0, taper=True)
            draw_sumi_stroke(d, [(x, y + 6) for x, y in ridge_pts], d_col, min_w=4.0, max_w=7.0, taper=True)
        elif pattern == "midstripe":
            mid_pts = catmull_rom_chain([(255, 252), (445, 228 + hump_dy), (675, 345)], closed=False)
            draw_sumi_stroke(d, mid_pts, a_col, min_w=7.0, max_w=12.0, taper=True)
        elif pattern == "eyemask":
            mask_ctrl = [(sx + 10, 342), (265, 295), (355, 312), (345, 358), (245, 362)]
            d.polygon(catmull_rom_chain(mask_ctrl, closed=True), fill=d_col)
        elif pattern == "xcross":
            c1 = catmull_rom_chain([(365, 245), (455, 295), (555, 345)], closed=False)
            c2 = catmull_rom_chain([(375, 345), (455, 295), (545, 245)], closed=False)
            draw_sumi_stroke(d, c1, d_col, min_w=8.0, max_w=16.0, taper=True)
            draw_sumi_stroke(d, c2, d_col, min_w=8.0, max_w=16.0, taper=True)
        elif pattern == "tristripes":
            for dy_off in (-28, 4, 36):
                sp = catmull_rom_chain([(335, 278 + dy_off), (475, 272 + dy_off + hump_dy * 0.4), (625, 335 + dy_off)], closed=False)
                draw_sumi_stroke(d, sp, d_col, min_w=8.0, max_w=15.0, taper=True)
        elif pattern in ("spots", "blotches", "warts", "lichen", "mottled", "squares", "triangle"):
            if pattern == "triangle":
                tri = catmull_rom_chain([(265, 252), (325, 252), (298, 298)], closed=True)
                d.polygon(tri, fill=d_col, outline=ink)
            spots = [
                (385, 265 + hump_dy * 0.5, 28, 18),
                (465, 255 + hump_dy * 0.7, 36, 22),
                (545, 282 + hump_dy * 0.4, 32, 20),
                (425, 318, 26, 17),
                (515, 332, 30, 19),
                (602, 325, 24, 16),
            ]
            for mx, my, rx_s, ry_s in spots:
                jx = mx + rng.randint(-12, 12)
                jy = int(my + rng.randint(-8, 8))
                blob = catmull_rom_chain([
                    (jx - rx_s, jy),
                    (jx, jy - ry_s),
                    (jx + rx_s, jy - 2),
                    (jx + 4, jy + ry_s),
                ], closed=True)
                d.polygon(blob, fill=d_col)
                draw_sumi_stroke(d, blob, ink_soft, min_w=2.0, max_w=4.0, taper=False)
                if pattern == "warts":
                    d.ellipse([jx - 5, jy - 5, jx + 5, jy + 5], fill=a_col)

        # Parotoid gland behind eye for True Toads
        if morph == "toad":
            parotoid = catmull_rom_chain([(305, 268), (355, 256), (392, 282), (345, 298)], closed=True)
            d.polygon(parotoid, fill=d_col)
            draw_sumi_stroke(d, parotoid, ink, min_w=3.0, max_w=5.0, taper=False)

        # Outline the main body with confident sumi-e brush linework
        draw_sumi_stroke(d, body_poly, ink, min_w=4.0, max_w=8.5, taper=False)

        # 5. Folded Z-shaped Hind Leg (Femur + Tibiofibula + Webbed Pes)
        hind_leg_ctrl = [
            (495, 365),   # Hip joint
            (615, 318),   # Upper knee arch
            (728, 368),   # Posterior heel bend
            (715, 452),   # Lower calf / ankle
            (595, 492),   # Tarsus base
            (465, 512),   # Forward foot arch
            (455, 482),   # Inner ankle
            (545, 442),   # Knee crease
        ]
        hind_leg_poly = catmull_rom_chain(hind_leg_ctrl, closed=True)
        d.polygon(hind_leg_poly, fill=b_col)
        # Hind leg dark crossbars
        for bx_bar in (565, 635, 688):
            bar_pts = catmull_rom_chain([(bx_bar - 18, 345), (bx_bar + 5, 395), (bx_bar + 22, 455)], closed=False)
            draw_sumi_stroke(d, bar_pts, d_col, min_w=10.0, max_w=18.0, taper=True)
        draw_sumi_stroke(d, hind_leg_poly, ink, min_w=4.0, max_w=7.5, taper=False)
        # Inner thigh fold line
        knee_crease = catmull_rom_chain([(485, 448), (575, 412), (668, 428)], closed=False)
        draw_sumi_stroke(d, knee_crease, ink, min_w=3.0, max_w=6.0, taper=True)

        # Hind toes fanning forward
        for ti, (tx_end, ty_end) in enumerate([(385, 518), (408, 535), (442, 546), (485, 548)]):
            toe_pts = catmull_rom_chain([(495 + ti * 12, 498), ((495 + tx_end) * 0.5, (498 + ty_end) * 0.5 - 4), (tx_end, ty_end)], closed=False)
            draw_sumi_stroke(d, toe_pts, b_col, min_w=10.0, max_w=14.0, taper=True)
            draw_sumi_stroke(d, toe_pts, ink, min_w=3.0, max_w=5.0, taper=True)
            if morph == "treefrog":
                d.ellipse([tx_end - 11, ty_end - 9, tx_end + 11, ty_end + 9], fill=a_col, outline=ink, width=3)

        # 6. Near-side Forelimb (Humerus + Radioulna + Hand with 4 fingers)
        fore_leg_ctrl = [
            (342, 382),   # Shoulder
            (318, 445),   # Anterior forearm
            (292, 518),   # Wrist front
            (338, 526),   # Wrist back
            (372, 462),   # Elbow rear
            (388, 398),   # Axilla
        ]
        fore_leg_poly = catmull_rom_chain(fore_leg_ctrl, closed=True)
        d.polygon(fore_leg_poly, fill=b_col)
        draw_sumi_stroke(d, fore_leg_poly, ink, min_w=3.5, max_w=7.0, taper=False)

        for fi, (fx_end, fy_end) in enumerate([(238, 528), (258, 544), (288, 552), (322, 548)]):
            f_pts = catmull_rom_chain([(308 + fi * 6, 518), (fx_end, fy_end)], closed=False)
            draw_sumi_stroke(d, f_pts, b_col, min_w=9.0, max_w=13.0, taper=True)
            draw_sumi_stroke(d, f_pts, ink, min_w=2.8, max_w=4.5, taper=True)
            if morph == "treefrog":
                d.ellipse([fx_end - 11, fy_end - 9, fx_end + 11, fy_end + 9], fill=a_col, outline=ink, width=3)

        # 7. Facial Anatomy: Mouth, Nostril, Tympanum, and Golden Amphibian Eye
        mouth_pts = catmull_rom_chain([(sx + 2, 344), (248, 364), (328, 354)], closed=False)
        draw_sumi_stroke(d, mouth_pts, ink, min_w=3.5, max_w=6.5, taper=True)
        # Nostril
        d.ellipse([sx + 24, 304, sx + 36, 314], fill=ink)

        # Tympanum membrane behind eye
        tx, ty = 326, 314
        tr = int(eye_r * 0.68)
        d.ellipse([tx - tr, ty - tr, tx + tr, ty + tr], fill=d_col, outline=ink, width=4)
        d.ellipse([tx - 6, ty - 6, tx + 6, ty + 6], fill=a_col)
        # Supratympanic fold curving over the ear
        st_fold = catmull_rom_chain([(292, 282), (332, 286), (362, 326)], closed=False)
        draw_sumi_stroke(d, st_fold, ink, min_w=3.0, max_w=6.5, taper=True)

        # Eye positioning
        ex, ey = 266, 266

    else:
        # =====================================================================
        # POSE 2: Dynamic Mid-Leap Posture (Outstretched Hind & Fore Limbs)
        # =====================================================================
        sx = 155 - snout_len
        # Extended trailing hind legs (pair)
        for dy_leg, fill_c in [(-28, d_col), (14, b_col)]:
            h_ctrl = [
                (520, 295 + dy_leg),
                (635, 320 + dy_leg),
                (745, 395 + dy_leg),
                (825, 465 + dy_leg),
                (795, 488 + dy_leg),
                (695, 425 + dy_leg),
                (585, 365 + dy_leg),
                (495, 342 + dy_leg),
            ]
            h_poly = catmull_rom_chain(h_ctrl, closed=True)
            d.polygon(h_poly, fill=fill_c)
            draw_sumi_stroke(d, h_poly, ink, min_w=3.5, max_w=6.5, taper=False)
            # Splayed webbed hind toes
            fx_base, fy_base = 810, 476 + dy_leg
            for t_ang in (-18, 2, 22, 42):
                rad = math.radians(t_ang)
                tx_e = fx_base + int(62 * math.cos(rad))
                ty_e = fy_base + int(62 * math.sin(rad))
                draw_sumi_stroke(d, [(fx_base, fy_base), (tx_e, ty_e)], fill_c, min_w=6.0, max_w=10.0, taper=True)
                draw_sumi_stroke(d, [(fx_base, fy_base), (tx_e, ty_e)], ink, min_w=2.5, max_w=4.0, taper=True)
                if morph == "treefrog":
                    d.ellipse([tx_e - 9, ty_e - 8, tx_e + 9, ty_e + 8], fill=a_col, outline=ink, width=3)

        # Streamlined airborne body arch
        leap_ctrl = [
            (sx, 245),
            (sx + 35, 198),
            (255, 172),
            (385, 178 + hump_dy * 0.4),
            (535, 232),
            (575, 315),
            (465, 352),
            (325, 338),
            (225, 308),
            (sx + 18, 282),
        ]
        leap_poly = catmull_rom_chain(leap_ctrl, closed=True)
        d.polygon(leap_poly, fill=b_col)

        belly_leap = catmull_rom_chain([
            (sx + 20, 276), (265, 268), (415, 292), (545, 315),
            (465, 350), (325, 336), (225, 306),
        ], closed=True)
        d.polygon(belly_leap, fill=belly_col)

        if pattern in ("stripe", "dorsolateral", "midstripe"):
            sp = catmull_rom_chain([(sx + 18, 258), (335, 248), (525, 288)], closed=False)
            draw_sumi_stroke(d, sp, a_col, min_w=8.0, max_w=15.0, taper=True)
        else:
            for mx, my in [(345, 215), (425, 235), (485, 265), (385, 262)]:
                blob = catmull_rom_chain([(mx - 22, my), (mx, my - 14), (mx + 22, my), (mx, my + 14)], closed=True)
                d.polygon(blob, fill=d_col)

        draw_sumi_stroke(d, leap_poly, ink, min_w=4.0, max_w=8.0, taper=False)

        # Forward reaching forelimbs
        for dy_arm in (-12, 28):
            f_pts = catmull_rom_chain([(265, 295 + dy_arm), (195, 345 + dy_arm), (132, 378 + dy_arm)], closed=False)
            draw_sumi_stroke(d, f_pts, b_col, min_w=16.0, max_w=24.0, taper=True)
            draw_sumi_stroke(d, f_pts, ink, min_w=3.5, max_w=6.0, taper=True)
            for tf in (-18, 0, 18):
                tx_f, ty_f = 96, 385 + dy_arm + tf
                draw_sumi_stroke(d, [(132, 378 + dy_arm), (tx_f, ty_f)], ink, min_w=2.5, max_w=4.5, taper=True)
                if morph == "treefrog":
                    d.ellipse([tx_f - 9, ty_f - 8, tx_f + 9, ty_f + 8], fill=a_col, outline=ink, width=3)

        mouth_pts = catmull_rom_chain([(sx + 4, 252), (225, 268), (295, 260)], closed=False)
        draw_sumi_stroke(d, mouth_pts, ink, min_w=3.5, max_w=6.0, taper=True)
        ex, ey = 238, 192

    # Shared Prominent Amphibian Eye (Metallic Gold/Copper Iris + Pupil)
    d.ellipse([ex - eye_r - 6, ey - eye_r - 6, ex + eye_r + 6, ey + eye_r + 6], fill=b_col, outline=ink, width=5)
    d.ellipse([ex - eye_r, ey - eye_r, ex + eye_r, ey + eye_r], fill=(238, 186, 48, 255), outline=ink, width=4)
    # Subtle copper outer iris ring
    d.arc([ex - eye_r + 3, ey - eye_r + 3, ex + eye_r - 3, ey + eye_r - 3], start=0, end=360, fill=(186, 118, 28, 190), width=4)
    if morph == "spadefoot":
        d.ellipse([ex - 7, ey - int(eye_r * 0.78), ex + 7, ey + int(eye_r * 0.78)], fill=(16, 16, 16, 255))
    else:
        d.ellipse([ex - int(eye_r * 0.68), ey - int(eye_r * 0.44), ex + int(eye_r * 0.68), ey + int(eye_r * 0.44)], fill=(16, 16, 16, 255))
    # Specular highlight
    d.ellipse([ex - int(eye_r * 0.45), ey - int(eye_r * 0.55), ex - int(eye_r * 0.12), ey - int(eye_r * 0.22)], fill=(255, 255, 255, 245))

    # Apply kachō-e watercolor wash texture
    im = apply_kacho_e_watercolor(im, seed)

    # Crop to bounding box and downsample 2x -> 640px max dimension for razor-sharp edges
    bbox = im.getchannel("A").getbbox()
    if bbox:
        pad = 18
        bbox = (max(0, bbox[0] - pad), max(0, bbox[1] - pad), min(W, bbox[2] + pad), min(H, bbox[3] + pad))
        im = im.crop(bbox)

    cw, ch = im.size
    scale = 580.0 / max(cw, ch)
    im = im.resize((max(1, int(round(cw * scale))), max(1, int(round(ch * scale)))), Image.LANCZOS)
    return im


def main() -> None:
    # 1. Generate Frog Logos & Icons
    img_dir = ROOT / "homepage" / "images"
    img_dir.mkdir(parents=True, exist_ok=True)
    (ROOT / "assets").mkdir(parents=True, exist_ok=True)
    (ROOT / "frontend").mkdir(parents=True, exist_ok=True)

    generate_frog_icon_svg(img_dir / "bird.svg")

    icon_128 = draw_frog_emblem(128)
    icon_85 = draw_frog_emblem(85)
    icon_64 = draw_frog_emblem(64)

    icon_85.save(img_dir / "bird.png", "PNG")
    icon_128.save(ROOT / "assets" / "favicon.png", "PNG")
    icon_128.save(ROOT / "frontend" / "favicon.png", "PNG")
    icon_64.save(img_dir / "favicon.ico", format="ICO", sizes=[(32, 32), (64, 64)])
    icon_64.save(ROOT / "frontend" / "favicon.ico", format="ICO", sizes=[(32, 32), (64, 64)])

    generate_bnp_banner(img_dir / "bnp.png")
    print("✓ Generated FrogNet-Pi logos & icons (bnp.png, bird.png, bird.svg, favicon.png, favicon.ico)")

    # 2. Generate Empty Lily Pad Illustrations (nest.webp, lilypad.webp, nest-eggs.webp)
    generate_empty_lilypad(ROOT / "frontend" / "nest.webp", with_bud=False)
    generate_empty_lilypad(ROOT / "frontend" / "lilypad.webp", with_bud=False)
    generate_empty_lilypad(ROOT / "frontend" / "nest-eggs.webp", with_bud=True)
    print("✓ Generated empty lily pad illustrations (nest.webp, lilypad.webp, nest-eggs.webp)")

    # 3. Generate all 41 Frog & Toad species cutout illustrations (Resting + Leaping poses)
    illus_dir = ROOT / "assets" / "illustrations"
    illus_dir.mkdir(parents=True, exist_ok=True)
    for sci, com, morph, base_rgb, dark_rgb, accent_rgb, pattern in SPECIES_PROFILES:
        slug = slugify(sci)
        im1 = draw_frog_cutout(sci, com, morph, base_rgb, dark_rgb, accent_rgb, pattern, pose=1)
        im1.save(illus_dir / f"{slug}.png", "PNG")
        im2 = draw_frog_cutout(sci, com, morph, base_rgb, dark_rgb, accent_rgb, pattern, pose=2)
        im2.save(illus_dir / f"{slug}-2.png", "PNG")
    print(f"✓ Generated {len(SPECIES_PROFILES) * 2} frog & toad illustrations across {len(SPECIES_PROFILES)} species")


if __name__ == "__main__":
    main()
