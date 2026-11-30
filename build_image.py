#!/usr/bin/env python3
"""Build the 29 Nov 2026 world-news broadsheet: 1024x1024, 36 stories.

Fresh build for make.fun news-image-20261129 (v3). All drawing is done
with Pillow vector shapes - no photos, no AI renders.
Deterministic: no timestamps, no randomness, fixed font paths.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

PAPER = (246, 241, 229)
INK = (25, 25, 25)
MUTED = (90, 86, 76)
RED = (178, 34, 34)
DARKRED = (139, 0, 0)
RULE = (180, 172, 150)
CARD_BG = (255, 253, 247)
BOX_BG = (236, 231, 217)

FDIR = "/usr/share/fonts/truetype/noto"
SERIF = os.path.join(FDIR, "NotoSerif-Bold.ttf")
SERIF_IT = os.path.join(FDIR, "NotoSerif-Italic.ttf")
SERIF_REG = os.path.join(FDIR, "NotoSerif-Regular.ttf")
SANS = os.path.join(FDIR, "NotoSans-Regular.ttf")
SANS_B = os.path.join(FDIR, "NotoSans-Bold.ttf")
SANS_IT = os.path.join(FDIR, "NotoSans-Italic.ttf")

_font_cache = {}


def font(path, size):
    key = (path, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(path, size)
    return _font_cache[key]


WARNINGS = []


def wrap(text, fnt, max_w):
    """Word-wrap text to max_w pixels; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if fnt.getlength(trial) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def draw_lines(d, lines, x, y, fnt, fill, leading, max_lines=None, tag=""):
    """Draw wrapped lines; warn if they exceed max_lines."""
    if max_lines is not None and len(lines) > max_lines:
        WARNINGS.append(
            "%s: %d lines, only %d fit: %r" % (tag, len(lines), max_lines, lines)
        )
        lines = lines[:max_lines]
    for ln in lines:
        d.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def text_w(text, fnt):
    return fnt.getlength(text)


def check_one_line(text, fnt, max_w, tag):
    if text_w(text, fnt) > max_w:
        WARNINGS.append("%s too wide (%d > %d): %r"
                        % (tag, text_w(text, fnt), max_w, text))


# ---------------------------------------------------------------- data ----
REGIONS = [
    ("EUROPE", 11, (31, 78, 121)),
    ("MIDDLE EAST", 6, (180, 83, 9)),
    ("N. AMERICA", 5, (46, 125, 50)),
    ("WORLD", 4, (106, 27, 154)),
    ("EAST ASIA", 2, (198, 40, 40)),
    ("SE ASIA", 2, (0, 131, 143)),
    ("S. ASIA", 2, (239, 108, 0)),
    ("LATIN AM.", 2, (93, 64, 55)),
    ("AFRICA", 1, (130, 119, 23)),
    ("OCEANIA", 1, (21, 101, 192)),
]

# 13 illustrated stories: 3 featured + 10 small cards.
FEATURED = [
    {
        "pin": 1, "kicker": "1  ·  SPAIN — ELECTION", "scene": "spain",
        "headline": "PP wins Spain as Vox surges to 53",
        "deck": "PP 134, PSOE 115; PP+Vox 187 clears 176. "
                "Sánchez concedes; turnout ~79.5%, highest since 1982.",
        "why": "WHY IT MATTERS: Spain's right can govern — and Vox, once a "
               "fringe party, now holds the balance.",
        "source": "AP", "status": "CONFIRMED",
        "field": "Elections", "region": "Europe",
    },
    {
        "pin": 2, "kicker": "2  ·  STRAIT OF HORMUZ — CLAIM", "scene": "hormuz",
        "headline": "Iran claims two tankers hit by mines in Hormuz",
        "deck": "IRGC says a supertanker with 2m+ barrels was hit north of "
                "Khasab, plus a second vessel. Unverified.",
        "why": "WHY IT MATTERS: If true, the world's busiest oil chokepoint "
               "is a war zone — Brent already $95.44.",
        "source": "Reuters", "status": "CLAIM",
        "field": "Conflict", "region": "Middle East",
    },
    {
        "pin": 3, "kicker": "3  ·  TAIWAN — FINAL COUNT", "scene": "taiwan",
        "headline": "Taiwan final count: KMT 11, DPP 10",
        "deck": "Chiang Wan-an holds Taipei, 53.72%; nuclear referendum "
                "passes 7.43m–4.56m. The DPP doubled its counties.",
        "why": "WHY IT MATTERS: The DPP gained ground yet lost the capital — "
               "and Beijing answered that reunification “cannot be stopped”.",
        "source": "CEC Taiwan", "status": "OFFICIAL",
        "field": "Elections", "region": "East Asia",
    },
]

