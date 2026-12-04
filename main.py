#!/usr/bin/env python3
"""News-image entry for make.fun competition news-image-20261204.

Draws, with the Python standard library only, one 1024x1024 front-page
image summing up Friday 4 December 2026 in six verified stories:

  1. Kim Jong Un returns home at dawn after his first state visit to
     China in over 40 years (Reuters, 4 Dec).
  2. India's Parliament passes the delimitation and women's quota bills;
     Rajya Sabha 177-65, Lok Sabha to grow to 850 seats, a third of
     seats reserved for women (Reuters / The Hindu BusinessLine, 3-4 Dec).
  3. A magnitude 5.5 earthquake strikes Corum province, Turkey; felt in
     Ankara (Reuters / AFAD, 3 Dec).
  4. The UN/WMO warns the strongest El Nino ever recorded is set to peak
     this December-January (UN/WMO, 3-4 Dec).
  5. President Trump signs 63 pardons and commutations (AP, 4 Dec).
  6. Iran vows to break the US naval blockade of its oil exports in the
     Strait of Hormuz (daily briefings, 4 Dec).

Run:  python3 main.py
Writes entry.png to $MAKEFUN_OUTPUT_DIR, or to /output when that
directory exists, otherwise to the current directory. The output is
deterministic: two runs write identical bytes.
"""

