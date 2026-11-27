#!/usr/bin/env python3
"""Sum up 27 November 2026's world news in one image.

A newspaper front page drawn with pure Python (stdlib only) and encoded
as a PNG by hand. No network, no randomness, no clock: two runs write
identical bytes. Writes MAKEFUN_OUTPUT_DIR/entry.png (or /output/entry.png).

Stories (all first reported / leading the news cycle on Fri 27 Nov 2026):
  * Iranian drone strike in Kuwait kills two Italian technicians; Iran
    blamed, Tehran denies a role.
  * Thanksgiving storm wrecks the US East Coast: the 100th Macy's parade
    postponed for the first time in 100 years, 800,000+ without power.
  * Israeli strikes kill 10 in Gaza; Hamas weighs its response.
  * Massive fire at Bangkok's Bangchak oil refinery; nine hurt.
  * Diesel tanker capsizes off Ibiza; one dead, up to 7,000 tonnes aboard.
  * UK net migration falls to its lowest since 1997.
  * World Chess Championship, Game 3: Gukesh v Sindarov ends drawn.
  * Trump seeks a probe into "FAKE" GDP figures; Black Friday begins.
"""

import math
import os
import struct
import zlib

W = H = 1024

# ---------------------------------------------------------------- palette
PAPER = (246, 241, 230)
INK = (22, 26, 34)
NAVY = (20, 33, 61)
NAVY_DK = (13, 22, 42)
GOLD = (201, 162, 39)
CHARCOAL = (32, 33, 38)
SLATE = (56, 78, 108)
SLATE_DK = (44, 62, 88)
CARD = (255, 253, 247)
RED = (158, 32, 32)
ORANGE = (214, 104, 24)
TEAL = (16, 110, 130)
GREY = (110, 110, 104)
LGREY = (214, 210, 198)
WHITE = (255, 255, 255)
OFFWHITE = (238, 236, 228)
YELLOW = (244, 196, 48)
FLAME = (232, 116, 24)
FLAME_IN = (250, 204, 72)

# ------------------------------------------------------- 5x7 bitmap font
# Each glyph is 7 rows of 5 bits, written as strings of '0'/'1'.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
}


def text_width(text, scale):
    """Pixel width of text drawn at the given scale (6 px advance/char)."""
    return len(text) * 6 * scale


def wrap_text(text, scale, max_w):
    """Greedy word wrap; returns a list of lines fitting max_w pixels."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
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

    def hline(self, x, y, w, c):
        for xx in range(x, x + w):
            self.set(xx, y, c)

    def vline(self, x, y, h, c):
        for yy in range(y, y + h):
            self.set(x, yy, c)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            self.hline(cx - dx, cy + dy, 2 * dx + 1, c)

    def ring(self, cx, cy, r, t, c):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            dx2 = int(math.sqrt(max(0, (r - t) * (r - t) - dy * dy))) if abs(dy) < r - t else 0
            self.hline(cx - dx, cy + dy, dx - dx2, c)
            self.hline(cx + dx2 + 1, cy + dy, dx - dx2, c)

    def poly(self, pts, c):
        """Scanline fill of a simple polygon given as [(x, y), ...]."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.hline(int(xs[i]), y, int(xs[i + 1]) - int(xs[i]) + 1, c)

    def text(self, x, y, s, scale, c):
        s = s.upper()  # the bitmap font carries capitals only
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx

    def text_right(self, x_right, y, s, scale, c):
        self.text(x_right - text_width(s, scale), y, s, scale, c)

    def text_center(self, cx, y, s, scale, c):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, c)

    def paragraph(self, x, y, lines, scale, c, leading=None):
        lh = (7 * scale + 4) if leading is None else leading
        for ln in lines:
            self.text(x, y, ln, scale, c)
            y += lh
        return y


def png_bytes(cv):
    """Encode the canvas as a PNG (filter 0 per row), deterministically."""
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    data = zlib.compress(bytes(raw), 9)

    def chunk(kind, payload):
        out = struct.pack(">I", len(payload)) + kind + payload
        out += struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", data) + chunk(b"IEND", b""))