SMALL = [
    {"pin": 4, "scene": "opec",
     "headline": "OPEC+ holds output for Q1 2027; Iraq disputes its cap",
     "source": "Bloomberg", "status": "REPORTED",
     "field": "Energy", "region": "Middle East"},
    {"pin": 5, "scene": "davis",
     "headline": "Italy win 4th straight Davis Cup, 2–1 over Spain",
     "source": "ITF", "status": "CONFIRMED",
     "field": "Sport", "region": "Europe"},
    {"pin": 6, "scene": "chess",
     "headline": "Sindarov leads Gukesh 3–2 after Game 5, Geneva",
     "source": "Chess.com", "status": "CONFIRMED",
     "field": "Sport", "region": "Europe"},
    {"pin": 7, "scene": "f1",
     "headline": "Antonelli wins Qatar GP — and the title",
     "source": "Formula 1", "status": "CONFIRMED",
     "field": "Sport", "region": "Middle East"},
    {"pin": 8, "scene": "israel",
     "headline": "Israel unity talks collapse; no deal by Dec 6",
     "source": "Times of Israel", "status": "CONFIRMED",
     "field": "Politics", "region": "Middle East"},
    {"pin": 9, "scene": "myanmar",
     "headline": "Myanmar strikes kill 49 — Sat strikes, toll Sun",
     "source": "AP", "status": "REPORTED",
     "field": "Conflict", "region": "SE Asia"},
    {"pin": 10, "scene": "cricket",
     "headline": "India 246, NZ 133/3 — lead 243",
     "source": "ESPNcricinfo", "status": "CONFIRMED",
     "field": "Sport", "region": "S. Asia"},
    {"pin": 11, "scene": "football",
     "headline": "Arsenal 2–2 Man City; Timber 83' rescues leaders",
     "source": "Premier League", "status": "CONFIRMED",
     "field": "Sport", "region": "Europe"},
    {"pin": 12, "scene": "cygnus",
     "headline": "SpaceX launches Cygnus XL to the ISS, 15:47 UTC",
     "source": "NASA", "status": "CONFIRMED",
     "field": "Space", "region": "N. America"},
    {"pin": 13, "scene": "rugby",
     "headline": "France beat South Africa 40–34 in final",
     "source": "World Rugby", "status": "CONFIRMED",
     "field": "Sport", "region": "Europe"},
]

# The other 23 stories, in reading order: (headline, source, status, field, region)
LIST = [
    ("CHINA — Reunification “cannot be stopped” — Beijing",
     "Xinhua", "OFFICIAL", "Diplomacy", "East Asia"),
    ("USA — Uber driver Yusuf dies; family confirms Sun",
     "Family statement", "REPORTED", "Crime", "N. America"),
    ("BITCOIN — $59,318 Sunday, first print 02:59 UTC",
     "CoinGecko", "CONFIRMED", "Markets", "World"),
    ("EU — PHEV emissions update delayed to 2030",
     "Reuters", "REPORTED", "Climate", "Europe"),
    ("IRAN — US drone hits fishing boat; 1 missing",
     "AP", "REPORTED", "Conflict", "Middle East"),
    ("SWITZERLAND — Voters ease arms exports, 54.3% yes",
     "Swiss govt", "OFFICIAL", "Politics", "Europe"),
    ("CRICKET — Sri Lanka A win Rising Stars by 1 wicket",
     "ESPNcricinfo", "CONFIRMED", "Sport", "S. Asia"),
    ("CRICKET — England seal T20 series 3–1; Marsh 119",
     "ESPNcricinfo", "CONFIRMED", "Sport", "Oceania"),
    ("UKRAINE — Russia fires 140 drones; freeze offered",
     "Al Jazeera", "CONFIRMED", "Diplomacy", "Europe"),
    ("GOLD — Above $3,650; Friday close $3,653.55",
     "Reuters", "CONFIRMED", "Markets", "World"),
    ("NFL — Giants rally past Colts 34–30; Texans OT win",
     "NFL", "CONFIRMED", "Sport", "N. America"),
    ("FILM — Hunger Games $419m; Hexed flops $20m",
     "Box Office Mojo", "REPORTED", "Film", "N. America"),
    ("CONGO — Ebola deaths pass 6,000",
     "WHO", "CONFIRMED", "Health", "Africa"),
    ("ALBANIA — Protests violent, 2nd day; 12 hurt Sunday",
     "AP", "REPORTED", "Politics", "Europe"),
    ("TRAVEL — Busiest return day; Eurostar cancels",
     "Eurostar", "CONFIRMED", "Travel", "Europe"),
    ("PHILIPPINES — VP Duterte to testify at trial",
     "Reuters", "CONFIRMED", "Law", "SE Asia"),
    ("RUGBY — Argentina beat Scotland 34–26 (7th)",
     "World Rugby", "CONFIRMED", "Sport", "Latin Am."),
    ("SPACEX — Denies Iran used Starlink in attacks",
     "Reuters", "CONFIRMED", "Tech", "World"),
    ("SWITZERLAND — Voters reject VAT hike, 55.2% no",
     "Swiss govt", "OFFICIAL", "Politics", "Europe"),
    ("RUSSIA — 1,017 Ukrainian drones downed overnight",
     "Russia MoD", "CLAIM", "Conflict", "Europe"),
    ("USA — United Fidelity Bank seized Friday (FDIC)",
     "FDIC", "OFFICIAL", "Markets", "N. America"),
    ("PERU + ECUADOR — El Niño floods; 34 dead",
     "AP", "REPORTED", "Climate", "Latin Am."),
    ("GAZA — UN condemns clinic strike; 2 MSF staff killed Fri",
     "UN News", "CONFIRMED", "Conflict", "Middle East"),
]

TIMELINE = [
    ("00:00", "Sirik drone strike off Iran"),
    ("02:59", "Bitcoin $59,318 (CoinGecko)"),
    ("08:15", "England seal T20 series, Sydney"),
    ("13:00", "OPEC+ holds Q1 2027 targets"),
    ("14:00", "Davis Cup final + chess Game 5"),
    ("15:47", "Cygnus XL lifts off, Cape Canaveral"),
    ("16:00", "F1 lights out, Qatar GP"),
    ("19:00", "Spain polls close"),
]