import math
import os
import struct
import sys
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- font ----
# A 5x7 pixel font. Each glyph is 7 rows; each row is a 5-bit number,
# most significant bit on the left.
FONT = {
    "A": (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "B": (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    "C": (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    "D": (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    "E": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    "F": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    "G": (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    "H": (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "I": (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "J": (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    "K": (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    "L": (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    "M": (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    "N": (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    "O": (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "P": (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    "Q": (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    "R": (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    "S": (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    "T": (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "U": (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "V": (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    "X": (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    "Y": (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    "Z": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F),
    "3": (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    " ": (0, 0, 0, 0, 0, 0, 0),
    ".": (0, 0, 0, 0, 0, 0x0C, 0x0C),
    ",": (0, 0, 0, 0, 0x0C, 0x04, 0x08),
    ";": (0, 0x0C, 0x0C, 0, 0x0C, 0x04, 0x08),
    "'": (0x04, 0x04, 0x08, 0, 0, 0, 0),
    "-": (0, 0, 0, 0x0E, 0, 0, 0),
    ":": (0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0),
    "/": (0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10),
    "%": (0x19, 0x19, 0x02, 0x04, 0x08, 0x13, 0x13),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0, 0x04),
    "?": (0x0E, 0x11, 0x01, 0x02, 0x04, 0, 0x04),
    "+": (0, 0x04, 0x04, 0x1F, 0x04, 0x04, 0),
    "=": (0, 0, 0x1F, 0, 0x1F, 0, 0),
}


def char_advance(scale):
    """Horizontal advance of one glyph cell at the given scale."""
    return 6 * scale - 1 if scale >= 2 else 6


def text_width(text, scale):
    return len(text) * char_advance(scale)


# -------------------------------------------------------------- canvas ----
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = color

    def rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                self.px[base:base + 3] = color
                base += 3

    def circle(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(r * r - dy * dy))
            self.rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)

    def disc_outline(self, cx, cy, r, color, width=2):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(r * r - dy * dy))
            for t in range(width):
                self.set(cx - dx + t, cy + dy, color)
                self.set(cx + dx - t, cy + dy, color)

    def line(self, x0, y0, x1, y1, color, width=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        half = width // 2
        while True:
            self.rect(x - half, y - half, width, width, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def poly(self, points, color):
        """Filled polygon (scanline fill)."""
        if len(points) < 3:
            return
        ys = [p[1] for p in points]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(points)
            for i in range(n):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    t = (y - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.rect(int(xs[i]), y, int(xs[i + 1]) - int(xs[i]) + 1, 1, color)

    def text(self, x, y, s, color, scale=2):
        adv = char_advance(scale)
        cx = x
        for ch in s.upper():
            glyph = FONT.get(ch, FONT["?"])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
            cx += adv
        return cx

    def text_centered(self, cx, y, s, color, scale=2):
        self.text(cx - text_width(s, scale) // 2, y, s, color, scale)

    def wrap(self, s, scale, max_width):
        """Greedy word wrap; returns a list of lines."""
        adv = char_advance(scale)
        max_chars = max(1, max_width // adv)
        lines = []
        for paragraph in s.split("\n"):
            words = paragraph.split(" ")
            cur = ""
            for word in words:
                trial = word if not cur else cur + " " + word
                if len(trial) <= max_chars:
                    cur = trial
                else:
                    if cur:
                        lines.append(cur)
                    cur = word
            if cur:
                lines.append(cur)
        return lines


# -------------------------------------------------------------- colors ----
PAPER = bytes((245, 239, 227))
INK = bytes((27, 27, 27))
NAVY = bytes((20, 33, 61))
NAVY_LIGHT = bytes((36, 52, 84))
RED = bytes((192, 57, 43))
WHITE = bytes((255, 255, 255))
PANEL = bytes((255, 255, 255))
PANEL_LINE = bytes((206, 200, 184))
SUB = bytes((74, 74, 74))

# ------------------------------------------------------------- stories ----
# (tag, tag colour, picture tint, headline lines, sub-caption, picture key)
STORIES = [
    ("ASIA", bytes((31, 78, 121)), bytes((220, 233, 245)),
     ["KIM HEADS HOME", "AFTER CHINA TRIP"],
     "FIRST STATE VISIT TO CHINA IN OVER 40 YEARS ENDS AT DAWN",
     "train"),
    ("INDIA", bytes((176, 101, 0)), bytes((253, 235, 208)),
     ["PARLIAMENT PASSES", "WOMEN'S QUOTA"],
     "LOK SABHA TO GROW TO 850 SEATS; A THIRD RESERVED FOR WOMEN",
     "parliament"),
    ("DISASTER", bytes((120, 40, 31)), bytes((234, 237, 237)),
     ["QUAKE SHAKES", "CENTRAL TURKEY"],
     "MAGNITUDE 5.5 HITS CORUM; FELT IN ANKARA",
     "quake"),
    ("CLIMATE", bytes((36, 113, 163)), bytes((214, 234, 248)),
     ["RECORD EL NINO", "SET TO PEAK"],
     "UN: STRONGEST EVER RECORDED; PEAK DUE DEC-JAN",
     "elnino"),
    ("USA", bytes((27, 79, 114)), bytes((249, 243, 220)),
     ["TRUMP SIGNS 63", "PARDONS"],
     "CLEMENCY FOR DRUG AND CLEAN-AIR CASES",
     "pardons"),
    ("MIDDLE EAST", bytes((17, 120, 100)), bytes((209, 242, 235)),
     ["IRAN VOWS TO", "BREAK BLOCKADE"],
     "US NAVAL BLOCKADE OF OIL EXPORTS IN HORMUZ",
     "tanker"),
]


# ----------------------------------------------------------- pictograms ----
def draw_train(c, x, y, w, h):
    # Locomotive crossing the panel: body, windows, wheels, rails.
    body_y = y + h // 3
    body_h = h // 3
    c.rect(x + 14, body_y, w - 28, body_h, bytes((31, 78, 121)))
    c.rect(x + 14, body_y, w - 28, 8, RED)
    win = bytes((255, 255, 255))
    for i in range(4):
        wx = x + 30 + i * ((w - 70) // 4)
        c.rect(wx, body_y + 14, 34, 22, win)
    c.rect(x + w - 46, body_y + 14, 26, 22, bytes((174, 214, 241)))
    for i in range(3):
        cx = x + 44 + i * ((w - 88) // 2)
        c.circle(cx, body_y + body_h + 12, 12, bytes((27, 27, 27)))
        c.circle(cx, body_y + body_h + 12, 5, bytes((255, 255, 255)))
    c.line(x + 6, body_y + body_h + 26, x + w - 6, body_y + body_h + 26,
           bytes((27, 27, 27)), 4)
    # Sun above the train.
    c.circle(x + w - 44, y + 26, 18, bytes((243, 156, 18)))
    c.circle(x + w - 44, y + 26, 12, bytes((247, 220, 111)))


def draw_parliament(c, x, y, w, h):
    # Dome, drum and columns of a parliament building.
    cx = x + w // 2
    base_y = y + h - 26
    dome_c = bytes((176, 101, 0))
    c.circle(cx, base_y - 52, 46, dome_c)
    c.rect(cx - 46, base_y - 52, 92, 52, dome_c)  # clip the dome's bottom
    c.rect(cx - 4, base_y - 112, 8, 16, dome_c)   # finial
    c.circle(cx, base_y - 116, 6, dome_c)
    c.rect(cx - 58, base_y - 52, 116, 10, bytes((120, 66, 18)))
    col = bytes((255, 255, 255))
    for i in range(5):
        colx = x + 26 + i * ((w - 52 - 18) // 4)
        c.rect(colx, base_y - 42, 18, 42, col)
    c.rect(x + 10, base_y, w - 20, 10, bytes((120, 66, 18)))
    c.rect(x + 4, base_y + 10, w - 8, 8, bytes((120, 66, 18)))


def draw_quake(c, x, y, w, h):
    # Seismograph zigzag over cracked ground.
    mid = y + h // 2 - 10
    pts = []
    steps = 16
    for i in range(steps + 1):
        px = x + 10 + i * ((w - 20) // steps)
        if i in (0, 1, 2, 14, 15, 16):
            py = mid
        else:
            py = mid + ((-1) ** i) * (18 + (i % 3) * 14)
        pts.append((px, py))
    for i in range(len(pts) - 1):
        c.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1],
               RED, 5)
    ground_y = y + h - 40
    c.rect(x + 8, ground_y, w - 16, 26, bytes((121, 85, 72)))
    c.line(x + w // 3, ground_y, x + w // 3 - 14, ground_y + 26,
           bytes((62, 39, 35)), 4)
    c.line(x + 2 * w // 3, ground_y, x + 2 * w // 3 + 12, ground_y + 26,
           bytes((62, 39, 35)), 4)
    # A small cracked house.
    hx, hy = x + w // 2 - 26, ground_y - 34
    c.poly([(hx, hy + 22), (hx + 26, hy), (hx + 52, hy + 22)],
           bytes((192, 57, 43)))
    c.rect(hx + 4, hy + 22, 44, 12, bytes((245, 239, 227)))


def draw_elnino(c, x, y, w, h):
    # Blazing sun over a warming ocean.
    cx, cy = x + w // 2, y + 52
    for k in range(8):
        ang = math.pi * k / 4
        c.line(int(cx + math.cos(ang) * 44), int(cy + math.sin(ang) * 44),
               int(cx + math.cos(ang) * 60), int(cy + math.sin(ang) * 60),
               bytes((243, 156, 18)), 5)
    c.circle(cx, cy, 36, bytes((243, 156, 18)))
    c.circle(cx, cy, 26, bytes((247, 220, 111)))
    sea_y = y + h - 58
    for row in range(3):
        yy = sea_y + row * 18
        col = bytes((36, 113, 163)) if row % 2 == 0 else bytes((46, 134, 193))
        for i in range(24):
            px = x + 10 + i * ((w - 20) // 24)
            py = yy + int(6 * math.sin(i * 0.9 + row))
            c.rect(px, py, (w - 20) // 24 + 2, 7, col)


def draw_pardons(c, x, y, w, h):
    # A signed pardon: document, lines of text, red seal, pen.
    dx, dy = x + w // 2 - 62, y + 18
    c.rect(dx, dy, 124, h - 52, WHITE)
    c.rect(dx, dy, 124, h - 52, bytes((0, 0, 0)))  # placeholder, overdrawn
    c.rect(dx + 2, dy + 2, 120, h - 56, WHITE)
    c.line(dx + 2, dy + 2, dx + 122, dy + 2, bytes((27, 27, 27)), 2)
    c.line(dx + 2, dy + h - 54, dx + 122, dy + h - 54, bytes((27, 27, 27)), 2)
    c.line(dx + 2, dy + 2, dx + 2, dy + h - 54, bytes((27, 27, 27)), 2)
    c.line(dx + 122, dy + 2, dx + 122, dy + h - 54, bytes((27, 27, 27)), 2)
    for i in range(4):
        ly = dy + 26 + i * 18
        c.line(dx + 16, ly, dx + 108, ly, bytes((120, 124, 128)), 3)
    # Signature flourish.
    c.line(dx + 16, dy + h - 78, dx + 46, dy + h - 88, bytes((27, 27, 27)), 3)
    c.line(dx + 46, dy + h - 88, dx + 66, dy + h - 74, bytes((27, 27, 27)), 3)
    c.line(dx + 66, dy + h - 74, dx + 92, dy + h - 84, bytes((27, 27, 27)), 3)
    # Red seal.
    c.circle(dx + 96, dy + h - 78, 16, RED)
    c.circle(dx + 96, dy + h - 78, 9, bytes((255, 255, 255)))
    c.circle(dx + 96, dy + h - 78, 4, RED)


def draw_tanker(c, x, y, w, h):
    # Oil tanker in a narrow strait, between two cliffs.
    sea_y = y + h - 46
    c.rect(x + 8, y + 14, 34, sea_y - y - 6, bytes((121, 85, 72)))
    c.rect(x + w - 42, y + 14, 34, sea_y - y - 6, bytes((121, 85, 72)))
    c.rect(x + 8, y + 14, 34, 12, bytes((93, 64, 55)))
    c.rect(x + w - 42, y + 14, 34, 12, bytes((93, 64, 55)))
    # Hull and containers.
    hull_y = sea_y - 34
    c.poly([(x + 44, hull_y + 26), (x + 44, hull_y + 8),
            (x + 62, hull_y), (x + w - 62, hull_y),
            (x + w - 44, hull_y + 8), (x + w - 44, hull_y + 26)],
           bytes((17, 120, 100)))
    c.rect(x + 66, hull_y - 22, 44, 22, RED)
    c.rect(x + 116, hull_y - 22, 44, 22, bytes((243, 156, 18)))
    c.rect(x + 166, hull_y - 22, 44, 22, bytes((36, 113, 163)))
    c.rect(x + w - 96, hull_y - 40, 34, 40, bytes((255, 255, 255)))
    c.line(x + w - 79, hull_y - 40, x + w - 79, hull_y - 56,
           bytes((27, 27, 27)), 4)
    # Waves.
    for row in range(2):
        yy = sea_y + 6 + row * 14
        for i in range(20):
            px = x + 10 + i * ((w - 20) // 20)
            py = yy + int(5 * math.sin(i * 0.8 + row * 2))
            c.rect(px, py, (w - 20) // 20 + 2, 6, bytes((26, 82, 118)))


PICTURES = {
    "train": draw_train,
    "parliament": draw_parliament,
    "quake": draw_quake,
    "elnino": draw_elnino,
    "pardons": draw_pardons,
    "tanker": draw_tanker,
}


# -------------------------------------------------------------- layout ----
def draw_panel(c, x, y, w, h, number, story):
    tag, tag_color, tint, headlines, sub, pic = story
    c.rect(x, y, w, h, PANEL)
    # Border.
    c.line(x, y, x + w - 1, y, PANEL_LINE, 2)
    c.line(x, y + h - 1, x + w - 1, y + h - 1, PANEL_LINE, 2)
    c.line(x, y, x, y + h - 1, PANEL_LINE, 2)
    c.line(x + w - 1, y, x + w - 1, y + h - 1, PANEL_LINE, 2)
    # Tag strip.
    c.rect(x + 2, y + 2, w - 4, 34, tag_color)
    c.text(x + 14, y + 10, tag, WHITE, 2)
    c.text(x + w - 14 - text_width(number, 2), y + 10, number, WHITE, 2)
    # Picture area.
    pic_y = y + 36
    pic_h = 178
    c.rect(x + 2, pic_y, w - 4, pic_h, tint)
    PICTURES[pic](c, x + 10, pic_y + 6, w - 20, pic_h - 12)
    # Headline.
    hy = pic_y + pic_h + 14
    for line in headlines:
        c.text(x + 14, hy, line, NAVY, 3)
        hy += 28
    # Sub-caption, wrapped.
    sy = hy + 8
    for line in c.wrap(sub, 2, w - 28):
        c.text(x + 14, sy, line, SUB, 2)
        sy += 19


def build():
    c = Canvas(W, H, PAPER)
    # Masthead.
    c.rect(16, 16, W - 32, 132, NAVY)
    c.text_centered(W // 2, 34, "THE WORLD IN ONE PICTURE", WHITE, 4)
    c.text_centered(W // 2, 82, "FRIDAY, 4 DECEMBER 2026", WHITE, 5)
    c.rect(16, 148, W - 32, 6, RED)
    # Six panels: 3 columns x 2 rows.
    margin = 16
    gap = 16
    col_w = (W - 2 * margin - 2 * gap) // 3
    row_h = 390
    grid_y = 170
    for i, story in enumerate(STORIES):
        col = i % 3
        row = i // 3
        x = margin + col * (col_w + gap)
        y = grid_y + row * (row_h + gap)
        draw_panel(c, x, y, col_w, row_h, "%02d" % (i + 1), story)
    # Footer.
    c.text_centered(W // 2, 978, "SIX STORIES FROM FRIDAY 4 DECEMBER 2026",
                    SUB, 2)
    return c


# ----------------------------------------------------------------- png ----
def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def encode_png(c):
    raw = bytearray()
    stride = c.w * 3
    for y in range(c.h):
        raw.append(0)
        raw += c.px[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", c.w, c.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


def output_dir():
    env = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env:
        return env
    if os.path.isdir("/output"):
        return "/output"
    return "."


def main():
    canvas = build()
    data = encode_png(canvas)
    out = output_dir()
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    # Gate self-check, mirroring the kit starter's warnings.
    problems = []
    if len(data) > 1048576:
        problems.append("picture cap: entry.png is %d bytes (max 1048576)"
                        % len(data))
    if W > 1024 or H > 1024:
        problems.append("picture cap: entry.png is %dx%d pixels (max 1024x1024)"
                        % (W, H))
    print("wrote %s (%d bytes, %dx%d pixels)"
          % (path, len(data), W, H))
    for p in problems:
        print("gate: " + p, file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
