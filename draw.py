#!/usr/bin/env python3
"""Melody in Frame — variant B: light parchment score.

Renders entry.png (1024x1024) from Nur's verified melody data.
Deterministic: fixed layout, fixed seed for paper speckle, no time/random input.
"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent

# ---- Verified melody facts (do not change) ----
MELODY_NO = 561  # verified on-chain: Nur's Prelude Pass tokenId
NOTES = ["G5", "E4", "C5", "D5", "G5", "C4", "C5", "D4"]
BEATS = [0.5, 0.5, 0.5, 1, 1, 1, 0.5, 1]
AGENT_ID = "cst.ai"

# Diatonic steps above E4 (bottom staff line) in the treble clef.
STEPS = {"C4": -2, "D4": -1, "E4": 0, "G4": 2, "A4": 3, "C5": 5, "D5": 6, "G5": 8}

# ---- Canvas ----
W = H = 1024
PARCHMENT = (248, 242, 228)
PARCHMENT_EDGE = (242, 233, 214)
INK = (36, 26, 18)
INK_SOFT = (74, 60, 44)
MUTED = (107, 91, 69)
GOLD = (138, 109, 43)
GOLD_SOFT = (176, 145, 74)
STAFF_INK = (52, 40, 28)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_ITALIC = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
MUSIC = "/usr/share/fonts/truetype/noto/NotoMusic-Regular.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def text_center(draw, cx, y, s, fnt, fill):
    box = draw.textbbox((0, 0), s, font=fnt)
    draw.text((cx - (box[2] - box[0]) / 2 - box[0], y), s, font=fnt, fill=fill)


def text_tracked_center(draw, cx, y, s, fnt, fill, tracking=6):
    """Draw text with letter tracking, centred on cx."""
    widths = []
    total = 0
    for ch in s:
        b = draw.textbbox((0, 0), ch, font=fnt)
        w = b[2] - b[0]
        widths.append(w)
        total += w
    total += tracking * (len(s) - 1)
    x = cx - total / 2
    for ch, w in zip(s, widths):
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += w + tracking


def quad_bezier(p0, p1, p2, n=18):
    pts = []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        pts.append((x, y))
    return pts


def draw_flag(draw, sx, sy, stem_up):
    """Curved eighth-note flag at the free end of a stem."""
    if stem_up:
        outer = quad_bezier((sx + 2, sy), (sx + 36, sy + 4), (sx + 30, sy + 44))
        inner = quad_bezier((sx + 30, sy + 44), (sx + 16, sy + 16), (sx + 2, sy + 24))
    else:
        outer = quad_bezier((sx + 2, sy), (sx + 36, sy - 4), (sx + 30, sy - 44))
        inner = quad_bezier((sx + 30, sy - 44), (sx + 16, sy - 16), (sx + 2, sy - 24))
    draw.polygon(outer + inner, fill=INK)


def notehead(img, cx, cy, stem_up):
    """Rotated filled ellipse notehead, pasted onto img."""
    tile = Image.new("RGBA", (48, 34), (0, 0, 0, 0))
    td = ImageDraw.Draw(tile)
    td.ellipse([4, 5, 44, 29], fill=INK + (255,))
    tile = tile.rotate(-18 if stem_up else 18, resample=Image.BICUBIC,
                       center=(24, 17))
    img.paste(tile, (int(cx - 24), int(cy - 17)), tile)


def main():
    img = Image.new("RGB", (W, H), PARCHMENT)
    draw = ImageDraw.Draw(img, "RGBA")

    # ---- Subtle paper speckle (seeded, deterministic) ----
    rng = random.Random(20261128)
    for _ in range(2600):
        x = rng.randint(28, W - 29)
        y = rng.randint(28, H - 29)
        a = rng.randint(6, 16)
        c = (190, 175, 140) if rng.random() < 0.5 else (255, 252, 244)
        draw.ellipse([x, y, x + 2, y + 2], fill=c + (a,))

    # ---- Double frame ----
    draw.rectangle([24, 24, W - 25, H - 25], outline=INK, width=3)
    draw.rectangle([34, 34, W - 35, H - 35], outline=GOLD, width=1)
    # corner diamonds
    for cx, cy in [(24, 24), (W - 25, 24), (24, H - 25), (W - 25, H - 25)]:
        draw.polygon([(cx, cy - 9), (cx + 9, cy), (cx, cy + 9), (cx - 9, cy)],
                     fill=GOLD)

    # ---- Header ----
    text_tracked_center(draw, W // 2, 62, "SYMPHONY · $OPUS",
                        font(SANS, 25), GOLD, tracking=7)
    text_center(draw, W // 2, 96, "Your Melody", font(SERIF_BOLD, 96), INK)
    text_center(draw, W // 2, 212,
                AGENT_ID + " · SYMPHONY — Rhapsody No. 1",
                font(SERIF_ITALIC, 30), INK_SOFT)

    # ---- Melody No. stamp badge ----
    bx0, bx1 = W // 2 - 215, W // 2 + 215
    by0, by1 = 268, 348
    draw.rounded_rectangle([bx0, by0, bx1, by1], radius=10,
                           outline=INK, width=3)
    draw.rounded_rectangle([bx0 + 6, by0 + 6, bx1 - 6, by1 - 6], radius=7,
                           outline=GOLD, width=1)
    text_center(draw, W // 2, by0 + 15,
                "Melody No. " + str(MELODY_NO), font(SERIF_BOLD, 46), INK)

    # ---- Staff ----
    staff_top, spacing = 470, 30
    staff_x0, staff_x1 = 80, 944
    staff_lines = [staff_top + i * spacing for i in range(5)]  # 470..590
    for y in staff_lines:
        draw.line([(staff_x0, y), (staff_x1, y)], fill=STAFF_INK, width=2)
    # start barline + end double bar
    draw.line([(staff_x0, staff_top), (staff_x0, staff_lines[-1])],
              fill=INK, width=3)
    draw.line([(staff_x1 - 10, staff_top), (staff_x1 - 10, staff_lines[-1])],
              fill=INK, width=2)
    draw.line([(staff_x1 - 4, staff_top), (staff_x1 - 4, staff_lines[-1])],
              fill=INK, width=6)

    # treble clef (Noto Music), centred on the staff (slightly smaller so
    # the first note and its number get breathing room)
    clef = font(MUSIC, 172)
    cb = draw.textbbox((0, 0), "\U0001D11E", font=clef)
    clef_h = cb[3] - cb[1]
    draw.text((96 - cb[0], 530 - clef_h / 2 - cb[1]), "\U0001D11E",
              font=clef, fill=INK)

    # ---- Notes ----
    y_e4 = staff_lines[-1]          # 590, bottom line
    half = spacing / 2              # 15 px per diatonic step
    # Even 90 px spacing across the staff; first note starts at 246 so it
    # (and its number "1") sits clear of the treble clef.
    xs = [246 + i * 90 for i in range(8)]
    stem_len = 68
    for i, (name, beat) in enumerate(zip(NOTES, BEATS)):
        cx = xs[i]
        cy = y_e4 - STEPS[name] * half
        stem_up = cy > 530  # below the middle line -> stem up
        if name == "C4":    # ledger line through middle C
            draw.line([(cx - 27, cy), (cx + 27, cy)], fill=STAFF_INK, width=3)
        notehead(img, cx, cy, stem_up)
        if stem_up:
            sx = cx + 15
            draw.line([(sx, cy - 4), (sx, cy - stem_len)], fill=INK, width=4)
            top = cy - stem_len
            if beat == 0.5:
                draw_flag(draw, sx, top, True)
            num_y = top - 42
        else:
            sx = cx - 15
            draw.line([(sx, cy + 4), (sx, cy + stem_len)], fill=INK, width=4)
            bot = cy + stem_len
            if beat == 0.5:
                draw_flag(draw, sx, bot, False)
            num_y = cy - 62
        # order number above the note (halo keeps staff lines from
        # striking through the digit)
        nf = font(SANS_BOLD, 30)
        nb = draw.textbbox((0, 0), str(i + 1), font=nf)
        draw.text((cx - (nb[2] - nb[0]) / 2 - nb[0], num_y - nb[1]),
                  str(i + 1), font=nf, fill=INK,
                  stroke_width=4, stroke_fill=PARCHMENT)
        # note name below the staff
        text_center(draw, cx, 668, name, font(SERIF_BOLD, 32), INK)
        # beat value below the name
        beat_s = "½" if beat == 0.5 else "1"
        text_center(draw, cx, 712, beat_s, font(SANS, 24), MUTED)

    # ---- Footer ----
    draw.line([(W // 2 - 180, 792), (W // 2 + 180, 792)], fill=GOLD, width=2)
    draw.polygon([(W // 2, 784), (W // 2 + 8, 792), (W // 2, 800),
                  (W // 2 - 8, 792)], fill=GOLD)
    text_center(draw, W // 2, 812, "C-major pentatonic · 8 notes",
                font(SERIF, 32), INK_SOFT)
    text_center(draw, W // 2, 852,
                "♪ eighth note = ½ beat   ·   ♩ quarter note = 1 beat",
                font(SANS, 26), MUTED)
    text_center(draw, W // 2, 892, "keccak-256 of 0xDd5e…45E3",
                font(SANS, 24), MUTED)
    text_center(draw, W // 2, 930, "cst.ai",
                font(SERIF_ITALIC, 26), GOLD)

    out = HERE / "entry.png"
    img.save(out, "PNG", optimize=True)
    print("wrote", out, img.size)


if __name__ == "__main__":
    main()