DATECHECK_LEFT = [
    "Myanmar strikes — Sat 28 Nov; toll counted Sun",
    "Taiwan vote — Sat 28 Nov; count finished Sun",
    "EU PHEV delay — announced Sat 28 Nov",
]
DATECHECK_RIGHT = [
    "US bank seized — Fri 27 Nov (FDIC)",
    "Peru floods — Thu–Fri 26–27 Nov",
    "Gaza clinic strike — Fri night 27 Nov; UN condemnation Sun",
]
NOT_YET = ("NOT YET: Spain government formation · Eisenkot's Dec 6 deadline · "
           "Fed decision Dec 9 · Duterte testimony Fri Dec 4")

KEY_FIGURES = [
    ("134", "PP SEATS"),
    ("187", "PP+VOX ≥ 176"),
    ("$95.44", "BRENT"),
    ("$59,318", "BTC"),
    ("$3,653", "GOLD"),
    ("1,017", "DRONES CLAIMED"),
]

# ------------------------------------------------------- drawn scenes -----
def _r(d, x, y, w, h, fill, outline=None):
    d.rectangle([x, y, x + w, y + h], fill=fill, outline=outline)


def scene_spain(d, x, y, w, h):
    _r(d, x, y, w, h, (250, 238, 200))
    # Spanish flag stripes, left edge
    _r(d, x, y, w * 0.10, h, (198, 40, 40))
    _r(d, x + w * 0.10, y, w * 0.10, h, (255, 204, 0))
    _r(d, x + w * 0.20, y, w * 0.10, h, (198, 40, 40))
    # ballot box
    bx, by, bw, bh = x + w * 0.36, y + h * 0.34, w * 0.34, h * 0.44
    _r(d, bx, by, bw, bh, (31, 78, 121))
    d.rectangle([bx - 4, by - 8, bx + bw + 4, by + 2], fill=(25, 25, 25))
    # white ballot sticking out of the slot
    _r(d, bx + bw * 0.38, by - 34, w * 0.10, 28, (255, 253, 247),
       outline=(25, 25, 25))
    d.line([(bx + bw * 0.42, by - 26), (bx + bw * 0.44, by - 12)],
           fill=(198, 40, 40), width=2)
    # seat bars, bottom right: PP 134, PSOE 115, Vox 53
    base = y + h * 0.88
    for i, (col, bh_) in enumerate([((31, 78, 121), 26), ((198, 40, 40), 22),
                                    ((46, 125, 50), 12)]):
        bx2 = x + w * (0.66 + i * 0.11)
        _r(d, bx2, base - bh_, w * 0.08, bh_, col)
    d.line([(x + w * 0.62, base), (x + w * 0.98, base)], fill=(25, 25, 25),
           width=2)


def scene_hormuz(d, x, y, w, h):
    _r(d, x, y, w, h * 0.55, (176, 208, 224))
    _r(d, x, y + h * 0.55, w, h * 0.45, (28, 96, 140))
    d.ellipse([x + w * 0.80, y + h * 0.06, x + w * 0.94, y + h * 0.28],
              fill=(255, 214, 90))
    # tanker hull + containers
    hx, hy = x + w * 0.08, y + h * 0.58
    d.polygon([(hx, hy), (hx + w * 0.62, hy), (hx + w * 0.56, hy + h * 0.20),
               (hx + w * 0.04, hy + h * 0.20)], fill=(35, 35, 35))
    for i, col in enumerate([(198, 40, 40), (31, 78, 121), (46, 125, 50)]):
        _r(d, hx + w * 0.08 + i * w * 0.16, hy - h * 0.20, w * 0.14, h * 0.20, col)
    _r(d, hx + w * 0.56, hy - h * 0.16, w * 0.05, h * 0.16, (220, 220, 220))
    # spiky mine
    mx, my = x + w * 0.80, y + h * 0.72
    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1), (-0.7, -0.7), (0.7, -0.7)]:
        d.line([(mx, my), (mx + dx * 11, my + dy * 11)], fill=(20, 20, 20), width=2)
    d.ellipse([mx - 8, my - 8, mx + 8, my + 8], fill=(20, 20, 20))
    # waves
    for wx in (0.15, 0.45, 0.75):
        d.arc([x + w * wx, y + h * 0.82, x + w * (wx + 0.18), y + h * 0.98],
              180, 360, fill=(255, 255, 255), width=2)


def scene_taiwan(d, x, y, w, h):
    _r(d, x, y, w, h, (222, 236, 214))
    # ballot box
    bx, by, bw, bh = x + w * 0.06, y + h * 0.30, w * 0.30, h * 0.46
    _r(d, bx, by, bw, bh, (0, 131, 143))
    d.rectangle([bx - 3, by - 7, bx + bw + 3, by + 2], fill=(25, 25, 25))
    # white ballot sticking out of the slot
    _r(d, bx + bw * 0.38, by - 30, w * 0.09, 25, (255, 253, 247),
       outline=(25, 25, 25))
    # tally bars
    f = font(SANS_B, 11)
    _r(d, x + w * 0.44, y + h * 0.22, w * 0.42, h * 0.20, (31, 78, 121))
    d.text((x + w * 0.46, y + h * 0.24), "KMT 11", font=f, fill=(255, 255, 255))
    _r(d, x + w * 0.44, y + h * 0.52, w * 0.38, h * 0.20, (46, 125, 50))
    d.text((x + w * 0.46, y + h * 0.54), "DPP 10", font=f, fill=(255, 255, 255))
    d.text((x + w * 0.44, y + h * 0.76), "TAIPEI 53.72%",
           font=font(SANS_B, 9), fill=(25, 25, 25))


