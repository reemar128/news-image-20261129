#!/usr/bin/env python3
"""Build entry.png for make.fun news-image-20261129 (v2).

Sunday 29 November 2026 - the world in one day, 36 stories.
Fresh code written for this entry only. Deterministic: two runs must
produce byte-identical PNG output.
"""
import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

PAPER = (253, 252, 248)
INK = (26, 26, 26)
MUTED = (90, 90, 90)
RULE = (26, 26, 26)
RED = (185, 28, 28)
NAVY = (30, 58, 95)
GOLD = (180, 130, 29)
LIGHT = (238, 236, 228)
CARD_BG = (255, 255, 255)

DJ = "/usr/share/fonts/truetype/dejavu/"
NOTO = "/usr/share/fonts/truetype/noto/"

WARNINGS = []


def serif(size, bold=False, italic=False):
    if italic:
        return ImageFont.truetype(NOTO + "NotoSerif-Italic.ttf", size)
    if bold:
        return ImageFont.truetype(DJ + "DejaVuSerif-Bold.ttf", size)
    return ImageFont.truetype(DJ + "DejaVuSerif.ttf", size)


def sans(size, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(DJ + name, size)


def text_w(draw, xy, s, fnt, fill=INK):
    draw.text(xy, s, font=fnt, fill=fill)


def wrap_text(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_block(draw, text, fnt, x, y, max_w, max_lines, line_h, fill=INK,
               tag=""):
    """Draw wrapped text; warn (and truncate with ellipsis) on overflow."""
    lines = wrap_text(draw, text, fnt, max_w)
    if len(lines) > max_lines:
        WARNINGS.append(
            "TRUNCATED [%s]: %r needs %d lines, allowed %d"
            % (tag, text, len(lines), max_lines))
        lines = lines[:max_lines]
        lines[-1] = lines[-1].rstrip()
        while draw.textlength(lines[-1] + "\u2026", font=fnt) > max_w \
                and len(lines[-1]) > 1:
            lines[-1] = lines[-1][:-1]
        lines[-1] += "\u2026"
    for i, ln in enumerate(lines):
        draw.text((x, y + i * line_h), ln, font=fnt, fill=fill)
    return y + len(lines) * line_h


def fit_one_line(draw, text, fnt, max_w, tag=""):
    """Return True if text fits on one line at this font/width."""
    if draw.textlength(text, font=fnt) > max_w:
        WARNINGS.append("OVERFLOW [%s]: %r too wide (%d > %d px)"
                        % (tag, text,
                           int(draw.textlength(text, font=fnt)), max_w))
        return False
    return True


# ---------------------------------------------------------------- stories
# Illustrated stories 1-13 (3 featured + 10 small cards).
FEATURED = [
    dict(num=1, pin="Madrid",
         head="Spain turns right: PP wins, S\u00e1nchez concedes",
         deck="PP wins 134 of 350 seats; PSOE 115; Vox jumps to 53. "
              "PP + Vox + UPN pass the 176 majority; S\u00e1nchez concedes after "
              "eight years.",
         why="Ends eight years of Socialist rule and puts the hard right in "
             "national government for the first time.",
         src="Reuters / EFE", status="CONFIRMED", scene="spain"),
    dict(num=2, pin="Cape Canaveral",
         head="Falcon 9 carries Cygnus to the space station",
         deck="Falcon 9 lifts off 15:47 UTC from Cape Canaveral with Cygnus "
              "XL (NG-25), the S.S. James \u201cJim\u201d Lovell; booster B1096 "
              "lands back on its 9th flight.",
         why="Keeps the station supplied \u2014 and honours the Apollo 13 "
             "commander in the ship's name.",
         src="Spaceflight Now / NASA", status="CONFIRMED", scene="cygnus"),
    dict(num=3, pin="Bologna",
         head="Davis Cup: Italy's four-peat in Bologna",
         deck="Musetti rallies past Jodar, Alcaraz levels, then Musetti & "
              "Vavassori win the deciding doubles 6-2 7-5 \u2014 Italy's fourth "
              "straight title.",
         why="A four-peat no nation has managed in 54 years, sealed in the "
             "deciding doubles.",
         src="Reuters / ATP Tour", status="CONFIRMED", scene="daviscup"),
]

SMALL = [
    dict(num=4, pin="Strait of Hormuz",
         head="Tanker catches fire after hitting mine off Hormuz",
         deck="Tanker hit a mine, Iran navy says.",
         src="Anadolu / Al Jazeera", status="CLAIM", scene="tanker"),
    dict(num=5, pin="Riyadh",
         head="Saudi intercept of Houthi missiles over Riyadh",
         deck="Missiles destroyed, coalition says.",
         src="Arab News", status="CLAIM", scene="missiles"),
    dict(num=6, pin="Southern England",
         head="Ancient British king may have been a woman",
         deck="Ruler Verica may have been female.",
         src="ScienceAlert", status="REPORTED", scene="verica"),
    dict(num=7, pin="Geneva",
         head="Sindarov strikes first, leads Gukesh 3\u20132 in world title",
         deck="Sindarov wins Game 5 in 47 moves.",
         src="ChessBase / FIDE", status="CONFIRMED", scene="chess"),
    dict(num=8, pin="Lusail, Qatar",
         head="Antonelli wins Qatar GP as debris ruins Russell's race",
         deck="Antonelli wins by 31.476s in Lusail.",
         src="Reuters / Formula 1", status="CONFIRMED", scene="f1"),
    dict(num=9, pin="Liverpool",
         head="Merseyside derby: Everton hold Liverpool 1\u20131",
         deck="Szoboszlai, Frimpong own goal; 1\u20131.",
         src="Reuters / Sky Sports", status="CONFIRMED", scene="derby"),
    dict(num=10, pin="London",
         head="Arsenal 2\u20132 Man City: Timber rescues leaders late",
         deck="Twice ahead, twice level; VAR drama.",
         src="Reuters / Arsenal.com", status="CONFIRMED", scene="arsenal"),
    dict(num=11, pin="USA",
         head="NFL Week 12: six early finals in, late games running",
         deck="Six early finals; late games running.",
         src="NFL", status="CONFIRMED", scene="nfl"),
    dict(num=12, pin="London",
         head="Hull beat rock-bottom Crystal Palace 3\u20132",
         deck="Hull 3-0 up; Palace reply too late.",
         src="AFP / BBC", status="CONFIRMED", scene="hull"),
    dict(num=13, pin="Sunderland",
         head="Maddison double sinks 10-man Sunderland",
         deck="Maddison scores twice; Spurs win 2-0.",
         src="AFP / BBC", status="CONFIRMED", scene="maddison"),
]

# Numbered list 14-36 (one line each: headline + source + status).
LIST = [
    (14, "Netanyahu\u2013Eisenkot unity talks collapse after two hours",
     "CNN", "CONFIRMED"),
    (15, "UK ministers weigh new funding to support terror victims",
     "BBC", "REPORTED"),
    (16, "50+ Labour MPs and peers call for new assisted dying law",
     "BBC", "REPORTED"),
    (17, "DMK backs delimitation bill; Lok Sabha seats of 97 MPs changed",
     "NDTV", "REPORTED"),
    (18, "Denmark explores defence cooperation with India",
     "Times of India", "REPORTED"),
    (19, "J&K notifies National Law University, HQ in Budgam",
     "The Hindu", "OFFICIAL"),
    (20, "US airmen accused of child abuse in UK avoided British trial",
     "The Guardian", "REPORTED"),
    (21, "Eight arrested as a tonne of cocaine found in orange boxes",
     "BBC", "CONFIRMED"),
    (22, "AI labs sitting on \u2018bombshell\u2019 revelations, experts warn",
     "The Guardian", "REPORTED"),
    (23, "Coming off the pill: no longer the automatic choice",
     "BBC", "REPORTED"),
    (24, "Huw Edwards says he sometimes regrets pleading guilty",
     "BBC", "REPORTED"),
    (25, "Prince Harry makes \u2018secret visit alone\u2019 to King Charles",
     "BBC", "REPORTED"),
    (26, "David Fincher says \u2018Cliff Booth\u2019 could be his last film",
     "Variety", "REPORTED"),
    (27, "Indonesian film crews and Amar Bank tackle cash-flow gaps",
     "Variety", "REPORTED"),
    (28, "Indonesia\u2019s co-production fund moves toward implementation",
     "Variety", "REPORTED"),
    (29, "Schools to be told to set time aside for reading for pleasure",
     "BBC", "REPORTED"),
    (30, "Jury directions on rape myths should always be given",
     "BBC", "REPORTED"),
    (31, "Kapil Dev reacts to Siraj\u2019s continued Test snub",
     "Times of India", "REPORTED"),
    (32, "Can the US regain influence in the Sahel?",
     "Al Jazeera", "REPORTED"),
    (33, "Newcastle beat Brighton 1\u20130, Barnes penalty settles it",
     "AFP / BBC", "CONFIRMED"),
    (34, "Bournemouth\u2019s 11th straight win: 2\u20131 at Fulham",
     "AFP / BBC", "CONFIRMED"),
    (35, "Hawks visit Knicks at the Garden \u2014 tips 23:00 UTC, in progress",
     "Reuters", "ONGOING"),
    (36, "Today\u2019s Wordle: hints and answer for Sunday, Nov 29 (#1989)",
     "CNET", "REPORTED"),
]

TIMELINE = [
    ("00:46", "Tanker hit by a mine, Strait of Hormuz (first report)"),
    ("01:43", "Saudi defences intercept Houthi missiles over Riyadh"),
    ("08:00", "Spain's polling stations open"),
    ("12:00", "Merseyside derby kicks off; ends 1\u20131"),
    ("15:47", "Falcon 9 launches Cygnus NG-25, Cape Canaveral"),
    ("16:00", "Qatar GP starts; Antonelli wins by 31.5s"),
    ("19:00", "Spain polls close; PP 134, PSOE 115, Vox 53"),
    ("23:00", "Hawks @ Knicks tip off, Madison Square Garden"),
]

REGIONS = [
    ("Western Europe", 19, (29, 78, 216)),
    ("Middle East", 4, (180, 83, 9)),
    ("South Asia", 4, (21, 128, 61)),
    ("Southeast Asia", 2, (14, 116, 144)),
    ("North America", 5, (124, 58, 237)),
    ("Africa", 1, (190, 24, 93)),
    ("Global", 1, (71, 85, 105)),
]

DATE_CHECK = [
    ("USSF-380 launch", "02:26 UTC Mon 30 Nov"),
    ("Hawks 111\u201399 Knicks", "Fri 27 Nov \u2014 Friday's game"),
    ("Taiwan elections voting", "Sat 28 Nov"),
    ("Victoria election voting", "Sat 28 Nov"),
    ("Kunar school explosion", "Sat 28 Nov"),
    ("LA earthquake", "Sat 28 Nov"),
    ("Macy's parade", "Sat 28 Nov"),
    ("United Fidelity Bank seized", "Fri 27 Nov"),
]
NOT_YET = ("USSF-380 launch (02:26 UTC Mon 30 Nov) \u00b7 Hawks\u2013Knicks final "
           "(~01:30 UTC Mon) \u00b7 Raiders\u2013Browns SNF (01:20 UTC Mon) \u00b7 "
           "Victoria final seat count \u00b7 Taiwan CEC certification")

# ------------------------------------------------------------------ scenes
# Every scene is drawn vector art with PIL primitives. No photos, no AI.

def _sky(draw, x, y, w, h, top, bot):
    for i in range(h):
        r = top[0] + (bot[0] - top[0]) * i // h
        g = top[1] + (bot[1] - top[1]) * i // h
        b = top[2] + (bot[2] - top[2]) * i // h
        draw.line([(x, y + i), (x + w, y + i)], fill=(r, g, b))


def scene_spain(draw, x, y, w, h):
    _sky(draw, x, y, w, h, (253, 224, 130), (250, 196, 90))
    # parliament building
    draw.rectangle([x + w * 0.08, y + h * 0.45, x + w * 0.92, y + h * 0.86],
                   fill=(245, 240, 225), outline=(120, 100, 60))
    draw.polygon([(x + w * 0.05, y + h * 0.45), (x + w * 0.5, y + h * 0.22),
                  (x + w * 0.95, y + h * 0.45)], fill=(170, 40, 40))
    for i in range(5):
        cx = x + w * (0.18 + i * 0.16)
        draw.rectangle([cx, y + h * 0.5, cx + w * 0.05, y + h * 0.86],
                       fill=(200, 180, 140))
    # ballot box + ballot
    bx, by, bw, bh = x + w * 0.62, y + h * 0.55, w * 0.3, h * 0.3
    draw.rectangle([bx, by, bx + bw, by + bh], fill=(170, 40, 40))
    draw.rectangle([bx + bw * 0.1, by - h * 0.08, bx + bw * 0.9, by],
                   fill=(120, 25, 25))
    draw.polygon([(bx + bw * 0.35, by - h * 0.26), (bx + bw * 0.75, by - h * 0.30),
                  (bx + bw * 0.68, by - h * 0.06), (bx + bw * 0.28, by - h * 0.02)],
                 fill=(255, 255, 255), outline=(26, 26, 26))
    draw.line([(bx + bw * 0.4, by - h * 0.2), (bx + bw * 0.55, by - h * 0.12)],
              fill=(170, 40, 40), width=2)
    # Spanish flag strip
    draw.rectangle([x, y + h * 0.88, x + w, y + h], fill=(170, 40, 40))
    draw.rectangle([x, y + h * 0.92, x + w, y + h * 0.96], fill=(250, 196, 90))


def scene_cygnus(draw, x, y, w, h):
    _sky(draw, x, y, w, h, (10, 16, 40), (30, 50, 100))
    for sx, sy, r in [(0.12, 0.15, 1), (0.3, 0.08, 1), (0.55, 0.2, 2),
                      (0.75, 0.1, 1), (0.88, 0.3, 1), (0.2, 0.35, 1),
                      (0.65, 0.45, 1), (0.42, 0.12, 1)]:
        draw.ellipse([x + w * sx - r, y + h * sy - r,
                      x + w * sx + r, y + h * sy + r], fill=(255, 255, 255))
    # Earth curve
    draw.ellipse([x - w * 0.4, y + h * 0.82, x + w * 1.4, y + h * 1.7],
                 fill=(40, 110, 180))
    draw.arc([x - w * 0.4, y + h * 0.82, x + w * 1.4, y + h * 1.7],
             200, 340, fill=(140, 200, 240), width=3)
    # rocket body
    rx, rw = x + w * 0.46, w * 0.08
    draw.rectangle([rx, y + h * 0.18, rx + rw, y + h * 0.62], fill=(240, 240, 240))
    draw.polygon([(rx, y + h * 0.18), (rx + rw / 2, y + h * 0.04),
                  (rx + rw, y + h * 0.18)], fill=(185, 28, 28))
    draw.rectangle([rx - w * 0.02, y + h * 0.52, rx, y + h * 0.66],
                   fill=(185, 28, 28))
    draw.rectangle([rx + rw, y + h * 0.52, rx + rw + w * 0.02, y + h * 0.66],
                   fill=(185, 28, 28))
    # flame
    draw.polygon([(rx + w * 0.01, y + h * 0.62), (rx + rw / 2, y + h * 0.82),
                  (rx + rw - w * 0.01, y + h * 0.62)], fill=(255, 160, 40))
    draw.polygon([(rx + w * 0.025, y + h * 0.62), (rx + rw / 2, y + h * 0.74),
                  (rx + rw - w * 0.025, y + h * 0.62)], fill=(255, 230, 120))
    # Cygnus capsule (small, upper right)
    cx, cy = x + w * 0.78, y + h * 0.3
    draw.ellipse([cx - w * 0.05, cy - h * 0.06, cx + w * 0.05, cy + h * 0.06],
                 fill=(220, 220, 220), outline=(26, 26, 26))
    draw.rectangle([cx - w * 0.09, cy - h * 0.015, cx - w * 0.05, cy + h * 0.015],
                   fill=(40, 110, 180))
    draw.rectangle([cx + w * 0.05, cy - h * 0.015, cx + w * 0.09, cy + h * 0.015],
                   fill=(40, 110, 180))


def scene_daviscup(draw, x, y, w, h):
    _sky(draw, x, y, w, h, (180, 220, 245), (220, 235, 245))
    # court
    draw.rectangle([x, y + h * 0.5, x + w, y + h], fill=(60, 140, 90))
    draw.rectangle([x + w * 0.1, y + h * 0.55, x + w * 0.9, y + h * 0.95],
                   fill=(40, 110, 200), outline=(255, 255, 255), width=2)
    draw.line([(x + w * 0.5, y + h * 0.55), (x + w * 0.5, y + h * 0.95)],
              fill=(255, 255, 255), width=2)
    # net
    draw.rectangle([x + w * 0.1, y + h * 0.42, x + w * 0.9, y + h * 0.52],
                   fill=(220, 220, 220), outline=(26, 26, 26))
    for i in range(9):
        lx = x + w * (0.14 + i * 0.09)
        draw.line([(lx, y + h * 0.42), (lx, y + h * 0.52)], fill=(150, 150, 150))
    # ball
    bx, by = x + w * 0.72, y + h * 0.3
    draw.ellipse([bx - w * 0.05, by - h * 0.06, bx + w * 0.05, by + h * 0.06],
                 fill=(200, 230, 60), outline=(26, 26, 26))
    draw.arc([bx - w * 0.05, by - h * 0.06, bx + w * 0.05, by + h * 0.06],
             300, 60, fill=(255, 255, 255), width=2)
    # trophy
    tx, ty = x + w * 0.16, y + h * 0.18
    draw.polygon([(tx, ty), (tx + w * 0.16, ty), (tx + w * 0.13, ty + h * 0.16),
                  (tx + w * 0.03, ty + h * 0.16)], fill=(230, 190, 60),
                 outline=(120, 90, 20))
    draw.arc([tx - w * 0.04, ty + h * 0.02, tx + w * 0.04, ty + h * 0.1],
             90, 270, fill=(230, 190, 60), width=3)
    draw.arc([tx + w * 0.12, ty + h * 0.02, tx + w * 0.2, ty + h * 0.1],
             270, 90, fill=(230, 190, 60), width=3)
    draw.rectangle([tx + w * 0.06, ty + h * 0.16, tx + w * 0.1, ty + h * 0.22],
                   fill=(230, 190, 60))
    draw.rectangle([tx + w * 0.02, ty + h * 0.22, tx + w * 0.14, ty + h * 0.26],
                   fill=(120, 90, 20))


def scene_tanker(draw, x, y, w, h):
    _sky(draw, x, y, w, h, (240, 200, 140), (200, 120, 60))
    # sea
    draw.rectangle([x, y + h * 0.6, x + w, y + h], fill=(30, 80, 130))
    for i in range(3):
        wy = y + h * (0.68 + i * 0.1)
        draw.line([(x + w * 0.05, wy), (x + w * 0.95, wy)], fill=(120, 180, 220),
                  width=1)
    # tanker
    draw.rectangle([x + w * 0.12, y + h * 0.42, x + w * 0.78, y + h * 0.62],
                   fill=(120, 30, 30))
    draw.rectangle([x + w * 0.66, y + h * 0.3, x + w * 0.78, y + h * 0.42],
                   fill=(240, 240, 240))
    draw.line([(x + w * 0.2, y + h * 0.42), (x + w * 0.2, y + h * 0.28)],
              fill=(26, 26, 26), width=2)
    # flames + smoke
    fx = x + w * 0.3
    for j, (ox, fh, col) in enumerate([(0, 0.3, (255, 120, 20)),
                                       (0.06, 0.38, (255, 170, 40)),
                                       (0.12, 0.28, (255, 90, 20))]):
        draw.polygon([(fx + w * ox, y + h * 0.44),
                      (fx + w * (ox + 0.03), y + h * (0.44 - fh)),
                      (fx + w * (ox + 0.07), y + h * 0.44)], fill=col)
    draw.ellipse([x + w * 0.28, y + h * 0.02, x + w * 0.44, y + h * 0.16],
                 fill=(90, 90, 90))
    draw.ellipse([x + w * 0.38, y + h * 0.0, x + w * 0.54, y + h * 0.12],
                 fill=(120, 120, 120))
    # spiky mine in water
    mx, my, mr = x + w * 0.86, y + h * 0.72, w * 0.05
    for ang in range(0, 360, 45):
        import math
        a = math.radians(ang)
        draw.line([(mx, my),
                   (mx + math.cos(a) * mr * 1.8, my + math.sin(a) * mr * 1.8)],
                  fill=(26, 26, 26), width=2)
    draw.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(26, 26, 26))


def scene_missiles(draw, x, y, w, h):
    _sky(draw, x, y, w, h, (12, 18, 48), (50, 70, 120))
    for sx, sy in [(0.1, 0.15), (0.35, 0.08), (0.6, 0.2), (0.85, 0.12),
                   (0.2, 0.3), (0.75, 0.32)]:
        draw.ellipse([x + w * sx - 1, y + h * sy - 1,
                      x + w * sx + 1, y + h * sy + 1], fill=(255, 255, 255))
    # skyline
    for i, (bx0, bh, bw) in enumerate([(0.02, 0.3, 0.12), (0.16, 0.42, 0.1),
                                       (0.28, 0.34, 0.12), (0.42, 0.48, 0.1),
                                       (0.54, 0.36, 0.12), (0.68, 0.44, 0.1),
                                       (0.8, 0.32, 0.12)]):
        draw.rectangle([x + w * bx0, y + h * (0.95 - bh), x + w * (bx0 + bw),
                        y + h * 0.95], fill=(20, 25, 45))
        for wy in range(3):
            draw.rectangle([x + w * (bx0 + 0.02), y + h * (0.95 - bh + 0.05 + wy * 0.09),
                            x + w * (bx0 + 0.04), y + h * (0.95 - bh + 0.09 + wy * 0.09)],
                           fill=(255, 220, 120))
    draw.rectangle([x, y + h * 0.95, x + w, y + h], fill=(10, 12, 25))
    # missile trails arcing down + intercept bursts
    for tx in (0.25, 0.6, 0.85):
        draw.arc([x + w * (tx - 0.14), y + h * 0.05, x + w * (tx + 0.14),
                  y + h * 0.55], 300, 60, fill=(255, 170, 60), width=2)
        bx, by = x + w * tx, y + h * 0.42
        for k in range(8):
            import math
            a = math.radians(k * 45)
            draw.line([(bx, by),
                       (bx + math.cos(a) * w * 0.06, by + math.sin(a) * h * 0.09)],
                      fill=(255, 230, 120), width=2)
        draw.ellipse([bx - 3, by - 3, bx + 3, by + 3], fill=(255, 255, 200))


def scene_verica(draw, x, y, w, h):
    _sky(draw, x, y, w, h, (235, 225, 200), (200, 180, 140))
    # dig ground
    draw.rectangle([x, y + h * 0.62, x + w, y + h], fill=(150, 110, 70))
    draw.rectangle([x + w * 0.08, y + h * 0.68, x + w * 0.92, y + h * 0.92],
                   fill=(120, 85, 50), outline=(80, 55, 30))
    # big gold coin (sized to the shorter side so it fits wide-short cards)
    r = min(w, h) * 0.30
    cx, cy = x + w * 0.5, y + h * 0.42
    draw.ellipse([cx - r, cy - r * 1.15, cx + r, cy + r * 1.15],
                 fill=(230, 190, 60), outline=(140, 100, 20), width=2)
    draw.ellipse([cx - r * 0.75, cy - r * 0.85, cx + r * 0.75, cy + r * 0.85],
                 outline=(140, 100, 20), width=1)
    # profile silhouette on coin
    draw.ellipse([cx - r * 0.3, cy - r * 0.7, cx + r * 0.35, cy - r * 0.05],
                 fill=(170, 120, 30))
    draw.polygon([(cx - r * 0.3, cy - r * 0.1), (cx + r * 0.35, cy - r * 0.1),
                  (cx + r * 0.15, cy + r * 0.5), (cx - r * 0.1, cy + r * 0.5)],
                 fill=(170, 120, 30))
    # crown above coin
    draw.polygon([(cx - r * 0.45, cy - r * 1.15), (cx - r * 0.2, cy - r * 1.5),
                  (cx, cy - r * 1.25), (cx + r * 0.2, cy - r * 1.5),
                  (cx + r * 0.45, cy - r * 1.15)], fill=(230, 190, 60),
                 outline=(140, 100, 20))
    # small finds in the trench
    draw.ellipse([x + w * 0.18, y + h * 0.74, x + w * 0.28, y + h * 0.82],
                 fill=(230, 190, 60), outline=(140, 100, 20))
    draw.rectangle([x + w * 0.7, y + h * 0.76, x + w * 0.82, y + h * 0.84],
                   fill=(180, 180, 180), outline=(26, 26, 26))


def scene_chess(draw, x, y, w, h):
    # board
    sq = w / 8
    for r in range(4):
        for c in range(8):
            col = (240, 220, 180) if (r + c) % 2 == 0 else (120, 80, 50)
            draw.rectangle([x + c * sq, y + r * (h / 4),
                            x + (c + 1) * sq, y + (r + 1) * (h / 4)], fill=col)
    draw.rectangle([x, y, x + w - 1, y + h - 1], outline=(60, 40, 20), width=2)
    # white king
    kx, ky = x + w * 0.2, y + h * 0.42
    draw.ellipse([kx - w * 0.05, ky - h * 0.14, kx + w * 0.05, ky - h * 0.04],
                 fill=(255, 255, 255), outline=(26, 26, 26))
    draw.polygon([(kx - w * 0.06, ky - h * 0.04), (kx + w * 0.06, ky - h * 0.04),
                  (kx + w * 0.04, ky + h * 0.14), (kx - w * 0.04, ky + h * 0.14)],
                 fill=(255, 255, 255), outline=(26, 26, 26))
    draw.line([(kx, ky - h * 0.2), (kx, ky - h * 0.1)], fill=(26, 26, 26), width=2)
    draw.line([(kx - w * 0.02, ky - h * 0.15), (kx + w * 0.02, ky - h * 0.15)],
              fill=(26, 26, 26), width=2)
    # black knight
    nx, ny = x + w * 0.68, y + h * 0.45
    draw.polygon([(nx - w * 0.06, ny + h * 0.14), (nx - w * 0.05, ny - h * 0.05),
                  (nx + w * 0.02, ny - h * 0.16), (nx + w * 0.07, ny - h * 0.1),
                  (nx + w * 0.05, ny - h * 0.02), (nx + w * 0.07, ny + h * 0.14)],
                 fill=(26, 26, 26))
    # clock
    draw.rectangle([x + w * 0.78, y + h * 0.05, x + w * 0.97, y + h * 0.3],
                   fill=(240, 240, 240), outline=(26, 26, 26))
    draw.text((x + w * 0.82, y + h * 0.1), "3:2", font=sans(11, bold=True),
              fill=(185, 28, 28))


def scene_f1(draw, x, y, w, h):
    _sky(draw, x, y, w, h, (250, 210, 140), (240, 180, 90))
    # desert + track
    draw.rectangle([x, y + h * 0.6, x + w, y + h], fill=(200, 160, 110))
    draw.rectangle([x, y + h * 0.66, x + w, y + h * 0.86], fill=(60, 60, 60))
    for i in range(6):
        lx = x + w * (0.05 + i * 0.17)
        draw.rectangle([lx, y + h * 0.74, lx + w * 0.08, y + h * 0.78],
                       fill=(255, 255, 255))
    # F1 car (side profile)
    cx, cy = x + w * 0.18, y + h * 0.62
    draw.polygon([(cx, cy), (cx + w * 0.42, cy - h * 0.08),
                  (cx + w * 0.55, cy), (cx + w * 0.5, cy + h * 0.06),
                  (cx + w * 0.05, cy + h * 0.06)], fill=(200, 30, 30))
    draw.polygon([(cx + w * 0.3, cy - h * 0.02), (cx + w * 0.38, cy - h * 0.14),
                  (cx + w * 0.46, cy - h * 0.02)], fill=(200, 30, 30))
    draw.rectangle([cx - w * 0.02, cy - h * 0.16, cx + w * 0.02, cy + h * 0.02],
                   fill=(26, 26, 26))  # rear wing
    for wx in (0.14, 0.48):
        draw.ellipse([x + w * wx - w * 0.05, cy + h * 0.02,
                      x + w * wx + w * 0.05, cy + h * 0.12], fill=(26, 26, 26))
        draw.ellipse([x + w * wx - w * 0.02, cy + h * 0.05,
                      x + w * wx + w * 0.02, cy + h * 0.09], fill=(180, 180, 180))
    # checkered flag
    fx, fy = x + w * 0.78, y + h * 0.12
    draw.line([(fx, fy), (fx, fy + h * 0.5)], fill=(26, 26, 26), width=2)
    for r in range(3):
        for c in range(4):
            col = (26, 26, 26) if (r + c) % 2 == 0 else (255, 255, 255)
            draw.rectangle([fx + c * w * 0.045, fy + r * h * 0.09,
                            fx + (c + 1) * w * 0.045, fy + (r + 1) * h * 0.09],
                           fill=col, outline=(26, 26, 26))
    # speed lines
    for i in range(3):
        ly = y + h * (0.2 + i * 0.08)
        draw.line([(x + w * 0.05, ly), (x + w * 0.2, ly)], fill=(255, 255, 255),
                  width=2)


def _stadium(draw, x, y, w, h, shirt_a, shirt_b):
    _sky(draw, x, y, w, h, (150, 200, 240), (200, 225, 240))
    # stands
    draw.rectangle([x, y + h * 0.3, x + w, y + h * 0.62], fill=(90, 100, 120))
    for i in range(14):
        px = x + w * (0.03 + i * 0.07)
        draw.ellipse([px, y + h * 0.38, px + w * 0.03, y + h * 0.46],
                     fill=(220, 220, 220))
    # pitch
    draw.rectangle([x, y + h * 0.62, x + w, y + h], fill=(50, 160, 80))
    draw.ellipse([x + w * 0.42, y + h * 0.72, x + w * 0.58, y + h * 0.92],
                 outline=(255, 255, 255), width=2)
    # two players
    for px, col in ((0.3, shirt_a), (0.62, shirt_b)):
        px0 = x + w * px
        draw.ellipse([px0 - w * 0.03, y + h * 0.6, px0 + w * 0.03, y + h * 0.68],
                     fill=(240, 200, 160))
        draw.rectangle([px0 - w * 0.035, y + h * 0.68, px0 + w * 0.035,
                        y + h * 0.82], fill=col)
        draw.line([(px0 - w * 0.02, y + h * 0.82), (px0 - w * 0.03, y + h * 0.95)],
                  fill=(26, 26, 26), width=2)
        draw.line([(px0 + w * 0.02, y + h * 0.82), (px0 + w * 0.03, y + h * 0.95)],
                  fill=(26, 26, 26), width=2)
    # ball
    bx, by = x + w * 0.48, y + h * 0.86
    draw.ellipse([bx - w * 0.035, by - h * 0.045, bx + w * 0.035, by + h * 0.045],
                 fill=(255, 255, 255), outline=(26, 26, 26))
    draw.polygon([(bx, by - h * 0.02), (bx + w * 0.02, by + h * 0.01),
                  (bx - w * 0.02, by + h * 0.01)], fill=(26, 26, 26))


def scene_derby(draw, x, y, w, h):
    _stadium(draw, x, y, w, h, (30, 80, 200), (200, 30, 30))


def scene_arsenal(draw, x, y, w, h):
    _stadium(draw, x, y, w, h, (200, 30, 30), (140, 200, 240))
    # scoreboard strip
    draw.rectangle([x + w * 0.62, y + h * 0.06, x + w * 0.98, y + h * 0.22],
                   fill=(26, 26, 26))
    draw.text((x + w * 0.65, y + h * 0.08), "ARS 2-2",
              font=sans(8, bold=True), fill=(255, 255, 255))


def scene_nfl(draw, x, y, w, h):
    _sky(draw, x, y, w, h, (20, 30, 70), (60, 90, 140))
    # floodlights
    for lx in (0.12, 0.88):
        draw.line([(x + w * lx, y + h * 0.1), (x + w * lx, y + h * 0.5)],
                  fill=(200, 200, 200), width=2)
        draw.ellipse([x + w * lx - w * 0.05, y + h * 0.04,
                      x + w * lx + w * 0.05, y + h * 0.12], fill=(255, 240, 180))
    # field
    draw.rectangle([x, y + h * 0.55, x + w, y + h], fill=(40, 130, 70))
    for i in range(5):
        lx = x + w * (0.1 + i * 0.2)
        draw.line([(lx, y + h * 0.55), (lx, y + h)], fill=(255, 255, 255), width=1)
    # goalposts
    draw.line([(x + w * 0.5, y + h * 0.3), (x + w * 0.5, y + h * 0.6)],
              fill=(255, 220, 60), width=3)
    draw.line([(x + w * 0.42, y + h * 0.3), (x + w * 0.58, y + h * 0.3)],
              fill=(255, 220, 60), width=3)
    draw.line([(x + w * 0.42, y + h * 0.3), (x + w * 0.42, y + h * 0.42)],
              fill=(255, 220, 60), width=2)
    draw.line([(x + w * 0.58, y + h * 0.3), (x + w * 0.58, y + h * 0.42)],
              fill=(255, 220, 60), width=2)
    # football
    bx, by = x + w * 0.5, y + h * 0.72
    draw.ellipse([bx - w * 0.09, by - h * 0.07, bx + w * 0.09, by + h * 0.07],
                 fill=(140, 80, 40), outline=(90, 50, 20))
    draw.line([(bx - w * 0.04, by), (bx + w * 0.04, by)], fill=(255, 255, 255),
              width=2)
    for k in range(-2, 3):
        draw.line([(bx + w * k * 0.016, by - h * 0.03),
                   (bx + w * k * 0.016, by + h * 0.03)], fill=(255, 255, 255),
                  width=1)


def scene_hull(draw, x, y, w, h):
    _stadium(draw, x, y, w, h, (255, 170, 40), (30, 60, 160))
    # scoreboard strip
    draw.rectangle([x + w * 0.62, y + h * 0.06, x + w * 0.98, y + h * 0.22],
                   fill=(26, 26, 26))
    draw.text((x + w * 0.65, y + h * 0.08), "CRY 2-3",
              font=sans(8, bold=True), fill=(255, 255, 255))


def scene_maddison(draw, x, y, w, h):
    _sky(draw, x, y, w, h, (150, 200, 240), (200, 225, 240))
    # goal
    draw.rectangle([x + w * 0.55, y + h * 0.25, x + w * 0.95, y + h * 0.7],
                   outline=(255, 255, 255), width=3)
    for i in range(5):
        lx = x + w * (0.58 + i * 0.08)
        draw.line([(lx, y + h * 0.25), (lx, y + h * 0.7)], fill=(255, 255, 255),
                  width=1)
    for j in range(3):
        ly = y + h * (0.32 + j * 0.14)
        draw.line([(x + w * 0.55, ly), (x + w * 0.95, ly)], fill=(255, 255, 255),
                  width=1)
    # pitch
    draw.rectangle([x, y + h * 0.7, x + w, y + h], fill=(50, 160, 80))
    # corner flag
    draw.line([(x + w * 0.12, y + h * 0.35), (x + w * 0.12, y + h * 0.85)],
              fill=(255, 255, 255), width=2)
    draw.polygon([(x + w * 0.12, y + h * 0.35), (x + w * 0.26, y + h * 0.4),
                  (x + w * 0.12, y + h * 0.45)], fill=(255, 220, 60))
    # curling ball path (dotted arc from corner to goal)
    for t in range(11):
        tt = t / 10
        px = x + w * (0.14 + 0.55 * tt)
        py = y + h * (0.78 - 0.45 * tt + 0.1 * tt * tt)
        draw.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(255, 255, 255))
    # ball in the net
    bx, by = x + w * 0.78, y + h * 0.4
    draw.ellipse([bx - w * 0.04, by - h * 0.05, bx + w * 0.04, by + h * 0.05],
                 fill=(255, 255, 255), outline=(26, 26, 26))
    # "2" badge
    draw.ellipse([x + w * 0.82, y + h * 0.72, x + w * 0.97, y + h * 0.94],
                 fill=(26, 26, 26))
    draw.text((x + w * 0.865, y + h * 0.76), "2", font=sans(12, bold=True),
              fill=(255, 255, 255))


