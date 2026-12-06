# THE WORLD TODAY — one-page newspaper image for Sunday 6 December 2026.
#
# Renders entry.png (1024x1024, PNG) deterministically from the verified
# stories embedded below as constants. Pure Python 3.13 standard library:
# a hand-built 5x7 bitmap font draws every glyph, a tiny raster canvas
# draws the masthead, story blocks and flat pictograms, and a hand-rolled
# PNG encoder (zlib + CRC32) writes the file. No network, no files read,
# no timestamps in the output, so two runs write identical bytes.
#
# Run locally:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
# (the grader runs it as main.py with Python 3.13; out/ defaults to ./out)

import os
import struct
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
W, H = 1024, 1024

# ------------------------------------------------------------------ palette
PAPER = (247, 242, 231)   # newsprint cream
INK = (18, 18, 18)        # near-black ink
GREY = (110, 104, 90)     # muted rule / caption ink
RED = (168, 32, 28)       # restrained red for kickers only
BLUE = (28, 58, 110)      # flag blue / sea
ORANGE = (214, 110, 20)   # flame
TEAL = (24, 96, 88)       # sea green

# ------------------------------------------------------- 5x7 bitmap font
# Each glyph: 7 rows of 5 cells, "#" = ink, "." = blank.
_G = {
"A": ("##.##", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
"B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
"C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
"D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
"E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
"F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
"G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
"H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
"I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
"J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
"K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
"L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
"M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
"N": ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
"O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
"P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
"Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
"R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
"S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
"T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
"U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
"V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
"W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
"X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
"Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
"Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
"a": (".....", ".....", ".####", "....#", ".####", "#...#", ".####"),
"b": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
"c": (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
"d": ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
"e": (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
"f": ("..##.", ".#...", ".#...", "####.", ".#...", ".#...", ".#..."),
"g": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
"h": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
"i": (".....", "..#..", ".....", ".##..", "..#..", "..#..", ".###."),
"j": (".....", "...#.", ".....", "..##.", "...#.", "...#.", ".##.."),
"k": ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
"l": (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
"m": (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
"n": (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
"o": (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
"p": (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
"q": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
"r": (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
"s": (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
"t": (".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."),
"u": (".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"),
"v": (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
"w": (".....", ".....", "#...#", "#...#", "#.#.#", "#.#.#", ".#.#."),
"x": (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
"y": (".....", ".....", "#...#", "#...#", ".####", "....#", ".###."),
"z": (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
"0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
"1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
"2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
"3": (".###.", "#...#", "....#", "..##.", "....#", "#...#", ".###."),
"4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
"5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
"6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
"7": ("#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."),
"8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
"9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
"!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
"?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
"'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
'"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
"-": (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
"–": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
"—": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
"(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
"/": ("....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."),
"%": ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.#.#", "#..##"),
"$": ("..#..", ".####", "#.#.#", ".###.", "..#.#", "####.", "..#.."),
"&": (".##..", "#..#.", "#..#.", ".#...", "#.#.#", "#..#.", ".##.#"),
"*": (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
"+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
"=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
"#": (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
"@": (".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."),
"_": (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
"•": (".....", ".....", ".##..", ".##..", ".....", ".....", "....."),
"[": (".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
"]": (".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###."),
"<": ("...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#."),
">": (".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#..."),
"°": ("..#..", ".#.#.", ".#.#.", "..#..", ".....", ".....", "....."),
" ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
}
# Fallbacks for look-alike punctuation.
_G["’"] = _G["'"]
_G["‘"] = _G["'"]
_G["“"] = _G['"']
_G["”"] = _G['"']

# ------------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, c)

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c):
        # Bresenham
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill and d <= r * r:
                    self.set(xx, yy, c)
                elif not fill and abs(d - r * r) <= r:
                    self.set(xx, yy, c)

    def triangle(self, x0, y0, x1, y1, x2, y2, c):
        # scanline fill
        xs = sorted([(x0, y0), (x1, y1), (x2, y2)], key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = xs
        def edge(xa, ya, xb, yb, y):
            if yb == ya:
                return xa
            return xa + (xb - xa) * (y - ya) / (yb - ya)
        for y in range(ay, cy + 1):
            if y < by:
                xa, xb = edge(ax, ay, bx, by, y), edge(ax, ay, cx, cy, y)
            else:
                xa, xb = edge(bx, by, cx, cy, y), edge(ax, ay, cx, cy, y)
            for x in range(int(min(xa, xb)), int(max(xa, xb)) + 1):
                self.set(x, y, c)


def text_w(s, scale):
    return sum((6 if ch != " " else 6) for ch in s) * scale - scale


def draw_text(cv, x, y, s, scale, c):
    cx = x
    for ch in s:
        g = _G.get(ch, _G[" "])
        for r, row in enumerate(g):
            for col, cell in enumerate(row):
                if cell == "#":
                    cv.rect(cx + col * scale, y + r * scale, scale, scale, c)
        cx += 6 * scale
    return cx


def draw_centered(cv, cx, y, s, scale, c):
    draw_text(cv, cx - text_w(s, scale) // 2, y, s, scale, c)


def wrap(s, max_w, scale):
    words = s.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if text_w(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_para(cv, x, y, s, max_w, scale, c, lh=None):
    lh = lh or (9 * scale)
    for line in wrap(s, max_w, scale):
        draw_text(cv, x, y, line, scale, c)
        y += lh
    return y

# ------------------------------------------------------------- pictograms
def icon_flag(cv, x, y, w, h):
    # US flag, stylised: stripes + blue canton with star dots.
    stripe = max(2, h // 13)
    for i in range(13):
        c = RED if i % 2 == 0 else PAPER
        cv.rect(x, y + i * stripe, w, stripe, c)
    cw, ch = w * 2 // 5, stripe * 7
    cv.rect(x, y, cw, ch, BLUE)
    for r in range(4):
        for col in range(5):
            sx = x + 6 + col * (cw - 12) // 4
            sy = y + 5 + r * (ch - 10) // 3
            cv.rect(sx, sy, 3, 3, PAPER)
    cv.rect(x, y, w, 1, INK)
    cv.rect(x, y + h - 1, w, 1, INK)


def icon_tunnel(cv, x, y, w, h):
    cv.rect(x, y, w, h, (60, 52, 44))
    # tunnel mouth: dark rectangular opening with the fire inside
    mx, mw, mh = x + w // 2 - 42, 84, h - 12
    cv.rect(mx, y + 6, mw, mh, (22, 19, 17))
    cv.rect(mx - 4, y + 2, mw + 8, 4, INK)
    # flame
    fx, fy = x + w // 2, y + h // 2 + 4
    cv.triangle(fx - 11, fy + 12, fx, fy - 14, fx + 11, fy + 12, ORANGE)
    cv.triangle(fx - 5, fy + 12, fx, fy - 2, fx + 5, fy + 12, (240, 200, 40))
    # road line
    cv.rect(x, y + h - 5, w, 3, PAPER)
    cv.rect(x + w // 2 - 2, y + h - 12, 4, 4, PAPER)


def icon_mine(cv, x, y, w, h):
    cv.rect(x, y, w, h, (214, 196, 160))
    # mountains
    cv.triangle(x, y + h, x + w // 3, y + h // 4, x + w * 2 // 3, y + h, (120, 96, 66))
    cv.triangle(x + w // 3, y + h, x + w * 5 // 6, y + h // 6, x + w, y + h, (96, 76, 52))
    # shaft entrance
    cv.rect(x + w // 2 - 14, y + h - 34, 28, 34, (30, 26, 22))
    cv.rect(x + w // 2 - 18, y + h - 38, 36, 4, INK)
    # gold nuggets
    cv.circle(x + w // 5, y + h - 10, 5, (222, 178, 40))
    cv.circle(x + w * 4 // 5, y + h - 8, 4, (222, 178, 40))


def icon_jet(cv, x, y, w, h):
    cv.rect(x, y, w, h, (196, 214, 226))
    # sea
    cv.rect(x, y + h * 3 // 4, w, h // 4, BLUE)
    cv.hline(x, y + h * 3 // 4 + 5, w, PAPER, 2)
    # jet, nose left: fuselage bar + nose + swept wings + tail fin
    cy = y + h // 2 - 4
    cv.rect(x + 30, cy - 4, w - 72, 8, INK)
    cv.triangle(x + 30, cy - 4, x + 30, cy + 4, x + 8, cy, INK)
    cv.triangle(x + w // 2 - 12, cy - 4, x + w // 2 + 34, cy - 4,
                x + w // 2 + 8, y + 6, INK)
    cv.triangle(x + w // 2 - 12, cy + 4, x + w // 2 + 34, cy + 4,
                x + w // 2 + 8, y + h // 2 + 8, INK)
    cv.rect(x + w - 44, cy - 12, 6, 10, INK)
    # drone boat on the water
    cv.rect(x + w // 2 - 16, y + h * 3 // 4 + 4, 32, 5, PAPER)
    cv.rect(x + w // 2 - 4, y + h * 3 // 4 - 1, 8, 5, PAPER)


def icon_podium(cv, x, y, w, h):
    cv.rect(x, y, w, h, (226, 220, 208))
    # lectern
    cv.rect(x + w // 2 - 22, y + h // 2, 44, h // 2, (70, 58, 44))
    cv.rect(x + w // 2 - 28, y + h // 2 - 8, 56, 10, (70, 58, 44))
    # seal
    cv.circle(x + w // 2, y + h // 2 + 12, 10, PAPER)
    cv.circle(x + w // 2, y + h // 2 + 12, 10, INK, fill=False)
    # microphone
    cv.line(x + w // 2 + 14, y + h // 2 - 8, x + w // 2 + 26, y + h // 5, INK)
    cv.circle(x + w // 2 + 27, y + h // 5, 4, INK)
    # flags behind
    cv.rect(x + 8, y + 8, 4, h // 2, INK)
    cv.rect(x + 12, y + 8, 22, 14, RED)
    cv.rect(x + w - 34, y + 8, 4, h // 2, INK)
    cv.rect(x + w - 30, y + 8, 22, 14, BLUE)


def icon_chart(cv, x, y, w, h):
    cv.rect(x, y, w, h, (232, 228, 216))
    # axes
    cv.hline(x + 8, y + h - 12, w - 16, INK, 2)
    cv.vline(x + 8, y + 8, h - 20, INK, 2)
    # bars: four months, last one down (red)
    bw, gap = 14, 12
    vals = [0.55, 0.7, 0.62, 0.3]
    for i, v in enumerate(vals):
        bx = x + 20 + i * (bw + gap)
        bh = int((h - 30) * v)
        col = RED if i == 3 else TEAL
        cv.rect(bx, y + h - 12 - bh, bw, bh, col)
    # minus sign on the last bar
    cv.rect(x + 20 + 3 * (bw + gap) + 2, y + h - 12 - int((h - 30) * 0.3) - 12, 10, 3, RED)

# ---------------------------------------------------------------- stories
# Every fact below was verified in live reporting on 6 December 2026:
# US Army / AP / Reuters (Fort Hood), AP / Reuters (Reko Diq),
# Xinhua / CCTV (Fujian tunnel), CENTCOM / Reuters (F-16),
# AP / CNBC (Waltz, Bolton), US jobs report (AP).
LEAD = {
    "kicker": "UNITED STATES  —  FORT HOOD, TEXAS",
    "head": ["FORT HOOD GUNMAN", "EXECUTED BY FIRING SQUAD"],
    "dek": "Nidal Hasan, who killed 13 people in the 2009 attack, is put to "
           "death — the first U.S. military execution since 1961, and the "
           "first by firing squad since 1945.",
    "cap": "The 13-member firing squad fired at 1:14 p.m.; Hasan was "
          "pronounced dead at 1:17 p.m. Victims' families watched.",
}
STORIES = [
    {
        "kicker": "PAKISTAN",
        "head": "EIGHT HOSTAGES KILLED AT GOLD MINE",
        "body": "Militants seized about 30 workers at the Reko Diq mine. "
                "Eight hostages were killed before troops ended the siege.",
        "icon": icon_mine,
    },
    {
        "kicker": "CHINA",
        "head": "TUNNEL FIRE KILLS 26 IN FUJIAN",
        "body": "A truck fire in the Jikeng tunnel trapped a bus. "
                "Twenty-two died at the scene, four more in hospital.",
        "icon": icon_tunnel,
    },
    {
        "kicker": "U.S. – IRAN",
        "head": "F-16 DOWN NEAR HORMUZ; PILOT RESCUED",
        "body": "A U.S. F-16 went down near Hormuz. A drone boat rescued "
                "the pilot; the cause is under investigation.",
        "icon": icon_jet,
    },
    {
        "kicker": "WASHINGTON",
        "head": "WALTZ TO BE PRESS SECRETARY; BOLTON JAILED",
        "body": "Trump named Mike Waltz press secretary from 1 January. "
                "John Bolton got six months for keeping classified material.",
        "icon": icon_podium,
    },
]
ECONOMY = {
    "kicker": "ECONOMY",
    "head": "U.S. LOST 6,000 JOBS IN NOVEMBER",
    "body": "Employers cut jobs and unemployment stood at 4%, a surprise "
           "days before the Federal Reserve's rate decision.",
}
ALSO = ("Rain floods Gaza tent camps, aid groups warn of cold and disease  •  "
        "Heatwave tops 40°C across eastern Australia  •  "
        "Chelsea beat Liverpool 3–0  •  Bitcoin slides below $41,000  •  "
        "Gonzalez returns to Venezuela after 27 months in exile  •  "
        "MI6 chief: more than 600,000 Russian troops killed in Ukraine")

# ------------------------------------------------------------------ layout
def build():
    cv = Canvas(W, H, PAPER)
    MX = 28                      # side margin
    RW = W - 2 * MX              # content width

    # ---- masthead
    cv.hline(MX, 22, RW, INK, 3)
    draw_centered(cv, W // 2, 36, "THE WORLD TODAY", 8, INK)
    cv.hline(MX, 106, RW, INK, 3)
    draw_text(cv, MX, 118, "SUNDAY, 6 DECEMBER 2026", 2, INK)
    right = "ONE DAY  •  THE WORLD'S NEWS"
    draw_text(cv, W - MX - text_w(right, 2), 118, right, 2, INK)
    cv.hline(MX, 140, RW, INK, 2)
    cv.hline(MX, 144, RW, INK, 1)

    # ---- lead story
    y = 158
    draw_text(cv, MX, y, LEAD["kicker"], 2, RED)
    y += 22
    for line in LEAD["head"]:
        draw_text(cv, MX, y, line, 4, INK)
        y += 32
    # flag panel on the right of the lead
    px, py, pw, ph = 700, 158, 296, 128
    icon_flag(cv, px, py, pw, ph)
    cv.rect(px, py, pw, 2, INK)
    cv.rect(px, py + ph - 2, pw, 2, INK)
    y += 6
    y = draw_para(cv, MX, y, LEAD["dek"], 640, 2, INK) + 8
    draw_para(cv, MX, y, LEAD["cap"], 640, 2, GREY)
    draw_text(cv, px, py + ph + 12, "FORT HOOD, TEXAS —", 2, GREY)
    draw_text(cv, px, py + ph + 30, "THE BASE WHERE HE", 2, GREY)
    draw_text(cv, px, py + ph + 48, "KILLED 13 IN 2009.", 2, GREY)
    cv.hline(MX, 396, RW, INK, 2)

    # ---- story grid: two rows x two columns
    col_w = (RW - 24) // 2
    rows = [(STORIES[0], STORIES[1], 410), (STORIES[2], STORIES[3], 606)]
    for left, right, top in rows:
        for st, cx in ((left, MX), (right, MX + col_w + 24)):
            draw_text(cv, cx, top, st["kicker"], 2, RED)
            hy = top + 20
            for line in wrap(st["head"], col_w, 3):
                draw_text(cv, cx, hy, line, 3, INK)
                hy += 26
            iy = hy + 6
            st["icon"](cv, cx, iy, col_w, 44)
            by = iy + 44 + 8
            draw_para(cv, cx, by, st["body"], col_w, 2, INK, lh=17)
        cv.hline(MX, top + 184, RW, INK, 1)
    # vertical divider between the two columns
    cv.vline(MX + col_w + 12, 410, 380, GREY, 1)

    # ---- economy strip
    y = 800
    draw_text(cv, MX, y, ECONOMY["kicker"] + "  —  ", 2, RED)
    kx = MX + text_w(ECONOMY["kicker"] + "  —  ", 2)
    draw_text(cv, kx, y, ECONOMY["head"], 3, INK)
    draw_para(cv, MX, y + 30, ECONOMY["body"], RW, 2, INK)
    cv.hline(MX, 872, RW, INK, 2)

    # ---- also today
    y = 884
    draw_text(cv, MX, y, "ALSO TODAY", 2, RED)
    draw_para(cv, MX, y + 22, ALSO, RW, 2, INK, lh=17)

    # ---- footer
    cv.hline(MX, 978, RW, INK, 2)
    draw_text(cv, MX, 990,
              "Sources: AP, Reuters, U.S. Army, Xinhua, CCTV, CENTCOM — "
              "reported 6 Dec 2026.", 2, GREY)
    return cv

# -------------------------------------------------------------- PNG writer
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(cv, path):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    path.write_bytes(png)
    return len(png)


def main():
    env = os.environ.get("MAKEFUN_OUTPUT_DIR", "")
    if env:
        out_dir = Path(env) if os.path.isabs(env) else (ROOT / env).resolve()
    else:
        out_dir = ROOT / "out"
    # Never delete the output directory: the grader mounts it as a volume.
    out_dir.mkdir(parents=True, exist_ok=True)
    size = write_png(build(), out_dir / "entry.png")
    print(f"wrote {out_dir / 'entry.png'} ({size} bytes, {W}x{H})")


if __name__ == "__main__":
    main()
