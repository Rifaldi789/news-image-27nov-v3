#!/usr/bin/env python3
"""THE WORLD IN ONE DAY - a dense newspaper front page summing up Friday 27 November 2026.
Drawn from scratch with PIL in this session: 3D raised cards, a beveled masthead with a
3D globe, a bigger world map, and a small flag on every story card. All text in English."""

from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math

W, H = 1024, 1024
OUT = "entry.png"

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

NAVY = (13, 34, 58)
NAVY2 = (16, 62, 78)
TEAL = (14, 96, 110)
GOLD = (212, 168, 60)
GOLD_LT = (232, 196, 110)
CREAM = (250, 246, 233)
CREAM2 = (242, 234, 214)
INK = (28, 28, 28)
MUTED = (74, 74, 74)
RED = (178, 34, 34)

REGION_COLOR = {
    "EUROPE": (31, 78, 156),
    "MIDDLE EAST": (179, 74, 0),
    "AMERICAS": (106, 63, 160),
    "ASIA": (14, 122, 107),
    "AFRICA": (46, 125, 50),
    "UNITED NATIONS": (138, 109, 0),
    "MARKETS": (150, 100, 0),
}
REGION_TINT = {
    "EUROPE": (238, 243, 251),
    "MIDDLE EAST": (253, 240, 230),
    "AMERICAS": (243, 238, 251),
    "ASIA": (233, 245, 242),
    "AFRICA": (237, 246, 236),
    "UNITED NATIONS": (251, 246, 227),
    "MARKETS": (253, 246, 224),
}


def font(path, size):
    return ImageFont.truetype(path, size)