SCENES = {
    "spain": scene_spain, "cygnus": scene_cygnus, "daviscup": scene_daviscup,
    "tanker": scene_tanker, "missiles": scene_missiles, "verica": scene_verica,
    "chess": scene_chess, "f1": scene_f1, "derby": scene_derby,
    "arsenal": scene_arsenal, "nfl": scene_nfl, "hull": scene_hull,
    "maddison": scene_maddison,
}

# ------------------------------------------------------------------ layout

def draw_masthead(draw):
    draw.line([(0, 8), (W, 8)], fill=RULE, width=2)
    title = "THE WORLD IN ONE DAY"
    f = serif(40, bold=True)
    tw = draw.textlength(title, font=f)
    draw.text(((W - tw) / 2, 12), title, font=f, fill=INK)
    date = "SUNDAY  29  NOVEMBER  2026"
    f2 = sans(14, bold=True)
    tw = draw.textlength(date, font=f2)
    draw.text(((W - tw) / 2, 58), date, font=f2, fill=NAVY)
    deck = ("Spain turns right as S\u00e1nchez concedes  \u00b7  a Falcon 9 carries "
            "Cygnus to the station  \u00b7  Italy's Davis Cup four-peat")
    f3 = serif(13, italic=True)
    tw = draw.textlength(deck, font=f3)
    fit_one_line(draw, deck, f3, 992, tag="masthead deck")
    draw.text(((W - tw) / 2, 78), deck, font=f3, fill=MUTED)
    draw.line([(16, 100), (W - 16, 100)], fill=RULE, width=1)


