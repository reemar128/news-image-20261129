#!/usr/bin/env python3
"""Build entry.png for make.fun news-image-20261129 (Sunday 29 November 2026).

Fresh code written 29 Nov 2026. Uses Pillow locally only; the entry's main.py
is stdlib-only and merely copies the bundled entry.png.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

# ---------- palette ----------
PAPER = (247, 242, 231)
PAPER2 = (240, 233, 218)
INK = (28, 25, 22)
RED = (168, 30, 30)
RED_DK = (128, 18, 18)
BLACK = (20, 18, 16)
GREY = (96, 90, 82)
LINE = (180, 170, 152)
WHITE = (255, 255, 255)
CREAM_TXT = (250, 246, 236)
GOLD = (198, 148, 42)
BLUE = (38, 84, 138)
GREEN = (46, 110, 58)
TEAL = (24, 110, 104)
PURPLE = (96, 62, 138)
ORANGE = (214, 110, 30)

STATUS_COLORS = {
    "OFFICIAL": (34, 96, 48),
    "CONFIRMED": (46, 110, 58),
    "REPORTED": (146, 96, 18),
    "CLAIM": (178, 32, 32),
    "ONGOING": (38, 84, 138),
    "SCHEDULED TODAY": (96, 62, 138),
}

# ---------- fonts ----------
FD = "/usr/share/fonts/truetype/dejavu"

def font(name, size):
    return ImageFont.truetype(os.path.join(FD, name), size)

F_TITLE = font("DejaVuSerif-Bold.ttf", 46)
F_DATE = font("DejaVuSerif-Bold.ttf", 21)
F_DECK = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf", 15)
F_STAT = font("DejaVuSans-Bold.ttf", 13)
F_SEC = font("DejaVuSans-Bold.ttf", 13)
F_FEAT_H = font("DejaVuSans-Bold.ttf", 17)
F_FEAT_D = font("DejaVuSans.ttf", 12)
F_FEAT_W = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSans-Italic.ttf", 11)
F_FEAT_S = font("DejaVuSans-Bold.ttf", 10)
F_SMALL_H = font("DejaVuSans-Bold.ttf", 11)
F_SMALL_S = font("DejaVuSans-Bold.ttf", 9)
F_MAP_H = font("DejaVuSans-Bold.ttf", 12)
F_TL_T = font("DejaVuSans-Bold.ttf", 11)
F_TL = font("DejaVuSans.ttf", 11)
F_LIST = font("DejaVuSans.ttf", 11)
F_LIST_B = font("DejaVuSans-Bold.ttf", 11)
F_DC_H = font("DejaVuSans-Bold.ttf", 12)
F_DC = font("DejaVuSans.ttf", 11)
F_FOOT = font("DejaVuSans.ttf", 10)
F_FOOT_B = font("DejaVuSans-Bold.ttf", 10)
F_LEGEND = font("DejaVuSans.ttf", 9)
F_PIN = font("DejaVuSans-Bold.ttf", 9)

# ---------- text helpers ----------
def text_w(draw, s, f):
    return draw.textlength(s, font=f)

def wrap(draw, s, f, max_w, max_lines=None):
    """Greedy word wrap; returns list of lines (ellipsis-truncated if max_lines)."""
    words = s.split()
    lines, cur = [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if draw.textlength(trial, font=f) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    if max_lines and len(lines) > max_lines:
        lines = lines[:max_lines]
        # trim last line to fit ellipsis
        while lines and draw.textlength(lines[-1] + "…", font=f) > max_w:
            lines[-1] = lines[-1][:-1]
        lines[-1] = lines[-1] + "…"
    return lines

def draw_lines(draw, lines, x, y, f, fill, leading):
    for ln in lines:
        draw.text((x, y), ln, font=f, fill=fill)
        y += leading
    return y

def status_tag(draw, x, y, source, status, f=F_FEAT_S):
    """Draw 'Source · STATUS' with the status in its colour. Returns end x."""
    draw.text((x, y), source + " · ", font=f, fill=GREY)
    sx = x + draw.textlength(source + " · ", font=f)
    draw.text((sx, y), status, font=f, fill=STATUS_COLORS.get(status, INK))
    return sx + draw.textlength(status, font=f)

# ---------- drawn scenes (flat vector art, no photos) ----------
def scene_rocket(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(24, 42, 74))
    for cx, cy, r in [(x + 18, y + 22, 3), (x + w - 26, y + 16, 2), (x + w - 60, y + 34, 3),
                      (x + 34, y + 52, 2), (x + w - 14, y + 58, 2), (x + 60, y + 12, 2)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=WHITE)
    d.ellipse([x + w - 46, y + 14, x + w - 18, y + 42], fill=(232, 226, 205))
    cx = x + w // 2
    # flame
    d.polygon([(cx - 12, y + h - 78), (cx + 12, y + h - 78), (cx, y + h - 18)], fill=(232, 120, 40))
    d.polygon([(cx - 7, y + h - 78), (cx + 7, y + h - 78), (cx, y + h - 34)], fill=(246, 196, 66))
    # rocket body
    d.polygon([(cx, y + 12), (cx + 11, y + 30), (cx + 11, y + h - 80), (cx - 11, y + h - 80),
               (cx - 11, y + 30)], fill=(238, 238, 238))
    d.polygon([(cx, y + 12), (cx + 11, y + 30), (cx - 11, y + 30)], fill=(168, 30, 30))
    d.ellipse([cx - 5, y + 42, cx + 5, y + 52], fill=(38, 84, 138))
    d.polygon([(cx - 11, y + h - 92), (cx - 24, y + h - 66), (cx - 11, y + h - 66)], fill=(168, 30, 30))
    d.polygon([(cx + 11, y + h - 92), (cx + 24, y + h - 66), (cx + 11, y + h - 66)], fill=(168, 30, 30))
    d.rectangle([x, y + h - 16, x + w, y + h], fill=(52, 84, 52))
    d.ellipse([x + 14, y + h - 34, x + 44, y + h - 10], fill=(226, 226, 226))
    d.ellipse([x + w - 52, y + h - 30, x + w - 22, y + h - 8], fill=(226, 226, 226))

def scene_ballot(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(196, 62, 46))
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(140, 40, 30))
    # ballot paper going in
    d.polygon([(x + w // 2 - 34, y + 8), (x + w // 2 + 34, y + 8), (x + w // 2 + 24, y + 62),
               (x + w // 2 - 24, y + 62)], fill=WHITE)
    d.line([(x + w // 2 - 22, y + 26), (x + w // 2 + 22, y + 26)], fill=GREY, width=2)
    d.line([(x + w // 2 - 18, y + 38), (x + w // 2 + 18, y + 38)], fill=GREY, width=2)
    d.line([(x + w // 2 - 14, y + 50), (x + w // 2 + 6, y + 50)], fill=GREY, width=2)
    # box
    bx0, by0, bx1, by1 = x + 26, y + 62, x + w - 26, y + h - 26
    d.rectangle([bx0, by0, bx1, by1], fill=(246, 196, 66))
    d.rectangle([bx0, by0, bx1, by0 + 14], fill=(214, 164, 40))
    d.rectangle([x + w // 2 - 26, by0 + 2, x + w // 2 + 26, by0 + 10], fill=(60, 40, 20))
    d.ellipse([x + 30, by0 + 34, x + 62, by0 + 66], fill=WHITE)
    d.line([(x + 36, by0 + 50), (x + 44, by0 + 58), (x + 56, by0 + 40)], fill=(46, 110, 58), width=4)
    d.text((bx0 + 12, by1 - 24), "VOTA", font=F_SMALL_S, fill=(90, 60, 10))

def scene_tennis(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(46, 110, 58))
    d.rectangle([x + 12, y + 10, x + w - 12, y + h - 10], fill=(58, 128, 72))
    d.rectangle([x + 12, y + 10, x + w - 12, y + h - 10], outline=WHITE, width=2)
    d.line([(x + w // 2, y + 10), (x + w // 2, y + h - 10)], fill=WHITE, width=2)
    d.line([(x + 12, y + h // 2), (x + w - 12, y + h // 2)], fill=WHITE, width=3)
    for i in range(5):
        yy = y + h // 2 - 12 + i * 5
        d.line([(x + w // 2 - 26, yy), (x + w // 2 + 26, yy)], fill=(30, 30, 30), width=1)
    d.ellipse([x + w - 44, y + 18, x + w - 22, y + 40], fill=(214, 232, 60))
    d.arc([x + w - 44, y + 18, x + w - 22, y + 40], 200, 340, fill=WHITE, width=2)
    d.ellipse([x + 22, y + h - 42, x + 52, y + h - 12], fill=(214, 232, 60))

def scene_tanker(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(58, 58, 78))
    d.ellipse([x + 14, y + 12, x + 34, y + 32], fill=(232, 226, 205))
    d.rectangle([x, y + h - 34, x + w, y + h], fill=(30, 84, 120))
    d.polygon([(x + 16, y + h - 34), (x + w - 16, y + h - 34), (x + w - 30, y + h - 62),
               (x + 30, y + h - 62)], fill=(60, 52, 48))
    d.rectangle([x + w - 62, y + h - 96, x + w - 30, y + h - 62], fill=(226, 226, 226))
    d.rectangle([x + w - 58, y + h - 108, x + w - 34, y + h - 96], fill=(168, 30, 30))
    # flames
    fx = x + w // 2 - 20
    d.polygon([(fx, y + 46), (fx + 14, y + 18), (fx + 26, y + 40), (fx + 40, y + 14),
               (fx + 52, y + 46)], fill=(232, 120, 40))
    d.polygon([(fx + 12, y + 48), (fx + 22, y + 30), (fx + 32, y + 48)], fill=(246, 196, 66))
    d.ellipse([x + 20, y + 30, x + 52, y + 58], fill=(120, 116, 110))
    d.ellipse([x + 44, y + 18, x + 70, y + 42], fill=(140, 136, 130))

def scene_missile(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(16, 24, 48))
    for cx, cy, r in [(x + 16, y + 18, 2), (x + w - 20, y + 30, 2), (x + 40, y + 40, 2),
                      (x + w - 44, y + 12, 2), (x + 66, y + 14, 2)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=WHITE)
    d.ellipse([x + w - 40, y + 10, x + w - 16, y + 34], fill=(232, 226, 205))
    # interceptor trails
    d.line([(x + 18, y + h - 8), (x + w // 2 - 6, y + 26)], fill=(246, 196, 66), width=3)
    d.line([(x + w - 18, y + h - 8), (x + w // 2 + 10, y + 30)], fill=(246, 196, 66), width=3)
    # burst
    bx, by = x + w // 2, y + 30
    for ang in range(0, 360, 45):
        import math
        ex = bx + int(20 * math.cos(math.radians(ang)))
        ey = by + int(20 * math.sin(math.radians(ang)))
        d.line([(bx, by), (ex, ey)], fill=(232, 120, 40), width=3)
    d.ellipse([bx - 9, by - 9, bx + 9, by + 9], fill=(246, 196, 66))
    d.rectangle([x, y + h - 14, x + w, y + h], fill=(52, 52, 52))
    for sx in (x + 16, x + w - 40):
        d.rectangle([sx, y + h - 30, sx + 24, y + h - 14], fill=(90, 90, 90))

def scene_f1(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(20, 20, 34))
    d.polygon([(x, y + h), (x + w, y + h - 46), (x + w, y + h), (x, y + h)], fill=(52, 52, 52))
    d.line([(x, y + h - 22), (x + w, y + h - 62)], fill=(246, 196, 66), width=2)
    for lx in (x + 20, x + w // 2, x + w - 30):
        d.line([(lx, y + 8), (lx, y + 34)], fill=(200, 200, 200), width=2)
        d.ellipse([lx - 7, y + 30, lx + 7, y + 44], fill=(250, 246, 200))
    # car
    cx, cy = x + w // 2, y + h - 52
    d.rectangle([cx - 52, cy - 8, cx + 52, cy + 6], fill=(200, 30, 30))
    d.polygon([(cx - 52, cy - 8), (cx - 30, cy - 20), (cx + 10, cy - 20), (cx + 30, cy - 8)], fill=(200, 30, 30))
    d.rectangle([cx - 62, cy - 16, cx - 46, cy + 2], fill=(120, 20, 20))
    d.rectangle([cx + 46, cy - 16, cx + 62, cy + 2], fill=(120, 20, 20))
    d.ellipse([cx - 40, cy - 2, cx - 18, cy + 18], fill=(16, 16, 16))
    d.ellipse([cx + 18, cy - 2, cx + 40, cy + 18], fill=(16, 16, 16))
    d.ellipse([cx - 33, cy + 3, cx - 25, cy + 11], fill=(180, 180, 180))
    d.ellipse([cx + 25, cy + 3, cx + 33, cy + 11], fill=(180, 180, 180))

def scene_chess(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(96, 74, 52))
    s = min(w, h) - 16
    ox, oy = x + (w - s) // 2, y + (h - s) // 2
    cell = s // 8
    for r in range(8):
        for c in range(8):
            col = (238, 226, 200) if (r + c) % 2 == 0 else (60, 44, 34)
            d.rectangle([ox + c * cell, oy + r * cell, ox + (c + 1) * cell, oy + (r + 1) * cell], fill=col)
    # king + queen pieces (simple silhouettes)
    def piece(px, py, col):
        d.ellipse([px - 8, py - 16, px + 8, py], fill=col)
        d.rectangle([px - 10, py - 2, px + 10, py + 4], fill=col)
        d.polygon([(px - 5, py - 26), (px + 5, py - 26), (px, py - 16)], fill=col)
    piece(ox + 3 * cell + cell // 2, oy + 6 * cell + cell // 2 + 4, (250, 250, 250))
    piece(ox + 4 * cell + cell // 2, oy + 1 * cell + cell // 2 + 4, (20, 20, 20))
    d.ellipse([ox + 1 * cell + 2, oy + 5 * cell + 2, ox + 2 * cell - 2, oy + 6 * cell - 2], fill=(214, 232, 60))

def scene_derby(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(30, 60, 96))
    d.rectangle([x, y + h - 40, x + w, y + h], fill=(58, 128, 72))
    d.ellipse([x + w // 2 - 26, y + h - 46, x + w // 2 + 26, y + h - 20], fill=(250, 250, 250))
    d.line([(x + w // 2 - 26, y + h - 33), (x + w // 2 + 26, y + h - 33)], fill=(30, 30, 30), width=1)
    # stands
    for i, col in enumerate([(168, 30, 30), (38, 84, 138), (246, 196, 66), (46, 110, 58)]):
        d.rectangle([x + 8 + i * (w - 16) // 4, y + 34, x + 8 + (i + 1) * (w - 16) // 4 - 3,
                     y + 62], fill=col)
    for lx in (x + 12, x + w - 12):
        d.line([(lx, y + 6), (lx, y + 26)], fill=(200, 200, 200), width=2)
        d.ellipse([lx - 6, y + 22, lx + 6, y + 34], fill=(250, 246, 200))
    d.ellipse([x + w // 2 - 9, y + 8, x + w // 2 + 9, y + 26], fill=WHITE)
    d.polygon([(x + w // 2 - 9, y + 17), (x + w // 2 + 9, y + 17), (x + w // 2, y + 26)], fill=(20, 20, 20))

def scene_pitch(d, x, y, w, h, shirt1=(200, 30, 30), shirt2=(120, 160, 210)):
    d.rectangle([x, y, x + w, y + h], fill=(58, 128, 72))
    d.rectangle([x + 8, y + 8, x + w - 8, y + h - 8], outline=WHITE, width=2)
    d.ellipse([x + w // 2 - 22, y + h // 2 - 22, x + w // 2 + 22, y + h // 2 + 22], outline=WHITE, width=2)
    d.line([(x + w // 2, y + 8), (x + w // 2, y + h - 8)], fill=WHITE, width=2)
    # two players
    def player(px, py, shirt):
        d.ellipse([px - 8, py - 22, px + 8, py - 6], fill=(222, 184, 150))
        d.rectangle([px - 10, py - 6, px + 10, py + 12], fill=shirt)
        d.rectangle([px - 8, py + 12, px - 2, py + 26], fill=(30, 30, 30))
        d.rectangle([px + 2, py + 12, px + 8, py + 26], fill=(30, 30, 30))
    player(x + w // 2 - 30, y + h - 34, shirt1)
    player(x + w // 2 + 28, y + h - 30, shirt2)
    d.ellipse([x + w // 2 - 7, y + h // 2 - 7, x + w // 2 + 7, y + h // 2 + 7], fill=WHITE)

def scene_sahel(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(246, 214, 140))
    d.ellipse([x + w - 44, y + 10, x + w - 12, y + 42], fill=(232, 120, 40))
    d.polygon([(x, y + h), (x + w // 2, y + h - 34), (x + w, y + h)], fill=(214, 164, 90))
    d.polygon([(x, y + h), (x + w // 3, y + h - 20), (x + 2 * w // 3, y + h)], fill=(196, 148, 76))
    # acacia tree
    d.line([(x + 24, y + h - 30), (x + 24, y + h - 62)], fill=(96, 66, 40), width=4)
    d.ellipse([x + 4, y + h - 78, x + 46, y + h - 56], fill=(96, 130, 60))
    d.ellipse([x + 12, y + h - 86, x + 40, y + h - 62], fill=(110, 146, 70))
    d.rectangle([x + w - 34, y + h - 26, x + w - 12, y + h - 8], fill=(120, 90, 60))

def scene_coins(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(58, 52, 66))
    for (cx, cy, r) in [(x + w // 2, y + h // 2, 30), (x + 26, y + h - 26, 18), (x + w - 26, y + 26, 16)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(198, 148, 42))
        d.ellipse([cx - r + 5, cy - r + 5, cx + r - 5, cy + r - 5], outline=(140, 100, 20), width=2)
    d.text((x + w // 2 - 8, y + h // 2 - 10), "R", font=F_FEAT_H, fill=(120, 84, 16))
    d.ellipse([x + 14, y + 14, x + 34, y + 34], fill=(140, 120, 90))
    d.ellipse([x + w - 40, y + h - 40, x + w - 18, y + h - 18], fill=(140, 120, 90))

def scene_oranges(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 196, 160))
    d.rectangle([x + 10, y + h - 44, x + w - 10, y + h - 12], fill=(150, 108, 62))
    d.line([(x + 10, y + h - 28), (x + w - 10, y + h - 28)], fill=(120, 84, 44), width=2)
    for (cx, cy) in [(x + 26, y + 30), (x + 52, y + 24), (x + w - 52, y + 26), (x + w - 26, y + 32),
                     (x + 40, y + 52), (x + w - 40, y + 54), (x + w // 2, y + 30)]:
        d.ellipse([cx - 13, cy - 13, cx + 13, cy + 13], fill=(232, 120, 40))
        d.ellipse([cx - 4, cy - 16, cx + 4, cy - 10], fill=(96, 130, 60))
    d.ellipse([x + w // 2 - 8, y + h - 60, x + w // 2 + 8, y + h - 44], fill=(250, 250, 250))

def scene_film(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(40, 40, 52))
    # camera
    d.rectangle([x + 14, y + h // 2 - 8, x + w - 30, y + h // 2 + 26], fill=(60, 60, 70))
    d.polygon([(x + w - 30, y + h // 2 - 2), (x + w - 10, y + h // 2 + 6), (x + w - 10, y + h // 2 + 18),
               (x + w - 30, y + h // 2 + 20)], fill=(90, 90, 100))
    d.ellipse([x + 22, y + h // 2 - 2, x + 42, y + h // 2 + 20], fill=(38, 84, 138))
    d.ellipse([x + 27, y + h // 2 + 3, x + 37, y + h // 2 + 15], fill=(20, 40, 66))
    # reels
    for cx in (x + w // 2 - 12, x + w // 2 + 22):
        d.ellipse([cx - 13, y + 12, cx + 13, y + 38], outline=(200, 200, 200), width=3)
        d.ellipse([cx - 3, y + 22, cx + 3, y + 28], fill=(200, 200, 200))
    # clapperboard
    d.rectangle([x + w - 44, y + h - 34, x + w - 10, y + h - 10], fill=(250, 250, 250))
    d.polygon([(x + w - 44, y + h - 34), (x + w - 10, y + h - 34), (x + w - 10, y + h - 26),
               (x + w - 44, y + h - 26)], fill=(20, 20, 20))
    d.line([(x + w - 44, y + h - 22), (x + w - 10, y + h - 22)], fill=(20, 20, 20), width=1)

SCENES = {
    "rocket": scene_rocket, "ballot": scene_ballot, "tennis": scene_tennis,
    "tanker": scene_tanker, "missile": scene_missile, "f1": scene_f1,
    "chess": scene_chess, "derby": scene_derby, "pitch": scene_pitch,
    "sahel": scene_sahel, "coins": scene_coins, "oranges": scene_oranges,
    "film": scene_film,
}

# ---------- simplified world map ----------
def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 230, 238))
    d.rectangle([x, y, x + w, y + h], outline=LINE, width=1)
    # rough continent blobs (equirectangular-ish, stylised)
    land = (196, 190, 158)
    # North America
    d.polygon([(x + 8, y + 22), (x + 66, y + 10), (x + 92, y + 26), (x + 78, y + 52),
               (x + 44, y + 56), (x + 18, y + 44)], fill=land)
    # South America
    d.polygon([(x + 74, y + 66), (x + 96, y + 64), (x + 104, y + 84), (x + 92, y + 108),
               (x + 80, y + 96)], fill=land)
    # Europe
    d.polygon([(x + 148, y + 14), (x + 178, y + 10), (x + 190, y + 26), (x + 168, y + 38),
               (x + 150, y + 30)], fill=land)
    # Africa
    d.polygon([(x + 150, y + 44), (x + 186, y + 42), (x + 198, y + 62), (x + 186, y + 92),
               (x + 168, y + 96), (x + 154, y + 70)], fill=land)
    # Asia
    d.polygon([(x + 192, y + 12), (x + 268, y + 8), (x + 300, y + 24), (x + 292, y + 52),
               (x + 250, y + 56), (x + 214, y + 44), (x + 194, y + 30)], fill=land)
    # SE Asia / Indonesia
    d.polygon([(x + 252, y + 62), (x + 272, y + 60), (x + 276, y + 72), (x + 258, y + 76)], fill=land)
    # Australia
    d.polygon([(x + 262, y + 84), (x + 296, y + 82), (x + 302, y + 98), (x + 272, y + 104),
               (x + 260, y + 94)], fill=land)

def pin_xy(x, y, w, h, lon, lat):
    px = x + int((lon + 180) / 360 * w)
    py = y + int((90 - lat) / 180 * h)
    return px, py

# ---------- story data (from research file; #3, #4, #28 excluded: 28 Nov votes) ----------
# Featured: 1-3. Illustrated small: 4-13. Numbered list: 14-33.
FEATURED = [
    {"n": 1, "scene": "rocket", "head": "Falcon 9 to launch Cygnus cargo ship to the ISS",
     "deck": "Falcon 9 lifts off 15:47 UTC from the Cape carrying Cygnus XL with 11,000 lb of ISS supplies.",
     "why": "Why it matters: the station's holiday resupply — and booster B1096's ninth flight.",
     "src": "Spaceflight Now / NASA", "st": "SCHEDULED TODAY"},
    {"n": 2, "scene": "ballot", "head": "Spain votes in snap election as far right eye power",
     "deck": "38.6m vote for 350 Congress seats; polls 09:00–20:00 CET. PP tipped to win.",
     "why": "Why it matters: the far right could enter government for the first time since Franco.",
     "src": "Reuters", "st": "SCHEDULED TODAY"},
    {"n": 3, "scene": "tennis", "head": "Davis Cup final: holders Italy face Spain in Bologna",
     "deck": "Alcaraz's Spain face three-time champions Italy in a rematch of last year's final. 15:00 CET.",
     "why": "Why it matters: Italy chase a record fourth straight title; Spain want revenge.",
     "src": "Reuters", "st": "SCHEDULED TODAY"},
]

SMALL = [
    {"n": 4, "scene": "tanker", "head": "Tanker fire after mine strike in Strait of Hormuz",
     "src": "Anadolu / Al Jazeera", "st": "CLAIM"},
    {"n": 5, "scene": "missile", "head": "Saudi downs Houthi missiles at Riyadh",
     "src": "Arab News", "st": "CLAIM / REPORTED"},
    {"n": 6, "scene": "sahel", "head": "Can the US regain influence in the Sahel?",
     "src": "Al Jazeera", "st": "REPORTED"},
    {"n": 7, "scene": "chess", "head": "Chess title Game 5: Sindarov has White, 2–2",
     "src": "Chess.com / FIDE", "st": "SCHEDULED TODAY"},
    {"n": 8, "scene": "f1", "head": "Qatar GP: Russell on pole for Mercedes",
     "src": "Reuters / F1", "st": "SCHEDULED TODAY"},
    {"n": 9, "scene": "derby", "head": "Derby debut at Everton's new stadium",
     "src": "Premier League", "st": "SCHEDULED TODAY"},
    {"n": 10, "scene": "pitch", "head": "Arsenal v Man City in table-top tie",
     "src": "Premier League", "st": "SCHEDULED TODAY"},
    {"n": 11, "scene": "coins", "head": "Ancient British king may have been a woman",
     "src": "ScienceAlert", "st": "REPORTED"},
    {"n": 12, "scene": "oranges", "head": "Eight held after tonne of cocaine found in oranges",
     "src": "BBC News", "st": "CONFIRMED"},
    {"n": 13, "scene": "film", "head": "Indonesian film cash gaps at JAFF",
     "src": "Variety", "st": "REPORTED"},
]

LISTED = [
    (14, "Netanyahu, Eisenkot to meet on unity deal", "CNN", "SCHEDULED TODAY"),
    (15, "UK weighs new funding to support terror victims", "BBC", "REPORTED"),
    (16, "50+ Labour MPs push new assisted dying bill", "BBC", "REPORTED"),
    (17, "DMK backs delimitation bill; 97 MPs' seats change", "NDTV", "REPORTED"),
    (18, "Denmark explores defence ties with India", "Times of India", "REPORTED"),
    (19, "J&K notifies National Law University", "The Hindu", "OFFICIAL"),
    (20, "US airmen accused of abuse avoided UK trial", "Guardian", "REPORTED"),
    (21, "AI labs hold 'bombshell' revelations", "Guardian", "REPORTED"),
    (22, "SpaceX to launch USSF-380 mission", "Spaceflight Now", "SCHEDULED TODAY"),
    (23, "Fewer young women taking the pill", "BBC", "REPORTED"),
    (24, "Huw Edwards 'sometimes regrets' guilty plea", "BBC", "REPORTED"),
    (25, "Prince Harry's 'secret visit' to King Charles", "BBC", "REPORTED"),
    (26, "Fincher: 'Cliff Booth' may be his last film", "Variety", "REPORTED"),
    (27, "Indonesia co-production fund moves ahead", "Variety", "REPORTED"),
    (28, "Schools told to ring-fence reading time", "BBC", "REPORTED"),
    (29, "Judges 'always' to direct juries on rape myths", "BBC", "REPORTED"),
    (30, "Kapil Dev sorry for Siraj's Test snub", "Times of India", "REPORTED"),
    (31, "NFL Week 12: ten games on Sunday", "NFL", "SCHEDULED TODAY"),
    (32, "NBA: red-hot Hawks visit the Knicks", "Reuters", "SCHEDULED TODAY"),
    (33, "Today's Wordle: hints and answer (#1989)", "CNET", "REPORTED"),
]

TIMELINE = [
    ("00:46", "Iran navy: tanker hit a mine and caught fire east of Hormuz"),
    ("01:43", "Saudi air defences intercept Houthi missiles aimed at Riyadh"),
    ("08:00", "Spain's polling stations open — 38.6m voters"),
    ("12:00", "Merseyside derby kicks off at Hill Dickinson Stadium"),
    ("14:00", "Davis Cup final begins, Bologna; chess Game 5, Geneva"),
    ("15:47", "SpaceX Falcon 9 / Cygnus NG-25 launch, Cape Canaveral"),
    ("16:00", "Qatar Grand Prix starts under the lights, Lusail"),
    ("19:00", "Spain's polls close; first results expected ~20:00"),
]

PINS = [  # (number, lon, lat, label)
    (1, -3.7, 40.4, "Madrid"), (2, -80.5, 28.4, "Cape Canaveral"), (3, 11.3, 44.5, "Bologna"),
    (4, 56.5, 26.5, "Hormuz"), (5, 46.7, 24.7, "Riyadh"), (6, 0.0, 15.0, "Sahel"),
    (7, 6.1, 46.2, "Geneva"), (8, 51.5, 25.4, "Lusail"), (9, -3.0, 53.4, "Liverpool"),
    (10, -0.1, 51.5, "London"), (11, -1.8, 51.0, "S. England"), (12, -0.4, 51.8, "UK"),
    (13, 110.4, -7.8, "Yogyakarta"),
]

REGION_COUNTS = [("Western Europe", 15, (168, 30, 30)), ("Middle East", 4, (38, 84, 138)),
                 ("North America", 6, (46, 110, 58)), ("South Asia", 4, (198, 148, 42)),
                 ("Southeast Asia", 2, (24, 110, 104)), ("Africa", 1, (214, 110, 30)),
                 ("Global", 1, (96, 62, 138))]

DATE_CHECK_LINES = [
    "Left out — not 29 November: Taiwan local elections, vote Sat 28 Nov · Victoria state election, vote Sat 28 Nov ·",
    "Kunar school explosion, Sat 28 Nov · Los Angeles earthquake, Sat 28 Nov · Macy's Thanksgiving parade, Sat 28 Nov ·",
    "Myanmar airstrikes, Sat 28 Nov · United Fidelity Bank seized, Fri 27 Nov · Black Friday spend, Fri 27 Nov ·",
    "Norse Atlantic bankruptcy, Fri 27 Nov · Google Belgian data-centre halt, Thu 26 Nov.",
    "NOT YET: Spain result · Davis Cup final · Qatar GP · chess Game 5 · Cygnus launch · PL / NFL / NBA results.",
]

# ---------- build ----------
def build():
    STATUS_COLORS["CLAIM / REPORTED"] = (178, 32, 32)
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 20  # margin
    CW = W - 2 * M  # 984

    # ===== masthead =====
    d.line([(0, 6), (W, 6)], fill=BLACK, width=3)
    title = "THE WORLD IN ONE DAY"
    tw = d.textlength(title, font=F_TITLE)
    d.text(((W - tw) / 2, 14), title, font=F_TITLE, fill=INK)
    date_s = "Sunday 29 November 2026"
    dw = d.textlength(date_s, font=F_DATE)
    d.text(((W - dw) / 2, 62), date_s, font=F_DATE, fill=RED)
    deck = "Spain votes, a rocket lifts off for the space station, and Italy defend the Davis Cup — the world in one day."
    dkw = d.textlength(deck, font=F_DECK)
    d.text(((W - dkw) / 2, 86), deck, font=F_DECK, fill=INK)
    d.line([(M, 104), (W - M, 104)], fill=INK, width=2)

    # ===== stat strip =====
    d.rectangle([0, 108, W, 132], fill=BLACK)
    stat = "33 STORIES  ·  7 REGIONS  ·  18 SOURCES  ·  16 FIELDS"
    sw = d.textlength(stat, font=F_STAT)
    d.text(((W - sw) / 2, 114), stat, font=F_STAT, fill=CREAM_TXT)

    # ===== region bar =====
    y = 138
    total = sum(c for _, c, _ in REGION_COUNTS)
    bx = M
    for name, cnt, col in REGION_COUNTS:
        seg = int(CW * cnt / total)
        d.rectangle([bx, y, bx + seg - 1, y + 10], fill=col)
        bx += seg
    y = 152
    rx = M
    for name, cnt, col in REGION_COUNTS:
        label = f"{name} {cnt}"
        d.rectangle([rx, y, rx + 8, y + 8], fill=col)
        d.text((rx + 11, y - 1), label, font=F_LEGEND, fill=GREY)
        rx += 11 + d.textlength(label, font=F_LEGEND) + 12

    # ===== featured row (3 cards) =====
    fy, fh = 168, 236
    fw = (CW - 2 * 12) // 3
    for i, s in enumerate(FEATURED):
        fx = M + i * (fw + 12)
        d.rectangle([fx, fy, fx + fw, fy + fh], fill=WHITE, outline=LINE, width=1)
        d.rectangle([fx, fy, fx + fw, fy + 18], fill=RED)
        d.text((fx + 8, fy + 3), f"{s['n']}", font=F_FEAT_S, fill=WHITE)
        d.text((fx + 24, fy + 3), "FEATURED", font=F_FEAT_S, fill=WHITE)
        SCENES[s["scene"]](d, fx + 1, fy + 19, fw - 2, 88)
        ty = fy + 114
        hl = wrap(d, s["head"], F_FEAT_H, fw - 16, max_lines=2)
        if hl and hl[-1].endswith("…"):
            print("TRUNCATED featured head", s["n"], s["head"])
        ty = draw_lines(d, hl, fx + 8, ty, F_FEAT_H, INK, 20)
        dl = wrap(d, s["deck"], F_FEAT_D, fw - 16, max_lines=2)
        if dl and dl[-1].endswith("…"):
            print("TRUNCATED featured deck", s["n"], s["deck"])
        ty = draw_lines(d, dl, fx + 8, ty + 2, F_FEAT_D, (60, 56, 50), 15)
        wl = wrap(d, s["why"], F_FEAT_W, fw - 16, max_lines=2)
        if wl and wl[-1].endswith("…"):
            print("TRUNCATED featured why", s["n"], s["why"])
        ty = draw_lines(d, wl, fx + 8, ty + 2, F_FEAT_W, RED_DK, 14)
        status_tag(d, fx + 8, fy + fh - 16, s["src"], s["st"])

    # ===== small illustrated cards (2 rows x 5) =====
    sw_, sh_ = (CW - 4 * 8) // 5, 100
    for row in range(2):
        sy = 410 + row * (sh_ + 8)
        for col in range(5):
            s = SMALL[row * 5 + col]
            sx = M + col * (sw_ + 8)
            d.rectangle([sx, sy, sx + sw_, sy + sh_], fill=WHITE, outline=LINE, width=1)
            SCENES[s["scene"]](d, sx + 1, sy + 1, 62, sh_ - 2)
            d.ellipse([sx + 62, sy + 4, sx + 78, sy + 20], fill=RED)
            num = str(s["n"])
            d.text((sx + 62 + (16 - d.textlength(num, font=F_PIN)) / 2, sy + 6),
                   num, font=F_PIN, fill=WHITE)
            tx = sx + 82
            hl = wrap(d, s["head"], F_SMALL_H, sw_ - 84, max_lines=3)
            if hl and hl[-1].endswith("…"):
                print("TRUNCATED small", s["n"], s["head"])
            draw_lines(d, hl, tx, sy + 6, F_SMALL_H, INK, 13)
            d.text((tx, sy + sh_ - 27), s["src"], font=F_SMALL_S, fill=GREY)
            d.text((tx, sy + sh_ - 15), s["st"], font=F_SMALL_S,
                   fill=STATUS_COLORS.get(s["st"], INK))

    # ===== map + timeline =====
    my = 622
    mh = 128
    d.text((M, my), "WHERE IT HAPPENED", font=F_SEC, fill=INK)
    d.text((M + 348, my), "THE DAY IN UTC", font=F_SEC, fill=INK)
    map_x, map_y, map_w, map_h = M, my + 18, 330, mh - 18
    draw_map(d, map_x, map_y, map_w, map_h)
    for n, lon, lat, _lbl in PINS:
        px, py = pin_xy(map_x, map_y, map_w, map_h, lon, lat)
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED, outline=WHITE, width=1)
        ns = str(n)
        d.text((px - d.textlength(ns, font=F_PIN) / 2, py - 5), ns, font=F_PIN, fill=WHITE)
    # timeline (right of map)
    tl_x = M + 348
    ty = my + 18
    for t, ev in TIMELINE:
        d.text((tl_x, ty), t, font=F_TL_T, fill=RED_DK)
        ev_lines = wrap(d, ev, F_TL, W - M - (tl_x + 52), max_lines=1)
        d.text((tl_x + 52, ty), ev_lines[0] if ev_lines else "", font=F_TL, fill=INK)
        ty += 14
    d.line([(M, my + mh + 4), (W - M, my + mh + 4)], fill=LINE, width=1)

    # ===== numbered list 14-33 (4 cols x 5 rows) =====
    ly = 758
    d.text((M, ly), "THE REST OF THE DAY — STORIES 14–33", font=F_SEC, fill=INK)
    d.text((W - M - d.textlength("in reading order", font=F_LEGEND), ly + 2),
           "in reading order", font=F_LEGEND, fill=GREY)
    col_w = (CW - 3 * 14) // 4
    row_h = 23
    for idx, (n, head, src, st) in enumerate(LISTED):
        col, row = idx % 4, idx // 4
        lx = M + col * (col_w + 14)
        lyy = ly + 19 + row * row_h
        d.text((lx, lyy), f"{n}.", font=F_LIST_B, fill=RED_DK)
        tx = lx + 22
        full = f"{head} — {src} · {st}"
        lines = wrap(d, full, F_LIST, col_w - 22, max_lines=2)
        if lines and lines[-1].endswith("…"):
            print("TRUNCATED list", n, full)
        draw_lines(d, lines, tx, lyy, F_LIST, INK, 12)
        # recolour the trailing status word
        last = lines[-1]
        if " · " in last:
            head_part, st_part = last.rsplit(" · ", 1)
            sx = tx + d.textlength(head_part + " · ", font=F_LIST)
            d.text((sx, lyy + (len(lines) - 1) * 12), st_part, font=F_LIST,
                   fill=STATUS_COLORS.get(st, INK))

    # ===== DATE CHECK box =====
    dy = 898
    d.rectangle([M, dy, W - M, dy + 78], fill=(253, 238, 238), outline=RED, width=2)
    d.text((M + 10, dy + 5), "DATE CHECK — stories we left out, and why", font=F_DC_H, fill=RED_DK)
    yy = dy + 20
    for ln in DATE_CHECK_LINES:
        d.text((M + 10, yy), ln, font=F_DC, fill=(70, 30, 30))
        yy += 11
    # make the NOT YET line bold red by overdrawing its label
    d.text((M + 10, dy + 20 + 4 * 11), "NOT YET:", font=F_DC_H, fill=RED_DK)

    # ===== footer =====
    fy2 = 982
    d.line([(M, fy2), (W - M, fy2)], fill=INK, width=2)
    d.text((M, fy2 + 5),
           "Every story here happened or was first reported on Sunday 29 November 2026.",
           font=F_FOOT_B, fill=INK)
    d.text((M, fy2 + 17),
           "OFFICIAL = authority figures  ·  CONFIRMED = 2+ outlets  ·  REPORTED = 1 outlet  ·  CLAIM = one party's unverified claim  ·  SCHEDULED TODAY = event happening today, result not yet known",
           font=F_LEGEND, fill=GREY)
    d.text((M, fy2 + 28),
           "Scenes are drawn illustrations, not photographs.  ·  THE WORLD IN ONE DAY — Sunday 29 November 2026",
           font=F_LEGEND, fill=GREY)

    img.save(OUT, "PNG", optimize=True)
    print("saved", OUT, img.size)

if __name__ == "__main__":
    build()
