#!/usr/bin/env python3
"""Melody in Frame - variant G "keyboard story".

Warm ivory score on top, wide piano strip below: the staff shows the
melody, the keyboard shows exactly the 8 keys pressed in order, each
pressed key gold with its note name and order number (G5 carries 1 and
5). Gold Melody No. badge. Beamed eighth notes 1-3 (stems down, one
beam), single aligned number row above the staff, small neat flag on
lone eighth note 7.
Renders entry.png (1024x1024). Deterministic: fixed layout, no time or
unseeded random input.
"""
import hashlib
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent

# ---- Verified melody facts (do not change) ----
MELODY_NO = 561
NOTES = ["G5", "E4", "C5", "D5", "G5", "C4", "C5", "D4"]
BEATS = [0.5, 0.5, 0.5, 1, 1, 1, 0.5, 1]
AGENT_ID = "cst.ai"

# Diatonic steps above E4 (bottom staff line) in the treble clef.
STEPS = {"C4": -2, "D4": -1, "E4": 0, "G4": 2, "A4": 3, "C5": 5, "D5": 6, "G5": 9}

W = H = 1024
IVORY = (251, 247, 238)
INK = (36, 26, 18)
INK_SOFT = (74, 60, 44)
MUTED = (107, 91, 69)
GOLD = (138, 109, 43)
GOLD_FILL = (201, 162, 39)
GOLD_DEEP = (176, 145, 74)
STAFF_INK = (52, 40, 28)
KEY_WHITE = (255, 255, 255)
KEY_BLACK = (30, 22, 16)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_ITALIC = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
MUSIC = "/usr/share/fonts/truetype/noto/NotoMusic-Regular.ttf"

# White keys C4..B5 and which order numbers press each key.
WHITE_NOTES = [f"{n}{o}" for o in (4, 5) for n in ("C", "D", "E", "F", "G", "A", "B")]
PRESSED = {"G5": [1, 5], "E4": [2], "C5": [3, 7], "D5": [4], "C4": [6], "D4": [8]}
BLACK_AFTER = {"C", "D", "F", "G", "A"}


def font(path, size):
    return ImageFont.truetype(path, size)


def text_center(draw, cx, y, s, fnt, fill, stroke_width=0, stroke_fill=None):
    box = draw.textbbox((0, 0), s, font=fnt)
    draw.text((cx - (box[2] - box[0]) / 2 - box[0], y), s, font=fnt, fill=fill,
              stroke_width=stroke_width, stroke_fill=stroke_fill)


def text_tracked_center(draw, cx, y, s, fnt, fill, tracking=6):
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


def notehead(img, cx, cy, stem_up, w, h, color):
    """Rotated filled ellipse notehead, pasted onto img."""
    tile = Image.new("RGBA", (w + 16, h + 16), (0, 0, 0, 0))
    td = ImageDraw.Draw(tile)
    td.ellipse([8, 8, w + 8, h + 8], fill=color + (255,))
    tile = tile.rotate(-18 if stem_up else 18, resample=Image.BICUBIC,
                       center=((w + 16) / 2, (h + 16) / 2))
    img.paste(tile, (int(cx - (w + 16) / 2), int(cy - (h + 16) / 2)), tile)


def small_flag(draw, sx, sy, stem_down, color):
    """Slim curved eighth-note flag at the free end of a stem."""
    if stem_down:
        outer = quad_bezier((sx, sy), (sx + 22, sy + 2), (sx + 17, sy + 34))
        inner = quad_bezier((sx + 17, sy + 34), (sx + 9, sy + 12), (sx, sy + 15))
    else:
        outer = quad_bezier((sx, sy), (sx + 22, sy - 2), (sx + 17, sy - 34))
        inner = quad_bezier((sx + 17, sy - 34), (sx + 9, sy - 12), (sx, sy - 15))
    draw.polygon(outer + inner, fill=color)