def draw_stats(draw):
    stats = "36 STORIES  \u00b7  7 REGIONS  \u00b7  18 SOURCES  \u00b7  16 FIELDS"
    f = sans(13, bold=True)
    tw = draw.textlength(stats, font=f)
    draw.text(((W - tw) / 2, 106), stats, font=f, fill=INK)
    draw.line([(16, 126), (W - 16, 126)], fill=RULE, width=1)


def draw_region_bar(draw):
    x, y, total_w, h = 16, 130, 992, 14
    total = sum(c for _, c, _ in REGIONS)
    cx = x
    for name, count, col in REGIONS:
        seg = int(total_w * count / total)
        draw.rectangle([cx, y, cx + seg - 1, y + h], fill=col)
        cx += seg
    # legend line
    lx = 16
    f = sans(10)
    for name, count, col in REGIONS:
        sw = 9
        draw.rectangle([lx, 150, lx + sw, 150 + sw], fill=col)
        label = "%s %d" % (name, count)
        draw.text((lx + sw + 3, 148), label, font=f, fill=INK)
        lx += sw + 3 + int(draw.textlength(label, font=f)) + 14


def paste_scene(img, fn, x, y, w, h):
    """Render a scene into a temp image of exactly the bbox, then paste.
    This clips any drawing that would spill outside the card."""
    tmp = Image.new("RGB", (w, h), PAPER)
    d = ImageDraw.Draw(tmp)
    fn(d, 0, 0, w, h)
    img.paste(tmp, (x, y))