# ------------------------------------------------------------ pictograms
def burst(cv, cx, cy, r_out, r_in, c):
    """12-point explosion starburst."""
    pts = []
    for i in range(24):
        ang = math.pi * i / 12.0
        r = r_out if i % 2 == 0 else r_in
        pts.append((int(cx + r * math.cos(ang)),
                    int(cy + r * math.sin(ang))))
    cv.poly(pts, c)


def drone(cv, x, y, s, c):
    """Small quadcopter silhouette, s = body half-length."""
    cv.rect(x - s, y - 4, 2 * s, 8, c)
    cv.rect(x - s - 14, y - 16, 8, 4, c)
    cv.rect(x + s + 6, y - 16, 8, 4, c)
    cv.rect(x - s - 14, y + 12, 8, 4, c)
    cv.rect(x + s + 6, y + 12, 8, 4, c)
    cv.line(x - s, y, x - s - 10, y - 14, c)
    cv.line(x + s, y, x + s + 10, y - 14, c)
    cv.line(x - s, y, x - s - 10, y + 14, c)
    cv.line(x + s, y, x + s + 10, y + 14, c)
    cv.disc(x - s - 10, y - 16, 3, c)
    cv.disc(x + s + 10, y - 16, 3, c)
    cv.disc(x - s - 10, y + 16, 3, c)
    cv.disc(x + s + 10, y + 16, 3, c)
    cv.disc(x, y, 3, RED)


def storm_cloud(cv, x, y, w, c):
    """Storm cloud with rain and a lightning bolt."""
    cv.disc(x + 40, y + 26, 34, c)
    cv.disc(x + 90, y + 14, 42, c)
    cv.disc(x + 150, y + 26, 36, c)
    cv.rect(x + 10, y + 26, w - 20, 34, c)
    cv.rect(x + 10, y + 50, w - 20, 10, c)
    for i in range(6):
        rx = x + 24 + i * 34
        cv.line(rx, y + 74, rx - 8, y + 100, (150, 190, 230))
        cv.line(rx + 1, y + 74, rx - 7, y + 100, (150, 190, 230))
    bolt = [(x + w - 52, y + 66), (x + w - 34, y + 66), (x + w - 48, y + 92),
            (x + w - 30, y + 92), (x + w - 58, y + 128), (x + w - 44, y + 128),
            (x + w - 56, y + 100), (x + w - 66, y + 100)]
    cv.poly(bolt, YELLOW)