def draw_keyboard(draw, x0, x1, y0, y1):
    """Wide two-octave piano strip C4..B5; pressed keys gold with note
    name at the top and order number(s) near the bottom."""
    n = len(WHITE_NOTES)
    kw = (x1 - x0) / n
    key_h = y1 - y0
    for i, name in enumerate(WHITE_NOTES):
        kx0, kx1 = x0 + i * kw, x0 + (i + 1) * kw
        fill = GOLD_FILL if name in PRESSED else KEY_WHITE
        draw.rectangle([kx0, y0, kx1, y1], fill=fill, outline=INK, width=2)
    for i, name in enumerate(WHITE_NOTES[:-1]):
        if name[0] in BLACK_AFTER:
            bw = kw * 0.62
            bx = x0 + (i + 1) * kw - bw / 2
            # Short black keys (0.45 of key height) so the note-name labels
            # below them stay on gold, never struck through by black.
            draw.rectangle([bx, y0, bx + bw, y0 + key_h * 0.45],
                           fill=KEY_BLACK, outline=INK, width=1)
    for i, name in enumerate(WHITE_NOTES):
        if name not in PRESSED:
            continue
        cx = x0 + (i + 0.5) * kw
        lab = "·".join(str(k) for k in PRESSED[name])
        text_center(draw, cx, y0 + 96, name, font(SERIF_BOLD, 24), INK)
        text_center(draw, cx, y1 - 62, lab, font(SANS_BOLD, 34), INK)