def draw_featured(img, draw, items, y0):
    card_w, gap, hgt = 322, 13, 186
    for i, st in enumerate(items):
        x = 16 + i * (card_w + gap)
        draw.rectangle([x, y0, x + card_w - 1, y0 + hgt - 1], fill=CARD_BG,
                       outline=RULE, width=1)
        paste_scene(img, SCENES[st["scene"]], x + 1, y0 + 1, card_w - 2, 76)
        # number badge
        draw.ellipse([x + 8, y0 + 82, x + 26, y0 + 100], fill=RED)
        draw.text((x + 13, y0 + 84), str(st["num"]), font=sans(10, bold=True),
                  fill=(255, 255, 255))
        draw_block(draw, st["head"], sans(13, bold=True), x + 32, y0 + 82,
                   card_w - 40, 2, 15, tag="featured head %d" % st["num"])
        draw_block(draw, st["deck"], sans(10), x + 8, y0 + 114,
                   card_w - 16, 3, 12, tag="featured deck %d" % st["num"])
        draw_block(draw, "WHY IT MATTERS: " + st["why"], serif(10, italic=True),
                   x + 8, y0 + 152, card_w - 16, 2, 10,
                   tag="featured why %d" % st["num"])
        src = "%s \u00b7 %s" % (st["src"], st["status"])
        draw.text((x + 8, y0 + hgt - 10), src, font=sans(8, bold=True),
                  fill=MUTED)