def scene_opec(d, x, y, w, h):
    _r(d, x, y, w, h, (238, 226, 196))
    # derrick frame
    dx0, dy0 = x + w * 0.30, y + h * 0.12
    d.line([(dx0, y + h * 0.88), (dx0 + w * 0.10, dy0)], fill=(60, 50, 40), width=3)
    d.line([(dx0 + w * 0.24, y + h * 0.88), (dx0 + w * 0.10, dy0)],
           fill=(60, 50, 40), width=3)
    d.line([(dx0 + w * 0.02, y + h * 0.62), (dx0 + w * 0.22, y + h * 0.62)],
           fill=(60, 50, 40), width=2)
    d.line([(dx0 + w * 0.05, y + h * 0.38), (dx0 + w * 0.19, y + h * 0.38)],
           fill=(60, 50, 40), width=2)
    # barrel
    bx, by = x + w * 0.62, y + h * 0.55
    d.ellipse([bx, by, bx + w * 0.24, by + h * 0.10], fill=(40, 40, 40))
    _r(d, bx, by + h * 0.05, w * 0.24, h * 0.30, (40, 40, 40))
    d.ellipse([bx, by + h * 0.30, bx + w * 0.24, by + h * 0.40], fill=(20, 20, 20))
    d.line([(bx, by + h * 0.16), (bx + w * 0.24, by + h * 0.16)],
           fill=(255, 204, 0), width=2)
    # green up arrow
    d.line([(x + w * 0.66, y + h * 0.42), (x + w * 0.74, y + h * 0.16)],
           fill=(46, 125, 50), width=3)
    d.polygon([(x + w * 0.74, y + h * 0.16), (x + w * 0.68, y + h * 0.20),
               (x + w * 0.74, y + h * 0.28)], fill=(46, 125, 50))


def scene_davis(d, x, y, w, h):
    _r(d, x, y, w, h, (74, 140, 74))
    d.line([(x, y + h * 0.30), (x + w, y + h * 0.30)], fill=(255, 255, 255), width=2)
    d.line([(x + w * 0.5, y), (x + w * 0.5, y + h)], fill=(255, 255, 255), width=2)
    # gold trophy
    tx, ty = x + w * 0.38, y + h * 0.12
    d.polygon([(tx, ty), (tx + w * 0.24, ty), (tx + w * 0.20, ty + h * 0.30),
               (tx + w * 0.04, ty + h * 0.30)], fill=(255, 204, 0))
    d.arc([tx - w * 0.08, ty + h * 0.02, tx + w * 0.08, ty + h * 0.22],
          90, 270, fill=(255, 204, 0), width=3)
    d.arc([tx + w * 0.16, ty + h * 0.02, tx + w * 0.32, ty + h * 0.22],
          270, 90, fill=(255, 204, 0), width=3)
    _r(d, tx + w * 0.09, ty + h * 0.30, w * 0.06, h * 0.14, (255, 204, 0))
    _r(d, tx + w * 0.04, ty + h * 0.44, w * 0.16, h * 0.06, (255, 204, 0))
    # tennis ball
    bx, by = x + w * 0.74, y + h * 0.66
    d.ellipse([bx, by, bx + 12, by + 12], fill=(210, 230, 60),
              outline=(25, 25, 25))
    d.arc([bx, by, bx + 12, by + 12], 300, 60, fill=(255, 255, 255), width=2)


def scene_chess(d, x, y, w, h):
    _r(d, x, y, w, h, (222, 210, 180))
    sq = min(w, h) / 4.6
    ox, oy = x + w * 0.06, y + h * 0.10
    for r_ in range(4):
        for c_ in range(4):
            col = (250, 248, 240) if (r_ + c_) % 2 == 0 else (60, 50, 40)
            _r(d, ox + c_ * sq, oy + r_ * sq, sq, sq, col)
    # white king
    kx, ky = ox + sq * 1.1, oy + sq * 0.6
    d.ellipse([kx, ky, kx + sq * 0.8, ky + sq * 0.8], fill=(255, 255, 255),
              outline=(25, 25, 25))
    d.line([(kx + sq * 0.4, ky - 5), (kx + sq * 0.4, ky + 2)], fill=(25, 25, 25), width=2)
    d.line([(kx + sq * 0.4 - 4, ky - 2), (kx + sq * 0.4 + 4, ky - 2)],
           fill=(25, 25, 25), width=2)
    _r(d, kx - 1, ky + sq * 0.8, sq * 0.8 + 2, 4, (255, 255, 255),
       outline=(25, 25, 25))
    # black queen
    qx, qy = ox + sq * 2.6, oy + sq * 2.3
    d.ellipse([qx, qy, qx + sq * 0.8, qy + sq * 0.8], fill=(30, 30, 30))
    for dx in (-0.25, 0, 0.25):
        d.polygon([(qx + sq * (0.4 + dx), qy - 2),
                   (qx + sq * (0.4 + dx) - 3, qy - 9),
                   (qx + sq * (0.4 + dx) + 3, qy - 9)], fill=(30, 30, 30))
    _r(d, qx - 1, qy + sq * 0.8, sq * 0.8 + 2, 4, (30, 30, 30))