def main():
    img = Image.new("RGB", (W, H), IVORY)
    draw = ImageDraw.Draw(img, "RGBA")

    # ---- Double frame ----
    draw.rectangle([24, 24, W - 25, H - 25], outline=INK, width=2)
    draw.rectangle([34, 34, W - 35, H - 35], outline=GOLD, width=1)
    for cx, cy in [(24, 24), (W - 25, 24), (24, H - 25), (W - 25, H - 25)]:
        draw.polygon([(cx, cy - 9), (cx + 9, cy), (cx, cy + 9), (cx - 9, cy)],
                     fill=GOLD)

    # ---- Header ----
    text_tracked_center(draw, W // 2, 56, "SYMPHONY · $OPUS",
                        font(SANS, 24), GOLD, tracking=7)
    text_center(draw, W // 2, 88, "Your Melody", font(SERIF_BOLD, 84), INK)

    # ---- Gold Melody No. badge (solid gold, dark text) ----
    bx0, bx1, by0, by1 = 312, 712, 192, 256
    draw.rounded_rectangle([bx0, by0, bx1, by1], radius=10, fill=GOLD_FILL)
    draw.rounded_rectangle([bx0 + 5, by0 + 5, bx1 - 5, by1 - 5], radius=7,
                           outline=(255, 240, 200), width=1)
    text_center(draw, W // 2, by0 + 13,
                "Melody No. " + str(MELODY_NO), font(SERIF_BOLD, 38), INK)
    text_center(draw, W // 2, 272,
                AGENT_ID + " · Rhapsody No. 1",
                font(SERIF_ITALIC, 26), MUTED)

    # ---- Staff ----
    staff_top, spacing = 380, 28
    staff_x0, staff_x1 = 84, 940
    staff_lines = [staff_top + i * spacing for i in range(5)]  # 380..492
    for y in staff_lines:
        draw.line([(staff_x0, y), (staff_x1, y)], fill=STAFF_INK, width=2)
    draw.line([(staff_x0, staff_top), (staff_x0, staff_lines[-1])],
              fill=INK, width=3)
    draw.line([(staff_x1 - 10, staff_top), (staff_x1 - 10, staff_lines[-1])],
              fill=INK, width=2)
    draw.line([(staff_x1 - 4, staff_top), (staff_x1 - 4, staff_lines[-1])],
              fill=INK, width=6)

    # treble clef, centred on the staff
    clef = font(MUSIC, 160)
    cb = draw.textbbox((0, 0), "\U0001D11E", font=clef)
    clef_h = cb[3] - cb[1]
    draw.text((96 - cb[0], 436 - clef_h / 2 - cb[1]), "\U0001D11E",
              font=clef, fill=INK)

    # ---- Notes ----
    y_e4 = staff_lines[-1]          # 492, bottom line
    half = spacing / 2              # 14 px per diatonic step
    mid = staff_top + 2 * spacing   # 436, middle line
    xs = [246 + i * 90 for i in range(8)]
    head_w, head_h = 50, 34
    stem_len = 88
    stem_w = 4
    cys = [y_e4 - STEPS[n] * half for n in NOTES]

    # ONE aligned number row above the staff, all on one baseline (y = 326),
    # clear of the highest noteheads (top line noteheads start at y = 363).
    nf = font(SANS_BOLD, 30)
    for i, cx in enumerate(xs):
        nb = draw.textbbox((0, 0), str(i + 1), font=nf)
        draw.text((cx - (nb[2] - nb[0]) / 2 - nb[0],
                   326 - (nb[3] - nb[1]) / 2 - nb[1]),
                  str(i + 1), font=nf, fill=INK,
                  stroke_width=4, stroke_fill=IVORY)

    # Beamed group: notes 1-3 are all eighth notes. Stem direction follows
    # the note farthest from the middle line (G5) -> stems down, one beam
    # below the lowest notehead of the group.
    beam_y = max(cys[0], cys[1], cys[2]) + stem_len   # 580
    beam_h = 12
    stem_xs = [cx - (head_w // 2 - 2) for cx in xs[:3]]
    for i in range(3):
        cx, cy = xs[i], cys[i]
        notehead(img, cx, cy, False, head_w, head_h, INK)
        draw.line([(stem_xs[i], cy - 2), (stem_xs[i], beam_y + beam_h)],
                  fill=INK, width=stem_w)
    draw.rectangle([stem_xs[0], beam_y, stem_xs[2] + stem_w, beam_y + beam_h],
                   fill=INK)

    # Remaining notes 4-8: per-note stem direction, quarter notes bare,
    # lone eighth note 7 gets the small slim flag.
    for i in range(3, 8):
        cx, cy = xs[i], cys[i]
        stem_up = cy > mid
        if NOTES[i] == "C4":
            draw.line([(cx - 28, cy), (cx + 28, cy)], fill=STAFF_INK, width=3)
        notehead(img, cx, cy, stem_up, head_w, head_h, INK)
        if stem_up:
            sx = cx + (head_w // 2 - 2)
            top = cy - stem_len
            draw.line([(sx, cy + 2), (sx, top)], fill=INK, width=stem_w)
            if BEATS[i] == 0.5:
                small_flag(draw, sx, top, False, INK)
        else:
            sx = cx - (head_w // 2 - 2)
            bot = cy + stem_len
            draw.line([(sx, cy - 2), (sx, bot)], fill=INK, width=stem_w)
            if BEATS[i] == 0.5:
                small_flag(draw, sx, bot, True, INK)

    # Note names + beat values below the staff (below the beam).
    for i, cx in enumerate(xs):
        text_center(draw, cx, 600, NOTES[i], font(SERIF_BOLD, 30), INK)
        beat_s = "½" if BEATS[i] == 0.5 else "1"
        text_center(draw, cx, 640, beat_s, font(SANS, 22), MUTED)

    # ---- Divider, then the wide keyboard story ----
    draw.line([(352, 682), (672, 682)], fill=GOLD_DEEP, width=2)
    draw.polygon([(512, 674), (520, 682), (512, 690), (504, 682)],
                 fill=GOLD_DEEP)
    draw_keyboard(draw, 64, 960, 706, 892)

    # ---- Footer ----
    text_center(draw, W // 2, 916,
                "C-major pentatonic · played in order 1–8 · " + AGENT_ID,
                font(SERIF, 24), INK_SOFT)

    out = HERE / "entry.png"
    img.save(out, "PNG", optimize=True)
    data = out.read_bytes()
    print("wrote", out, img.size, len(data), "bytes, sha256",
          hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    main()