def draw_small(img, draw, items, y0):
    card_w, gap, hgt = 192, 6, 96
    for i, st in enumerate(items):
        row, col = divmod(i, 5)
        x = 16 + col * (card_w + gap)
        y = y0 + row * (hgt + 6)
        draw.rectangle([x, y, x + card_w - 1, y + hgt - 1], fill=CARD_BG,
                       outline=RULE, width=1)
        paste_scene(img, SCENES[st["scene"]], x + 1, y + 1, card_w - 2, 38)
        draw.ellipse([x + 5, y + 42, x + 19, y + 56], fill=RED)
        draw.text((x + 9, y + 44), str(st["num"]), font=sans(9, bold=True),
                  fill=(255, 255, 255))
        draw_block(draw, st["head"], sans(10, bold=True), x + 23, y + 42,
                   card_w - 28, 2, 12, tag="small head %d" % st["num"])
        draw_block(draw, st["deck"], sans(8), x + 5, y + 68,
                   card_w - 10, 1, 10, tag="small deck %d" % st["num"])
        src = "%s \u00b7 %s" % (st["src"], st["status"])
        draw.text((x + 5, y + hgt - 12), src, font=sans(8, bold=True),
                  fill=MUTED)


def draw_map(draw, x0, y0, w, h):
    draw.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=CARD_BG,
                   outline=RULE, width=1)
    draw.text((x0 + 8, y0 + 5), "WHERE IT HAPPENED \u2014 PINS 1\u201313",
              font=sans(10, bold=True), fill=INK)
    mx, my = x0, y0 + 20
    mw, mh = w, h - 20
    draw.rectangle([mx, my, mx + mw - 1, my + mh - 1], fill=(205, 225, 245))
    # graticule
    for gx in range(0, mw, 60):
        draw.line([(mx + gx, my), (mx + gx, my + mh)], fill=(255, 255, 255),
                  width=1)
    for gy in range(0, mh, 27):
        draw.line([(mx, my + gy), (mx + mw, my + gy)], fill=(255, 255, 255),
                  width=1)
    land = (232, 222, 190)
    edge = (160, 150, 120)
    polys = [
        [(28, 12), (105, 8), (118, 30), (100, 42), (78, 52), (55, 48),
         (35, 32), (22, 22)],
        [(105, 58), (140, 54), (152, 78), (132, 98), (112, 78)],
        [(222, 14), (262, 10), (272, 30), (248, 38), (228, 30)],
        [(230, 46), (278, 44), (288, 72), (258, 92), (236, 70)],
        [(280, 10), (420, 6), (455, 28), (428, 52), (380, 62), (320, 54),
         (288, 34)],
        [(388, 80), (438, 76), (448, 92), (398, 96)],
    ]
    sx, sy = mw / 480.0, mh / 108.0
    for poly in polys:
        pts = [(mx + px * sx, my + py * sy) for px, py in poly]
        draw.polygon(pts, fill=land, outline=edge)
    pins = [(1, 222, 52), (2, 140, 44), (3, 270, 44), (4, 326, 52),
            (5, 298, 60), (6, 222, 38), (7, 256, 36), (8, 318, 42),
            (9, 216, 20), (10, 248, 26), (11, 116, 38), (12, 260, 12),
            (13, 236, 10)]
    for num, px, py in pins:
        cx, cy = mx + px * sx, my + py * sy
        r = 6
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED,
                     outline=(255, 255, 255), width=1)
        lbl = str(num)
        tw = draw.textlength(lbl, font=sans(7, bold=True))
        draw.text((cx - tw / 2, cy - 4), lbl, font=sans(7, bold=True),
                  fill=(255, 255, 255))
    draw.text((x0 + 8, y0 + h - 13),
              "Pins match the 13 illustrated stories. Map schematic, not to scale.",
              font=sans(8), fill=MUTED)