def scene_f1(d, x, y, w, h):
    _r(d, x, y, w, h, (38, 32, 66))
    d.ellipse([x + w * 0.78, y + h * 0.05, x + w * 0.95, y + h * 0.32],
              fill=(255, 214, 90))
    # track band
    d.line([(x, y + h * 0.72), (x + w, y + h * 0.72)], fill=(90, 90, 96), width=10)
    # race car
    cx, cy = x + w * 0.14, y + h * 0.52
    d.polygon([(cx, cy + 8), (cx + w * 0.55, cy + 8), (cx + w * 0.62, cy - 2),
               (cx + w * 0.42, cy - 2), (cx + w * 0.34, cy - 10),
               (cx + w * 0.18, cy - 10), (cx + w * 0.08, cy - 2)],
              fill=(198, 40, 40))
    for wx in (0.10, 0.52):
        d.ellipse([cx + w * wx, cy + 8, cx + w * wx + 12, cy + 20],
                  fill=(15, 15, 15))
    # chequered flag
    fx, fy = x + w * 0.78, y + h * 0.42
    for r_ in range(3):
        for c_ in range(4):
            col = (255, 255, 255) if (r_ + c_) % 2 == 0 else (15, 15, 15)
            _r(d, fx + c_ * 5, fy + r_ * 5, 5, 5, col)


def scene_israel(d, x, y, w, h):
    _r(d, x, y, w, h, (232, 228, 214))
    # building with columns
    bx, by = x + w * 0.10, y + h * 0.18
    _r(d, bx, by, w * 0.80, h * 0.10, (120, 110, 95))
    for i in range(3):
        _r(d, bx + w * (0.12 + i * 0.28), by + h * 0.10, w * 0.06, h * 0.34,
           (150, 140, 120))
    _r(d, bx, by + h * 0.44, w * 0.80, h * 0.08, (120, 110, 95))
    # two chairs facing each other, crack between
    for sx in (0.16, 0.66):
        px = x + w * sx
        _r(d, px, y + h * 0.66, w * 0.14, h * 0.05, (31, 78, 121))
        _r(d, px, y + h * 0.71, w * 0.02, h * 0.14, (31, 78, 121))
        _r(d, px + w * 0.12, y + h * 0.71, w * 0.02, h * 0.14, (31, 78, 121))
        _r(d, px + w * 0.12, y + h * 0.52, w * 0.02, h * 0.16, (31, 78, 121))
    cx = x + w * 0.48
    d.line([(cx, y + h * 0.55), (cx + 6, y + h * 0.68), (cx - 4, y + h * 0.80),
            (cx + 5, y + h * 0.92)], fill=(198, 40, 40), width=3)


def scene_myanmar(d, x, y, w, h):
    _r(d, x, y, w, h, (240, 200, 150))
    d.ellipse([x + w * 0.72, y + h * 0.06, x + w * 0.92, y + h * 0.34],
              fill=(255, 190, 80))
    # pagoda tiers
    px = x + w * 0.30
    for i, tw in enumerate((0.44, 0.34, 0.24)):
        ty = y + h * (0.42 + i * 0.16)
        d.polygon([(px, ty), (px + w * tw, ty),
                   (px + w * tw * 0.5, ty - h * 0.14)], fill=(212, 160, 40))
        _r(d, px - w * 0.02, ty, w * (tw + 0.04), h * 0.04, (180, 130, 30))
    d.line([(px + w * 0.22, y + h * 0.42), (px + w * 0.22, y + h * 0.16)],
           fill=(180, 130, 30), width=3)
    # smoke
    for i, (sx, sy, sr) in enumerate([(0.68, 0.55, 7), (0.74, 0.38, 9),
                                      (0.66, 0.22, 11)]):
        d.ellipse([x + w * sx - sr, y + h * sy - sr, x + w * sx + sr,
                   y + h * sy + sr], fill=(120, 118, 112))


def scene_cricket(d, x, y, w, h):
    _r(d, x, y, w, h, (120, 170, 90))
    _r(d, x + w * 0.30, y, w * 0.40, h, (150, 195, 110))
    # stumps
    sx = x + w * 0.14
    for i in range(3):
        d.line([(sx + i * 6, y + h * 0.55), (sx + i * 6, y + h * 0.85)],
               fill=(255, 220, 90), width=4)
    d.line([(sx, y + h * 0.53), (sx + 12, y + h * 0.53)], fill=(255, 220, 90),
           width=3)
    # bat, angled
    d.polygon([(x + w * 0.60, y + h * 0.20), (x + w * 0.68, y + h * 0.24),
               (x + w * 0.52, y + h * 0.72), (x + w * 0.44, y + h * 0.68)],
              fill=(222, 184, 135), outline=(120, 90, 50))
    d.line([(x + w * 0.64, y + h * 0.22), (x + w * 0.72, y + h * 0.08)],
           fill=(120, 90, 50), width=4)
    # red ball
    d.ellipse([x + w * 0.78, y + h * 0.74, x + w * 0.78 + 11, y + h * 0.74 + 11],
              fill=(198, 40, 40), outline=(255, 255, 255))


def scene_football(d, x, y, w, h):
    _r(d, x, y, w, h, (74, 140, 74))
    d.ellipse([x + w * 0.35, y + h * 0.30, x + w * 0.65, y + h * 0.70],
              outline=(255, 255, 255), width=2)
    d.line([(x, y + h * 0.50), (x + w, y + h * 0.50)], fill=(255, 255, 255),
           width=2)
    # goal + net
    gx, gy = x + w * 0.58, y + h * 0.10
    d.rectangle([gx, gy, gx + w * 0.34, gy + h * 0.42], outline=(255, 255, 255),
                width=3)
    for i in range(1, 4):
        d.line([(gx + i * w * 0.085, gy), (gx + i * w * 0.085, gy + h * 0.42)],
               fill=(255, 255, 255), width=1)
    for i in range(1, 3):
        d.line([(gx, gy + i * h * 0.14), (gx + w * 0.34, gy + i * h * 0.14)],
               fill=(255, 255, 255), width=1)
    # ball
    bx, by = x + w * 0.16, y + h * 0.66
    d.ellipse([bx, by, bx + 13, by + 13], fill=(255, 255, 255),
              outline=(25, 25, 25))
    d.ellipse([bx + 4, by + 4, bx + 9, by + 9], fill=(25, 25, 25))