def flame(cv, x, y, h, c_out, c_in):
    """Flame pictogram, base at (x, y), height h."""
    w = h * 3 // 5
    outer = [(x, y), (x + w // 4, y - h * 2 // 3), (x + w // 2, y - h),
             (x + w * 3 // 4, y - h * 2 // 3), (x + w, y),
             (x + w * 3 // 4, y - h // 6), (x + w // 2, y - h // 3),
             (x + w // 4, y - h // 6)]
    cv.poly(outer, c_out)
    inner = [(x + w // 4, y - 4), (x + w // 2, y - h * 2 // 3),
             (x + w * 3 // 4, y - 4), (x + w // 2, y - h // 4)]
    cv.poly(inner, c_in)


def tanker(cv, x, y, w, c_hull, c_sea):
    """Capsized tanker: tilted hull, containers, waves."""
    hull = [(x, y), (x + w, y - 18), (x + w - 12, y + 22),
            (x + 12, y + 22)]
    cv.poly(hull, c_hull)
    cv.rect(x + 18, y - 34, 30, 16, ORANGE)
    cv.rect(x + 54, y - 30, 30, 12, GOLD)
    cv.rect(x + 90, y - 26, 26, 10, RED)
    for i in range(5):
        wx = x + i * (w // 4)
        cv.line(wx, y + 34, wx + 22, y + 34, c_sea)
        cv.line(wx + 8, y + 44, wx + 30, y + 44, c_sea)
    cv.line(x + 8, y + 26, x + w - 8, y + 26, c_sea)


def chessboard(cv, x, y, cell):
    """8x8 mini board with two kings."""
    for r in range(8):
        for col in range(8):
            if (r + col) % 2 == 0:
                cv.rect(x + col * cell, y + r * cell, cell, cell, WHITE)
            else:
                cv.rect(x + col * cell, y + r * cell, cell, cell, INK)
    cv.rect(x - 2, y - 2, 8 * cell + 4, 2, GOLD)
    cv.rect(x - 2, y + 8 * cell, 8 * cell + 4, 2, GOLD)
    cv.rect(x - 2, y - 2, 2, 8 * cell + 4, GOLD)
    cv.rect(x + 8 * cell, y - 2, 2, 8 * cell + 4, GOLD)
    kx, ky = x + 2 * cell + cell // 2, y + 6 * cell + cell // 2
    qx, qy = x + 5 * cell + cell // 2, y + 1 * cell + cell // 2
    cv.disc(kx, ky, cell // 2, WHITE)
    cv.disc(qx, qy, cell // 2, INK)
    cv.disc(kx, ky, 2, GOLD)
    cv.disc(qx, qy, 2, GOLD)


def bars_falling(cv, x, y, w, h_max, c):
    """Five descending bars (migration falling)."""
    bw = w // 6
    hs = [h_max, int(h_max * 0.82), int(h_max * 0.64),
          int(h_max * 0.46), int(h_max * 0.30)]
    for i, bh in enumerate(hs):
        bx = x + i * (bw + 4)
        cv.rect(bx, y + h_max - bh, bw, bh, c)
    cv.hline(x - 4, y + h_max + 2, w + 8, INK)


# ---------------------------------------------------------------- layout
def draw(cv):
    cv.rect(0, 0, W, H, PAPER)

    # --- masthead ------------------------------------------------------
    cv.rect(0, 0, W, 116, NAVY)
    cv.rect(0, 116, W, 6, GOLD)
    cv.text(28, 30, "THE WORLD IN ONE DAY", 4, WHITE)
    cv.text(28, 74, "SUMMING UP THE DAY'S WORLD NEWS", 2, GOLD)
    cv.text_right(996, 30, "FRIDAY 27 NOVEMBER 2026", 3, GOLD)
    cv.text_right(996, 74, "ONE DAY - ONE IMAGE", 2, OFFWHITE)

    # --- lead row ------------------------------------------------------
    # Kuwait (left, wide)
    cv.rect(24, 138, 640, 332, CHARCOAL)
    cv.rect(24, 138, 640, 8, RED)
    cv.text(44, 162, "MIDDLE EAST - LEAD STORY", 2, GOLD)
    burst(cv, 540, 330, 78, 34, ORANGE)
    burst(cv, 540, 330, 48, 20, YELLOW)
    burst(cv, 540, 330, 24, 10, WHITE)
    drone(cv, 560, 210, 26, (205, 205, 198))
    cv.text(44, 208, "DRONE STRIKE IN", 3, WHITE)
    cv.text(44, 240, "KUWAIT KILLS TWO", 3, WHITE)
    cv.text(44, 272, "ITALIANS", 3, WHITE)
    cv.paragraph(44, 330,
                 wrap_text("Iran blamed for the attack on an "
                           "air-defence site. Tehran denies any role. "
                           "Two Rheinmetall technicians dead; "
                           "a Kuwaiti officer and a Pakistani hurt.",
                           2, 400), 2, OFFWHITE)
    cv.text(44, 446, "REUTERS - NYT - BBC", 2, GREY)

    # Thanksgiving storm (right)
    cv.rect(680, 138, 320, 332, SLATE)
    cv.rect(680, 138, 320, 8, (150, 190, 230))
    cv.text(700, 162, "UNITED STATES", 2, YELLOW)
    storm_cloud(cv, 700, 206, 280, (168, 178, 190))
    cv.text(700, 330, "STORMS WRECK", 3, WHITE)
    cv.text(700, 362, "THANKSGIVING", 3, WHITE)
    cv.paragraph(700, 392,
                 wrap_text("Macy's 100th parade postponed, a first in "
                           "100 years. 800,000 lose power; flights axed.",
                           2, 280), 2, OFFWHITE)

    # --- middle row: three cards ---------------------------------------
    cards = [
        # x, header, kicker, headline, body, pictogram
        (24, RED, "GAZA",
         "ISRAEL KILLS 10 IN GAZA",
         "Hamas weighs response after strikes; 16 schoolchildren "
         "dead this month.", "blast"),
        (352, ORANGE, "THAILAND",
         "REFINERY BLAZE IN BANGKOK",
         "Nine hurt, three critically, as Bangchak shuts all "
         "units after the massive fire.", "flame"),
        (680, TEAL, "SPAIN",
         "TANKER CAPSIZES OFF IBIZA",
         "One dead; up to 7,000 tonnes of diesel aboard.",
         "tanker"),
    ]
    for x, hc, kicker, head, body, pic in cards:
        cv.rect(x, 486, 320, 244, CARD)
        cv.rect(x, 486, 320, 10, hc)
        cv.rect(x, 486, 320, 1, INK)
        cv.text(x + 16, 512, kicker, 2, hc)
        y = 540
        for ln in wrap_text(head, 3, 288):
            cv.text(x + 16, y, ln, 3, INK)
            y += 26
        cv.paragraph(x + 16, y + 6,
                     wrap_text(body, 2, 288), 2, (64, 64, 60))
        if pic == "blast":
            burst(cv, x + 250, 690, 34, 15, ORANGE)
            burst(cv, x + 250, 690, 18, 8, YELLOW)
            cv.text(x + 16, 692, "GAZA CITY", 2, GREY)
        elif pic == "flame":
            flame(cv, x + 236, 716, 52, FLAME, FLAME_IN)
            cv.text(x + 16, 692, "BANGKOK", 2, GREY)
        else:
            tanker(cv, x + 170, 690, 130, (70, 76, 88), TEAL)
            cv.text(x + 16, 692, "MEDITERRANEAN", 2, GREY)

    # --- bottom row: three cards ---------------------------------------
    cv.rect(24, 746, 320, 184, CARD)
    cv.rect(24, 746, 320, 10, INK)
    cv.text(44, 772, "SPORT - CHESS", 2, INK)
    chessboard(cv, 44, 800, 11)
    cv.text(152, 800, "GUKESH V", 2, INK)
    cv.text(152, 822, "SINDAROV", 2, INK)
    cv.text(152, 844, "DRAW GAME 3", 2, INK)
    cv.text(152, 868, "WORLD TITLE", 2, GREY)
    cv.text(152, 888, "MATCH LEVEL", 2, GREY)
    cv.text(44, 910, "DRAW AFTER THREE GAMES", 2, GREY)

    cv.rect(352, 746, 320, 184, CARD)
    cv.rect(352, 746, 320, 10, NAVY)
    cv.text(372, 772, "UNITED KINGDOM", 2, NAVY)
    bars_falling(cv, 372, 806, 180, 56, NAVY)
    cv.text(372, 880, "UK MIGRATION", 2, INK)
    cv.text(372, 902, "LOWEST SINCE 1997", 2, INK)

    cv.rect(680, 746, 320, 184, CARD)
    cv.rect(680, 746, 320, 10, GOLD)
    cv.text(700, 772, "ECONOMY - USA", 2, (120, 90, 10))
    cv.paragraph(700, 800,
                 wrap_text("TRUMP SEEKS PROBE OF 'FAKE' GDP FIGURES "
                           "AFTER GROWTH REVISED TO 4.3%.",
                           2, 280), 2, INK)
    cv.rect(700, 872, 280, 2, GOLD)
    cv.text(700, 888, "BLACK FRIDAY SALES BEGIN", 2, RED)

    # --- footer --------------------------------------------------------
    cv.rect(0, 946, W, 2, GOLD)
    cv.text_center(512, 966, "FRIDAY 27 NOVEMBER 2026 - THE WORLD'S "
                   "NEWS IN ONE IMAGE", 2, INK)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    cv = Canvas(W, H, PAPER)
    draw(cv)
    data = png_bytes(cv)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