def draw_timeline(draw, x0, y0, w, h):
    draw.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=CARD_BG,
                   outline=RULE, width=1)
    draw.text((x0 + 10, y0 + 5), "SUNDAY IN UTC \u2014 TIMELINE",
              font=sans(10, bold=True), fill=INK)
    lx = x0 + 52
    draw.line([(lx, y0 + 24), (lx, y0 + h - 22)], fill=NAVY, width=2)
    y = y0 + 22
    for t, ev in TIMELINE:
        draw.ellipse([lx - 4, y + 3, lx + 4, y + 11], fill=RED,
                     outline=(255, 255, 255))
        draw.text((x0 + 10, y), t, font=sans(10, bold=True), fill=NAVY)
        fit_one_line(draw, ev, sans(10), w - 70, tag="timeline %s" % t)
        draw.text((lx + 10, y), ev, font=sans(10), fill=INK)
        y += 12
    draw.text((x0 + 10, y0 + h - 12),
              "All times UTC, Sunday 29 November 2026.",
              font=sans(8), fill=MUTED)


def draw_list(draw, y0):
    draw.text((16, y0), "THE REST OF THE DAY \u2014 IN READING ORDER",
              font=sans(11, bold=True), fill=INK)
    draw.line([(16, y0 + 16), (W - 16, y0 + 16)], fill=RULE, width=1)
    y = y0 + 20
    cols = [LIST[:12], LIST[12:]]
    for ci, col in enumerate(cols):
        cx = 16 + ci * 508
        cy = y
        for num, head, src, status in col:
            line = "%d. %s \u2014 %s \u00b7 %s" % (num, head, src, status)
            fit_one_line(draw, line, sans(10), 484, tag="list %d" % num)
            draw.text((cx, cy), str(num) + ".", font=sans(10, bold=True),
                      fill=RED)
            draw.text((cx + 22, cy), head, font=sans(10), fill=INK)
            tail = "%s \u00b7 %s" % (src, status)
            tw = draw.textlength(tail, font=sans(9, bold=True))
            draw.text((cx + 484 - tw, cy), tail, font=sans(9, bold=True),
                      fill=MUTED)
            cy += 18