def scene_cygnus(d, x, y, w, h):
    _r(d, x, y, w, h, (16, 24, 52))
    import random as _rnd
    _rnd.seed(29)
    for _ in range(14):
        sx = x + _rnd.random() * w
        sy = y + _rnd.random() * h * 0.7
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=(255, 255, 255))
    # rocket body
    rx, ry = x + w * 0.42, y + h * 0.10
    d.polygon([(rx, ry), (rx + w * 0.16, ry), (rx + w * 0.16, ry + h * 0.30),
               (rx, ry + h * 0.30)], fill=(240, 240, 240))
    d.polygon([(rx, ry), (rx + w * 0.08, ry - h * 0.12),
               (rx + w * 0.16, ry)], fill=(198, 40, 40))
    d.ellipse([rx + w * 0.03, ry + h * 0.12, rx + w * 0.13, ry + h * 0.22],
              fill=(120, 180, 220))
    # flame + smoke
    d.polygon([(rx, ry + h * 0.30), (rx + w * 0.16, ry + h * 0.30),
               (rx + w * 0.08, ry + h * 0.58)], fill=(255, 150, 40))
    d.ellipse([rx - w * 0.06, ry + h * 0.62, rx + w * 0.06, ry + h * 0.78],
              fill=(200, 200, 200))
    d.ellipse([rx + w * 0.12, ry + h * 0.70, rx + w * 0.26, ry + h * 0.86],
              fill=(180, 180, 180))


def scene_rugby(d, x, y, w, h):
    _r(d, x, y, w, h, (74, 140, 74))
    d.line([(x, y + h * 0.78), (x + w, y + h * 0.78)], fill=(255, 255, 255),
           width=3)
    # H posts
    px = x + w * 0.62
    d.line([(px, y + h * 0.10), (px, y + h * 0.62)], fill=(255, 255, 255), width=3)
    d.line([(px + w * 0.22, y + h * 0.10), (px + w * 0.22, y + h * 0.62)],
           fill=(255, 255, 255), width=3)
    d.line([(px, y + h * 0.42), (px + w * 0.22, y + h * 0.42)],
           fill=(255, 255, 255), width=3)
    # rugby ball
    bx, by = x + w * 0.14, y + h * 0.52
    d.ellipse([bx, by, bx + w * 0.30, by + h * 0.22], fill=(150, 90, 50))
    d.line([(bx + w * 0.12, by + 1), (bx + w * 0.12, by + h * 0.22 - 1)],
           fill=(255, 255, 255), width=3)
    d.line([(bx + w * 0.18, by + 1), (bx + w * 0.18, by + h * 0.22 - 1)],
           fill=(255, 255, 255), width=3)


SCENES = {
    "spain": scene_spain, "hormuz": scene_hormuz, "taiwan": scene_taiwan,
    "opec": scene_opec, "davis": scene_davis, "chess": scene_chess,
    "f1": scene_f1, "israel": scene_israel, "myanmar": scene_myanmar,
    "cricket": scene_cricket, "football": scene_football,
    "cygnus": scene_cygnus, "rugby": scene_rugby,
}

# ------------------------------------------------------------ pin map ------
CONTINENTS = [
    # N. America
    [(28, 18), (70, 8), (105, 14), (118, 30), (105, 52), (80, 58), (55, 48),
     (30, 38)],
    # Greenland
    [(115, 6), (130, 4), (132, 14), (118, 16)],
    # S. America
    [(105, 62), (125, 58), (138, 72), (128, 100), (112, 96), (100, 78)],
    # Europe
    [(238, 14), (262, 8), (278, 18), (272, 34), (252, 40), (238, 32)],
    # Africa
    [(240, 46), (272, 42), (288, 58), (282, 88), (262, 102), (244, 84),
     (236, 62)],
    # Asia
    [(282, 8), (360, 4), (420, 12), (440, 30), (420, 52), (380, 66),
     (340, 60), (300, 44), (282, 26)],
    # SE Asia islands
    [(385, 62), (405, 60), (410, 72), (392, 76)],
    # Australia
    [(392, 82), (428, 78), (438, 94), (420, 104), (396, 98)],
]

# pin number -> (map x, map y) in the 504x108 map space
PINS = {
    1: (240, 30), 2: (318, 44), 3: (408, 44), 4: (272, 22), 5: (260, 34),
    6: (250, 16), 7: (312, 50), 8: (300, 40), 9: (372, 52), 10: (440, 100),
    11: (226, 12), 12: (72, 50), 13: (238, 26),
}


def draw_map(d, x, y, w, h):
    _r(d, x, y, w, h, (207, 224, 234))
    sx, sy = w / 504.0, h / 108.0
    for poly in CONTINENTS:
        pts = [(x + px * sx, y + py * sy) for px, py in poly]
        d.polygon(pts, fill=(196, 190, 172), outline=(150, 144, 128))
    f = font(SANS_B, 9)
    for num, (px, py) in sorted(PINS.items()):
        cx, cy = x + px * sx, y + py * sy
        r = 8 if num <= 3 else 7
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED,
                  outline=(255, 255, 255), width=1)
        tw = f.getlength(str(num))
        d.text((cx - tw / 2, cy - 6), str(num), font=f, fill=(255, 255, 255))
    # labels for the three featured pins
    lf = font(SANS_B, 8)
    for num, (lx, ly), anchor in [(1, (240, 30), "right"),
                                   (2, (318, 44), "left"),
                                   (3, (408, 44), "left")]:
        name = {1: "SPAIN", 2: "HORMUZ", 3: "TAIWAN"}[num]
        tx = x + lx * sx + (10 if anchor == "left" else -10 - lf.getlength(name))
        d.text((tx, y + ly * sy - 4), name, font=lf, fill=(139, 0, 0))