def vgrad(draw, box, top, bottom):
    """Vertical gradient across box (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = box
    n = max(1, y1 - y0)
    for i in range(n):
        t = i / n
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        draw.line([(x0, y0 + i), (x1, y0 + i)], fill=c)


def hgrad(draw, box, left, right):
    x0, y0, x1, y1 = box
    n = max(1, x1 - x0)
    for i in range(n):
        t = i / n
        c = tuple(int(left[k] + (right[k] - left[k]) * t) for k in range(3))
        draw.line([(x0 + i, y0), (x0 + i, y1)], fill=c)


def soft_shadow(img, box, radius=9, offset=(3, 4), alpha=110, blur=3):
    """Paint a soft drop shadow for a rounded card onto img (RGBA-aware)."""
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    x0, y0, x1, y1 = box
    d.rounded_rectangle([x0 + offset[0], y0 + offset[1], x1 + offset[0], y1 + offset[1]],
                        radius=radius, fill=(20, 20, 20, alpha))
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    img.alpha_composite(layer)


def card_face(draw, box, tint, accent, radius=9):
    """Raised card: tinted face, accent top strip, bevel highlight and base line."""
    x0, y0, x1, y1 = box
    draw.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=tint,
                           outline=(120, 110, 90), width=1)
    # accent strip clipped to the rounded top
    draw.rounded_rectangle([x0, y0, x1, y0 + 5], radius=3, fill=accent)
    draw.rectangle([x0, y0 + 3, x1, y0 + 5], fill=accent)
    # bevel: light line just under the top edge, dark line at the bottom
    draw.line([(x0 + 4, y0 + 6), (x1 - 4, y0 + 6)], fill=(255, 255, 255))
    draw.line([(x0 + 4, y1 - 1), (x1 - 4, y1 - 1)], fill=(170, 158, 130))


def wrap_text(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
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


def fit_font(draw, path, text, max_w, start):
    """Largest font size (<= start) whose text fits max_w."""
    size = start
    while size > 8:
        f = font(path, size)
        if draw.textlength(text, font=f) <= max_w:
            return f
        size -= 1
    return font(path, 8)


# ---------------------------------------------------------------- flags (26x17) --
def _stars(draw, cx, cy, r, n, color, dot=1):
    for i in range(n):
        a = -math.pi / 2 + 2 * math.pi * i / n
        draw.ellipse([cx + r * math.cos(a) - dot, cy + r * math.sin(a) - dot,
                      cx + r * math.cos(a) + dot, cy + r * math.sin(a) + dot], fill=color)


def flag_eu(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(0, 51, 153))
    _stars(d, x + w / 2, y + h / 2, min(w, h) * 0.32, 12, (255, 204, 0), dot=1)


def flag_iran(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h / 3], fill=(0, 122, 61))
    d.rectangle([x, y + h / 3, x + w, y + 2 * h / 3], fill=(255, 255, 255))
    d.rectangle([x, y + 2 * h / 3, x + w, y + h], fill=(218, 0, 0))
    d.ellipse([x + w / 2 - 2, y + h / 2 - 2, x + w / 2 + 2, y + h / 2 + 2], fill=(218, 0, 0))


def flag_palestine(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h / 3], fill=(0, 0, 0))
    d.rectangle([x, y + h / 3, x + w, y + 2 * h / 3], fill=(255, 255, 255))
    d.rectangle([x, y + 2 * h / 3, x + w, y + h], fill=(0, 122, 61))
    d.polygon([(x, y), (x, y + h), (x + w * 0.42, y + h / 2)], fill=(238, 0, 0))


def flag_ukraine(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h / 2], fill=(0, 91, 187))
    d.rectangle([x, y + h / 2, x + w, y + h], fill=(255, 213, 0))


def flag_usa(d, x, y, w, h):
    for i in range(7):
        d.rectangle([x, y + i * h / 7, x + w, y + (i + 1) * h / 7],
                    fill=(178, 34, 52) if i % 2 == 0 else (255, 255, 255))
    d.rectangle([x, y, x + w * 0.42, y + h * 4 / 7], fill=(60, 59, 110))
    for r in range(3):
        for c in range(4):
            d.ellipse([x + 2 + c * 4, y + 2 + r * 3, x + 3 + c * 4, y + 3 + r * 3],
                      fill=(255, 255, 255))


def flag_un(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(0, 158, 219))
    d.ellipse([x + w / 2 - 5, y + h / 2 - 5, x + w / 2 + 5, y + h / 2 + 5],
              outline=(255, 255, 255), width=1)
    d.line([(x + w / 2 - 5, y + h / 2), (x + w / 2 + 5, y + h / 2)], fill=(255, 255, 255))
    d.line([(x + w / 2, y + h / 2 - 5), (x + w / 2, y + h / 2 + 5)], fill=(255, 255, 255))


def flag_spain(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h / 4], fill=(170, 21, 27))
    d.rectangle([x, y + h / 4, x + w, y + 3 * h / 4], fill=(241, 191, 0))
    d.rectangle([x, y + 3 * h / 4, x + w, y + h], fill=(170, 21, 27))


def flag_pakistan(d, x, y, w, h):
    d.rectangle([x, y, x + w * 0.25, y + h], fill=(255, 255, 255))
    d.rectangle([x + w * 0.25, y, x + w, y + h], fill=(20, 90, 50))
    d.ellipse([x + w * 0.55, y + h / 2 - 4, x + w * 0.55 + 8, y + h / 2 + 4], fill=(255, 255, 255))
    d.ellipse([x + w * 0.55 + 2, y + h / 2 - 4, x + w * 0.55 + 10, y + h / 2 + 4], fill=(20, 90, 50))
    d.ellipse([x + w * 0.78, y + h / 2 - 2, x + w * 0.78 + 3, y + h / 2 + 1], fill=(255, 255, 255))


def flag_south_sudan(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h / 3], fill=(0, 0, 0))
    d.rectangle([x, y + h / 3, x + w, y + 2 * h / 3], fill=(218, 0, 0))
    d.rectangle([x, y + 2 * h / 3, x + w, y + h], fill=(0, 122, 61))
    d.polygon([(x, y), (x, y + h), (x + w * 0.42, y + h / 2)], fill=(0, 91, 187))
    d.ellipse([x + 4, y + h / 2 - 2, x + 7, y + h / 2 + 1], fill=(255, 213, 0))


def flag_uk(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(0, 36, 125))
    d.line([(x, y), (x + w, y + h)], fill=(255, 255, 255), width=3)
    d.line([(x + w, y), (x, y + h)], fill=(255, 255, 255), width=3)
    d.line([(x + w / 2, y), (x + w / 2, y + h)], fill=(255, 255, 255), width=4)
    d.line([(x, y + h / 2), (x + w, y + h / 2)], fill=(255, 255, 255), width=4)
    d.line([(x + w / 2, y), (x + w / 2, y + h)], fill=(204, 0, 0), width=2)
    d.line([(x, y + h / 2), (x + w, y + h / 2)], fill=(204, 0, 0), width=2)


def flag_indonesia(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h / 2], fill=(224, 0, 0))
    d.rectangle([x, y + h / 2, x + w, y + h], fill=(255, 255, 255))


def flag_egypt(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h / 3], fill=(206, 17, 38))
    d.rectangle([x, y + h / 3, x + w, y + 2 * h / 3], fill=(255, 255, 255))
    d.rectangle([x, y + 2 * h / 3, x + w, y + h], fill=(0, 0, 0))
    d.ellipse([x + w / 2 - 2, y + h / 2 - 2, x + w / 2 + 2, y + h / 2 + 2], fill=(200, 160, 0))


def flag_turkey(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(227, 10, 23))
    d.ellipse([x + w * 0.28, y + h / 2 - 5, x + w * 0.28 + 10, y + h / 2 + 5], fill=(255, 255, 255))
    d.ellipse([x + w * 0.28 + 2, y + h / 2 - 5, x + w * 0.28 + 12, y + h / 2 + 5], fill=(227, 10, 23))
    d.ellipse([x + w * 0.62, y + h / 2 - 2, x + w * 0.62 + 3, y + h / 2 + 1], fill=(255, 255, 255))


def flag_venezuela(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h / 3], fill=(255, 204, 0))
    d.rectangle([x, y + h / 3, x + w, y + 2 * h / 3], fill=(0, 51, 160))
    d.rectangle([x, y + 2 * h / 3, x + w, y + h], fill=(207, 20, 43))
    _stars(d, x + w / 2, y + h / 2, 4, 6, (255, 255, 255), dot=1)


def flag_north_korea(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h * 0.18], fill=(0, 0, 140))
    d.rectangle([x, y + h * 0.18, x + w, y + h * 0.27], fill=(255, 255, 255))
    d.rectangle([x, y + h * 0.27, x + w, y + h * 0.73], fill=(220, 0, 0))
    d.rectangle([x, y + h * 0.73, x + w, y + h * 0.82], fill=(255, 255, 255))
    d.rectangle([x, y + h * 0.82, x + w, y + h], fill=(0, 0, 140))
    d.ellipse([x + w * 0.3 - 4, y + h / 2 - 4, x + w * 0.3 + 4, y + h / 2 + 4], fill=(255, 255, 255))
    d.ellipse([x + w * 0.3 - 2, y + h / 2 - 2, x + w * 0.3 + 2, y + h / 2 + 2], fill=(220, 0, 0))


def flag_france(d, x, y, w, h):
    d.rectangle([x, y, x + w / 3, y + h], fill=(0, 85, 164))
    d.rectangle([x + w / 3, y, x + 2 * w / 3, y + h], fill=(255, 255, 255))
    d.rectangle([x + 2 * w / 3, y, x + w, y + h], fill=(239, 65, 53))


def flag_russia(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h / 3], fill=(255, 255, 255))
    d.rectangle([x, y + h / 3, x + w, y + 2 * h / 3], fill=(0, 57, 166))
    d.rectangle([x, y + 2 * h / 3, x + w, y + h], fill=(213, 0, 0))


def flag_nato(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(0, 73, 144))
    cx, cy = x + w / 2, y + h / 2
    d.polygon([(cx, cy - 6), (cx + 2, cy - 2), (cx + 6, cy), (cx + 2, cy + 2),
               (cx, cy + 6), (cx - 2, cy + 2), (cx - 6, cy), (cx - 2, cy - 2)], fill=(255, 255, 255))


def flag_estonia(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h / 3], fill=(0, 114, 206))
    d.rectangle([x, y + h / 3, x + w, y + 2 * h / 3], fill=(0, 0, 0))
    d.rectangle([x, y + 2 * h / 3, x + w, y + h], fill=(255, 255, 255))


FLAGS = {
    "eu": flag_eu, "iran": flag_iran, "palestine": flag_palestine, "ukraine": flag_ukraine,
    "usa": flag_usa, "un": flag_un, "spain": flag_spain, "pakistan": flag_pakistan,
    "south_sudan": flag_south_sudan, "uk": flag_uk, "indonesia": flag_indonesia,
    "egypt": flag_egypt, "turkey": flag_turkey, "venezuela": flag_venezuela,
    "north_korea": flag_north_korea, "france": flag_france, "russia": flag_russia,
    "nato": flag_nato, "estonia": flag_estonia,
}


def draw_flag(d, key, x, y, w=26, h=17):
    d.rectangle([x - 1, y - 1, x + w + 1, y + h + 1], outline=(90, 80, 60), width=1)
    FLAGS[key](d, x, y, w, h)

# ---------------------------------------------------------------- icons (24px) --
def icon_globe(d, x, y, s, c):
    d.ellipse([x, y, x + s, y + s], outline=c, width=2)
    d.ellipse([x + s * 0.28, y, x + s * 0.72, y + s], outline=c, width=1)
    d.line([(x, y + s / 2), (x + s, y + s / 2)], fill=c, width=1)
    d.line([(x + s * 0.15, y + s * 0.3), (x + s * 0.85, y + s * 0.3)], fill=c, width=1)
    d.line([(x + s * 0.15, y + s * 0.7), (x + s * 0.85, y + s * 0.7)], fill=c, width=1)


def icon_flame(d, x, y, s, c):
    d.polygon([(x + s * 0.5, y), (x + s * 0.85, y + s * 0.45), (x + s * 0.7, y + s * 0.8),
               (x + s * 0.3, y + s * 0.8), (x + s * 0.15, y + s * 0.45)], fill=c)
    d.ellipse([x + s * 0.35, y + s * 0.45, x + s * 0.65, y + s * 0.75], fill=(255, 220, 100))


def icon_dove(d, x, y, s, c):
    d.ellipse([x + s * 0.1, y + s * 0.4, x + s * 0.7, y + s * 0.75], fill=c)
    d.ellipse([x + s * 0.55, y + s * 0.2, x + s * 0.8, y + s * 0.45], fill=c)
    d.polygon([(x + s * 0.75, y + s * 0.3), (x + s, y + s * 0.25), (x + s * 0.78, y + s * 0.42)], fill=c)
    d.polygon([(x + s * 0.1, y + s * 0.55), (x - 2, y + s * 0.45), (x + s * 0.12, y + s * 0.7)], fill=c)


def icon_drone(d, x, y, s, c):
    for (cx, cy) in [(x + 3, y + 3), (x + s - 3, y + 3), (x + 3, y + s - 3), (x + s - 3, y + s - 3)]:
        d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], outline=c, width=2)
    d.rectangle([x + s * 0.35, y + s * 0.35, x + s * 0.65, y + s * 0.65], fill=c)
    d.line([(x + 3, y + 3), (x + s * 0.4, y + s * 0.4)], fill=c, width=2)
    d.line([(x + s - 3, y + 3), (x + s * 0.6, y + s * 0.4)], fill=c, width=2)
    d.line([(x + 3, y + s - 3), (x + s * 0.4, y + s * 0.6)], fill=c, width=2)
    d.line([(x + s - 3, y + s - 3), (x + s * 0.6, y + s * 0.6)], fill=c, width=2)


def icon_cloud(d, x, y, s, c):
    d.ellipse([x + 1, y + s * 0.25, x + s * 0.5, y + s * 0.65], fill=c)
    d.ellipse([x + s * 0.35, y + s * 0.1, x + s * 0.8, y + s * 0.6], fill=c)
    d.rectangle([x + 2, y + s * 0.45, x + s - 2, y + s * 0.65], fill=c)
    d.polygon([(x + s * 0.55, y + s * 0.6), (x + s * 0.4, y + s * 0.95), (x + s * 0.6, y + s * 0.95),
               (x + s * 0.68, y + s * 0.68)], fill=(255, 200, 0))


def icon_wheat(d, x, y, s, c):
    d.line([(x + s / 2, y + s), (x + s / 2, y)], fill=c, width=2)
    for i in range(4):
        yy = y + 3 + i * 5
        d.ellipse([x + s * 0.2, yy, x + s * 0.45, yy + 5], fill=c)
        d.ellipse([x + s * 0.55, yy, x + s * 0.8, yy + 5], fill=c)


def icon_ballot(d, x, y, s, c):
    d.rectangle([x + 2, y + s * 0.35, x + s - 2, y + s - 2], outline=c, width=2)
    d.line([(x + s * 0.3, y + s * 0.45), (x + s * 0.25, y + s * 0.3), (x + s * 0.35, y + s * 0.25)],
           fill=c, width=2)
    d.polygon([(x + s * 0.2, y + s * 0.55), (x + s * 0.45, y + s * 0.8), (x + s * 0.85, y + s * 0.25),
               (x + s * 0.7, y + s * 0.15), (x + s * 0.45, y + s * 0.6), (x + s * 0.35, y + s * 0.45)], fill=c)


def icon_storm(d, x, y, s, c):
    d.ellipse([x + 1, y + 2, x + s * 0.55, y + 12], fill=c)
    d.ellipse([x + s * 0.4, y, x + s - 1, y + 11], fill=c)
    d.rectangle([x + 2, y + 8, x + s - 2, y + 13], fill=c)
    for i, xx in enumerate([x + 4, x + 11, x + 18]):
        d.line([(xx, y + 15), (xx - 1, y + 15 + (4 if i % 2 == 0 else 6))], fill=c, width=2)


def icon_building(d, x, y, s, c):
    d.rectangle([x + 3, y + 2, x + s - 6, y + s - 2], outline=c, width=2)
    d.line([(x + 3, y + 2), (x + s - 6, y + s * 0.55)], fill=c, width=1)
    d.line([(x + s - 6, y + 2), (x + 3, y + s * 0.55)], fill=c, width=1)
    for yy in [y + 8, y + 14]:
        for xx in [x + 7, x + 13]:
            d.rectangle([xx, yy, xx + 3, yy + 3], fill=c)


def icon_flag(d, x, y, s, c):
    d.line([(x + 4, y + 1), (x + 4, y + s - 1)], fill=c, width=2)
    d.polygon([(x + 4, y + 2), (x + s - 2, y + 6), (x + 4, y + 10)], fill=c)


def icon_helmet(d, x, y, s, c):
    d.pieslice([x + 2, y + 4, x + s - 2, y + s - 4], 180, 360, fill=c)
    d.rectangle([x, y + s - 6, x + s, y + s - 3], fill=c)


def icon_waves(d, x, y, s, c):
    for i, yy in enumerate([y + 4, y + 11, y + 18]):
        d.arc([x, yy, x + s, yy + 10], 200, 340, fill=c, width=2)


def icon_truck(d, x, y, s, c):
    d.rectangle([x + 1, y + 6, x + s * 0.6, y + s - 6], fill=c)
    d.polygon([(x + s * 0.6, y + 8), (x + s - 2, y + 8), (x + s - 2, y + s - 6), (x + s * 0.6, y + s - 6)], fill=c)
    d.ellipse([x + 4, y + s - 7, x + 9, y + s - 2], fill=(40, 40, 40))
    d.ellipse([x + s - 7, y + s - 7, x + s - 2, y + s - 2], fill=(40, 40, 40))
    d.polygon([(x + s * 0.3, y), (x + s * 0.55, y + 4), (x + s * 0.2, y + 4)], fill=(255, 120, 0))


def icon_shield(d, x, y, s, c):
    d.polygon([(x + s / 2, y), (x + s - 2, y + 4), (x + s - 2, y + s * 0.55),
               (x + s / 2, y + s - 1), (x + 2, y + s * 0.55), (x + 2, y + 4)], outline=c, width=2)
    d.ellipse([x + s / 2 - 2, y + s * 0.35, x + s / 2 + 2, y + s * 0.35 + 4], fill=c)


def icon_rocket(d, x, y, s, c):
    d.polygon([(x + s / 2, y), (x + s * 0.75, y + s * 0.5), (x + s * 0.6, y + s * 0.7),
               (x + s * 0.4, y + s * 0.7), (x + s * 0.25, y + s * 0.5)], fill=c)
    d.polygon([(x + s * 0.35, y + s * 0.7), (x + s * 0.3, y + s - 1), (x + s * 0.45, y + s * 0.75)], fill=(255, 140, 0))
    d.polygon([(x + s * 0.65, y + s * 0.7), (x + s * 0.7, y + s - 1), (x + s * 0.55, y + s * 0.75)], fill=(255, 140, 0))
    d.ellipse([x + s / 2 - 2, y + s * 0.3, x + s / 2 + 2, y + s * 0.3 + 4], fill=(255, 255, 255))


def icon_chart(d, x, y, s, c):
    d.line([(x + 2, y + s - 4), (x + s * 0.4, y + s * 0.55), (x + s * 0.6, y + s * 0.7), (x + s - 3, y + 3)],
           fill=c, width=2)
    d.polygon([(x + s - 8, y + 3), (x + s - 2, y + 3), (x + s - 2, y + 9)], fill=c)


def icon_tube(d, x, y, s, c):
    d.ellipse([x + 1, y + 1, x + s - 1, y + s - 1], outline=c, width=3)
    d.rectangle([x - 1, y + s / 2 - 3, x + s + 1, y + s / 2 + 3], fill=c)


def icon_radar(d, x, y, s, c):
    d.ellipse([x + 1, y + 1, x + s - 1, y + s - 1], outline=c, width=2)
    d.ellipse([x + 6, y + 6, x + s - 6, y + s - 6], outline=c, width=1)
    d.ellipse([x + s / 2 - 2, y + s / 2 - 2, x + s / 2 + 2, y + s / 2 + 2], fill=c)
    d.line([(x + s / 2, y + s / 2), (x + s - 2, y + 3)], fill=c, width=2)


def icon_star(d, x, y, s, c):
    cx, cy = x + s / 2, y + s / 2
    pts = []
    for i in range(10):
        a = -math.pi / 2 + math.pi * i / 5
        r = s * 0.48 if i % 2 == 0 else s * 0.2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=c)


def icon_barrel(d, x, y, s, c):
    d.ellipse([x + 3, y + 1, x + s - 3, y + 7], fill=c)
    d.rectangle([x + 3, y + 4, x + s - 3, y + s - 4], fill=c)
    d.ellipse([x + 3, y + s - 7, x + s - 3, y + s - 1], fill=c)
    d.line([(x + 3, y + 8), (x + s - 3, y + 8)], fill=(255, 255, 255), width=1)
    d.line([(x + 3, y + s - 8), (x + s - 3, y + s - 8)], fill=(255, 255, 255), width=1)


ICONS = {
    "globe": icon_globe, "flame": icon_flame, "dove": icon_dove, "drone": icon_drone,
    "cloud": icon_cloud, "wheat": icon_wheat, "ballot": icon_ballot, "storm": icon_storm,
    "building": icon_building, "flag": icon_flag, "helmet": icon_helmet, "waves": icon_waves,
    "truck": icon_truck, "shield": icon_shield, "rocket": icon_rocket, "chart": icon_chart,
    "tube": icon_tube, "radar": icon_radar, "star": icon_star, "barrel": icon_barrel,
}

# ---------------------------------------------------------------- data --
# (region, flag, icon, headline, fact)
CARDS = [
    ("EUROPE", "eu", "globe", "EU Summit Deadlocks",
     "After 12+ hours in Brussels, no deal on the 2028-2034 budget or a \u20ac45bn Ukraine loan."),
    ("MIDDLE EAST", "iran", "flame", "Hormuz Tanker Hit by Mines",
     "Iran said two oil tankers were struck by naval mines near Oman's Khasab port and caught fire."),
    ("MIDDLE EAST", "palestine", "dove", "Gaza: 10 Killed in Strikes",
     "Israeli strikes killed 10 Palestinians on Thursday, including Hamas official Khaled Abu Nada."),
    ("EUROPE", "ukraine", "drone", "Ukraine Under Drone Swarm",
     "Russia launched 155 drones overnight; defences downed 110. Strikes hit 27 sites; one killed."),
    ("AMERICAS", "usa", "cloud", "US Air Force Cloud Breached",
     "Hackers breached the Air Force's Cloud One service, Reuters reported."),
    ("UNITED NATIONS", "un", "wheat", "Hunger and Ebola Warnings",
     "The UN named 16 hunger hotspots. Congo's Ebola outbreak passed 12,000 cases."),
    ("EUROPE", "spain", "ballot", "Spain Votes on Sunday",
     "The general election campaign ended; voters go to the polls on Sunday."),
    ("AMERICAS", "usa", "storm", "Thanksgiving Storms Cut Power",
     "Severe storms disrupted electricity supplies across the United States."),
    ("ASIA", "pakistan", "building", "Karachi Collapse: 7 Dead",
     "Rescuers pulled more bodies from the rubble; 14 people are still missing."),
    ("AFRICA", "south_sudan", "flag", "South Sudan Emergency Lifted",
     "President Kiir lifted the state of emergency in four states before February elections."),
    ("EUROPE", "uk", "helmet", "UK Reservists on Combat Alert",
     "Britain told 100,000 reservists to prepare for combat, a first since the Cold War."),
    ("ASIA", "indonesia", "waves", "Indonesia Mine Flood: 13 Dead",
     "The death toll rose to 13; thirteen people remain missing."),
    ("AFRICA", "egypt", "truck", "Cairo Fuel-Truck Fire Kills 31",
     "A fuel truck inferno on a highway left 31 dead."),
    ("MIDDLE EAST", "turkey", "shield", "Turkey Ratifies Mecca Pact",
     "Erdogan approved the joint defence agreement with Pakistan and Saudi Arabia."),
    ("AMERICAS", "venezuela", "ballot", "Venezuela Eases Opposition Curbs",
     "Caracas considers removing restrictions on opposition politicians."),
    ("ASIA", "north_korea", "rocket", "Kim Vows More Nuclear Arms",
     "Kim Jong Un pledged new weapons after rejecting Trump's offer."),
    ("EUROPE", "uk", "chart", "UK Migration Falls to 77,000",
     "Net migration hit its lowest in three decades."),
    ("EUROPE", "uk", "tube", "London Tube Strike Begins",
     "A 24-hour strike brought disruption across the capital."),
    ("EUROPE", "russia", "radar", "Russian Sabotage Up 16%",
     "Moscow-linked sabotage across Europe rose 16% in a year; Germany and Poland hit most."),
    ("AMERICAS", "nato", "star", "Trump Softens NATO Wording",
     "Trump changed a joint NATO statement's wording and rejected strikes on Iran."),
    ("EUROPE", "eu", "ballot", "24 States Back Ukraine Loan",
     "24 states backed the \u20ac45bn loan; the decision waits until December."),
    ("EUROPE", "estonia", "radar", "Estonia Air Alert",
     "Estonia issued an air-threat warning as NATO jets scrambled."),
    ("EUROPE", "france", "flag", "Macron: Don't Abandon Kyiv",
     "Macron warned against abandoning Ukraine."),
    ("MARKETS", "uk", "barrel", "Brent's First Weekly Gain",
     "Brent crude about $97.71 a barrel, first weekly gain in four weeks."),
]

DATA_STRIP = [
    ("65/130", "NZ COALITION SEATS"),
    ("$97.71", "BRENT CRUDE"),
    ("$3,565", "GOLD"),
    ("19 MO", "WALL ST'S BEST WEEK"),
    ("77,000", "UK NET MIGRATION"),
    ("12,021", "CONGO EBOLA CASES"),
]

ALSO_ON = [
    "83 of the 155 drones were jet-powered Shaheds",
    "Opportunity Party holds 7 seats in NZ",
    "Ukraine loan decision waits until December",
    "Ebola: 12,021 infections, 5,904 deaths",
    "Venezuela considers removing restrictions on opposition politicians",
    "Kim Jong Un vowed to build more nuclear weapons after rejecting Trump's offer",
    "UK migration fell to 77,000, the lowest in three decades",
    "London Tube strike: 24-hour strike began",
]

# coarse world dot-map for the masthead (land = '#')
DOTMAP = [
    "                            ",
    "  ####   ##     ##  ######  ",
    " ######  ##    ### ######## ",
    "  ####  ###    ####  #####  ",
    "   ##    #    #####   ###   ",
    "   #          ####    #     ",
    "    ##       ###            ",
    "     #       ##      ###    ",
    "            #       ###    ",
    "                            ",
]

# world map polygons (panel coords, x 0..400, y 0..140)
CONTINENTS = [
    [(18, 18), (70, 10), (118, 16), (128, 38), (104, 62), (78, 78), (52, 82), (28, 58), (14, 34)],
    [(108, 82), (138, 76), (152, 96), (140, 128), (122, 134), (110, 108)],
    [(196, 52), (238, 44), (262, 58), (268, 84), (250, 118), (226, 122), (206, 96), (192, 72)],
    [(196, 12), (232, 8), (248, 22), (238, 40), (212, 44), (196, 30)],
    [(252, 10), (330, 6), (392, 14), (394, 48), (360, 66), (312, 74), (282, 58), (256, 34)],
    [(322, 98), (372, 92), (384, 108), (368, 124), (332, 122)],
]
# (x, y) marker positions on the map panel
MARKERS = [
    (386, 122), (218, 30), (268, 62), (258, 58), (238, 26), (252, 30),
    (64, 40), (214, 38), (312, 88), (232, 100), (206, 20), (330, 84),
    (254, 66), (268, 34), (128, 92), (330, 44), (240, 18), (76, 26),
    (214, 26), (258, 22), (292, 42),
]


def draw_globe_3d(d, cx, cy, r):
    """A shaded 3D globe: layered circles, highlight, meridians."""
    for i in range(r, 0, -1):
        t = 1 - i / r
        c = (int(20 + 90 * t), int(110 + 110 * t), int(130 + 110 * t))
        d.ellipse([cx - i, cy - i, cx + i, cy + i], fill=c)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(220, 240, 245), width=2)
    d.ellipse([cx - r * 0.55, cy - r * 0.2, cx + r * 0.55, cy + r * 0.2], outline=(200, 225, 235), width=1)
    d.ellipse([cx - r * 0.35, cy - r, cx + r * 0.35, cy + r], outline=(200, 225, 235), width=1)
    d.line([(cx - r, cy), (cx + r, cy)], fill=(200, 225, 235), width=1)
    d.ellipse([cx - r * 0.55, cy - r * 0.75, cx - r * 0.05, cy - r * 0.35], fill=(255, 255, 255, 90))


def build():
    img = Image.new("RGBA", (W, H), (255, 255, 255, 255))
    d = ImageDraw.Draw(img)
    # paper: warm vertical gradient + gold outer frame
    vgrad(d, (0, 0, W, H), (252, 248, 238), (238, 230, 208))
    d.rectangle([3, 3, W - 4, H - 4], outline=GOLD, width=2)
    d.rectangle([7, 7, W - 8, H - 8], outline=GOLD, width=1)

    # ---- banner ----
    vgrad(d, (8, 8, W - 8, 34), NAVY, (24, 52, 74))
    d.text((18, 13), "THE WORLD IN ONE DAY", font=font(SANS_B, 14), fill=GOLD_LT)
    right = "24 STORIES  \u2022  6 REGIONS  \u2022  ALL FROM THIS ONE DAY"
    d.text((W - 18 - d.textlength(right, font=font(SANS_B, 12)), 15), right,
           font=font(SANS_B, 12), fill=(220, 225, 235))

    # ---- masthead: gradient sky, dotted world motif, 3D globe, giant date ----
    vgrad(d, (8, 34, W - 8, 116), NAVY, NAVY2)
    # giant headline first, so the dot motif can stay clear of it
    headline = "Friday 27 November 2026"
    hf = fit_font(d, SERIF_B, headline, 760, 62)
    hx = (W - 130 - d.textlength(headline, font=hf)) / 2
    hy = 44
    # dotted world map motif across the masthead, kept out of the headline box
    cell_w, cell_h = 34, 9
    for ri, row in enumerate(DOTMAP):
        for ci, ch in enumerate(row):
            if ch == "#":
                dx, dy = 20 + ci * cell_w, 40 + ri * cell_h
                if hx - 14 < dx < hx + d.textlength(headline, font=hf) + 14 and 36 < dy < 112:
                    continue
                d.ellipse([dx, dy, dx + 3, dy + 3], fill=(255, 255, 255, 55))
    # 3D globe at the right of the masthead
    draw_globe_3d(d, 948, 75, 34)
    # bevel: light line on top, dark line at the bottom of the masthead
    d.line([(8, 34), (W - 8, 34)], fill=(120, 180, 200), width=2)
    d.line([(8, 115), (W - 8, 115)], fill=(8, 20, 34), width=2)
    d.text((hx, hy), headline, font=hf, fill=(250, 244, 222))
    d.line([(300, 108), (594, 108)], fill=GOLD, width=2)

    # ---- sub-headline ----
    sub = ("NZ coalition loses its majority in final count  \u2022  Wall St caps best week in 19 months"
           "  \u2022  Iran says Hormuz tanker hit by mines")
    sf = fit_font(d, SANS, sub, 980, 15)
    d.text(((W - d.textlength(sub, font=sf)) / 2, 124), sub, font=sf, fill=INK)

    # ---- data strip: six raised boxes ----
    strip_y0, strip_y1 = 146, 194
    vgrad(d, (8, strip_y0, W - 8, strip_y1), (18, 42, 66), (12, 30, 50))
    d.line([(8, strip_y0), (W - 8, strip_y0)], fill=(120, 180, 200), width=1)
    d.line([(8, strip_y1), (W - 8, strip_y1)], fill=GOLD, width=1)
    label_w = 108
    d.text((18, strip_y0 + 10), "THE DAY", font=font(SANS_B, 11), fill=GOLD_LT)
    d.text((18, strip_y0 + 24), "IN NUMBERS", font=font(SANS_B, 11), fill=GOLD_LT)
    box_w = (W - 16 - label_w) / 6
    for i, (num, lab) in enumerate(DATA_STRIP):
        x0 = 8 + label_w + i * box_w
        # raised 3D box: soft shadow, lighter face, gold border, top bevel
        bx0, bx1 = x0 + 4, x0 + box_w - 4
        by0, by1 = strip_y0 + 4, strip_y1 - 4
        soft_shadow(img, (bx0, by0, bx1, by1), radius=6, offset=(2, 3), alpha=110, blur=2)
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([bx0, by0, bx1, by1], radius=6, fill=(44, 76, 106),
                            outline=GOLD, width=1)
        d.line([(bx0 + 5, by0 + 1), (bx1 - 5, by0 + 1)], fill=(150, 195, 225))
        nf = font(SANS_B, 19)
        d.text((x0 + (box_w - d.textlength(num, font=nf)) / 2, strip_y0 + 7), num, font=nf,
               fill=(255, 255, 255))
        lf = font(SANS_B, 8)
        d.text((x0 + (box_w - d.textlength(lab, font=lf)) / 2, strip_y0 + 30), lab, font=lf,
               fill=(190, 200, 215))

    # ---- story grid: 4 columns x 6 rows of raised 3D cards ----
    gx0, gy0, gap = 14, 202, 8
    cw = (W - 2 * gx0 - 3 * gap) // 4
    ch = 102
    head_f = font(SERIF_B, 15)
    fact_f = font(SANS, 10)
    lab_f = font(SANS_B, 9)
    for idx, (region, flag_key, icon_key, headline, fact) in enumerate(CARDS):
        row, col = divmod(idx, 4)
        x0 = gx0 + col * (cw + gap)
        y0 = gy0 + row * (ch + gap)
        x1, y1 = x0 + cw, y0 + ch
        soft_shadow(img, (x0, y0, x1, y1), radius=9, offset=(3, 4), alpha=100, blur=3)
        d = ImageDraw.Draw(img)
        card_face(d, (x0, y0, x1, y1), REGION_TINT[region], REGION_COLOR[region])
        # flag + region label + icon on the top row
        draw_flag(d, flag_key, x0 + 9, y0 + 10)
        d.text((x0 + 41, y0 + 12), region, font=lab_f, fill=REGION_COLOR[region])
        ICONS[icon_key](d, x1 - 30, y0 + 9, 22, REGION_COLOR[region])
        # headline, up to 2 lines
        hl = wrap_text(d, headline, head_f, cw - 18)
        hy = y0 + 31
        for line in hl[:2]:
            d.text((x0 + 9, hy), line, font=head_f, fill=INK)
            hy += 17
        # fact, up to 3 lines
        fl = wrap_text(d, fact, fact_f, cw - 18)
        fy = y0 + 68
        for line in fl[:3]:
            d.text((x0 + 9, fy), line, font=fact_f, fill=MUTED)
            fy += 12

    # ---- bottom: ALSO ON list (left) + WHERE IT HAPPENED map (right) ----
    by0, by1 = 844, 986
    # also-on panel, raised
    soft_shadow(img, (14, by0, 600, by1), radius=9, offset=(3, 4), alpha=100, blur=3)
    d = ImageDraw.Draw(img)
    card_face(d, (14, by0, 600, by1), CREAM, RED)
    d.text((26, by0 + 10), "ALSO ON FRIDAY 27 NOVEMBER", font=font(SANS_B, 12), fill=RED)
    col_w = 282
    for i, item in enumerate(ALSO_ON):
        col, r = divmod(i, 4)
        ix = 26 + col * col_w
        iy = by0 + 34 + r * 26
        d.text((ix, iy), f"{i + 1}.", font=font(SANS_B, 10), fill=RED)
        lines = wrap_text(d, item, font(SANS, 10), col_w - 22)
        ly = iy
        for line in lines[:2]:
            d.text((ix + 16, ly), line, font=font(SANS, 10), fill=INK)
            ly += 12
    # map panel, raised, bigger and more detailed
    soft_shadow(img, (612, by0, 1010, by1), radius=9, offset=(3, 4), alpha=100, blur=3)
    d = ImageDraw.Draw(img)
    card_face(d, (612, by0, 1010, by1), (232, 240, 244), NAVY)
    d.text((624, by0 + 10), "WHERE IT HAPPENED", font=font(SANS_B, 12), fill=NAVY)
    mx0, my0 = 612, by0 + 30
    # scale the map so every continent fits inside the panel
    for poly in CONTINENTS:
        pts = [(mx0 + px * 0.95, my0 + py * 0.8) for px, py in poly]
        d.polygon(pts, fill=(178, 192, 164), outline=(110, 128, 100))
    for (px, py) in MARKERS:
        mx, my = mx0 + px * 0.95, my0 + py * 0.8
        d.ellipse([mx - 3, my - 3, mx + 3, my + 3], fill=RED, outline=(255, 255, 255), width=1)
    d.text((624, by1 - 20), "21 places marked", font=font(SANS, 9), fill=MUTED)

    # ---- date check footer ----
    vgrad(d, (8, 992, W - 8, 1016), (18, 42, 66), (12, 30, 50))
    d.text((18, 999), "DATE CHECK", font=font(SANS_B, 11), fill=GOLD_LT)
    d.text((128, 999), "Every story on this page happened or was first reported on Friday 27 November 2026 (UTC).",
           font=font(SANS, 11), fill=(225, 230, 240))

    img.convert("RGB").save(OUT, optimize=True)
    print("saved", OUT)


if __name__ == "__main__":
    build()