def draw_datecheck(draw, y0, hgt):
    draw.rectangle([16, y0, W - 17, y0 + hgt - 1], fill=(254, 242, 242),
                   outline=RED, width=2)
    draw.text((26, y0 + 5), "DATE CHECK \u2014 LEFT OUT, NOT 29 NOVEMBER",
              font=sans(11, bold=True), fill=RED)
    items = "  \u00b7  ".join("%s \u2014 %s" % (s, d) for s, d in DATE_CHECK)
    draw_block(draw, items, sans(9), 26, y0 + 22, 972, 2, 11,
               tag="date check items")
    draw.text((26, y0 + hgt - 14), "NOT YET: " + NOT_YET,
              font=sans(9, bold=True), fill=INK)


def draw_footer(draw, y0):
    aff = ("Every story here happened or was first reported on "
           "Sunday 29 November 2026.")
    f = serif(11, bold=True)
    tw = draw.textlength(aff, font=f)
    draw.text(((W - tw) / 2, y0), aff, font=f, fill=INK)
    leg = ("OFFICIAL = authority action  \u00b7  CONFIRMED = 2+ outlets  "
           "\u00b7  REPORTED = 1 outlet  \u00b7  CLAIM = unverified claim  "
           "\u00b7  ONGOING = still running   \u2014   Scenes are drawn "
           "illustrations, not photographs.")
    f2 = sans(9)
    tw = draw.textlength(leg, font=f2)
    fit_one_line(draw, leg, f2, 992, tag="footer legend")
    draw.text(((W - tw) / 2, y0 + 13), leg, font=f2, fill=MUTED)


def build():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    draw_masthead(draw)
    draw_stats(draw)
    draw_region_bar(draw)
    draw_featured(img, draw, FEATURED, 164)
    draw_small(img, draw, SMALL, 356)
    draw_map(draw, 16, 560, 480, 132)
    draw_timeline(draw, 508, 560, 500, 132)
    draw_list(draw, 696)
    draw_datecheck(draw, 934, 62)
    draw_footer(draw, 1000)
    img.save(OUT, format="PNG")
    return img


def main():
    build()
    size = os.path.getsize(OUT)
    with open(OUT, "rb") as fh:
        sha = hashlib.sha256(fh.read()).hexdigest()
    print("entry.png: %d bytes, sha256 %s" % (size, sha))
    if size > 1048576:
        print("FAIL: entry.png over 1 MiB")
        sys.exit(1)
    im = Image.open(OUT)
    if im.size != (1024, 1024):
        print("FAIL: wrong size %s" % (im.size,))
        sys.exit(1)
    if WARNINGS:
        print("WARNINGS (%d):" % len(WARNINGS))
        for wmsg in WARNINGS:
            print("  " + wmsg)
        sys.exit(2)
    print("OK: no truncation warnings")


if __name__ == "__main__":
    main()