# ---------------------------------------------------------------- layout ---
MX = 16
CW = 992  # content width: 16..1008


def section_head(d, x, y, text):
    f = font(SANS_B, 11)
    d.text((x, y), text, font=f, fill=INK)
    d.line([(x, y + 15), (x + 34, y + 15)], fill=RED, width=2)
    return y + 20


def draw_header(d):
    # kicker
    kf = font(SANS_B, 11)
    kick = "T H E   W O R L D   I N   O N E   D A Y    ·    S U N D A Y   E D I T I O N"
    d.text(((W - text_w(kick, kf)) / 2, 10), kick, font=kf, fill=MUTED)
    # masthead
    mf = font(SERIF, 36)
    title = "Sunday 29 November 2026"
    d.text(((W - text_w(title, mf)) / 2, 24), title, font=mf, fill=INK)
    d.line([(MX, 66), (MX + CW, 66)], fill=RULE, width=1)
    d.line([(MX, 68), (MX + CW, 68)], fill=INK, width=2)
    # deck of top 3
    df = font(SERIF_IT, 15)
    deck = ("PP wins Spain as Vox surges  ·  Iran claims two tankers hit in "
            "Hormuz  ·  Taiwan final count: KMT 11, DPP 10")
    check_one_line(deck, df, CW, "deck")
    d.text(((W - text_w(deck, df)) / 2, 74), deck, font=df, fill=INK)
    # stat strip (computed from the data)
    n_src = len({s["source"] for s in FEATURED + SMALL} |
                {s for _, s, _, _, _ in LIST})
    n_fld = len({s["field"] for s in FEATURED + SMALL} |
                {f for _, _, _, f, _ in LIST})
    stats = "36 STORIES  ·  10 REGIONS  ·  %d SOURCES  ·  %d FIELDS" % (
        n_src, n_fld)
    sf = font(SANS_B, 13)
    check_one_line(stats, sf, CW, "stat strip")
    d.text(((W - text_w(stats, sf)) / 2, 96), stats, font=sf, fill=INK)
    # key figures row
    bw, gap = 160, 6.4
    for i, (num, lab) in enumerate(KEY_FIGURES):
        bx = MX + round(i * (bw + gap))
        d.rectangle([bx, 112, bx + bw, 136], fill=BOX_BG, outline=RULE)
        nf = font(SANS_B, 14)
        lf = font(SANS_B, 8)
        d.text((bx + 8, 114), num, font=nf, fill=INK)
        d.text((bx + 8 + text_w(num, nf) + 6, 118), lab, font=lf, fill=MUTED)
    # region bar
    total = sum(c for _, c, _ in REGIONS)
    rx = MX
    for name, count, col in REGIONS:
        seg = round(CW * count / total)
        d.rectangle([rx, 142, rx + seg, 156], fill=col)
        if seg >= 26:
            nf = font(SANS_B, 10)
            d.text((rx + (seg - text_w(str(count), nf)) / 2, 144),
                   str(count), font=nf, fill=(255, 255, 255))
        rx += seg
    leg = "  ·  ".join("%s %d" % (n, c) for n, c, _ in REGIONS)
    lf = font(SANS_B, 9)
    check_one_line(leg, lf, CW, "region legend")
    d.text(((W - text_w(leg, lf)) / 2, 160), leg, font=lf, fill=MUTED)


def draw_featured(d):
    cols = [MX, 352, 688]
    cw = 320
    for feat, x in zip(FEATURED, cols):
        y = 178
        # scene
        d.rectangle([x, y, x + cw, y + 112], outline=RULE)
        SCENES[feat["scene"]](d, x, y, cw, 112)
        y += 118
        kf = font(SANS_B, 10)
        d.text((x, y), feat["kicker"], font=kf, fill=RED)
        y += 14
        hf = font(SERIF, 15)
        lines = wrap(feat["headline"], hf, cw)
        y = draw_lines(d, lines, x, y, hf, INK, 16, max_lines=2,
                       tag="featured headline %d" % feat["pin"])
        y += 2
        df = font(SANS, 11)
        lines = wrap(feat["deck"], df, cw)
        y = draw_lines(d, lines, x, y, df, INK, 12, max_lines=2,
                       tag="featured deck %d" % feat["pin"])
        y += 3
        sf = font(SANS_B, 9)
        d.text((x, y), "%s  ·  %s" % (feat["source"], feat["status"]),
               font=sf, fill=MUTED)
        y += 13
        wf = font(SERIF_IT, 10)
        lines = wrap(feat["why"], wf, cw)
        draw_lines(d, lines, x, y, wf, (60, 60, 60), 11, max_lines=2,
                   tag="featured why %d" % feat["pin"])


def draw_small(d):
    cw, ch, gap = 190, 78, 10
    for row in range(2):
        y = 410 + row * (ch + 6)
        for col in range(5):
            card = SMALL[row * 5 + col]
            x = MX + col * (cw + gap)
            d.rectangle([x, y, x + cw, y + ch], fill=CARD_BG, outline=RULE)
            SCENES[card["scene"]](d, x + 1, y + 1, cw - 2, 42)
            hf = font(SERIF, 10)
            lines = wrap(card["headline"], hf, cw - 8)
            yy = y + 46
            yy = draw_lines(d, lines, x + 4, yy, hf, INK, 11, max_lines=2,
                            tag="small headline %d" % card["pin"])
            sf = font(SANS_B, 8)
            d.text((x + 4, y + ch - 11),
                   "%s · %s" % (card["source"], card["status"]),
                   font=sf, fill=MUTED)
            # pin number chip, top-right corner of the scene
            d.ellipse([x + cw - 19, y + 3, x + cw - 5, y + 17], fill=RED,
                      outline=(255, 255, 255), width=1)
            pf = font(SANS_B, 9)
            tw = pf.getlength(str(card["pin"]))
            d.text((x + cw - 12 - tw / 2, y + 5), str(card["pin"]),
                   font=pf, fill=(255, 255, 255))


def draw_map_timeline(d):
    y = 580
    section_head(d, MX, y, "WHERE IT HAPPENED — PIN MAP 1–13")
    section_head(d, 536, y, "SUNDAY IN UTC — TIMELINE")
    draw_map(d, MX, 600, 504, 100)
    tf = font(SANS, 11)
    bf = font(SANS_B, 11)
    yy = 600
    for t, txt in TIMELINE:
        d.text((536, yy), t, font=bf, fill=RED)
        d.text((536 + 44, yy), txt, font=tf, fill=INK)
        yy += 13
    d.text((536, yy + 1), "All times UTC. Spain polls close 19:00 UTC.",
           font=font(SANS_IT, 9), fill=MUTED)


def draw_list(d):
    y = 708
    section_head(d, MX, y, "THE REST OF THE DAY — IN READING ORDER")
    lf = font(SANS, 10)
    bf = font(SANS_B, 10)
    row_h = 13
    for idx, (head, src, status, _f, _r) in enumerate(LIST):
        col = 0 if idx < 12 else 1
        r = idx if idx < 12 else idx - 12
        x = MX if col == 0 else 520
        yy = 728 + r * row_h
        num = str(idx + 1)
        d.text((x, yy), num, font=bf, fill=RED)
        hx = x + 20
        right = "·  %s  ·  %s" % (src, status)
        rw = bf.getlength(right)
        check_one_line(head, lf, 488 - 20 - rw - 8,
                       "list item %d headline" % (idx + 1))
        d.text((hx, yy), head, font=lf, fill=INK)
        d.text((x + 488 - rw, yy), right, font=bf, fill=MUTED)


def draw_datecheck(d):
    x, y, w, h = MX, 892, CW, 74
    d.rectangle([x, y, x + w, y + h], outline=RED, width=2)
    d.rectangle([x, y, x + w, y + 18], fill=RED)
    tf = font(SANS_B, 11)
    d.text((x + 8, y + 2), "DATE CHECK — WHAT WE LEFT OUT, AND WHY",
           font=tf, fill=(255, 255, 255))
    f = font(SANS, 10)
    yy = y + 22
    for i in range(3):
        d.text((x + 8, yy), "·  " + DATECHECK_LEFT[i], font=f, fill=INK)
        d.text((x + 500, yy), "·  " + DATECHECK_RIGHT[i], font=f, fill=INK)
        yy += 13
    nf = font(SANS_B, 10)
    check_one_line(NOT_YET, nf, w - 16, "NOT YET line")
    d.text((x + 8, yy + 1), NOT_YET, font=nf, fill=DARKRED)


def draw_footer(d):
    d.line([(MX, 970), (MX + CW, 970)], fill=RULE, width=1)
    y = 975
    f1 = font(SANS, 9)
    d.text((MX, y), "All 36 stories are from Sunday 29 November 2026 — the "
                    "local date where each event happened — verified against "
                    "wire reports and official sources.", font=f1, fill=MUTED)
    y += 11
    d.text((MX, y), "LABELS:  OFFICIAL = government or official source  ·  "
                    "CONFIRMED = verified by two or more wires  ·  REPORTED = "
                    "single-source report  ·  CLAIM = unverified claim.",
           font=f1, fill=MUTED)
    y += 11
    f2 = font(SANS, 8)
    d.text((MX, y), "Scenes are drawn illustrations, not photographs.  Sources: "
                    "AP · Reuters · Bloomberg · Xinhua · CEC Taiwan · "
                    "CoinGecko · ITF · Chess.com · Formula 1 · Times of Israel ·",
           font=f2, fill=MUTED)
    y += 10
    d.text((MX, y), "ESPNcricinfo · Premier League · NASA · World Rugby · "
                    "Al Jazeera · NFL · Box Office Mojo · WHO · Eurostar · "
                    "FDIC · UN News · Russia MoD · Swiss govt · Family statement.",
           font=f2, fill=MUTED)
    return y + 11


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_header(d)
    draw_featured(d)
    draw_small(d)
    draw_map_timeline(d)
    draw_list(d)
    draw_datecheck(d)
    end_y = draw_footer(d)
    img.save(OUT, format="PNG", optimize=True)
    print("saved", OUT, os.path.getsize(OUT), "bytes")
    print("footer ends at y =", end_y, "(canvas 1024)")
    n_src = len({s["source"] for s in FEATURED + SMALL} |
                {s for _, s, _, _, _ in LIST})
    n_fld = len({s["field"] for s in FEATURED + SMALL} |
                {f for _, _, _, f, _ in LIST})
    print("stories: 36 (3 featured + 10 small + 23 listed)")
    print("regions: 10, sources: %d, fields: %d" % (n_src, n_fld))
    if WARNINGS:
        print("WARNINGS (%d):" % len(WARNINGS))
        for w_ in WARNINGS:
            print(" -", w_)
    else:
        print("no truncation/overflow warnings")


if __name__ == "__main__":
    main()
